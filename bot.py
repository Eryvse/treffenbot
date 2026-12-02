import os, re, json, time
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import requests
from playwright.sync_api import sync_playwright

BASE='https://www.treffeninfo.de/'
STATE=Path('posted.json')
seen=set(json.loads(STATE.read_text())) if STATE.exists() else set()
webhook=os.getenv('DISCORD_WEBHOOK_URL','')
preview=os.getenv('PREVIEW','true').lower()=='true'
images=os.getenv('ALLOW_IMAGES','false').lower()=='true'

def save():
    STATE.write_text(json.dumps(sorted(seen),indent=2)+'\n')

def post(embed):
    for _ in range(5):
        r=requests.post(webhook,json={'embeds':[embed],'allowed_mentions':{'parse':[]}},params={'wait':'true'},timeout=30)
        if r.status_code==429:
            time.sleep(float(r.json().get('retry_after',2))+0.2)
            continue
        if not r.ok: raise RuntimeError(f'Discord HTTP {r.status_code}')
        return
    raise RuntimeError('Discord rate limit')

with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(locale='de-DE')
    response=page.goto(BASE,wait_until='domcontentloaded',timeout=60000)
    if not response or not response.ok: raise RuntimeError('Startseite nicht erreichbar')
    def events():
        rows=page.locator('a[href]').evaluate_all('(xs)=>xs.map(a=>({url:a.href,text:a.innerText.trim(),image:a.querySelector("img")?.currentSrc||""}))')
        return {r['url'].split('#')[0]:r for r in rows if urlsplit(r['url']).netloc=='www.treffeninfo.de' and re.search(r'\((DE|AT|CH)\)',r['text']) and '☆' in r['text']}
    for _ in range(100):
        current=events()
        more=page.get_by_text('Weitere laden',exact=True).first
        if not more.is_visible(): break
        more.evaluate("element => element.click()")
        for i in range(30):
            page.wait_for_timeout(500)
            if len(events())>len(current): break
        else:
            if more.is_visible(): raise RuntimeError('Nachladen fehlgeschlagen; keine Posts versendet')
            break
    else: raise RuntimeError('Nachladegrenze erreicht')
    rows=events()
    counts=re.search(r'(\d+)\s+Events gefunden',page.locator('body').inner_text())
    if not rows:
        raise RuntimeError('Keine Treffen gefunden')

    if counts and len(rows) < int(counts.group(1)):
        print(f'WARNUNG: {len(rows)} von {counts.group(1)} Treffen erkannt')
        if len(rows) < int(counts.group(1)) * 0.98:
            raise RuntimeError('Unvollständige Liste')
    print(f'{len(rows)} Treffen erkannt, {len(set(rows)-seen)} neu')
    for url,r in rows.items():
        if url in seen: continue
        text=r['text']; before,after=text.split('☆',1)
        lines=[s.strip() for s in before.splitlines() if s.strip()]
        embed={'title':lines[-1][:256] if lines else 'Autotreffen','url':url,'description':after.strip()[:4000], 'color':5793266,'footer':{'text':'Quelle: treffeninfo.de • Angaben beim Veranstalter prüfen'}}
        if images and r['image'].startswith('https://'): embed['image']={'url':r['image']}
        if preview:
            print(json.dumps(embed,ensure_ascii=False)); continue
        if not webhook: raise RuntimeError('Webhook fehlt')
        post(embed); seen.add(url); save(); time.sleep(1)
    browser.close()
