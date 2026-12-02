# Treffenbot – Testversion
1. Betreiber um Erlaubnis für automatischen Abruf und Bildnutzung bitten.
2. GitHub-Repository erstellen, Dateien inklusive .github/workflows/treffen.yml hochladen.
3. Settings → Secrets and variables → Actions → New repository secret: DISCORD_WEBHOOK_URL.
4. Actions → Autotreffen → Run workflow. Standardmäßig nur Vorschau, keine Posts. Logs prüfen: Anzahl, Titel, Datum, Ort und Vollständigkeit.
5. Erst nach erfolgreichem Test und Erlaubnis unter Variables PREVIEW=false setzen. Für erlaubte Bilder ALLOW_IMAGES=true setzen. Erster Echtlauf postet alle gefundenen Treffen.
6. Actions → Autotreffen → Run workflow. Danach stündlich, ungefähr Minute 17.

Die Selektoren wurden aus der öffentlich sichtbaren Liste abgeleitet, nicht am Live-DOM getestet. Bei Fehlern nicht freischalten. Bilder werden nur verwendet, wenn die Listenkarte ein erkanntes Bild enthält; keine Garantie für das richtige Veranstaltungsbild. Keine Bearbeitung von Absagen oder Änderungen. Duplikatschutz durch URL und Git-Datei; falls Zustandscommit fehlschlägt, können Posts wiederholt werden. GitHub-Zeitpläne können sich verzögern. Private Repositories haben ein Freikontingent; Browserinstallation kann es überschreiten. Öffentliche Repositories mit Standardrunner sind für diesen Zweck kostenlos, Code und URL-Liste sind öffentlich, Secret bleibt geheim. Kein kostenpflichtiges Budget aktivieren. Bei Inaktivität können Zeitpläne deaktiviert werden.
