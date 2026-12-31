# Changelog

Polyglot Chat Translator ist aus einem Fork von TranslateForever hervorgegangen und zählt als eigenes Addon ab 1.0.0. Die Abschnitte unter „Vorgeschichte“ beschreiben den Fork davor; dessen Versionsnummern hängten an die des Originals eine vierte Stelle an.

## 1.0.69 – Oberfläche vollständig auf Türkisch

- Wer das Menü auf Türkisch benutzt, sah bei allem, was seit der Abspaltung vom Original neu ist, englische Texte. Jetzt ist alles übersetzt: im Addon gut 220 Texte, im Windows-Programm gut 280, dazu die Einrichtung in beiden.
- Die neuen türkischen Texte hat eine KI geschrieben, geprüft von Türkisch sprechenden Personen sind sie nicht. Verbesserungen sind willkommen, am einfachsten im Menü unter „Yardım“ über „Hata bildir ya da öneride bulun“.
- Fehlt künftig eine Übersetzung ins Deutsche, Englische oder Türkische, fällt das beim Bauen einer Version auf.
- Für Deutsch und Englisch ändert sich nichts. Nach dem Update von 1.0.58 oder neuer reicht `/reload`.

## 1.0.68 – Neue Leiste am Chat

### Addon

- Die Leiste mit den Sprachknöpfen sieht jetzt aus wie das Menü und folgt dessen Farbe, Nachtblau oder Dunkelgrau mit Gold. Die Sprache, in der man schreibt, ist ausgefüllt: gold für die eigene, blau für eine fremde.
- Die Leiste lässt sich senkrecht stellen. Dann ist sie schmal und passt an den Bildschirmrand.
- Wer das bisherige Aussehen lieber mag, schaltet es wieder ein. Platz und Einstellungen der Leiste bleiben beim Update erhalten.
- Der Knopf für Schnellnachrichten lässt sich aus der Leiste nehmen. Die Taste dafür geht weiter.
- Alles dazu steht im Menü auf der neuen Seite „Leiste am Chat“. Die Schalter für die Knöpfe sind von der Seite „Aussehen“ dorthin umgezogen.
- Durch automatische Tests geprüft, im Spiel noch nicht bestätigt. Nach dem Update von 1.0.58 oder neuer reicht `/reload`.

### Windows-Programm

- Keine Änderungen.

## 1.0.67 – Lokale KI auf einer zweiten Grafikkarte

### Windows-Programm

- Stecken zwei Grafikkarten im PC, lässt sich unter Einstellungen → Übersetzer → KI auf diesem PC jetzt auswählen, auf welcher die KI läuft. So bleibt die andere ganz für das Spiel. Bei „Automatisch“ nimmt das Programm wie bisher die Karte mit dem meisten freien Speicher. Mit nur einer Karte ändert sich nichts.
- Wird die gewählte Karte nicht gefunden, zum Beispiel weil ihr Treiber fehlt, sagt das Programm Bescheid und wählt so lange automatisch.
- Beim Start der KI steht im Programmfenster, worauf sie läuft: auf welcher Grafikkarte oder auf dem Prozessor.
- Durch automatische Tests geprüft, auf einem PC mit zwei Karten noch nicht bestätigt.

### Addon

- Neue Seite „Entwicklerwerkzeuge“ im Menü: Chatzeilen sammeln und das Addon ohne Windows-Programm testen. Beides ist ab Werk aus. Zum Spielen braucht man es nicht, und Übersetzungen oder Wörterbuch werden dadurch nicht besser. Was eingeschaltet ist, bleibt an, auch nach einem Neustart oder Update. Im Spiel noch nicht bestätigt.

## 1.0.66 – Werkzeug für die Entwicklung

- Für Nutzer ändert sich mit dieser Version nichts.
- Neu ist nur `/pct collect`, ein Werkzeug für die Entwicklung: Es schreibt im Hintergrund Chatzeilen mit, die später von Hand ausgewertet werden. Das eigene Wörterbuch und die Übersetzung werden dadurch nicht besser. Zum Spielen braucht man es nicht.
- Ab Werk ist es aus. Gesammelt werden Sagen, Schreien, Emotes, Gruppe, Schlachtzug und die öffentlichen Kanäle Allgemein, Handel und Gruppensuche, nur von Spielern geschriebene Zeilen. Flüstern, Gildenchat, eigene Kanäle und Ansagen anderer Addons bleiben draußen.
- Der Absender wird nicht gespeichert. Die Zeilen liegen nur in der Einstellungsdatei auf dem eigenen PC und werden nirgendwohin geschickt. Behalten werden die neuesten 5000, gleiche Zeilen nur einmal mit einem Zähler. `/pct collect clear` löscht sie.
- Durch automatische Tests geprüft, im Spiel noch nicht bestätigt. Nach dem Update von 1.0.58 oder neuer reicht `/reload`.

## 1.0.65 – Minimieren in die Taskleiste

### Windows-Programm

- Beim Minimieren geht das Fenster jetzt ganz in die Taskleiste. Vorher blieb ein kleiner Knopf auf dem Bildschirm stehen, auch wenn das Spiel gar nicht lief. Ein Klick in der Taskleiste holt das Fenster zurück.
- Wer den kleinen Knopf mag, schaltet ihn unter Einstellungen → Programm wieder ein. Er erscheint dann nur, solange das Spiel läuft.

## 1.0.64 – Programmfenster nur mit dem Spiel

### Windows-Programm

- Das Fenster des Windows-Programms ist nur noch offen, solange das Spiel läuft. Wird das Spiel geschlossen, verschwindet es nach ein paar Sekunden und kommt beim nächsten Spielstart von selbst wieder. Bisher galt das nur, wenn das Programm mit Windows gestartet wurde. Das Programm läuft im Hintergrund weiter.
- Ohne Spiel öffnet sich das Fenster nur noch, wenn man es selbst öffnet, also mit einem Doppelklick auf das Symbol. Dann bleibt es offen. Wer es während des Spiels ausblendet, bekommt es auch beim nächsten Spielstart nicht ungefragt zurück, außer das Programm startet mit Windows.

### Wörterbuch im Addon

- „Off-Hand“ wurde fälschlich als „Offtank“ übersetzt. Schildhand und Waffenhand kennt das Wörterbuch jetzt.
- Dazu kommen Weisheit, Einsicht und die Feuerverzauberung für Waffen sowie die Kurzform „Darna“ und häufige Tippfehler bei „Crusader“.
- Durch automatische Tests geprüft, im Spiel noch nicht bestätigt. Für das Addon reicht nach dem Update von 1.0.58 oder neuer `/reload`.

## 1.0.63 – Flüstern aus WIM kommt wieder an

- Flüsternachrichten aus WIM gingen in Ruhegebieten, zum Beispiel in der Stadt, nicht übersetzt raus. Dort behält das Textfeld von WIM nach dem Senden die Tastatur. Das Spiel nahm deshalb das Zeichen des Windows-Programms nicht an, und die fertige Übersetzung wurde nie geschrieben. Das Textfeld gibt dieses Zeichen jetzt weiter und bekommt die Tastatur danach zurück. Auch ankommende Übersetzungen warten nicht mehr, solange das leere Textfeld aktiv ist.
- Kommt eine einzelne Übersetzung nicht an, gilt das Windows-Programm nicht mehr sofort als ausgeschaltet. Der nächste Versuch geht also wieder an das Programm und nicht unübersetzt in den Chat.
- Eine Nachricht, die ins Chatfeld zurückkommt, behält ihren Kanal. Aus einer Flüsternachricht konnte dabei vorher eine Nachricht im zuletzt benutzten Kanal werden.
- Durch automatische Tests geprüft, im Spiel noch nicht bestätigt. Nach dem Update von 1.0.58 oder neuer reicht `/reload`.

## 1.0.62 – Menü-Knopf neben dem Chat

- Neben dem Chat gibt es jetzt den Knopf „Menü“. Er öffnet und schließt das Fenster mit allen Einstellungen. Bisher ging das nur mit `/pct`, über die Minikarte oder mit einem Rechtsklick auf die Symbole.
- Nach dem Update von 1.0.58 oder neuer reicht `/reload`.

## 1.0.61 – Mehr Stadtchat im Wörterbuch

