# Arbeitsregeln für dieses Repository

- Sprache: Deutsch für Commits, README, Changelog und Zwischenmeldungen. Der übernommene Code ist türkisch kommentiert; neue Kommentare im Code sind englisch.
- Commit-Nachrichten und Pull-Request-Texte enthalten keine Zeile „Claude-Session:“ und keinen Link auf eine Sitzung. Eine Zeile „Co-Authored-By“ ist erlaubt.
- Öffentliche Texte (README, Changelog, Commits, Code-Kommentare) bleiben allgemein: keine Personennamen, Spielernamen, Zitate aus dem Chat oder Uhrzeiten.
- Keine Zugangsdaten oder API-Schlüssel im Repository. `config.json` des Windows-Programms ist ignoriert.
- Dies ist ein Fork von `aktalaybilisim/TranslateForever` (MIT). Änderungen am übernommenen Code klein und erkennbar halten (Kommentar „Fork:“), damit neue Versionen des Originals übernommen werden können. Lizenz- und Herkunftsvermerke bleiben stehen; neue Fremdquellen zuerst in `docs/fremdquellen.md` eintragen.
- Addon und Windows-Programm sprechen ein gemeinsames Protokoll (`addon/TranslateForever/Core.lua` und `app/bridge.py`, `app/main.pyw`). Änderungen daran immer auf beiden Seiten und so, dass ein Original-Programm unbekannte Felder ignoriert.
- Eine Lua-Datei darf höchstens 200 lokale Variablen auf oberster Ebene haben. Neue Hilfen in `Core.lua` kommen in die Tabelle `F`.
- Texte der Oberfläche: Schlüssel bestehender Texte sind türkisch, neue Texte englisch. Jeder Text braucht einen Eintrag in der deutschen Tabelle in `Locale.lua`.
- Vor jedem Release: `python tests/test_addon.py` (braucht `lupa`). Die Versionsnummer steht nur in `addon/TranslateForever/TranslateForever.toc`; ein veröffentlichtes Release baut Programm, Setup und Addon-Zip.
- Releases bündeln; nur kritische Fehler einzeln veröffentlichen.
- Im Spiel lässt sich hier nichts ausprobieren. Was nur durch die Tests gedeckt ist, im Changelog nicht als im Spiel geprüft ausgeben.
