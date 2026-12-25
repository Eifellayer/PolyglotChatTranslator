<p align="center"><img src="docs/logo/polyglot-logo.png" width="180" alt="Logo von Polyglot Chat Translator"></p>

# Polyglot Chat Translator

Chat-Übersetzung für World of Warcraft (Forever, Classic Era, Retail): Fremdsprachige Zeilen im Chat werden von selbst in deine Sprache übersetzt, deine Antworten auf Wunsch in die Sprache der anderen. Übersetzt wird über einen Online-Dienst oder über eine eingebaute lokale KI, die ohne Internet auf deinem Rechner läuft.

Hervorgegangen aus [TranslateForever](https://github.com/aktalaybilisim/TranslateForever) von PlusWorks Studio (MIT). Dessen Anleitung steht unverändert in [README.original.md](README.original.md).

![Eigene Zeilen auf Deutsch getippt, auf Englisch gesendet, eine davon im RP-Modus](docs/screenshots/polyglot-programm.png)

![Ankommende Zeilen auf Englisch, darunter die deutsche Übersetzung im Spielchat](docs/screenshots/polyglot-ankommend.png)

Das Addon kann nicht selbst ins Internet. Übersetzt wird deshalb vom Windows-Programm `PolyglotChatTranslator.exe`, das neben dem Spiel läuft. Addon und Programm gehören zusammen.

## Schnellstart

1. **Laden:** Unter [Releases](../../releases/latest) das Setup `PolyglotChatTranslator-setup-<Version>.exe` und die Addon-Datei `PolyglotChatTranslator-addon-<Version>.zip` holen.
2. **Addon einspielen:** Den Ordner `PolyglotChatTranslator` aus der Zip-Datei nach `World of Warcraft/_forever_/Interface/AddOns/` entpacken.
3. **Programm installieren:** Das Setup ausführen und das Programm starten. Es läuft neben dem Spiel und sitzt als Symbol neben der Uhr. Windows zeigt beim ersten Start des Setups meist „Der Computer wurde durch Windows geschützt“, weil das Setup nicht signiert ist. Dann auf „Weitere Informationen“ und „Trotzdem ausführen“ klicken.
4. **Prüfen:** Im Spiel `/pct test` eingeben. Kommt „Die Verbindung funktioniert“, ist alles fertig.
5. **Spielen:** Fremdsprachige Zeilen in Gruppe, Schlachtzug, Gilde, „Sagen“ und Flüstern werden ab jetzt von selbst übersetzt.

Ohne Internet übersetzen: Im Programm die Einstellungen öffnen, „Eingebaute lokale KI“ wählen, ein Modell aussuchen und auf „Lokale KI einrichten“ klicken. Das lädt einmalig das Sprachmodell.

Die Kurzanleitung steht auch im Spiel: `/pct settings`, Seite „Hilfe“.

## Funktionen

- **Deine Sprache frei wählbar.** Beim ersten Start gilt die Sprache des Spielclients, ändern lässt sie sich in den Einstellungen. Oberfläche auf Deutsch, Englisch oder Türkisch (`/pct lang de`, `/pct lang en`, `/pct lang tr`).
- **Fremdsprachiges wird von selbst übersetzt.** Schreibt jemand in Gruppe, Schlachtzug, Instanz, Gilde, „Sagen“ oder per Flüstern nicht in deiner Sprache, folgt auf die Zeile die Übersetzung mit Herkunft, zum Beispiel `(aus Russisch übersetzt)`. Zeilen in deiner Sprache und Spielkürzel wie „gz“ bleiben unberührt.
- **Sprachknöpfe neben dem Chat.** Deine Sprache und Englisch sind immer da; für jede im Chat erkannte Sprache kommt ein Knopf dazu (`RU`, `DA` …). Ein Klick legt fest, in welcher Sprache deine Nachrichten rausgehen.
- **Sprache je Spieler.** Das Addon merkt sich, in welcher Sprache jemand zuletzt geschrieben hat. Flüstern an diesen Spieler geht in seiner Sprache raus.
- **Rechtschreibprüfung.** Nachrichten in deiner eigenen Sprache korrigiert das Programm vor dem Senden (Rechtschreibung, Grammatik, Satzzeichen). Braucht einen KI-Dienst, etwa die lokale KI.
- **Unsicher bei der Rechtschreibung?** Schreib einfach drauflos. Die lokale KI auf deinem PC kann deine Nachricht korrigieren, bevor sie im Chat landet. So muss dich keine Legasthenie und kein Tippfehler vom Mitreden abhalten.
- **Lokale KI ohne Internet.** Ein Knopf in den Einstellungen des Programms lädt einmalig ein Sprachmodell und das Programm llama.cpp. Zur Wahl stehen mehrere Modelle von etwa 3 bis 19 GB Arbeitsspeicher (Gemma 4 und Gemma 3). Gerechnet wird auf dem Prozessor oder, wenn gewünscht, auf der Grafikkarte; den Grafikspeicher teilt das Programm von selbst ein oder du legst ihn fest. „Modelle vergleichen“ misst, welches Modell auf deinem PC schnell genug ist.
- **Online-Dienste.** Google Übersetzer ohne Schlüssel, oder mit eigenem Schlüssel unter anderem Claude und ChatGPT. Eigene Nachrichten können über einen anderen Dienst laufen als die der anderen.
- **Erst lesen, dann senden** (Knopf „Prüfen“ am Chat oder `/pct review`): Die Übersetzung deiner Nachricht wartet im Chatfeld, bis du sie mit Enter abschickst.
- **Eigenes Fenster für Übersetzungen**, damit ein schneller Chat lesbar bleibt. Es blendet sich aus, wenn nichts Neues kommt, und erscheint mit der nächsten Übersetzung wieder. Abschaltbar, die Dauer ist einstellbar (`/pct window` zeigt es sofort).
- **Alle Einstellungen in einem Fenster** (`/pct`), in zwei Farben: Nachtblau oder Dunkelgrau mit Gold. Jeder Chatkanal lässt sich einzeln an- und ausschalten.
- **RP-Modus** (Knopf „RP“ am Chat oder `/pct rp`): Du schreibst normal, und die Nachricht geht so raus, wie deine Figur es sagen würde, auch in der Sprache der anderen. Den Charakter übernimmt er aus Total RP 3, oder du beschreibst ihn selbst. Braucht einen KI-Dienst, etwa die lokale KI.
- **Im Kampf ist Ruhe.** Eingehende Zeilen werden gesammelt und nach dem Kampf übersetzt (die letzten 30). Eigene Nachrichten werden auch im Kampf übersetzt.
- **Verträgt sich mit anderen Addons.** Flüstern aus den Fenstern von WIM wird mit übersetzt. Meldungen von Addons wie DBM, BigWigs oder Details! bleiben stehen, wie sie sind.
- **Merkt sich Übersetzungen.** Schon übersetzte Zeilen kommen sofort. Mit einem Rechtsklick im Programmfenster korrigierst du eine Übersetzung, deine Fassung gilt ab dann immer.
- **Auch ohne Spiel.** Im Programmfenster übersetzt „Nur übersetzen“ beliebigen Text, ohne dass etwas ins Spiel geht.
- **Update mit einem Klick.** Das Programm meldet neue Versionen und aktualisiert sich und das Addon zusammen.
- **An/Aus-Knopf** und **Debug-Protokoll** (`/pct debug`) für die Fehlersuche.

## Bedienung

| Was | Wie |
| --- | --- |
| Übersetzer an / aus | erster Chatknopf, oder `/pct on` und `/pct off` |
| Antwortsprache wählen | Sprachknopf anklicken, oder `/pct to ru` |
| Einzelne Zeile übersetzen | auf den Link am Zeilenende klicken (`[EN>DE]`) |
| Ausnahmsweise wie getippt senden | Umschalt+Enter, oder Nachricht mit `!` beginnen |
| Einstellungen | `/pct` oder `/pct settings` |
| Verbindung zum Windows-Programm prüfen | `/pct test` |
| Debug-Protokoll an / aus, anzeigen, leeren | `/pct debug`, `/pct debug show`, `/pct debug clear` |

`/polyglot` und das alte `/tf` funktionieren ebenso.

## Grenzen

- Jede Übersetzung bringt das Windows-Programm über die Zwischenablage ins Spiel. Es drückt dazu Strg+Alt+Umschalt+F12 und fügt den Text ein; die Tastatur im Spiel ist dafür einen Augenblick belegt. Das geht auch beim Laufen. Solange du tippst oder Umschalt, Strg oder Alt hältst, wartet das Programm und versucht es bis zu 60 Sekunden lang erneut. Die Zeile behält sonst ihren Link zum Anklicken.
- Die Tastenkombination Strg+Alt+Umschalt+F12 ist im Spiel für das Addon belegt.
- Das Spiel muss im Vordergrund sein, damit eine Übersetzung ankommt.
- In Schlachtfeldern, Bosskämpfen und Mythisch+ verbirgt das Spiel den Chat vor Addons. Dort geht keine Übersetzung.
- Die eingebaute Spracherkennung ist eine Schätzung anhand häufiger Wörter und Schriftzeichen. Die genaue Sprache meldet das Windows-Programm mit der Übersetzung zurück.
- Die Questpakete des Originals gehören nicht zu diesem Addon. Quests übersetzt das Windows-Programm.
- **Die lokale KI rechnet auf deinem eigenen PC.** Kommen viele Chatzeilen auf einmal, kann das Spiel ruckeln und Übersetzungen kommen verspätet, je nach gewähltem Modell. Dann in den Einstellungen des Programms ein kleineres Modell wählen (zum Beispiel Gemma 4 E4B) oder einen Online-Dienst. Speicher belegt sie nur, solange deine Figur in der Spielwelt ist. Ohne Spiel lädt sie erst, wenn du im Programm etwas übersetzt, und verschwindet nach fünf Minuten ohne Benutzung wieder.

## Hinweis zu den Regeln des Spiels

Das Addon hält sich an die Addon-Richtlinie von Blizzard. Das Windows-Programm drückt aber eine Tastenkombination im Spiel und fügt die Übersetzung in den Chat ein. Die Nutzungsbedingungen von Blizzard untersagen Fremdprogramme, die Eingaben automatisieren; ein Programm, das Tasten ans Spiel schickt, bewegt sich deshalb in einer Grauzone. Es liest keinen Spielspeicher, steuert keine Figur und betrifft nur den Chat. Eine Zusage von Blizzard gibt es dafür nicht: Die Nutzung geschieht auf eigenes Risiko.

## Installation

1. Unter [Releases](../../releases/latest) `PolyglotChatTranslator-addon-<Version>.zip` und `PolyglotChatTranslator-setup-<Version>.exe` laden.
2. Den Ordner `PolyglotChatTranslator` aus der Zip-Datei nach `World of Warcraft/_forever_/Interface/AddOns/` entpacken (Classic Era: `_classic_era_`, Retail: `_retail_`). Ein Ordner `TranslateForever` vom Original oder vom Vorgänger dieses Addons wird nicht mehr gebraucht und sollte gelöscht werden.
3. Das Setup ausführen (zur Windows-Warnung siehe oben unter „Programm installieren“). Ein installiertes TranslateForever-Programm wird dabei entfernt; seine Einstellungen und eine bereits geladene lokale KI werden übernommen.
4. Im Spiel `/pct test` eingeben.

## Sicherheit: Was die Exe-Datei tut und wie du sie prüfst

Ein fremdes Programm auf dem eigenen PC ist Vertrauenssache. Deshalb ist hier alles nachprüfbar:

- **Der Quellcode ist offen.** Addon, Windows-Programm, Setup-Skript und Bauanleitung liegen vollständig in diesem Repository (MIT-Lizenz).
- **Die Dateien baut GitHub, nicht ein privater PC.** Setup und Zip entstehen in [GitHub Actions](../../actions/workflows/build.yml) aus genau dem Stand, der zur Version gehört. Der Ablauf steht in [.github/workflows/build.yml](.github/workflows/build.yml).
- **Prüfsummen.** An jedem [Release](../../releases) hängt `SHA256SUMS.txt`. So vergleichst du deine heruntergeladene Datei in der PowerShell:
  `Get-FileHash .\PolyglotChatTranslator-setup-<Version>.exe -Algorithm SHA256`
- **Herkunftsnachweis.** GitHub bestätigt für jede Datei, aus welchem Quellstand und welchem Bau sie stammt. Mit der [GitHub-Kommandozeile](https://cli.github.com/) prüfbar:
  `gh attestation verify PolyglotChatTranslator-setup-<Version>.exe --repo Eifellayer/PolyglotChatTranslator`
- **Updates.** Das Programm lädt ein neues Setup nur von den Releases dieses Repositorys und startet es nur, wenn Größe und SHA-256 stimmen.

Was das Programm auf deinem PC macht:

- Es liest einen kleinen Bildbereich am Rand des Spielfensters, über den das Addon ihm Text übergibt, und bringt die Übersetzung über die Zwischenablage und Tastendrücke in den Chat. Es liest keinen Spielspeicher und steuert die Spielfigur nicht.
- **Internet:** Es spricht nur mit dem Übersetzungsdienst, den du eingestellt hast (voreingestellt Google Übersetzer; ein KI-Dienst nur mit deinem eigenen Schlüssel), mit GitHub (Suche nach Updates, Programm llama.cpp für die lokale KI) und mit Hugging Face (einmaliger Download des Sprachmodells). Es gibt keine Statistik und keine Nutzungsdaten.
- **Mit der lokalen KI bleibt dein Chat auf deinem PC.** Die Übersetzung läuft dann über eine Verbindung im eigenen Rechner.
- Einstellungen und ein eingetragener Schlüssel liegen nur lokal unter `%APPDATA%\PolyglotChatTranslator`.

Das Setup ist nicht signiert, weil ein Zertifikat dafür jedes Jahr Geld kostet. Deshalb zeigt Windows beim ersten Start die Warnung „Der Computer wurde durch Windows geschützt“, und manche Virenscanner prüfen die neue Datei erst einmal.

Wer der fertigen Exe nicht trauen möchte, braucht sie nicht: Mit installiertem [Python](https://www.python.org/) startet `Baslat.bat` das Programm direkt aus dem Quellcode. Zusätzliche Pakete sind dafür nicht nötig.

## Fehler melden, Verbesserungen vorschlagen

Am einfachsten über die [Meldeseite](https://github.com/Eifellayer/PolyglotChatTranslator/issues/new/choose): „Fehler melden“ oder „Verbesserung vorschlagen“ wählen, ein Satz genügt, Deutsch oder Englisch. Dorthin führen auch `/pct bug` im Spiel (zeigt die Adresse zum Kopieren), der Knopf auf der Seite „Hilfe“ und das Rechtsklick-Menü des Windows-Programms. Hilfreich bei Fehlern: die Version und die Ausgabe von `/pct debug show`. Bitte keine Zugangsdaten oder API-Schlüssel anhängen.

Found a bug or have an idea? Use the [report page](https://github.com/Eifellayer/PolyglotChatTranslator/issues/new/choose); German or English are both fine.

## Entwicklung

Tests: `pip install lupa`, dann `python tests/test_addon.py` (unter Windows). Arbeitsregeln stehen in [CLAUDE.md](CLAUDE.md), Änderungen in [CHANGELOG.md](CHANGELOG.md), Herkunft und Lizenzen in [docs/fremdquellen.md](docs/fremdquellen.md).

## Unterstützen

Polyglot Chat Translator ist ein kostenloses Hobbyprojekt. Wer mag, kann es freiwillig unterstützen: [Spenden mit PayPal](https://www.paypal.com/donate/?hosted_button_id=FG4Q7VKQJ9BW8).

## Lizenz

MIT, wie das Original (siehe [LICENSE](LICENSE)). Unabhängiges Fanprojekt, nicht mit Blizzard Entertainment verbunden.
