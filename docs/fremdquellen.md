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

## Zur Laufzeit geladen (nicht im Repository, nicht im Setup)

Die eingebaute lokale KI lädt erst auf Knopfdruck in den Einstellungen zwei Dateien nach `%LOCALAPPDATA%\TranslateForever\local-ai`. Beide werden weder verändert noch mit dem Programm verteilt.

| Quelle | Lizenz | Bewertung |
| --- | --- | --- |
| [llama.cpp](https://github.com/ggml-org/llama.cpp), Windows-Fassung für den Prozessor (fester Stand im Code: `app/localai.py`) | MIT | Wird als eigenes Programm gestartet und über eine lokale Schnittstelle angesprochen; kein Code übernommen |
| [Gemma 3 12B](https://huggingface.co/ggml-org/gemma-3-12b-it-GGUF) und [Gemma 3 4B](https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF), 4-Bit-Fassungen von ggml-org | Gemma-Nutzungsbedingungen von Google | Erlaubt Nutzung und Weitergabe unter den Bedingungen und der Richtlinie zur verbotenen Nutzung; hier nur heruntergeladen und lokal benutzt |

## Dienste zur Laufzeit

Das Windows-Programm schickt Chattext zur Übersetzung an den eingestellten Dienst: ohne Schlüssel an Google Translate, sonst an den selbst gewählten KI-Dienst. Zur Spracherkennung dient dieselbe Google-Anfrage. Mit der eingebauten lokalen KI und dem Haken „Nur lokal übersetzen“ geht nichts davon ins Internet; das Modell erkennt die Sprache selbst.