- Wer Lesen und Schreiben auf dieselbe Sprache gestellt hat, zum Beispiel beides Englisch, aber auf Deutsch tippt, bekommt die eigene Nachricht vom Wörterbuch jetzt trotzdem übersetzt. Bisher ging sie ohne Hinweis so raus, wie sie getippt war.
- Rund 50 neue Einträge in acht Sprachen für Verzauberer, Schließkassetten, Wasser vom Magier, Grüße und Geplauder im Stadtchat.
- Die Suche nach Tippfehlern verbiegt weniger gewöhnliche Wörter: Aus „Wochen“ wird nicht mehr „kochen“, aus „keinen“ nicht mehr „Leinen“.
- Deutsche Zeilen mit mehreren unbekannten Hauptwörtern gelten nicht mehr als fertig übersetzt. Dann stehen die bekannten Wörter da statt eines halben Satzes.
- Neues Emblem im Menü, im Windows-Programm und als Symbol der Exe, passend zum neuen Logo. Es ist auch klein gut lesbar.
- Nach dem Update von 1.0.58 oder neuer reicht `/reload`.

## 1.0.60 – Extra-Fenster nur unter der Maus

- Neuer Schalter auf der Seite „Fremde Nachrichten“: „Extra-Fenster nur unter der Maus zeigen“. Ist er an, öffnen neue Übersetzungen das Fenster nicht mehr. Es erscheint, wenn die Maus kurz auf seiner Stelle ruht, und blendet sich aus, sobald sie weg ist. Die Übersetzungen werden solange gesammelt, und Klicks gehen durch die leere Stelle hindurch ins Spiel. Beim Drehen der Kamera geht es nicht auf. Ohne den Schalter bleibt alles wie bisher.
- Nach dem Update von 1.0.58 oder 1.0.59 reicht `/reload`.

## 1.0.59 – Einrichtung beim ersten Start, ruhigere Startseite

### Addon

- Einrichtung: Wer das Addon neu hat, wird beim ersten Einloggen in drei Schritten nach der eigenen Sprache, der Sprache zum Schreiben und dem Übersetzer (Windows-Programm oder nur das Addon) gefragt. Sie lässt sich überspringen, öffnet sich nie im Kampf und kommt danach nicht mehr von selbst. Noch einmal starten: `/pct setup` oder Seite „Hilfe“. Wer das Addon schon benutzt, wird nicht gefragt.
- Die beiden Sprachen auf der Startseite sind jetzt deutlich als Auswahlfelder zu erkennen. Bisher sahen sie wie Verzierung aus.
- Die Startseite ist aufgeräumt: Sprachen, wer übersetzt und ob fremde Nachrichten von selbst übersetzt werden. Kanäle, englische Nachrichten und das Extra-Fenster stehen auf der neuen Seite „Fremde Nachrichten“.
- Nach dem Update von 1.0.58 reicht `/reload`.

### Windows-Programm

- Einrichtung: Beim allerersten Start sieht sich das Programm Grafikkarte, Arbeitsspeicher, Prozessor und freien Platz auf der Festplatte an und empfiehlt eine KI oder den Google Übersetzer. Das Modell lässt sich auch selbst wählen, zu jedem steht dabei, ob es zum PC passt. Heruntergeladen wird erst nach einem Klick auf den Knopf mit der Größe.
- Nach dem Download misst das Programm, wie schnell die KI auf diesem PC antwortet. Ist sie zu langsam, bietet es ein kleineres Modell oder Google an. Sind mehrere Modelle geladen, lassen sie sich vergleichen.
- Die Einrichtung lässt sich überspringen und später erneut öffnen: Einstellungen > Hilfe > Einrichtung. Wer das Programm schon benutzt, bekommt sie nicht von selbst. Was über den PC gelesen wird, bleibt auf dem PC.
- Wer beim ersten Start die KI auf dem eigenen PC wählt, bekommt jetzt wie in den Einstellungen „Nur lokal übersetzen“ eingeschaltet: Ist sie geladen, geht nichts mehr an Google.

## 1.0.58 – Übersetzt auch ohne das Windows-Programm, neues Aussehen

- Wer nur das Addon installiert, bekommt Chatzeilen jetzt sofort mit dem eingebauten Wörterbuch übersetzt, auch die der öffentlichen Kanäle. Das Addon sucht dann nicht mehr ständig nach dem Programm und meldet nicht mehr, dass es fehlt. Kennt es eine Zeile nur zum Teil, zeigt es die bekannten Wörter; bei zu wenigen bleibt es beim Sprachlink.
- Das Wörterbuch ist deutlich größer: Handel, Gruppensuche, Dungeons, Gilden, Berufe, Preise und Abkürzungen in acht Sprachen (Englisch, Deutsch, Französisch, Spanisch, Italienisch, Portugiesisch, Russisch, Türkisch). Freie Sätze, andere Sprachen, RP und Rechtschreibhilfe brauchen weiter das Programm. Ein Teil der Einträge stammt aus den freien Wortlisten von Forever Chat Translate und WoW-Translator (MIT, siehe `docs/fremdquellen.md`).
- `/pct solo` schaltet zum Ausprobieren um: Das Addon verhält sich dann, als gäbe es kein Programm. `/pct hear <Text>` zeigt, was aus einer ankommenden Zeile würde.
- Mit eingeschaltetem Debug-Log hält das Addon fest, welche Zeilen das Wörterbuch konnte und welche nicht, ohne Spielernamen.
- Neues Menü mit eigenem Aussehen: Alle Einstellungen stehen in einem Fenster (`/pct`), links wählt man die Seite, das Wichtigste steht auf der ersten. Die zweite Einstellungsseite unter Optionen > AddOns gibt es nicht mehr, dort führt ein Knopf zum Fenster. Zwei Farben zur Wahl: Nachtblau und Dunkelgrau mit Gold.
- Jeder Chatkanal lässt sich einzeln an- und ausschalten. Wer nichts ändert, behält das bisherige Verhalten.
- Übersetzungen erscheinen jetzt von Anfang an in ihrem eigenen Fenster. Es blendet sich nach 20 Sekunden ohne neue Übersetzung aus und kommt mit der nächsten wieder; die Zeilen bleiben erhalten. Dauer einstellbar, auch „bleibt offen“. Wer die Übersetzungen lieber im Chat liest, schaltet das Fenster auf der Startseite aus.
- Übersetzt nur das Addon, sind RP, Rechtschreibhilfe und alles andere, was das Windows-Programm braucht, ausgegraut und entsprechend beschriftet. Die gewählten Einstellungen bleiben gespeichert und gelten wieder, sobald das Programm benutzt wird. „Erst lesen, dann senden“ geht jetzt auch mit dem Wörterbuch.
- Neue Dateien: Nach dem Update muss WoW einmal ganz neu gestartet werden, `/reload` reicht nicht.
- Das Windows-Programm hat dasselbe neue Aussehen: Nachrichten stehen als Sprechblasen im Fenster, Gold ist immer die eigene Sprache, Blau die fremde. Die Farbe (Nachtblau oder Dunkelgrau mit Gold) wählt man in den Einstellungen unter „Aussehen“.
- Die Einstellungen des Programms sind auf sechs Seiten verteilt: Übersetzer, Sprachen, Eigene Nachrichten, Aussehen, Programm, Hilfe. Mit Windows starten, nach Updates suchen, Addon installieren und Fehler melden geht jetzt auch dort. Knöpfe führen von der Wahl des Übersetzers zu den eigenen Nachrichten und zurück. Vorhandene Einstellungen bleiben erhalten.

## 1.0.57 – Lokale KI übersetzt zuverlässiger

- Die lokale KI antwortete manchmal auf Englisch statt in der gewählten Sprache, vor allem bei russischen und dänischen Nachrichten. Die Anweisung nennt die Zielsprache jetzt deutlicher, und kommt doch einmal Englisch zurück, fragt das Programm einmal nach. Solche alten Antworten im Übersetzungsspeicher werden nicht mehr benutzt.
- Tippfehler durch eine falsche Nachbartaste („o had“ für „I had“) und Kürzel wie dc, mb, gtg und nvm sind der KI erklärt. Fehlt in einer Nachricht, wer etwas getan hat, ist der Schreibende gemeint und nicht „er“ oder „sie“.
- Neu für die Entwicklung: 158 typische Chatsätze in 13 Sprachen und ein Messlauf dafür (`tests/quality/cases.py`, `tools/measure_quality.py`). Gemma 4 E4B übersetzte damit 141 statt 126 Sätze richtig. Von den 48 Sätzen, die beim Verbessern nicht benutzt wurden, waren es 38 statt 36.

## 1.0.56 – Tastatur im Kampf sofort frei

