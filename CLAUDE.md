# Arbeitsregeln für dieses Repository

- Sprache: Deutsch für Commits, README, Changelog und Zwischenmeldungen. Der übernommene Code ist türkisch kommentiert; neue Kommentare im Code sind englisch.
- Commit-Nachrichten und Pull-Request-Texte enthalten keine Zeile „Claude-Session:“ und keinen Link auf eine Sitzung. Eine Zeile „Co-Authored-By“ ist erlaubt.
- Öffentliche Texte (README, Changelog, Commits, Code-Kommentare) bleiben allgemein: keine Personennamen, Spielernamen, Zitate aus dem Chat oder Uhrzeiten.
- Keine Zugangsdaten oder API-Schlüssel im Repository. `config.json` des Windows-Programms ist ignoriert.
- Dies ist das Addon „Polyglot Chat Translator“, hervorgegangen aus einem Fork von `aktalaybilisim/TranslateForever` (MIT). Änderungen am übernommenen Code erkennbar halten (Kommentar „Fork:“), damit Fehlerbehebungen des Originals übernommen werden können. Globale Namen (Lua-Globals, Slash-Befehl, Fenster, Mutex, Datenordner) dürfen nicht mit dem Original kollidieren, weil beide zugleich installiert sein können. Lizenz- und Herkunftsvermerke bleiben stehen; neue Fremdquellen zuerst in `docs/fremdquellen.md` eintragen.
- Addon und Windows-Programm sprechen ein gemeinsames Protokoll (`addon/PolyglotChatTranslator/Core.lua` und `app/bridge.py`, `app/main.pyw`). Änderungen daran immer auf beiden Seiten und so, dass ein Original-Programm unbekannte Felder ignoriert.
- Eine Lua-Datei darf höchstens 200 lokale Variablen auf oberster Ebene haben. Neue Hilfen in `Core.lua` kommen in die Tabelle `F`.
- Texte der Oberfläche: Schlüssel bestehender Texte sind türkisch, neue Texte englisch. Angeboten werden Deutsch, Englisch und Türkisch, und alle drei müssen vollständig sein: Ein neuer Text braucht einen deutschen und einen türkischen Eintrag, im Addon in `Locale.lua`, im Windows-Programm in `app/i18n.py`. Fehlt einer, bricht der Bau ab (`python tests/test_addon.py every_interface_language`).
- Vor jedem Release: `python tests/test_addon.py` (braucht `lupa`). Die Versionsnummer steht nur in `addon/PolyglotChatTranslator/PolyglotChatTranslator.toc`; ein veröffentlichtes Release baut Programm, Setup und Addon-Zip.
- Releases bündeln; nur kritische Fehler einzeln veröffentlichen.
- Im Spiel lässt sich hier nichts ausprobieren. Was nur durch die Tests gedeckt ist, im Changelog nicht als im Spiel geprüft ausgeben.
