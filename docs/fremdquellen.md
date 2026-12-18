# Fremdquellen und Lizenzen

Stand der Prüfung: 2026-12-17.

## Grundlage

| Quelle | Lizenz | Bewertung |
| --- | --- | --- |
| [TranslateForever](https://github.com/aktalaybilisim/TranslateForever), Version 1.7.1 (PlusWorks Studio) | MIT | Grundlage dieses Addons; Lizenztext und Copyright-Vermerk des Originals in `LICENSE` erhalten, eigener Vermerk ergänzt |

## Mit dem Original übernommen

| Quelle | Lizenz | Ort |
| --- | --- | --- |
| Schriften Alegreya und Metamorphous | SIL Open Font License | `addon/PolyglotChatTranslator/Fonts/`, Lizenztext in `OFL.txt` |

## Neu in diesem Addon

- Die Questpakete des Originals (Questübersetzungen unter MIT mit Einzelnachweisen) sind in Polyglot Chat Translator nicht mehr enthalten.
- Schrift „Polyglot Sans JP“ (`addon/PolyglotChatTranslator/Fonts/PolyglotSansJP-Regular.ttf`): zusammengesetzt aus [Noto Sans](https://github.com/google/fonts/tree/main/ofl/notosans) und [Noto Sans JP](https://github.com/google/fonts/tree/main/ofl/notosansjp), beide SIL Open Font License 1.1. Die Lizenz erlaubt Weitergabe und Veränderung; die veränderte Schrift trägt einen eigenen Namen. Lizenztext und Urheberhinweise in `Fonts/OFL-PolyglotSansJP.txt`, Bauanleitung in `tools/build_cjk_font.py`.
- `addon/PolyglotChatTranslator/Detect.lua` (Spracherkennung) und die deutschen Texte in `Locale.lua` sind selbst geschrieben. Es wurde kein fremder Code übernommen.

## Zur Laufzeit geladen (nicht im Repository, nicht im Setup)

Die eingebaute lokale KI lädt erst auf Knopfdruck in den Einstellungen zwei Dateien nach `%LOCALAPPDATA%\PolyglotChatTranslator\local-ai`. Beide werden weder verändert noch mit dem Programm verteilt.

| Quelle | Lizenz | Bewertung |
| --- | --- | --- |
| [llama.cpp](https://github.com/ggml-org/llama.cpp), Windows-Fassungen für den Prozessor und für Grafikkarten über Vulkan (fester Stand im Code: `app/localai.py`) | MIT | Wird als eigenes Programm gestartet und über eine lokale Schnittstelle angesprochen; kein Code übernommen |
| [Gemma 3 12B](https://huggingface.co/ggml-org/gemma-3-12b-it-GGUF) und [Gemma 3 4B](https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF), 4-Bit-Fassungen von ggml-org | Gemma-Nutzungsbedingungen von Google | Erlaubt Nutzung und Weitergabe unter den Bedingungen und der Richtlinie zur verbotenen Nutzung; hier nur heruntergeladen und lokal benutzt |

| Gemma 4 E2B, E4B, 12B und 26B, 4-Bit-Fassungen von [bartowski](https://huggingface.co/bartowski) (Adressen im Code: `app/localai.py`) | Apache-2.0 | Nutzung und Weitergabe erlaubt; hier nur heruntergeladen und lokal benutzt |

Welche Datei geladen wird, wählt man in den Einstellungen; es ist immer nur llama.cpp und ein Modell.

## Dienste zur Laufzeit

Das Windows-Programm schickt Chattext zur Übersetzung an den eingestellten Dienst: ohne Schlüssel an Google Translate, sonst an den selbst gewählten KI-Dienst. Zur Spracherkennung dient dieselbe Google-Anfrage. Mit der eingebauten lokalen KI und dem Haken „Nur lokal übersetzen“ geht nichts davon ins Internet; das Modell erkennt die Sprache selbst.
