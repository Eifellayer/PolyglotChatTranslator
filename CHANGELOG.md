# Changelog

Änderungen dieses Forks gegenüber dem Original. Die Versionsnummer hängt an die des Originals eine vierte Stelle an.

## Unveröffentlicht

- Windows-Programm: eingebaute lokale KI. Ein Knopf in den Einstellungen lädt einmalig llama.cpp und das Sprachmodell Gemma 3 4B (zusammen etwa 2,6 GB); danach übersetzt das Programm ohne Internet, nur auf dem Prozessor (etwa 3 GB Arbeitsspeicher, solange es läuft). Beim Deinstallieren wird beides entfernt.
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
