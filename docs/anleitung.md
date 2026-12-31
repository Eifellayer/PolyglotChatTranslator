<p align="center"><img src="logo/projektlogo.png" width="220" alt="Logo von Polyglot Chat Translator"></p>

# Anleitung

[English version](guide.md) · [Zurück zur Übersicht](../README.md)

Diese Anleitung gilt ab Version 1.0.58. Die Bilder zeigen die echten Fenster, aber mit Beispielnachrichten. Je nach Bildschirm können Schrift und Größe etwas abweichen.

- [1. Loslegen mit dem Addon allein](#1-loslegen-mit-dem-addon-allein)
- [2. Was das Wörterbuch kann und was nicht](#2-was-das-wörterbuch-kann-und-was-nicht)
- [3. Voller Umfang mit dem Windows-Programm](#3-voller-umfang-mit-dem-windows-programm)
- [4. Selbst schreiben](#4-selbst-schreiben)
- [5. Das Menü im Spiel](#5-das-menü-im-spiel)
- [6. Das Windows-Programm](#6-das-windows-programm)
- [7. Alle Befehle](#7-alle-befehle)
- [8. Wenn etwas nicht klappt](#8-wenn-etwas-nicht-klappt)

## 1. Loslegen mit dem Addon allein

1. Installiere das Addon über die CurseForge-App oder von Hand (siehe [README](../README.md#installation)).
2. Starte WoW ganz neu. Nach einem Update von 1.0.57 oder älter reicht `/reload` nicht, weil neue Dateien dazugekommen sind.
3. Beim ersten Mal öffnet sich die Einrichtung. Sie fragt in drei Schritten nach deiner Sprache, der Sprache, in der du schreibst, und wer übersetzt.
4. Fertig. Fremdsprachige Nachrichten werden jetzt von selbst übersetzt.

![Einrichtung, Schritt 1: Welche Sprache sprichst du?](screenshots/menue-einrichtung-de.png)

Du kannst die Einrichtung überspringen, dann gilt die Sprache des Spiels. Noch einmal starten kannst du sie mit `/pct setup` oder auf der Seite „Hilfe“. Einzeln änderst du die Sprachen mit `/pct` auf der ersten Seite.

![Startseite des Menüs: Sprachen, wer übersetzt, fremde Nachrichten](screenshots/menue-start-de.png)

Die Übersetzungen erscheinen in einem eigenen kleinen Fenster. Es blendet sich nach 20 Sekunden ohne neue Übersetzung aus und kommt mit der nächsten wieder. Mit „Extra-Fenster nur unter der Maus zeigen“ (Seite „Fremde Nachrichten“) bleibt es weg, bis du mit der Maus an seine Stelle fährst. Du kannst es verschieben, in der Größe ändern und mit dem Mausrad zurückblättern. Willst du die Übersetzungen lieber zwischen den Chatzeilen lesen, schalte auf der Seite „Fremde Nachrichten“ „Übersetzungen im Extra-Fenster zeigen“ aus.

## 2. Was das Wörterbuch kann und was nicht

Ohne Windows-Programm übersetzt ein Wörterbuch, das im Addon steckt. Es braucht kein Internet und antwortet sofort.

**Sprachen:** Englisch, Deutsch, Französisch, Spanisch, Italienisch, Portugiesisch, Russisch und Türkisch.

**Das klappt meistens:** Gruppensuche, Handel, Dungeons, Berufe, Gilden, Grüße und übliche Kürzel. Zum Beispiel:

| Im Chat steht | Du liest |
| --- | --- |
| need tank and healer for deadmines | suchen tank und heiler für todesminen |
| can someone summon me pls | kann mich jemand beschwören bitte |
| busco grupo para mazmorra | suche gruppe für dungeon |

**Das klappt oft nicht:** freies Geplauder und ganze Sätze mit eigener Grammatik. Kennt das Wörterbuch nur einen Teil, zeigt es die bekannten Wörter statt eines Satzes, zum Beispiel „mdr = lol, mort = tot, comment = wie“. Kennt es zu wenig, bleibt die Zeile, wie sie ist. Manchmal liegt es auch falsch.

So schnitt Version 1.0.58 bei unseren Testsätzen ab. Gezählt sind nur Sätze, die beim Verbessern nicht benutzt wurden:

| | ganzer Satz richtig | nur einzelne Wörter oder nichts | falsch |
| --- | --- | --- | --- |
| Handel und Gruppensuche (38 Sätze) | 33 | 0 | 5 |
| Freies Geplauder (32 Sätze) | 13 | 17 | 2 |

Die Sätze sind ausgedacht. Im echten Chat kann es besser oder schlechter laufen.

Nachschlagen kannst du mit `/pct dict <Wort>`. Was es aus einer Nachricht machen würde, zeigt `/pct hear <Text>`.

## 3. Voller Umfang mit dem Windows-Programm

Das Programm ist kostenlos und freiwillig. Es kommt dazu, weil Addons nicht ins Internet dürfen und keine KI starten können.

| | Nur das Addon | Mit Windows-Programm |
| --- | --- | --- |
| Sprachen | 8 | 35 |
| Handel, Gruppensuche, Kürzel | ja | ja |
| Ganze, freie Sätze | nur einfache | ja |
| Quests übersetzen | nein | ja |
| Rechtschreibung prüfen | nein | ja, mit KI |
| Rollenspiel (RP) | nein | ja, mit KI |
| Text auch außerhalb des Spiels übersetzen | nein | ja |

So richtest du es ein:

1. Lade unter [Releases](https://github.com/Eifellayer/PolyglotChatTranslator/releases/latest) die Datei `PolyglotChatTranslator-setup-<Version>.exe` und starte sie. Meldet Windows „Der Computer wurde durch Windows geschützt“, klicke auf „Weitere Informationen“ und „Trotzdem ausführen“. Das Setup ist nicht signiert. Was das Programm tut und wie du die Datei prüfst, steht in der [README unter Sicherheit](../README.md#sicherheit-was-die-exe-datei-tut-und-wie-du-sie-prüfst).
2. Beim ersten Start öffnet sich die Einrichtung. Das Programm sieht sich deinen PC an und empfiehlt, wer übersetzen soll. Du kannst auch etwas anderes wählen:

   ![Einrichtung im Programm: Empfehlung für deinen PC und Auswahl des Modells](screenshots/programm-willkommen-de.png)

   - **KI auf diesem PC** lädt einmalig ein Sprachmodell herunter, je nach Wahl etwa 3 bis 17 GB. Der Download beginnt erst, wenn du auf den Knopf mit der Größe klickst. Danach testet das Programm das Tempo und sagt dir, ob das Modell schnell genug ist.
   - **Google Übersetzer** ist kostenlos und sofort startklar, braucht aber Internet.
   - **Online-KI mit eigenem Schlüssel** führt dich zu den Einstellungen, wo du den Schlüssel einträgst.

   Überspringst du die Einrichtung, übersetzt Google. Noch einmal öffnen kannst du sie unter Einstellungen > Hilfe > Einrichtung.
3. Lass das Programm neben dem Spiel laufen und tippe im Spiel `/pct test`. Kommt „Die Verbindung funktioniert“, ist alles bereit.

Das Addon findet das Programm von selbst und stellt um. Zurück zum Wörterbuch geht es im Menü mit „Nur das Addon“ oder mit `/pct solo`. Alles, was das Programm braucht, ist dann ausgegraut. Deine Einstellungen bleiben gespeichert.

Die öffentlichen Kanäle (Handel, Allgemein, Gruppensuche) und Schreien sind beim Addon allein eingeschaltet, mit dem Programm zunächst aus. Dort kommen sehr viele Zeilen. Auf der Seite „Fremde Nachrichten“ kannst du jeden Kanal einzeln anhaken.

### Sicher herunterladen

**Nur hier herunterladen:**

- **Windows-Programm (Exe-Datei):** nur von der [Release-Seite auf GitHub](https://github.com/Eifellayer/PolyglotChatTranslator/releases).
- **Addon:** von derselben Seite oder von [CurseForge](https://www.curseforge.com/wow/addons/polyglot-chat-translator).

Andere offizielle Quellen gibt es nicht. Lade keine Kopien oder veränderten Fassungen von anderen Seiten, aus Discord oder aus privaten Nachrichten: Niemand kann dir sagen, was darin steckt.

## 4. Selbst schreiben

Neben dem Chat sitzt eine kleine Leiste mit Knöpfen. Sie erscheint, wenn die Maus darüber ist oder du tippst.

- **Sprache wählen:** Klicke auf einen Sprachknopf, zum Beispiel `EN`. Ab dann schickt Enter deine Nachricht übersetzt raus. Deine eigene Sprache bedeutet: senden, wie getippt.
- **Alle Einstellungen:** Der Knopf „Menü“ öffnet und schließt das Fenster mit allen Einstellungen.
- **Leiste im Weg?** Im Menü unter „Leiste am Chat“ stellst du sie senkrecht. Schalte dort „Leiste festhalten“ aus und zieh sie mit der Maus an eine freie Stelle.
- **Einmal anders:** Umschalt+Enter macht das Gegenteil. Ist die Übersetzung aus, sendet es übersetzt. Ist sie an, sendet es wie getippt.
- **Sicher wie getippt:** Beginne die Nachricht mit `!`.
- **Flüstern:** Das Addon merkt sich, in welcher Sprache dir jemand geschrieben hat, und antwortet in dieser Sprache.
- **Erst lesen, dann senden:** Die Übersetzung wartet im Chatfeld, bis du noch einmal Enter drückst. Schalter im Menü oder `/pct review`.

Kennt das Wörterbuch ohne Programm zu wenig von deinem Satz, geht er so raus, wie du ihn getippt hast.

![Seite „Eigene Nachrichten“ im Menü](screenshots/menue-eigene-nachrichten-de.png)

**Rechtschreibung prüfen** verbessert Nachrichten in deiner Sprache vor dem Senden. **Rollenspiel** schreibt sie so um, wie deine Figur reden würde. Die Figur kommt aus Total RP 3 oder aus deiner Beschreibung im Programm. Beides braucht das Windows-Programm mit einer KI.

## 5. Das Menü im Spiel

`/pct` öffnet alles in einem Fenster. Links wählst du die Seite.

| Seite | Was du dort findest |
| --- | --- |
| Start | deine Sprache, die Sprache deiner Nachrichten, wer übersetzt |
| Fremde Nachrichten | Kanäle, englische Nachrichten, Extra-Fenster |
| Eigene Nachrichten | wann übersetzt wird, erst lesen, Rechtschreibung, Rollenspiel |
| Schnellnachrichten | kurze Sätze für einen Klick und das Auswahlrad |
| Quests | Quests übersetzen (mit Windows-Programm) |
| Text übersetzen | eigenen Text übersetzen und in den Chat setzen |
| Wörterbuch | nachschlagen; gemerkte Übersetzungen ins Wörterbuch übernehmen |
| Leiste am Chat | waagerecht oder senkrecht, neues oder altes Aussehen, verschieben, ausblenden |
| Aussehen | Farbe, Sprache und Größe des Fensters, Schrift im Chat |
| Hilfe | Einrichtung noch einmal starten, Verbindung testen, Debug-Protokoll, Fehler melden |
| Entwicklerwerkzeuge | Chatzeilen sammeln, Addon ohne Programm testen. Ab Werk aus, zum Spielen nicht nötig |

Auf der Seite „Aussehen“ wählst du zwischen Nachtblau und Dunkelgrau mit Gold.

![Das Menü in Nachtblau und in Dunkelgrau mit Gold](screenshots/menue-farben-de.png)

Gold steht überall für deine Sprache, Blau für die fremde.

## 6. Das Windows-Programm

Das Fenster zeigt Original und Übersetzung als Sprechblasen. Unten kannst du direkt schreiben. Mit einem Rechtsklick auf eine Übersetzung korrigierst du sie, deine Fassung gilt ab dann immer.

Schließt du das Spiel, verschwindet das Fenster nach ein paar Sekunden. Das Programm wartet im Hintergrund, und beim nächsten Spielstart ist das Fenster wieder da. „—“ minimiert das Fenster in die Taskleiste. Ohne Spiel öffnest du es mit einem Doppelklick auf das Symbol. Ganz beenden geht mit einem Rechtsklick ins Fenster und „Beenden“.

![Programmfenster mit Sprechblasen](screenshots/programm-de.png)

Unter „Einstellungen“ wählst du auf der Seite „Übersetzer“ einen von drei Wegen:

![Einstellungen, Seite „Übersetzer“](screenshots/programm-uebersetzer-de.png)

- **KI auf diesem PC:** Dein Chat verlässt den PC nicht, wenn du auch „Nur lokal übersetzen“ einschaltest. Sonst springt bei Problemen der Google Übersetzer ein.
- **Google Übersetzer:** sofort startklar, braucht Internet.
- **Online-KI mit eigenem Schlüssel:** zum Beispiel ChatGPT, Gemini, Claude oder Groq. Der Anbieter kann dafür Geld verlangen.

Ein größeres KI-Modell übersetzt meist besser, braucht aber mehr Speicher und Zeit. „Modelle vergleichen“ misst, welche geladenen Modelle auf deinem PC schnell genug sind. Ruckelt das Spiel, nimm ein kleineres Modell wie Gemma 4 E4B oder stelle „Prozessor“ auf Niedrig.

Hat dein PC zwei Grafikkarten, wähl unter „Grafikkarte“ die aus, auf der das Spiel nicht läuft. Dann rechnet die KI dort, und das Spiel hat seine Karte für sich. Beide Karten brauchen einen passenden Treiber. Im Programmfenster steht nach dem Laden der KI, auf welcher Karte sie läuft.

Die übrigen Seiten: „Sprachen“, „Eigene Nachrichten“ (eigenes Modell und Rollenspiel), „Aussehen“, „Programm“ (mit Windows starten, Updates, Addon installieren, Tastenkürzel für andere Programme) und „Hilfe“.

## 7. Alle Befehle

`/polyglot` und `/tf` funktionieren genauso wie `/pct`.

| Befehl | Wirkung |
| --- | --- |
| `/pct` | Menü öffnen |
| `/pct setup` | Einrichtung noch einmal starten |
| `/pct on`, `/pct off` | Übersetzer an oder aus |
| `/pct to en` | in dieser Sprache schreiben |
| `/pct incoming` | Fremdes von selbst übersetzen an oder aus |
| `/pct review` | erst lesen, dann senden an oder aus |
| `/pct window` | Extra-Fenster zeigen oder schließen |
| `/pct show`, `/pct hide` | Knöpfe am Chat zeigen oder ausblenden |
| `/pct fade` | Knöpfe nur unter der Maus zeigen oder immer |
| `/pct dict <Wort>` | im Wörterbuch nachschlagen |
| `/pct rp` | Rollenspiel an oder aus (Windows-Programm) |
| `/pct quest` | offene Quest übersetzen (Windows-Programm) |
| `/pct test` | Verbindung zum Windows-Programm prüfen |
| `/pct solo` | nur das Addon benutzen, ohne Programm |
| `/pct hear <Text>` | zeigen, was aus einer ankommenden Nachricht würde |
| `/pct font` | Chatschrift für Japanisch an oder aus |
| `/pct lang de` | Sprache des Menüs (`de`, `en`, `tr`) |
| `/pct debug`, `/pct debug show`, `/pct debug clear` | Debug-Protokoll an oder aus, anzeigen, leeren |
| `/pct collect`, `/pct collect clear` | Werkzeug für die Entwicklung, zum Spielen nicht nötig: Chatzeilen mitschreiben an oder aus, Sammlung löschen. Verbessert dein Wörterbuch nicht. Ab Werk aus, nichts wird verschickt, nur auf deinem PC, ohne Absender, Flüstern und Gildenchat |
| `/pct bug` | Adresse zum Melden von Fehlern |

## 8. Wenn etwas nicht klappt

**Es wird nichts übersetzt.** Prüfe auf der Startseite, ob der Übersetzer an ist, und auf der Seite „Fremde Nachrichten“, ob der Kanal angehakt ist. In Schlachtfeldern, Bosskämpfen und Mythisch+ verbirgt das Spiel den Chat vor Addons, dort geht es nie.

**Nur einzelne Wörter statt ganzer Sätze.** Das ist das Wörterbuch. Ganze Sätze gibt es mit dem Windows-Programm.

**Das Programm antwortet nicht.** Es muss laufen, das Spiel muss im Vordergrund sein, und das Programmfenster darf die Ecke oben links im Spiel nicht verdecken. `/pct test` nennt den Grund.

**Übersetzungen kommen erst nach dem Kampf.** Das ist mit dem Programm Absicht. Die letzten 30 fremden Nachrichten werden danach nachgeholt.

**Nach dem Update fehlt etwas im Menü.** Beende WoW ganz und starte es neu.

**Die Chatknöpfe sind weg.** Tippe `/pct show`.

**Etwas anderes.** Schalte `/pct debug` ein, wiederhole das Problem und melde es über die [Meldeseite](https://github.com/Eifellayer/PolyglotChatTranslator/issues/new/choose). Die Ausgabe von `/pct debug show` hilft sehr. Bitte keine Schlüssel oder Zugangsdaten mitschicken.
