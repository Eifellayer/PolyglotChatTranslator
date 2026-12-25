# Fremdquellen und Lizenzen

Stand der Prüfung: 2026-12-18.

## Grundlage

| Quelle | Lizenz | Bewertung |
| --- | --- | --- |
| [TranslateForever](https://github.com/aktalaybilisim/TranslateForever), Version 1.7.1 (PlusWorks Studio) | MIT | Grundlage dieses Addons; Lizenztext und Copyright-Vermerk des Originals in `LICENSE` erhalten, eigener Vermerk ergänzt |

## Mit dem Original übernommen

| Quelle | Lizenz | Ort |
| --- | --- | --- |
| Schriften Alegreya und Metamorphous | SIL Open Font License | `addon/PolyglotChatTranslator/Fonts/`, Lizenztext in `OFL.txt`. Alegreya liegt unverändert auch im Windows-Programm (Überschriften), Lizenztext dort in `licenses/Alegreya-OFL.txt` |

## Neu in diesem Addon

- Die Questpakete des Originals (Questübersetzungen unter MIT mit Einzelnachweisen) sind in Polyglot Chat Translator nicht mehr enthalten.
- Schrift „Polyglot Sans JP“ (`addon/PolyglotChatTranslator/Fonts/PolyglotSansJP-Regular.ttf`): zusammengesetzt aus [Noto Sans](https://github.com/google/fonts/tree/main/ofl/notosans) und [Noto Sans JP](https://github.com/google/fonts/tree/main/ofl/notosansjp), beide SIL Open Font License 1.1. Die Lizenz erlaubt Weitergabe und Veränderung; die veränderte Schrift trägt einen eigenen Namen. Lizenztext und Urheberhinweise in `Fonts/OFL-PolyglotSansJP.txt`, Bauanleitung in `tools/build_cjk_font.py`.
- `addon/PolyglotChatTranslator/Detect.lua` (Spracherkennung) und die deutschen Texte in `Locale.lua` sind selbst geschrieben. Es wurde kein fremder Code übernommen.

## Wortlisten im eingebauten Wörterbuch

Geprüft am 25.12.2026. `addon/PolyglotChatTranslator/OfflineFree.lua` enthält eine Auswahl aus zwei freien Wortlisten, Lizenztext und Urheberzeilen stehen am Anfang der Datei. `OfflineMore.lua` ist selbst geschrieben.

| Quelle | Lizenz | Übernommen |
| --- | --- | --- |
| [Forever Chat Translate](https://www.curseforge.com/wow/addons/forever-chat-translate) 2.4.1 (jaamdev / miSkoMV) | MIT laut CurseForge-Seite, im Paket liegt keine eigene Lizenzdatei | Handgeschriebene Listen (WoWGlossary, CoreVocab, EverydayVocab, ForeverWorld, Requests, Supplement), nicht die Listen aus fremden Daten |
| [WoW-Translator](https://github.com/Pirson-s-Addons/WoW-Translator) (Pirson, Slang aus BabelChat von Andrey Yumashev) | MIT | Kürzel aus `Data/` |

Nicht übernommen: Listen unter GPL oder CC BY-SA, ohne Lizenz oder mit unklarer Herkunft.

## Im Windows-Programm und im Setup enthalten

Das Programm wird mit PyInstaller gebaut und bringt deshalb die Python-Laufzeit mit. Die Hinweise stehen in `THIRD-PARTY-NOTICES.txt`; der Build legt sie zusammen mit dem Lizenztext von Python (`licenses/Python-LICENSE.txt`) in den Programmordner.

| Quelle | Lizenz | Bewertung |
| --- | --- | --- |
| Python-Laufzeit und Standardbibliothek | PSF License 2 | Weitergabe erlaubt, Lizenztext liegt bei |
| Tcl/Tk (Fenster über tkinter) | Tcl/Tk-Lizenz (BSD-artig) | Weitergabe erlaubt, Text in der Python-Lizenzdatei |
| OpenSSL | Apache-2.0 | Weitergabe erlaubt, Text in der Python-Lizenzdatei |
| PyInstaller (Startprogramm) | GPL-2.0-or-later mit Ausnahme | Die Ausnahme erlaubt jede Lizenz für das gebaute Programm |
| Inno Setup (baut das Setup) | Inno-Setup-Lizenz | Nutzung frei; nur Werkzeug, kein Code im Programm |
| Pillow (nur beim Bauen, für das Symbol) | MIT-CMU | Wird nicht mitgeliefert |
| [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python) (`anthropic`, für Claude) | Apache-2.0 | Weitergabe erlaubt, Hinweis in THIRD-PARTY-NOTICES.txt |
| Pakete des SDK: annotated-types, anyio, docstring_parser, h11, jiter, pydantic, pydantic_core, truststore, typing-inspection (MIT); httpcore2, httpx2, idna (BSD-3-Clause); sniffio (MIT oder Apache-2.0); opentelemetry-api (Apache-2.0); typing_extensions (PSF-2.0) | siehe links | Alle erlauben die Weitergabe, keine GPL |

Das Logo im Programm und die Symbole sind mit `docs/logo/*.py` selbst gezeichnet; Addon und Programm enthalten keine fremden Bilder. Das runde Emblem im Menü und im Programm sowie das Symbol der Exe zeichnet `docs/logo/make_emblem.py` nach dem Vorbild des Projektlogos; die Buchstaben darin stammen aus den mitgelieferten Schriften Alegreya und Polyglot Sans JP. Die Formen der Fenster rechnet `app/shapes.py` selbst aus.

## Bilder für die Projektseiten

Nur in der Dokumentation und auf den Projektseiten, nicht im Addon und nicht im Programm.

| Bild | Herkunft |
| --- | --- |
| Projektlogo (`docs/logo/projektlogo.png`) | Vom Projektinhaber mit ChatGPT (OpenAI) erzeugt, nur verkleinert |
| Titelbild (`docs/logo/titelbild.jpg`) | Vom Projektinhaber mit ChatGPT (OpenAI) erzeugt; Emblem und Schriftzug aus dem Projektlogo eingesetzt |

## Zur Laufzeit geladen (nicht im Repository, nicht im Setup)

Die eingebaute lokale KI lädt erst auf Knopfdruck in den Einstellungen zwei Dateien nach `%LOCALAPPDATA%\PolyglotChatTranslator\local-ai`. Beide werden weder verändert noch mit dem Programm verteilt.

| Quelle | Lizenz | Bewertung |
| --- | --- | --- |
| [llama.cpp](https://github.com/ggml-org/llama.cpp), Windows-Fassungen für den Prozessor und für Grafikkarten über Vulkan (fester Stand im Code: `app/localai.py`) | MIT | Wird als eigenes Programm gestartet und über eine lokale Schnittstelle angesprochen; kein Code übernommen |
| [Gemma 3 12B](https://huggingface.co/ggml-org/gemma-3-12b-it-GGUF) und [Gemma 3 4B](https://huggingface.co/ggml-org/gemma-3-4b-it-GGUF), 4-Bit-Fassungen von ggml-org | Gemma-Nutzungsbedingungen von Google | Erlaubt Nutzung und Weitergabe unter den Bedingungen und der Richtlinie zur verbotenen Nutzung; hier nur heruntergeladen und lokal benutzt |
| Gemma 4 E2B, E4B, 12B und 26B, 4-Bit-Fassungen von [bartowski](https://huggingface.co/bartowski) (Adressen im Code: `app/localai.py`) | Apache-2.0 | Nutzung und Weitergabe erlaubt; hier nur heruntergeladen und lokal benutzt |

Welche Datei geladen wird, wählt man in den Einstellungen; es ist immer nur llama.cpp und ein Modell.

## Dienste zur Laufzeit

Das Windows-Programm schickt Chattext zur Übersetzung an den eingestellten Dienst: ohne Schlüssel an Google Translate, sonst an den selbst gewählten KI-Dienst (zum Beispiel Anthropic Claude, OpenAI ChatGPT, Google Gemini, xAI Grok, Groq) mit dem eigenen Schlüssel. Zur Spracherkennung dient dieselbe Google-Anfrage. Mit der eingebauten lokalen KI und dem Haken „Nur lokal übersetzen“ geht nichts davon ins Internet; das Modell erkennt die Sprache selbst.

Die Google-Anfrage ohne Schlüssel nutzt, wie im Original, eine nicht dokumentierte Adresse von Google Translate. Dafür gibt es keine Zusage von Google; sie kann jederzeit gesperrt werden.

## Spiel und Marken

Unabhängiges Fanprojekt ohne Verbindung zu Blizzard Entertainment. Das Addon ist kostenlos, sein Code offen lesbar, und es bittet im Spiel nicht um Spenden, wie es die Addon-Richtlinie von Blizzard verlangt. Der Spendenlink steht nur außerhalb des Spiels.
