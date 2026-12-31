<p align="center"><img src="docs/logo/titelbild.jpg" alt="Polyglot Chat Translator: Eine Elfe sagt am Lagerfeuer „Hallo!“, ihr Gegenüber „Hello!“"></p>

# Polyglot Chat Translator

Übersetzt den Chat in World of Warcraft (Forever, Classic Era, Retail) von selbst in deine Sprache und deine Antworten auf Wunsch in die Sprache der anderen.

**Das Addon funktioniert sofort und allein**, mit einem eingebauten Wörterbuch für einfache Sätze in 8 Sprachen. Das kostenlose Windows-Programm schaltet den vollen Umfang frei: ganze Sätze in 35 Sprachen, auf Wunsch mit einer KI, die ohne Internet auf deinem PC läuft.

Hervorgegangen aus [TranslateForever](https://github.com/aktalaybilisim/TranslateForever) von PlusWorks Studio (MIT). Dessen Anleitung steht unverändert in [README.original.md](README.original.md).

**[Anleitung auf Deutsch](docs/anleitung.md) · [Guide in English](docs/guide.md) · [Herunterladen](../../releases/latest) · [CurseForge](https://www.curseforge.com/wow/addons/polyglot-chat-translator)**

![Das Menü im Spiel: Sprachen, wer übersetzt, fremde Nachrichten](docs/screenshots/menue-start-de.png)

## Schnellstart

1. Addon installieren, über CurseForge oder [von Hand](#installation).
2. WoW ganz neu starten. Fremdsprachige Nachrichten werden jetzt übersetzt.
3. Beim ersten Mal fragt eine kurze Einrichtung nach deinen Sprachen. Später änderst du alles mit `/pct`.

Für ganze, freie Sätze kommt das [Windows-Programm](#installation) dazu.

## Was geht womit?

| | Nur das Addon | Mit Windows-Programm |
| --- | --- | --- |
| Sprachen | 8 (Englisch, Deutsch, Französisch, Spanisch, Italienisch, Portugiesisch, Russisch, Türkisch) | 35 |
| Handel, Gruppensuche, Kürzel | ja | ja |
| Ganze, freie Sätze | nur einfache | ja |
| Quests übersetzen | nein | ja |
| Rechtschreibung prüfen | nein | ja, mit KI |
| Rollenspiel (RP) | nein | ja, mit KI |

**Das Wörterbuch hat klare Grenzen.** Bei Testsätzen aus Handel und Gruppensuche lag es in 33 von 38 Fällen richtig, bei freiem Geplauder nur in 13 von 32. Oft zeigt es dann nur einzelne bekannte Wörter. Mehr dazu in der [Anleitung](docs/anleitung.md#2-was-das-wörterbuch-kann-und-was-nicht).

![Das Windows-Programm zeigt Original und Übersetzung als Sprechblasen](docs/screenshots/programm-de.png)

## Funktionen

Mit dem Addon allein:

- **Fremdes wird von selbst übersetzt**, mit Hinweis auf die Sprache, zum Beispiel `(aus Russisch übersetzt)`. Jeder Chatkanal lässt sich einzeln an- und ausschalten.
- **Eigenes Fenster für Übersetzungen**, damit ein schneller Chat lesbar bleibt. Es blendet sich aus, wenn nichts Neues kommt.
- **Sprachknöpfe neben dem Chat** legen fest, in welcher Sprache deine Nachrichten rausgehen. Für jede im Chat erkannte Sprache kommt ein Knopf dazu.
- **Sprache je Spieler:** Flüstern geht in der Sprache raus, in der dir jemand zuletzt geschrieben hat.
- **Erst lesen, dann senden:** Die Übersetzung wartet auf Wunsch im Chatfeld, bis du sie mit Enter abschickst.
- **Ein Menü für alles** (`/pct`), in Nachtblau oder Dunkelgrau mit Gold, auf Deutsch, Englisch oder Türkisch.
- **Verträgt sich mit anderen Addons:** Flüstern aus WIM wird mit übersetzt, Meldungen von DBM, BigWigs oder Details! bleiben unberührt.

Zusätzlich mit dem Windows-Programm:

- **KI ohne Internet:** Ein Knopf lädt einmalig ein Sprachmodell. Es rechnet auf dem Prozessor oder der Grafikkarte und belegt nur Speicher, wenn es gebraucht wird. Bei zwei Grafikkarten wählst du, auf welcher es läuft, dann bleibt die andere für das Spiel frei.
- **Oder online:** Google Übersetzer ohne Schlüssel, oder ChatGPT, Gemini, Claude und andere mit eigenem Schlüssel.
- **Rechtschreibprüfung:** Schreib einfach drauflos. Die KI korrigiert deine Nachricht, bevor sie im Chat landet. So muss dich keine Legasthenie und kein Tippfehler vom Mitreden abhalten.
- **RP-Modus:** Du schreibst normal, und die Nachricht geht so raus, wie deine Figur es sagen würde. Den Charakter übernimmt er aus Total RP 3.
- **Quests** in deiner Sprache.
- **Im Kampf ist Ruhe:** Fremde Nachrichten werden danach übersetzt (die letzten 30), eigene auch im Kampf.
- **Merkt sich Übersetzungen**, und ein Rechtsklick im Programmfenster korrigiert sie dauerhaft.
- **Auch ohne Spiel** und mit einem Tastenkürzel in anderen Programmen nutzbar.
- **Update mit einem Klick** für Programm und Addon.

![Das Menü in beiden Farben](docs/screenshots/menue-farben-de.png)

Die Bilder von Menü und Programm zeigen die echten Fenster mit Beispielnachrichten.

## Grenzen

- In Schlachtfeldern, Bosskämpfen und Mythisch+ verbirgt das Spiel den Chat vor Addons. Dort geht keine Übersetzung.
- Die Spracherkennung im Addon schätzt anhand häufiger Wörter und Schriftzeichen. Sie kann sich irren.
- Mit dem Windows-Programm muss das Spiel im Vordergrund sein. Das Programm fügt Übersetzungen über die Zwischenablage ein und drückt dafür Strg+Alt+Umschalt+F12. Diese Tasten sind im Spiel für das Addon belegt, und die Tastatur ist dabei einen Augenblick besetzt.
- Die lokale KI rechnet auf deinem PC. Kommen viele Zeilen auf einmal, kann das Spiel ruckeln. Dann hilft ein kleineres Modell (zum Beispiel Gemma 4 E4B) oder ein Online-Dienst.

## Hinweis zu den Regeln des Spiels

Das Addon hält sich an die Addon-Richtlinie von Blizzard und drückt allein keine Tasten. Das Windows-Programm drückt aber eine Tastenkombination im Spiel und fügt die Übersetzung in den Chat ein. Die Nutzungsbedingungen von Blizzard untersagen Fremdprogramme, die Eingaben automatisieren; ein Programm, das Tasten ans Spiel schickt, bewegt sich deshalb in einer Grauzone. Es liest keinen Spielspeicher, steuert keine Figur und betrifft nur den Chat. Eine Zusage von Blizzard gibt es dafür nicht: Die Nutzung geschieht auf eigenes Risiko.

## Installation

**Nur hier herunterladen:**

- **Windows-Programm (Exe-Datei):** nur von der [Release-Seite auf GitHub](https://github.com/Eifellayer/PolyglotChatTranslator/releases).
- **Addon:** von derselben Seite oder von [CurseForge](https://www.curseforge.com/wow/addons/polyglot-chat-translator).

Andere offizielle Quellen gibt es nicht. Lade keine Kopien oder veränderten Fassungen von anderen Seiten, aus Discord oder aus privaten Nachrichten: Niemand kann dir sagen, was darin steckt.

**Addon:** Am einfachsten über die [CurseForge-App](https://www.curseforge.com/wow/addons/polyglot-chat-translator). Von Hand: Unter [Releases](../../releases/latest) `PolyglotChatTranslator-addon-<Version>.zip` laden und den Ordner `PolyglotChatTranslator` nach `World of Warcraft/_forever_/Interface/AddOns/` entpacken (Classic Era: `_classic_era_`, Retail: `_retail_`). Danach WoW ganz neu starten. Einen Ordner `TranslateForever` vom Vorgänger dieses Addons kannst du löschen.

**Windows-Programm (freiwillig):**

1. Unter [Releases](../../releases/latest) `PolyglotChatTranslator-setup-<Version>.exe` laden und ausführen. Windows zeigt meist „Der Computer wurde durch Windows geschützt“, weil das Setup nicht signiert ist. Dann auf „Weitere Informationen“ und „Trotzdem ausführen“ klicken.
2. Die Einrichtung sieht sich deinen PC an und empfiehlt, ob die KI auf deinem PC oder Google übersetzt. Ein Klick genügt.
3. Im Spiel `/pct test` eingeben. Kommt „Die Verbindung funktioniert“, ist alles fertig.

Ein installiertes TranslateForever-Programm wird dabei entfernt; seine Einstellungen und eine bereits geladene lokale KI werden übernommen.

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

Wer der fertigen Exe nicht trauen möchte, braucht sie nicht: Das Addon übersetzt auch allein. Oder du startest das Programm direkt aus dem Quellcode: Mit installiertem [Python](https://www.python.org/) geht das mit `Baslat.bat`. Zusätzliche Pakete sind dafür nicht nötig.

## Fehler melden, Verbesserungen vorschlagen

Am einfachsten über die [Meldeseite](https://github.com/Eifellayer/PolyglotChatTranslator/issues/new/choose): „Fehler melden“ oder „Verbesserung vorschlagen“ wählen, ein Satz genügt, Deutsch oder Englisch. Dorthin führen auch `/pct bug` im Spiel (zeigt die Adresse zum Kopieren), der Knopf auf der Seite „Hilfe“ und das Rechtsklick-Menü des Windows-Programms. Hilfreich bei Fehlern: die Version und die Ausgabe von `/pct debug show`. Bitte keine Zugangsdaten oder API-Schlüssel anhängen.

Found a bug or have an idea? Use the [report page](https://github.com/Eifellayer/PolyglotChatTranslator/issues/new/choose); German or English are both fine.

## Entwicklung

Tests: `pip install lupa`, dann `python tests/test_addon.py` (unter Windows). Arbeitsregeln stehen in [CLAUDE.md](CLAUDE.md), Änderungen in [CHANGELOG.md](CHANGELOG.md), Herkunft und Lizenzen in [docs/fremdquellen.md](docs/fremdquellen.md).

## Unterstützen

Polyglot Chat Translator ist ein kostenloses Hobbyprojekt. Wer mag, kann es freiwillig unterstützen: [Spenden mit PayPal](https://www.paypal.com/donate/?hosted_button_id=FG4Q7VKQJ9BW8).

## Lizenz

MIT, wie das Original (siehe [LICENSE](LICENSE)). Unabhängiges Fanprojekt, nicht mit Blizzard Entertainment verbunden.