- Beginnt ein Kampf, während das Addon nach einem Klick auf einen Sprachlink auf die Übersetzung wartet, gehört die Tastatur sofort wieder dem Spiel. Bisher konnten Tasten mehrere Sekunden lang nicht ankommen. Dasselbe gilt mit Esc und beim Klick in ein Textfeld. Die Übersetzung steht dann im Fenster des Programms (nach TranslateForever 1.8.0).
- Besondere Bindestriche und Leerzeichen, die die KI manchmal schreibt und WoW nur als Kästchen zeigt, werden durch die normalen ersetzt (nach TranslateForever 1.7.2).
- Das Programm liest die Bildschirmecke pro Durchgang nur noch einmal statt zweimal aus und braucht dadurch weniger Rechenleistung.
- Bei langen Nachrichten wird das Wörterbuch nicht mehr unnötig durchsucht, und „Ins Wörterbuch“ für den ganzen Speicher verteilt die Arbeit auf mehrere Bilder. Beides konnte das Spiel kurz ruckeln lassen.
- RP-Modus: Kurze Nachrichten gingen manchmal wie getippt raus, weil die ausgeschmückte Fassung als zu lang galt. Sie dürfen jetzt bis zu 200 Zeichen lang werden.

## 1.0.55 – Lokale KI belegt nur noch Speicher, wenn sie gebraucht wird

- Die lokale KI wird erst geladen, wenn die Figur in der Spielwelt ist, nicht mehr beim Start des Programms, beim Start von WoW oder in der Charakterauswahl.
- Ist WoW geschlossen, wird sie nach wenigen Sekunden entladen, auch wenn das Programm offen bleibt. Ein minimiertes Spiel zählt weiter als offen.
- Wer ohne Spiel im Programm etwas übersetzt, lädt sie in diesem Moment. Nach fünf Minuten ohne Benutzung wird sie wieder entladen.

## 1.0.54 – Meldungen anderer Addons bleiben unangetastet

- Chat-Meldungen, die ein anderes Addon schreibt, werden nicht mehr automatisch übersetzt. Erkannt werden sie am Kennzeichen am Anfang: Healer Alerts, Healer Protection, Brimful, DBM, BigWigs, LittleWigs, Details!, Skada, Recount, Questie, Gargul, Nova World Buffs und Nova Instance Tracker. Solche Meldungen zählen auch nicht mehr als Hinweis darauf, welche Sprache ein Spieler schreibt. Der Link zum Übersetzen bleibt.

## 1.0.53 – Eingehende Übersetzungen pausieren im Kampf

- Eingehende Zeilen werden im Kampf nicht mehr übersetzt, sondern gesammelt und direkt danach nachgeholt (die letzten 30). Eigene Nachrichten werden auch im Kampf übersetzt, mit und ohne RP.
- Die Einstellung „Im Kampf: im Windows-Fenster zeigen“ gilt weiter für alle, die eingehende Zeilen auch im Kampf lesen wollen.

## 1.0.52 – RP auch im Kampf

- Im Kampf ließ der RP-Modus Nachrichten ohne Hinweis wie getippt durch. Jetzt schreibt er sie auch dort um. Die Rechtschreibprüfung bleibt im Kampf weiter aus.
- Geht eine Nachricht ohne RP oder Prüfung raus, steht der Grund jetzt im Debug-Protokoll des Addons (`/pct debug`).

## 1.0.51 – Claude Opus 5.6, RP ohne laufendes Spiel

- Claude Opus 5.6 ist auswählbar, für eigene Nachrichten und als Servis für alles. Opus 5.5 und Haiku 5.5 bleiben in der Liste; der eingetragene Schlüssel gilt weiter.
- Das Programm merkt sich den Charakter aus Total RP 3. „Nur übersetzen“ im RP-Modus schreibt damit auch in der Rolle, wenn das Spiel zu ist. Dafür muss nach dem Update einmal eine RP-Nachricht im Spiel geschrieben werden.

## 1.0.50 – Flüstern aus WIM

- Flüsternachrichten aus den Fenstern des Addons WIM gingen bisher am Übersetzer vorbei. Jetzt werden sie wie im normalen Chat übersetzt, im RP-Modus umgeschrieben oder auf Rechtschreibung geprüft; „!“ am Anfang schickt sie wie getippt.

## 1.0.49 – Keine Selbstkorrektur im Chat

