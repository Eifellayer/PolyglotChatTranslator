# Fremdquellen und Lizenzen

Stand der Prüfung: 2026-12-16.

## Grundlage

| Quelle | Lizenz | Bewertung |
| --- | --- | --- |
| [TranslateForever](https://github.com/aktalaybilisim/TranslateForever), Version 1.7.1 (PlusWorks Studio) | MIT | Grundlage dieses Forks; Lizenztext und Copyright-Vermerk in `LICENSE` unverändert |

## Mit dem Original übernommen

| Quelle | Lizenz | Ort |
| --- | --- | --- |
| Schriften Alegreya und Metamorphous | SIL Open Font License | `addon/TranslateForever/Fonts/`, Lizenztext in `OFL.txt` |
| Questübersetzungen der Sprachpakete | MIT (Einzelnachweise des Originals) | `addon/TranslateForever_Quests_*/`, Nachweise in `ATTRIBUTION.txt`, `LICENSES/` und `data/quests/SOURCES_AND_LICENSES.md` |

## In diesem Fork neu

- `addon/TranslateForever/Detect.lua` (Spracherkennung) und die deutschen Texte in `Locale.lua` sind selbst geschrieben. Es wurde kein fremder Code übernommen.

## Dienste zur Laufzeit

Das Windows-Programm schickt Chattext zur Übersetzung an den eingestellten Dienst: ohne Schlüssel an Google Translate, sonst an den selbst gewählten KI-Dienst. Dieser Fork ändert daran nichts; zur Spracherkennung dient dieselbe Google-Anfrage.
