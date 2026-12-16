# TranslateForever (DE)

Deutscher Fork von [TranslateForever](https://github.com/aktalaybilisim/TranslateForever) (PlusWorks Studio, MIT): Chat-Übersetzung für World of Warcraft (Forever, Classic Era, Retail). Die Anleitung des Originals steht unverändert in [README.original.md](README.original.md).

Das Addon kann nicht selbst ins Internet. Übersetzt wird deshalb vom Windows-Programm `TranslateForever.exe`, das neben dem Spiel läuft. Addon und Programm gehören zusammen; für die neuen Funktionen dieses Forks müssen **beide** aus diesem Fork stammen.

## Was dieser Fork anders macht

- **Deutsch statt Türkisch.** Oberfläche im Spiel auf Deutsch, „Meine Sprache“ ist Deutsch. Beim ersten Start des Forks wird eine türkische Voreinstellung einmalig umgestellt. Umschalten: `/tf lang de`, `/tf lang en`, `/tf lang tr`.
- **Fremdsprachiges wird von selbst übersetzt.** Schreibt jemand in Gruppe, Schlachtzug, Instanz, Gilde, „Sagen“ oder per Flüstern nicht in deiner Sprache, folgt auf die Zeile die Übersetzung mit Herkunft, zum Beispiel `(aus Russisch übersetzt)`. Deutsche Zeilen und Spielkürzel wie „gz“ bleiben unberührt.
- **Sprachknöpfe neben dem Chat.** `DE` und `EN` sind immer da; für jede im Chat erkannte Sprache kommt ein Knopf dazu (`RU`, `DA` …). Ein Klick legt fest, in welcher Sprache deine Nachrichten rausgehen. `DE` sendet so, wie du tippst.
- **Sprache je Spieler.** Das Addon merkt sich, in welcher Sprache jemand zuletzt geschrieben hat. Flüstern an diesen Spieler geht in seiner Sprache raus, egal welcher Knopf gewählt ist.
- **An/Aus-Knopf.** Der erste Chatknopf schaltet den Übersetzer ganz ab: dann wird nichts von selbst übersetzt und nichts läuft im Hintergrund. Ein Klick auf einen `[DE]`-Link übersetzt eine einzelne Zeile weiterhin.

## Bedienung

| Was | Wie |
| --- | --- |
| Übersetzer an / aus | erster Chatknopf, oder `/tf on` und `/tf off` |
| Antwortsprache wählen | Sprachknopf anklicken, oder `/tf to ru` |
| Einzelne Zeile übersetzen | auf `[DE]` am Zeilenende klicken |
| Ausnahmsweise unübersetzt senden | Umschalt+Enter, oder Nachricht mit `!` beginnen |
| Einstellungen | `/tf settings`, Reiter „Automatik“ |
| Verbindung zum Windows-Programm prüfen | `/tf test` |

Im Reiter „Automatik“ lässt sich einstellen, ob auch englische Zeilen und öffentliche Kanäle (Handel, Allgemein, Schreien) von selbst übersetzt werden.

## Grenzen

- Jede Übersetzung holt das Windows-Programm über die Zwischenablage ins Spiel. Dabei ist die Tastatur im Spiel etwa eine Sekunde belegt. Solange du tippst oder läufst, wird nichts geholt; solche Zeilen warten bis zu 30 Sekunden und behalten sonst ihren `[DE]`-Link.
- Im Kampf schreibt das Spiel keine Übersetzung in den Chat. Die Zeile behält ihren Link; wahlweise zeigt das Windows-Fenster die Übersetzung.
- In Schlachtfeldern, Bosskämpfen und Mythisch+ verbirgt das Spiel den Chat vor Addons. Dort geht keine Übersetzung.
- Die eingebaute Spracherkennung ist eine Schätzung anhand häufiger Wörter und Schriftzeichen. Die genaue Sprache meldet das Windows-Programm mit der Übersetzung zurück.
- Das Windows-Programm selbst ist weiterhin englisch oder türkisch beschriftet.
- Burning Crusade Classic ist eingetragen, aber noch nicht ausprobiert. Die Questpakete gelten nur für WoW Forever.

## Installation

1. Unter [Releases](../../releases/latest) `TranslateForever-addon-<Version>.zip` und `TranslateForever-setup-<Version>.exe` laden.
2. Den Ordner `TranslateForever` aus der Zip-Datei nach `World of Warcraft/_forever_/Interface/AddOns/` entpacken (Classic Era: `_classic_era_`, Burning Crusade Classic: `_anniversary_`, Retail: `_retail_`). Ein vorhandener Ordner wird ersetzt; die Einstellungen bleiben erhalten.
3. Das Setup ausführen. Es ersetzt ein installiertes Original-Programm.
4. Im Spiel `/tf test` eingeben.

Das Addon nicht über die CurseForge-App aktualisieren: sie würde es wieder durch das Original ersetzen.

## Entwicklung

Tests: `pip install lupa`, dann `python tests/test_addon.py` (unter Windows). Arbeitsregeln stehen in [CLAUDE.md](CLAUDE.md), Änderungen in [CHANGELOG.md](CHANGELOG.md), Herkunft und Lizenzen in [docs/fremdquellen.md](docs/fremdquellen.md).

## Lizenz

MIT, wie das Original. Unabhängiges Fanprojekt, nicht mit Blizzard Entertainment verbunden.