- Schrieb die KI bei einer eigenen Nachricht ihre Übersetzung samt Korrektur zurück („that's wrong. Translating properly …“), ging alles in den Chat. Jetzt fragt das Programm bei einer viel zu langen Antwort Google, und die Anweisung verbietet Kommentare zur eigenen Antwort.

## 1.0.48 – RP ohne Beleidigungen

- Der RP-Modus fügt keine Beleidigungen oder Anreden mehr hinzu, die man nicht selbst geschrieben hat (etwa „du Tölpel“), und Hochnäsigkeit bleibt höchstens angedeutet. Der Humor ist trocken, nie gemein.

## 1.0.47 – RP dezenter

- Der RP-Modus schreibt die Figur dezenter: ein Hauch ihrer Art statt einer Karikatur, und keine Geräusche wie „hicks“, kein Lallen und keine *Aktionen*, auch wenn die Figur trinkt.

## 1.0.46 – RP-Modus zuverlässiger

- Kommt eine RP-Nachricht fast wortgleich zurück, fragt das Programm die KI ein zweites Mal mit dem Hinweis, wirklich in der Rolle zu schreiben.
- Ging eine RP-Nachricht wie getippt raus, steht der Grund jetzt im Protokoll (zum Beispiel „Claude declined the message“). Ein Fehlschlag wird nicht mehr gemerkt, der nächste Versuch fragt neu.

## 1.0.45 – „Nur übersetzen“ mit Sprache und RP

- Im Kanal-Menü des Programmfensters stehen unter „Nur übersetzen“ jetzt „Übersetzen in“ (Automatisch oder eine feste Sprache) und „RP-Modus (in der Rolle)“. So lässt sich zum Beispiel ein deutscher Text auf Deutsch in der Rolle umschreiben. Der Kanal-Knopf zeigt die Wahl an.

## 1.0.44 – Kein Wort geht verloren

- Die KI-Anweisung verlangt jetzt ausdrücklich, jeden Teil der Nachricht zu übersetzen: Ja, Nein, Grüße und kurze Ausrufe fallen nicht mehr weg, und eine Nachricht wird nicht zu einem bekannten Spruch verkürzt (aus „Ja für die Horde“ wurde nur „For the Horde!“).

## 1.0.43 – Auch kurze eigene Nachrichten werden nachgefragt

- Die Nachfrage bei Google für unverändert zurückgekommene eigene Nachrichten greift schon ab zwei Wörtern (vorher drei). Anlass: „eigentlich ich“ ging trotz Englisch auf Deutsch raus.

## 1.0.42 – Unveränderte eigene Nachricht, langsame Grafikkarte besser erkannt

- Kommt eine eigene Nachricht (ab drei Wörtern) Wort für Wort unverändert vom KI-Dienst zurück, obwohl eine andere Sprache gewählt ist, wird stattdessen Google gefragt. Unveränderte Ergebnisse landen nicht in der Übersetzungs-Datenbank. Anlass: Eine deutsche Nachricht ging trotz Englisch auf Deutsch raus.
- Die Erkennung einer zu langsamen Grafikkarte zählt jetzt auch sehr langsames Schreiben (unter 8 Wörtern pro Sekunde) und Anfragen, die gar nicht rechtzeitig beantwortet werden. Bisher half sie nur, wenn schon das Lesen langsam war.

## 1.0.41 – RP-Modus auch für kurze Grüße

- Im RP-Modus gingen Nachrichten unter vier Buchstaben, etwa „Hi“, so raus, wie getippt (die Grenze stammt aus der Rechtschreibprüfung). Im RP-Modus reichen jetzt zwei Buchstaben; die Rechtschreibprüfung lässt kurze Zeilen weiter in Ruhe.

## 1.0.40 – Lokale KI merkt eine zu langsame Grafikkarte selbst

- Braucht das Spiel den Speicher der Grafikkarte selbst, lagert Windows die KI in den normalen Arbeitsspeicher aus. Dann liest die Karte eine Zeile nur noch mit wenigen Wörtern pro Sekunde, viel langsamer als der Prozessor, und Übersetzungen laufen in den Zeitüberlauf. Das Programm erkennt das jetzt selbst (zwei von drei Anfragen zu langsam), nimmt erst die Hälfte des Grafikspeichers und danach nur noch den Prozessor. Die KI startet dafür kurz im Hintergrund neu. Eine neue Wahl in den Einstellungen wird wieder ganz ausprobiert.

## 1.0.39 – RP-Knopf, kleinere Chatleiste

- Neuer kleiner Knopf „RP“ an der Chatleiste (hinter „Prüfen“): schaltet den RP-Modus an und aus, wie `/pct rp`. Gold mit Strich = an.
- Die Chatleiste ist insgesamt kleiner: Symbole 18 statt 22 Pixel, schmalere Sprachknöpfe und „Prüfen“-Knopf, weniger Abstand.

## 1.0.38 – Keine Schleife nach Programm-Update, ganzer RP-Charakter

- Fehler behoben: Nach einem Programm-Update (Neustart ohne /reload im Spiel) wusste das Programm nicht, dass das Addon das Chatfeld selbst öffnet, und tippte die Zeile blind ins Spiel. Das Addon hielt sie für eine neue eigene Nachricht und schickte sie erneut los, immer wieder. Jetzt merkt sich das Programm diese Angabe dauerhaft, das Addon schickt sie bei eigenen Nachrichten erneut mit, und kommt dieselbe Lage mehrmals in wenigen Sekunden vor, geht die Nachricht so raus, wie getippt (mit Hinweis).
- Total RP 3: Die Beschreibung der Figur (Reiter „Über“) kommt jetzt zuerst und vollständig an, bis etwa 1.300 Zeichen in mehreren Teilen. Bisher wurde nach 360 Zeichen abgeschnitten, sodass gerade die Beschreibung von Sprechweise und Eigenheiten fehlte.

## 1.0.37 – RP-Modus spricht die Übersetzungssprache

- RP-Modus und Übersetzung zusammen: Ist ein Sprachknopf wie EN gewählt, schreibt die Figur ihre Zeile gleich in dieser Sprache. Bisher wurde mit eingeschalteter Übersetzung nur übersetzt (ohne Rolle) und ohne Übersetzung nur in der eigenen Sprache umformuliert.
- Einstellungen: neuer Schalter „Charakter aus Total RP 3 übernehmen (automatisch)“, standardmäßig an. Dann ist das aktive Total-RP-3-Profil die Rolle, das Textfeld gilt nur ohne Total RP 3. Ausgeschaltet zählt der eigene Text.

## 1.0.36 – RP: Charakter aus Total RP 3, ausgeschmückte Nachrichten

- Ist Total RP 3 installiert, schickt das Addon vor einer RP-Nachricht den Charakter aus dem aktiven Profil an das Programm (Name, Titel, Alter, Volk, Klasse, „Derzeit“, Zusatzinfos, Persönlichkeit). Bleibt im Programm das Feld „Rolle oder Hintergrund“ leer, schreibt die KI im Stil dieser Figur. Ein eigener Text im Feld hat weiter Vorrang.
- RP-Nachrichten dürfen ausgeschmückt werden: ein Ausruf, ein Grummeln, eine kurze Bemerkung, höchstens etwa doppelt so lang und nie über 230 Zeichen. Gesagtes bleibt vollständig erhalten.
- Die eigene Rollenbeschreibung darf länger sein (420 statt 300 Zeichen).
- Ältere Programme überspringen die neue Nachricht des Addons.

## 1.0.35 – Lokale KI: richtige Grafikkarte, NVIDIA mit CUDA

- Hat ein Rechner zwei Grafikeinheiten (zum Beispiel Intel im Prozessor und eine NVIDIA- oder AMD-Karte), läuft das Modell jetzt nur auf der eigenen Grafikkarte. Bisher konnte llama.cpp es auf beide verteilen, und die eingebaute Grafik bremste alles. Das Protokoll (app.log) nennt die gefundenen Karten und die gewählte.
- Einstellungen, lokale KI: Neue Auswahl „Läuft mit“. „Jede Grafikkarte (Vulkan)“ wie bisher, oder „NVIDIA-Karte: CUDA“, die eigene Technik von NVIDIA, auf NVIDIA-Karten meist schneller. CUDA lädt einmalig etwa 770 MB nach.
- Die Modelldateien bleiben dieselben; welches Modell auf dem eigenen Rechner am schnellsten ist, zeigt „Modelle vergleichen“.

## 1.0.34 – RP: Akzent und fremde Flüche erlaubt

- RP-Modus: Verlangt die eigene Beschreibung der Figur (Einstellungen, „Rolle oder Hintergrund“) einen Akzent, gebrochene Grammatik, Mundart oder Wörter und Flüche einer anderen Sprache, hat das jetzt Vorrang vor den Regeln „richtige Rechtschreibung“ und „nur eine Sprache“. Ohne eigene Beschreibung bleibt alles wie bisher.

## 1.0.33 – Übersetzungs-Datenbank und eigene Korrekturen

- Programm: Übersetzungen werden in einer Datenbank auf dem eigenen Rechner gespeichert (translations.db im Datenordner). Eine Zeile, die schon einmal übersetzt wurde, kommt beim nächsten Mal sofort, ohne die KI zu fragen, auch nach einem Neustart. Groß- und Kleinschreibung, doppelte Leerzeichen und Punkte oder Ausrufezeichen am Ende zählen dabei nicht.
- Was gespeichert wird: Zeilen bis 200 Zeichen ohne Spiel-Links. Antworten des Ersatzdienstes (wenn die KI ausfiel) werden nicht gespeichert. Bei mehr als 50.000 Einträgen fallen die am längsten nicht mehr gebrauchten weg.
- Korrigieren: Rechtsklick auf eine übersetzte Zeile im Programmfenster, „Übersetzung korrigieren …“. Die eigene Fassung wird ab dann immer genommen, die KI überschreibt sie nie, und „Leeren“ lässt sie stehen.
- Einstellungen: Schalter „Übersetzungen merken“ (an), Anzahl der gespeicherten und korrigierten Zeilen, Knopf „Leeren“.
- Das Addon hat zusätzlich ein eigenes kleines Gedächtnis im Spiel; eine dort schon gemerkte Zeile zeigt die alte Übersetzung, bis dieses Gedächtnis geleert wird.

## 1.0.32 – Aufgeräumtes Programmfenster, „Nur übersetzen“

- Programmfenster: Kopfzeile in zwei Zeilen. Oben Titel, Zahnrad (Einstellungen), Verkleinern und Schließen; darunter Verbindungsstand und Version. In schmalen Fenstern wird nichts mehr abgeschnitten. Mindestbreite 340 Pixel.
- Eingabefeld unten: Beim Kanal-Knopf gibt es ganz oben „Nur übersetzen (nichts geht ins Spiel)“. Dann übersetzt Enter den Text (eigene Sprache in die Spielsprache und umgekehrt), zeigt ihn im Fenster und legt ihn in die Zwischenablage. Ein vorangestelltes /p, /w usw. schickt weiterhin ins Spiel.
- Kürzerer Hinweis im Eingabefeld. Das Fenster „Text übersetzen“ bleibt im Rechtsklick-Menü.

## 1.0.31 – Programm und Addon mit einem Klick

- Update: Der Hinweis auf eine neue Version heißt jetzt „Programm und Spiel-Addon jetzt aktualisieren“. Ein Klick legt zuerst das Addon derselben Version in jeden gefundenen Spielordner und startet dann das Setup des Programms. Lässt sich das Addon nicht schreiben, läuft das Programm-Update trotzdem weiter.
- Gilt ab dem nächsten Update, das von dieser Version aus gestartet wird.

## 1.0.30 – Text übersetzen

- Programm: Neues Fenster „Übersetzen“ (oben neben „Einstellungen“ und im Rechtsklick-Menü unter „Text übersetzen...“). Text hineinschreiben oder einfügen, Zielsprache wählen, „Übersetzen“ oder Strg+Enter, Ergebnis mit einem Klick kopieren. Kein Chatkanal, nichts geht ins Spiel.
- Das Fenster übersetzt in der Voreinstellung mit der lokalen KI auf dem eigenen Rechner, auch wenn der Chat einen Online-Dienst nutzt (die lokale KI wird dann bei Bedarf gestartet). Unten im Fenster lässt sich auf „Gleicher Dienst wie im Chat“ umstellen; die Wahl wird gemerkt.

## 1.0.29 – Modelle vergleichen

- Einstellungen: Neuer Knopf „Modelle vergleichen“ bei der lokalen KI. Das Programm lässt jedes heruntergeladene Modell auf diesem Rechner nacheinander ein paar Chatzeilen übersetzen, misst die Zeit und trägt Vorschläge ein: das größte Modell, das eingehende Zeilen in etwa 3 Sekunden schafft, und das größte, das eigene Nachrichten in etwa 10 Sekunden schafft. Übernommen wird erst mit „Speichern“.
- Am besten mit laufendem Spiel vergleichen, denn das Spiel teilt sich Prozessor und Grafikkarte mit der KI. Während des Vergleichs ruht die Übersetzung; danach starten die Modelle wieder. Gemessen wird nur die Geschwindigkeit, nicht die Qualität.
- KI-Anweisung: Zeilen werden als Spielgeschehen gelesen (zum Beispiel „right“ als Richtung „rechts“).

## 1.0.28 – Grafikspeicher automatisch

- Neue Auswahl beim Grafikspeicher der eingebauten lokalen KI: „so viel wie frei ist (automatisch)“. Das Programm misst beim Start des Modells, wie viel Grafikspeicher gerade frei ist, lässt 512 MB für Spiel und Treiber übrig und legt so viel vom Modell auf die Grafikkarte, wie hineinpasst. Den Rest rechnet der Prozessor. Lässt sich nichts messen oder ist keine Grafikkarte da, läuft alles auf dem Prozessor.
- Das ist jetzt die Voreinstellung für neue Installationen. Wer schon eine feste Menge eingestellt hat, behält sie und kann in den Einstellungen umstellen.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt, auf einem echten PC nicht ausprobiert.

## 1.0.27 – Zeitmessung der lokalen KI im Protokoll

- Das Protokoll des Programms nennt jetzt bei jeder Anfrage an die eingebaute lokale KI, wie lange sie für die Anweisung und für die Antwort gebraucht hat und wie viele Wörter pro Sekunde sie schreibt. Damit lässt sich sehen, woran es liegt, wenn eine Übersetzung lange dauert.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt.

## 1.0.26 – Fehler aus 1.0.25 behoben

- In 1.0.25 brach das Senden jeder eigenen übersetzten Nachricht mit einem Programmfehler ab („'dict' object is not callable“). Ursache war ein Namenskonflikt im neuen Code zum Aufteilen langer Nachrichten. Behoben; ein Test prüft jetzt den ganzen Weg bis zum Tippen.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt, im Spiel nicht ausprobiert.

## 1.0.25 – Lange Übersetzungen in mehreren Zeilen

- Das Spiel nimmt höchstens 255 Bytes pro Chatzeile. War die Übersetzung einer eigenen Nachricht länger, landete sie bisher nur in der Zwischenablage, und das Addon meldete einen Zeitüberlauf. Jetzt teilt das Windows-Programm sie in mehrere Zeilen, möglichst am Satzende, sonst zwischen Wörtern, und schickt sie nacheinander in denselben Kanal. Gegenstands- und Questlinks werden nicht zerschnitten. Klappt eine Zeile nicht, kommt der Rest in die Zwischenablage.
- Nur das Windows-Programm ist geändert (mit einem Addon ab 1.0.20). Durch Tests gedeckt, im Spiel nicht ausprobiert.

## 1.0.24 – RP-Modus gleich nach /reload, Knöpfe nur unter der Maus

- RP-Modus und Rechtschreibprüfung schicken eigene Nachrichten jetzt auch gleich nach einem /reload oder einem Update des Programms ans Programm. Bisher warteten sie, bis sich das Programm in dieser Sitzung einmal gemeldet hatte, und das tat es erst bei der nächsten fremden Zeile. Bis dahin ging jede Nachricht still so raus, wie sie getippt war. Läuft das Programm wirklich nicht, kommt die Nachricht mit einem Hinweis zurück ins Chatfeld.
- Die Chat-Knöpfe sind jetzt von Haus aus nur zu sehen, solange die Maus darüber ist oder man schreibt. Immer anzeigen: `/pct fade` oder Rechtsklick auf das „x“.
- Nur das Addon ist geändert. Durch Tests gedeckt, im Spiel nicht ausprobiert.

## 1.0.23 – Grafikspeicher nur so viel, wie frei ist

- Die eingebaute lokale KI fragt vor dem Start die Grafikkarte, wie viel Speicher gerade frei ist, und nimmt höchstens das (abzüglich einer Reserve von 512 MB für Spiel und Treiber). Bisher nahm sie stur die eingestellte Menge. Hielt das Spiel schon einen Teil des Grafikspeichers, legte Windows den Rest in den normalen Arbeitsspeicher und reichte ihn über die Grafikkarte durch. Das ist deutlich langsamer als ganz ohne Grafikkarte, so dass mehr eingestellter Grafikspeicher die KI langsamer machen konnte. Ist kaum etwas frei, läuft das Modell ganz auf dem Prozessor.
- Das Protokoll des Programms nennt jetzt bei jedem Start die eingestellte und die freie Menge und wie viele Schichten des Modells auf der Grafikkarte liegen.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt, auf einem echten PC nicht ausprobiert.

## 1.0.22 – Claude und ChatGPT als Dienst

- Neue Dienste in den Einstellungen: Anthropic Claude (Haiku 5.5, schnell und günstig, oder Opus 5.5, genauer) und OpenAI ChatGPT (GPT-5.4 mini). Sie stehen bei „Servis“ für alle Übersetzungen und bei „Eigene Nachrichten“ für das, was man selbst schreibt. Man braucht dafür einen eigenen Schlüssel des Anbieters; der Link, wo man ihn bekommt, steht unter dem Feld.
- Claude wird über die offizielle Programmbibliothek von Anthropic angesprochen, mit wenig Nachdenkaufwand, damit eine Chatzeile schnell zurückkommt. Lehnt bei Opus ein Sicherheitsfilter eine Nachricht ab, beantwortet Anthropic sie im selben Aufruf mit einem Ersatzmodell. Lehnt Claude trotzdem ab oder antwortet nicht, übersetzt bei eigenen Nachrichten die lokale KI.
- Der Bau prüft jetzt, dass das fertige Programm Claude erreichen kann.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt, mit den Diensten nicht ausprobiert.

## 1.0.21 – Eigene Nachrichten online, RP-Charakter

- Eigene Nachrichten können jetzt über einen Online-Dienst laufen, während fremde Zeilen weiter von der eingebauten lokalen KI übersetzt werden. In den Einstellungen bei „Eigene Nachrichten“ stehen dafür Groq, Google Gemini und xAI Grok zur Wahl; darunter kommt ein Feld für den eigenen Schlüssel, mit Link, wo man ihn bekommt. Online geht nur, was man selbst schreibt. Fehlt der Schlüssel oder antwortet der Dienst nicht, übersetzt die lokale KI.
- RP-Modus: In den Einstellungen lässt sich die Art des Charakters wählen (neutral, freundlich, grimmig, edel, derb, geheimnisvoll, Zwerg, Elfe, Ork, Untoter) und frei eine Rolle oder ein Hintergrund beschreiben. Volk, Klasse und Geschlecht schickt das Addon von selbst mit; die KI richtet Wortwahl, Ton und grammatisches Geschlecht danach.
- Addon und Windows-Programm sind geändert. Durch Tests gedeckt, im Spiel und mit den Diensten nicht ausprobiert.

## 1.0.20 – Kein Dazwischenfunken beim Tippen, WoW-Slang

- Das Windows-Programm tippt eine fertig übersetzte eigene Nachricht nicht mehr blind in den Chat. Bisher drückte es Enter, fügte ein und drückte wieder Enter, egal was der Spieler gerade tat: Wer in dem Moment die nächste Nachricht schrieb, dem wurde sie abgeschnitten oder halb abgeschickt. Jetzt fragt das Programm das Addon mit einer eigenen Tastenkombination (Strg+Alt+Umschalt+F11). Nur wenn kein Textfeld benutzt wird, öffnet das Addon das Chatfeld und meldet das; erst dann wird getippt. Sonst versucht das Programm es kurz darauf wieder.
- Solange der Spieler schreibt, verlängert das Addon die Wartezeit auf die Übersetzung in Schritten von 10 Sekunden (höchstens zwei Minuten) und sagt dem Programm, dass es die Übersetzung so lange aufheben soll. Läuft auch das ab, wird nichts über den getippten Text geschrieben; eine Chatzeile nennt die nicht gesendete Nachricht.
- Eine Nachricht, die der Spieler abschickt, während die vorige noch übersetzt wird, wird jetzt wie jede andere übersetzt. Vorher hielt das Addon sie für die erwartete Übersetzung und schickte sie unübersetzt ab.
- Die KI kennt jetzt von Haus aus WoW-Slang: Spielbegriffe wie aggro, pull, add, wipe, OOM, rezz, mats, need und greed oder Kürzel von Instanzen und Klassen bleiben stehen und werden nicht wörtlich übersetzt. Chat-Kürzel wie brb, omw, np oder die deutschen mom, kp, ka, ini und reppen werden verstanden und in der Zielsprache passend wiedergegeben. Die Rechtschreibprüfung hält solche Kürzel nicht für Fehler.
- Addon und Windows-Programm sind geändert und brauchen beide die neue Version; mit einem älteren Addon tippt das Programm wie bisher. Durch Tests gedeckt, im Spiel und mit den lokalen Modellen nicht ausprobiert.

## 1.0.19 – Eigene Nachrichten gehen vor

- Während eine eigene Nachricht übersetzt wird, beginnt das Windows-Programm keine neue Übersetzung einer fremden Zeile. Vorher hielt reger Chat ein langsames lokales Modell so beschäftigt, dass selbst ein kurzes „Ja“ des Spielers dahinter in den Zeitüberlauf lief. Fremde Zeilen kommen dadurch in dem Moment etwas später.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt, auf einem echten PC nicht ausprobiert.

## 1.0.18 – Prozessorlast wählbar, Grafikspeicher für das Antwortmodell

- Neue Auswahl „Prozessor“ in den Einstellungen der eingebauten lokalen KI: Niedrig, Mittel oder Hoch. Mittel ist das bisherige Verhalten (die Hälfte der Prozessor-Threads, höchstens 8); Niedrig nimmt ein Viertel, Hoch drei Viertel (höchstens 16). Die Auswahl zeigt die Zahl der Threads für den eigenen PC.
- Mit dem Schalter „immer nur ein Modell“ nutzt das Modell für eigene Nachrichten jetzt den eingestellten Grafikspeicher, den das Chat-Modell beim Entladen freigibt. Dafür wird das Chat-Modell immer zuerst entladen; während des Wechsels wartet eingehender Text.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt, auf einem echten PC nicht ausprobiert.

## 1.0.17 – „Immer nur ein Modell“ greift auch, wenn schon beide geladen sind

- Der Schalter aus 1.0.15 entlud das Chat-Modell nur in dem Moment, in dem das Modell für eigene Nachrichten geladen wurde. War es beim Einschalten schon geladen, liefen weiter beide und bremsten sich aus. Jetzt macht das Chat-Modell bei der nächsten eigenen Nachricht Platz.
- Läuft das Modell für eigene Nachrichten allein, bekommt es fast die ganze Wartezeit statt des größeren Teils, weil kein anderes Modell einspringen kann.
- Nur das Windows-Programm ist geändert. Durch Tests gedeckt, auf einem echten PC nicht ausprobiert.

## 1.0.16 – Englische Zeilen nicht mehr als Deutsch markiert

- Eine Zeile wie „im running“ wurde wegen des einen Wortes „im“ als Deutsch markiert und nicht übersetzt. Ein einzelnes gemeinsames Wort reicht jetzt nicht mehr: Die Zeile gilt als unbekannt und geht an das Windows-Programm, das die Sprache bestimmt.
- Die Erkennung kennt eilig getipptes Englisch ohne Apostroph (im, dont, didnt, cant, thats …).
- Nur das Addon ist geändert. Durch Tests gedeckt, im Spiel nicht ausprobiert.

## 1.0.15 – Immer nur ein lokales Modell im Speicher

- Neuer Schalter in den Einstellungen des Windows-Programms (eingebaute lokale KI, zweites Modell für eigene Nachrichten): Solange das Modell für eigene Nachrichten geladen ist, übersetzt es auch den fremden Chat, und das Chat-Modell wird entladen. Wird es nach der Pause wieder entladen, übernimmt das Chat-Modell. Das spart Arbeitsspeicher; ist das zweite Modell das langsamere, kommen fremde Zeilen in der Zeit später.
- Reicht der freie Speicher nicht für beide Modelle, macht das Chat-Modell mit diesem Schalter zuerst Platz, statt dass das zweite Modell ausgelassen wird. Während des Wechsels antwortet kurz keines der beiden; eingehender Text wartet so lange.
- Der Schalter ist in der Voreinstellung aus. Durch Tests gedeckt, auf einem echten PC nicht ausprobiert.

## 1.0.14 – Chat-Knöpfe nur unter der Maus

- Die Chat-Knöpfe können unsichtbar bleiben, bis die Maus darüber ist oder das Chatfeld offen ist: Rechtsklick auf das „x“ am Ende der Leiste oder `/pct fade`. Derselbe Weg schaltet zurück.
- Das laufende Windows-Programm sucht alle drei Stunden nach einer neuen Version statt einmal am Tag.
- Durch Tests gedeckt, im Spiel nicht ausprobiert.

## 1.0.13 – Chat-Knöpfe ausblenden

- Am Ende der Knopfleiste am Chat steht ein kleines „x“, das alle Chat-Knöpfe ausblendet; der Übersetzer arbeitet weiter. Beim Ausblenden erklärt ein Fenster, das bestätigt werden muss, und eine Zeile im Chat, wie die Knöpfe zurückkommen: `/pct show` oder Alt+Klick auf den Knopf an der Minikarte. Dazu `/pct hide`.
- Nur das Addon ist geändert. Durch Tests gedeckt, im Spiel nicht ausprobiert.

## 1.0.12 – Erst lesen, dann senden

- Neuer Schalter „Erst lesen, dann senden“: als Knopf „Prüfen“ neben den Sprachknöpfen am Chat, in den Optionen unter „Chat“ und als `/pct review`. Ist er an, wird eine übersetzte eigene Nachricht nicht von selbst gesendet. Sie steht mit ihrem Kanal im Chatfeld, lässt sich dort lesen und ändern und geht mit Enter so hinaus, wie sie dasteht. Das gilt auch für den RP-Modus; eine reine Rechtschreibprüfung wird weiter sofort gesendet.
- Nur das Addon ist geändert. Durch Tests gedeckt, im Spiel nicht ausprobiert.

## 1.0.11 – Programm und Setup kommen sich nicht mehr in die Quere

- Wurde das Programm gestartet, während ein Setup noch lief, sperrte es die Datei, die das Setup gerade ersetzen wollte; das Setup brach mit „Zugriff verweigert“ ab. Jetzt startet das Programm nicht, solange ein Setup läuft, und sagt das. Die Kopie, die das Setup am Ende selbst startet, wartet, bis das Setup fertig ist.
- Nur das Programm und das Setup sind geändert. Durch Tests gedeckt; das stille Setup mit Neustart läuft beim Bau auf einem Windows-Rechner durch.

## 1.0.10 – Hinweis zur Windows-Warnung beim Setup

- README, der Hinweis im Spiel bei fehlendem Programm und die Update-Meldung im Programm erklären jetzt, dass Windows beim Start des Setups „Der Computer wurde durch Windows geschützt“ zeigen kann (das Setup ist nicht signiert) und wie es weitergeht: „Weitere Informationen“, dann „Trotzdem ausführen“.

## 1.0.9 – Update mit einem Klick, Addon aus dem Programm, mehr Zeit für lange Nachrichten

- **Update mit einem Klick:** Findet das Programm eine neue Version, steht im Fenster „Hier klicken, um jetzt zu aktualisieren“. Das Programm lädt das Setup selbst, prüft es und startet es; Windows fragt einmal nach Erlaubnis, danach startet das Programm von selbst neu. Im Rechtsklick-Menü gibt es dazu „Jetzt nach neuer Version suchen“. Das gilt ab dieser Version; wer eine ältere hat, installiert dieses Setup noch einmal von Hand.
- **Addon aus dem Programm:** Fehlt das Addon im Spiel oder ist es älter als die neueste Version, sagt das Programm das und installiert es auf einen Klick in den Spielordner (auch über das Rechtsklick-Menü). Wer das Addon über CurseForge bezieht, braucht das nicht.
- Heruntergeladen wird nur von der Release-Seite dieses Projekts, und nur Dateien, deren SHA-256 mit der Angabe von GitHub übereinstimmt.
- **Lange eigene Nachrichten:** Addon und Programm rechnen aus der Länge der Nachricht dieselbe Wartezeit aus (25 Sekunden plus eine Sekunde je 4 Zeichen, höchstens 60). Dafür wird im Spiel nichts abgefragt oder getippt. Vorher galten für jede Länge 25 Sekunden.
- Das Modell für eigene Nachrichten wird schon geladen, wenn im Spiel eine Schreibsprache gewählt wird, und liest dabei seine Anweisung vorab. Bisher geschah beides erst, wenn die Nachricht schon wartete, und kostete auf dem Prozessor über 10 Sekunden.
- Wird das Modell für eigene Nachrichten abgebrochen, hört es jetzt nach wenigen Sekunden auf zu rechnen und bremst das Chat-Modell nicht mehr aus.
- Die lokale KI setzte von sich aus eckige Klammern um Wörter („[Dungeon]“, „[Bär]“). Die Anweisung verbietet das jetzt; Spiel-Links in eckigen Klammern bleiben unverändert.
- Fehler melden und Verbesserungen vorschlagen: `/pct bug` und ein Knopf im Reiter „Hilfe“ zeigen die Adresse der Meldeseite zum Kopieren, das Rechtsklick-Menü des Windows-Programms öffnet sie im Browser und trägt die Version ein. Auf GitHub gibt es dafür zwei kurze Formulare.
- Addon und Programm sind geändert. Durch Tests gedeckt; das Update mit einem Klick und die Addon-Installation laufen beim Bau auf einem Windows-Rechner durch. Im Spiel noch nicht ausprobiert.

## 1.0.8 – Japanisch im Chat lesbar

- Die Chatschrift des Spiels kennt keine japanischen Silbenzeichen (Hiragana, Katakana) und zeigt dafür Kästchen. Das Addon bringt jetzt eine freie Schrift mit, die lateinische Buchstaben samt Umlauten und Japanisch enthält (aus Noto Sans und Noto Sans JP, SIL Open Font License).
- Sie schaltet sich ein, sobald Japanisch im Chat auftaucht oder als Schreibsprache gewählt wird, und das Addon sagt das einmal. Aus und an: `/pct font` oder in den Optionen unter „Chat“. Der Chat sieht damit etwas anders aus als mit der Spielschrift.
- Auf chinesischen, koreanischen und japanischen Spielversionen ändert das Addon an der Chatschrift nichts, dort stellt das Spiel diese Schriften selbst dar.
- Nach dem Update muss das Spiel einmal ganz neu gestartet werden, `/reload` lädt keine neue Schriftdatei.
- Nur das Addon ist geändert. Durch Tests gedeckt, im Spiel noch nicht ausprobiert.

## 1.0.7 – In jeder Sprache schreiben

- Neben den Sprachknöpfen am Chat steht ein „+“. Es öffnet die Liste aller 35 Sprachen; die gewählte Sprache wird zur Schreibsprache und bekommt einen eigenen Knopf. So lässt sich auch in Sprachen schreiben, die im Chat noch nicht vorkamen, etwa Japanisch oder Chinesisch.
- Dafür muss das Windows-Programm laufen. Schriften, die die Spielschrift nicht kennt, zeigt das Spiel beim Absender unter Umständen als Kästchen.
- Nur das Addon ist geändert. Durch Tests gedeckt, im Spiel noch nicht ausprobiert.

## 1.0.6 – Kein falscher Alarm „Programm läuft nicht“

- Fehler aus 1.0.1 behoben: Das Addon meldete nach dem Einloggen oder `/reload` „Das Windows-Programm läuft nicht“, obwohl es lief. Es hatte das Programm bis dahin nur nicht gefragt. Jetzt fragt es erst nach und meldet das Fehlen nur, wenn keine Antwort kommt. Beim Laufen, Tippen und im Kampf wartet die Frage.
- Nur das Addon ist geändert.

## 1.0.5 – Eigene Nachrichten bekommen genug Zeit

- Eigene Nachrichten: Das Addon wartet jetzt 25 statt 7 Sekunden darauf, dass das Programm die Übersetzung schreibt, und das Programm schreibt sie bis kurz davor statt nur 5 Sekunden lang. Vorher meldete das Addon „Programm antwortet nicht“, und die Übersetzung landete in der Zwischenablage, sobald ein lokales Modell länger brauchte. Addon und Programm müssen dafür beide diese Version haben; gemischt gilt die alte Wartezeit.
- Das zweite Modell lädt mit niedrigster Priorität. Bei Bedarf geladen nahm es dem Chat-Modell den Prozessor weg, das die Nachricht in der Zwischenzeit übersetzt.
- Antwortet das zweite Modell nicht in 12 Sekunden (vorher 20), übernimmt das Chat-Modell.
- Das Chat-Modell startet auch dann, wenn das zweite Modell noch heruntergeladen wird. Vorher wurde so lange gar nichts übersetzt.
- Durch Tests gedeckt, im Spiel noch nicht ausprobiert.

## 1.0.4 – Setup in 20 Sprachen

- Das Setup richtet sich nach der Sprache von Windows und fragt nur noch, wenn Windows keine der angebotenen Sprachen spricht.
- Neue Setup-Sprachen neben Deutsch, Englisch und Türkisch: Dänisch, Niederländisch, Französisch, Spanisch, Italienisch, Portugiesisch (auch Brasilien), Polnisch, Russisch, Ukrainisch, Tschechisch, Finnisch, Norwegisch, Ungarisch, Japanisch, dazu Schwedisch und Koreanisch, wenn die verwendete Inno-Setup-Version sie mitbringt.
- Die eigenen Texte des Setups in den neuen Sprachen sind maschinell übersetzt und nicht von Muttersprachlern geprüft. Das Programm selbst bleibt vorerst bei Deutsch, Englisch und Türkisch.

## 1.0.3 – Speichern schließt das Fenster wieder

- Fehler aus 1.0.1 behoben: „Speichern“ in den Einstellungen brach ab, das Fenster blieb offen und die lokale KI wurde danach nicht gestartet. Ursache war der neue Menüeintrag „Erste Schritte“.
- „Speichern“ schließt das Fenster jetzt in jedem Fall.
- Fehler in Knöpfen und Zeitgebern des Programms verschwinden nicht mehr still: Sie stehen im Fenster und in der Protokolldatei.
- Fehlermeldungen aus Hintergrundarbeiten zeigen wieder ihren Text (der Fehler stammte aus dem Original).
- Beim Bau wird jetzt das echte Programmfenster geöffnet und „Speichern“ in jeder Sprache gedrückt; unbekannte Namen im Code brechen den Bau ab.

## 1.0.2 – Zweites Modell kostet keine Nachricht mehr

- Ein zweites Modell für eigene Nachrichten wird nur noch geladen, wenn genug Arbeitsspeicher frei ist. Vorher konnte ein zu großes Modell den Rechner zum Auslagern bringen, und eigene Nachrichten liefen dann in einen Zeitüberlauf („timed out“).
- Antwortet das zweite Modell nicht innerhalb von 20 Sekunden, übernimmt das Chat-Modell die Nachricht. Das Programm sagt dann im Fenster, dass ein kleineres Modell gewählt werden sollte.
- Die Einstellungen warnen, wenn die gewählten Modelle neben dem Spiel zu viel Arbeitsspeicher brauchen.
- Durch Tests gedeckt, im Spiel noch nicht ausprobiert.

## 1.0.1 – Einfacher Einstieg

- Erster Start des Windows-Programms: ein Fenster „Erste Schritte“ mit drei Schritten und einer einzigen Frage, wie übersetzt werden soll. „Sofort loslegen“ nutzt den Google Übersetzer ohne Einrichtung, „Ohne Internet“ lädt die eingebaute KI. Später erreichbar über Rechtsklick auf das Programm, „Erste Schritte“.
- Die lokale KI wird im Hintergrund heruntergeladen. Das Einstellungsfenster darf dabei geschlossen werden, der Fortschritt steht im Hauptfenster, und die KI startet danach von selbst. Bis dahin übersetzt der bisherige Dienst weiter. Ein abgebrochener Download wird beim nächsten Programmstart fortgesetzt.
- Wer die eingebaute KI wählt und speichert, ohne sie eingerichtet zu haben, bekommt den Download von selbst statt einer Fehlermeldung.
- Addon: einmalige Begrüßung im Chat. Läuft das Windows-Programm nach dem Einloggen nicht, sagt das Addon das in einfachen Worten, mit dem Download-Link.
- Text am GitHub-Release: Umlaute bleiben heil.
- Nur durch Tests und einen Fensteraufbau beim Bau gedeckt, im Spiel noch nicht ausprobiert.

## 1.0.0 – Polyglot Chat Translator

Erste Version unter eigenem Namen. Änderungen gegenüber dem Fork-Stand 1.7.1.1:


- Eigenes Addon unter neuem Namen: Addon-Ordner `PolyglotChatTranslator`, Programm `PolyglotChatTranslator.exe`, eigene Lua-Globals, eigener Slash-Befehl `/pct` (auch `/polyglot`, das alte `/tf` geht weiter). Original und dieses Addon stören sich nicht mehr gegenseitig.
- Eigene Sprache beim ersten Start aus der Sprache des Spielclients statt fest Deutsch; wählbar wie bisher in den Einstellungen.
- Übersetzungen wahlweise in einem eigenen, verschiebbaren Fenster mit Uhrzeit und Kanal statt im Chat (Optionen, Reiter „Automatik“, oder `/pct window`).
- RP-Modus für Rollenspiel-Server: Nachrichten in der eigenen Sprache in Sagen, Schreien, Emote, Flüstern, Gruppe und Schlachtzug schreibt das Programm so um, wie der Charakter sie sagen würde. `((…))` und `!` gehen wie getippt raus. Schalter in den Optionen oder `/pct rp`; braucht einen KI-Dienst.
- Rechtschreibprüfung: Eine englische Nachricht wird auf Englisch korrigiert und bleibt englisch.
- Das Setup entfernt ein installiertes TranslateForever-Programm. Einstellungen und eine bereits geladene lokale KI ziehen in die neuen Ordner um, das Modell wird nicht neu geladen.
- Zustellung umgebaut: Das Windows-Programm liefert eine fertige Übersetzung selbst ins Spiel, auch während man läuft. Es drückt dazu eine eigene Tastenkombination (Strg+Alt+Umschalt+F12), das Addon nimmt die Tastatur für einen Augenblick und gibt sie sofort zurück. Das Addon fragt nicht mehr nach und wartet nicht mehr auf Stillstand; Zeilen verfallen dadurch nicht mehr, während man unterwegs ist.
- Das Programm schickt kein Enter mehr ins Spiel. Vorher konnte ein verspätetes Enter den Chat öffnen. Das Addon übernimmt eingefügten Text sofort.
- Das Addon merkt sich, dass das Programm selbst liefert, und braucht nach dem Einloggen keine erste Rückfrage mehr.
- Lokale KI: Auswahl aus mehreren Modellen (Gemma 4 E2B, E4B, 12B und 26B, dazu wie bisher Gemma 3 12B und 4B) und Betrieb auf der Grafikkarte mit einstellbarem Grafikspeicher ab 1 GB; passt das Modell nicht ganz hinein, rechnet der Rest auf dem Prozessor. Das Nachdenken der Gemma-4-Modelle ist abgeschaltet, weil eine Chatzeile sonst 15 bis 30 Sekunden brauchte.
- Lokale KI: Für eigene Nachrichten (Übersetzung in andere Sprachen, Rechtschreibprüfung, RP-Modus) lässt sich ein zweites Modell wählen, etwa ein schnelles für den eingehenden Chat und ein genaueres für das, was man schreibt. Das zweite Modell rechnet auf dem Prozessor und wird in der Voreinstellung erst mit der ersten eigenen Nachricht geladen und fünf Minuten nach der letzten wieder entladen; solange es lädt, antwortet das erste Modell, damit keine Nachricht wartet.
- Einstellungen im Spiel aufgeräumt: Der Reiter mit den Alltagsschaltern heißt „Übersetzen“ und steht vorn, neu ist der Reiter „Hilfe“ mit einer Kurzanleitung. Eigenes Logo.
- Das Addon lässt sich bei einem neuen Release von selbst zu CurseForge hochladen (Variable `CF_PROJECT_ID`, Secret `CF_API_TOKEN`); noch nicht gelaufen.
- Die Questpakete des Originals und ihre Werkzeuge sind entfernt; Quests übersetzt das Windows-Programm.
- Einstellungen des Addons aus `TranslateForever` werden nicht übernommen (eigene SavedVariables-Datei).
- Burning Crusade Classic ist nicht mehr eingetragen.
- Nur durch Tests gedeckt, im Spiel noch nicht ausprobiert.

# Vorgeschichte (Fork von TranslateForever)

## 1.7.1.1 – Nachträge (Dateien am selben Release ersetzt)

- Addon: Die automatische Übersetzung blieb in Instanzen oder im Kampf stehen, weil das Spiel dort die Laufgeschwindigkeit als geschützten Wert liefert und der Vergleich damit einen Fehler auslöste. Die Bewegungsprüfung fängt das jetzt ab.
- Addon: abschaltbares Debug-Protokoll (Optionen, Reiter „Automatik“, oder `/tf debug`, `/tf debug show`, `/tf debug clear`). Es schreibt auf, was mit jeder Chatzeile passiert, und landet beim Ausloggen oder `/reload` in der SavedVariables-Datei.

- Addon: Der Link hinter einer Chatzeile zeigt jetzt die erkannte Sprache der Zeile: „[DE]“ für eine deutsche Zeile, „[EN>DE]“ für eine englische (Klick übersetzt), „[>DE]“ wenn unklar. Vorher stand dort immer die eigene Sprache, was wie „diese Zeile ist deutsch“ aussah.
- Selbsttätige Übersetzung: Das Programm übersetzt eingehende Zeilen vorab, während das Spiel die Tastatur behält; das Addon holt die fertige Übersetzung ab, sobald man kurz steht. Ist sie noch nicht fertig, antwortet das Programm „später“ statt die Tastatur festzuhalten. Vorher verfiel eine Übersetzung, die länger als gut drei Sekunden brauchte (etwa mit der lokalen KI).
- Addon: Kurze fremdsprachige Zeilen werden ebenfalls von selbst übersetzt, besonders von Spielern, deren Sprache schon bekannt ist. Zeilen warten bis zu 90 Sekunden (vorher 30), wenn gerade gelaufen wird.
- Windows-Programm: eingebaute lokale KI. Ein Knopf in den Einstellungen lädt einmalig llama.cpp und das Sprachmodell Gemma 3 4B (zusammen etwa 2,6 GB); danach übersetzt das Programm ohne Internet, nur auf dem Prozessor (etwa 3 GB Arbeitsspeicher, solange es läuft). Beim Deinstallieren wird beides entfernt.
- Rechtschreibprüfung: Nachrichten in der eigenen Sprache, die unübersetzt rausgehen, korrigiert vorher das Programm (Rechtschreibung, Grammatik, Satzzeichen; die Wortwahl bleibt). Braucht einen KI-Dienst, etwa die lokale KI. Schalter im Reiter „Automatik“; mit „!“ am Anfang geht eine Nachricht wie getippt raus.
- Windows-Programm: Die lokale KI gibt es in zwei Größen, wählbar in den Einstellungen: Groß (Gemma 3 12B, deutlich bessere Übersetzungen, ca. 8 GB Arbeitsspeicher, Voreinstellung) und Klein (Gemma 3 4B, ca. 3 GB).
- Windows-Programm: Schalter „Nur lokal übersetzen“. Dann fragt das Programm weder Google als Ersatz noch zur Spracherkennung.

## 1.7.1.1

Grundlage: TranslateForever 1.7.1.

- Oberfläche im Spiel auf Deutsch; Deutsch ist Voreinstellung für Oberfläche und „Meine Sprache“. Eine türkische Voreinstellung wird beim ersten Start einmalig umgestellt.
- Fremdsprachige Zeilen in Gruppe, Schlachtzug, Instanz, Gilde, „Sagen“ und Flüstern werden von selbst übersetzt, mit Hinweis auf die Herkunftssprache. Englische Zeilen und öffentliche Kanäle sind einzeln schaltbar.
- Eingebaute Spracherkennung für Chatzeilen (Schriftsysteme und häufige Wörter); das Windows-Programm meldet die genaue Sprache mit der Übersetzung zurück.
- Windows-Programm und Setup auf Deutsch (nachgereicht, gleiche Versionsnummer). Wer Windows auf Deutsch nutzt, bekommt die deutsche Oberfläche beim ersten Start von selbst; die Sprache lässt sich in den Einstellungen des Programms ändern.
- Sprachknöpfe neben dem Chat für die eigene Sprache, Englisch und die im Chat erkannten Sprachen.
- Sprache je Spieler: Flüstern geht in der Sprache des Empfängers raus.
- Der erste Chatknopf ist der Hauptschalter des Übersetzers; Umschalt+Klick auf den Minikarten-Knopf schaltet ebenfalls.
- Offline-Wörterbuch: eine Zeile in einer Sprache, die es nicht kennt, wird nicht mehr als „schon in deiner Sprache“ gemeldet.
- Windows-Programm: fragt bei Zeilen, die schon in der eigenen Sprache sind, keinen KI-Dienst mehr; Voreinstellung „Meine Sprache“ ist Deutsch; Hinweis auf neue Versionen kommt aus diesem Fork.
- Neue Befehle: `/tf on`, `/tf off`, `/tf to <Sprache>`, `/tf incoming`, `/tf lang de`.
- Burning Crusade Classic (Interface 20506) steht in der Addon-Liste; dort bisher ungeprüft.
- Nicht mehr enthalten: Veröffentlichung auf CurseForge.

Stand der Prüfung: durch die automatischen Tests gedeckt, im Spiel noch nicht ausprobiert.
