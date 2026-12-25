"""Köprünün arayüz dili.

Arayüz yazıları kaynak kodda Türkçedir. Dil İngilizce seçildiğinde tr() bu sözlükteki karşılığı
döndürür; sözlükte olmayan yazı olduğu gibi kalır. Günlük (log) satırları çevrilmez.
"""
from __future__ import annotations

import ctypes

LANGUAGES = (("de", "Deutsch"), ("en", "English"), ("tr", "Türkçe"))
_language = "tr"

EN = {
    # ana pencere
    "Ayarlar": "Settings",
    # yazı kutusunun kanalı
    "Oyundaki kanal": "Game's channel",
    "Grup": "Party",
    "Lonca": "Guild",
    "Genel": "General",
    "Fısıltı…": "Whisper…",
    "Fısıltı: ": "Whisper: ",
    "Kime?": "To whom?",
    "Ad en çok iki kelime olabilir (Ad Soyad).": "A name can be at most two words (First Last).",
    "Ayarlar (diller, çeviri servisi, anahtar)...": "Settings (languages, translation service, key)...",
    "Temizle": "Clear",
    "Tanılama görüntüsü kaydet": "Save diagnostic image",
    "Ayar dosyasını aç": "Open the settings file",
    "Gizle (arka planda çalışır)": "Hide (keeps running in the background)",
    "Tamamen kapat": "Quit",
    "Windows açılınca başlat (oyun açılınca görünür)": "Start with Windows (shows up when the game starts)",
    "Windows açılınca başlayacak; oyun açılınca pencere görünür.":
        "It will start with Windows; the window shows up when the game starts.",
    "Windows açılışından kaldırıldı.": "Removed from Windows startup.",
    "Yeni sürüm çıkınca haber ver": "Tell me when a new version is out",
    "Pencere oyunun sol üst köşesini örtüyordu; eklentinin istekleri orada okunduğu için biraz aşağı alındı.":
        "The window was covering the top-left corner of the game, where the addon's requests are read, so it "
        "was moved down a little.",
    "Yeni sürüm çıkınca burada haber verilecek.": "A new version will be announced here.",
    "Yeni sürüm denetimi kapatıldı.": "New version check turned off.",
    "Yeni sürüm var: {} (sizdeki {}). Kurulumu indirip çalıştırın; köprüyü kapatmanız gerekmez, ayarlar korunur.":
        "New version available: {} (you have {}). Download and run the installer; no need to close the bridge, "
        "your settings are kept.",
    "İndirme sayfasını açmak için tıklayın": "Click to open the download page",
    "Windows başlangıç ayarı değiştirilemedi.": "Could not change the Windows startup setting.",
    "Masaüstüne ve Başlat menüsüne kısayol ekle": "Add shortcuts to the desktop and Start menu",
    "Kısayol oluşturulamadı.": "Could not create the shortcuts.",
    "Kısayol eklendi: masaüstünde ve Başlat menüsünde Polyglot Chat Translator. Programı kapattıktan sonra oradan açabilirsiniz.":
        "Shortcuts added: Polyglot Chat Translator on the desktop and in the Start menu. Open the program from there after closing it.",
    "Bu pencere arka planda açık kalmalı; çeviriler oyunun içinde görünür.\n"
    "✕ gizler, — küçültür. Oyunda sohbetteki Masaüstü düğmesi ya da minimap düğmesine sağ "
    "tık geri çağırır. Yazmak için alttaki kutuya tıklayın; Enter gönderir, Ctrl+Enter yalnızca "
    "çevirip panoya koyar, Esc vazgeçer.":
        "This window has to stay open in the background; translations show up inside the game.\n"
        "✕ hides it, — collapses it. The Desktop button in chat or a right-click on the minimap button "
        "brings it back. Click the box below to type; Enter sends, Ctrl+Enter only translates and copies, "
        "Esc cancels.",
    "Oyun penceresi bulunamadı.": "Game window not found.",
    "Ekran görüntüsü alınamadı.": "Could not capture the screen.",
    "Kaydedildi: {}": "Saved: {}",
    "Eski kopyanın ayarları alındı: {}": "Settings taken over from the old copy: {}",
    "Çeviri ({}): yapay zekâ ({}); yanıt vermezse Google.": "Translation ({}): AI ({}); Google if it does not answer.",
    "Çeviri ({}): Google Translate. Yapay zekâ için Ayarlar'dan anahtar girin.":
        "Translation ({}): Google Translate. Enter a key in Settings to use an AI service.",
    "Çeviri ({}): Google Translate.": "Translation ({}): Google Translate.",
    "Ayarlar kaydedildi.": "Settings saved.",
    "Ayarlar kaydedilemedi (config.json yazılamadı).": "Could not save the settings (config.json is not writable).",
    "config.json okunamadı (yazım hatası olabilir); eski ayarlar kullanılıyor.":
        "Could not read config.json (it may contain a typo); keeping the previous settings.",
    "Ayarlar yeniden yüklendi.": "Settings reloaded.",
    "✔ Oyun bağlantısı çalışıyor.": "✔ Game connection works.",
    "Yapay zekâ servisi yanıt vermedi, Google kullanıldı: ": "The AI service did not answer, Google was used: ",
    "(çeviri yapılamadı: {})": "(translation failed: {})",
    "Köprü hatası: ": "Bridge error: ",
    "✔ gönderildi": "✔ sent",
    "Oyuna yazılamadı; panoda — oyunda Enter, Ctrl+V, Enter": "Could not type into the game; on the clipboard — Enter, Ctrl+V, Enter in game",
    "[hazır mesaj]": "[ready message]",
    "Çeviri yapılamadı: ": "Translation failed: ",
    "✔ oyuna yazıldı": "✔ written into the game",
    "✔ panoda — oyunda Enter, Ctrl+V, Enter": "✔ on the clipboard — Enter, Ctrl+V, Enter in game",
    "  (uyarı: sohbet sınırı olan 255 karakterden uzun)": "  (warning: longer than the 255 character chat limit)",
    "Panoya kopyalanamadı; elle kopyalayın.": "Could not copy to the clipboard; copy it by hand.",
    "sen": "you",
    "[elle] sen": "[typed] you",
    "[elle {}] sen": "[typed {}] you",
    # ayar penceresi
    "Polyglot Chat Translator ayarları": "Polyglot Chat Translator settings",
    "Arayüz dili": "Interface language",
    "Diller": "Languages",
    "Diller oyundaki eklentiden alındı.": "Languages taken from the game addon.",
    "Çeviri servisi": "Translation service",
    "Servis": "Service",
    "Konuşma tarzı": "Speaking style",
    "Günlük (oyuncu dili)": "Everyday (gamer chat)",
    "Sade (kolay anlaşılır)": "Plain (easy to understand)",
    "Kibar": "Polite",
    "Model": "Model",
    "Adres": "Address",
    "göster": "show",
    "Anahtar al: ": "Get a key: ",
    "Bilgisayarınızda çalışan bir model (Ollama gibi). Anahtar gerekmez; model adını siz yazın.":
        "A model running on your computer (such as Ollama). No key needed; type the model name yourself.",
    "Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar boşsa ya da "
    "servis yanıt vermezse çeviriyi Google Translate yapar.":
        "The key is stored only in config.json on this computer. If the key is empty or the service does not "
        "answer, Google Translate does the translation.",
    "Deneme cümlesi": "Test sentence",
    "Dene": "Test",
    "deneniyor...": "testing...",
    " (anahtar girilmedi)": " (no key entered)",
    "Hata: ": "Error: ",
    "Kaydet": "Save",
    "Vazgeç": "Cancel",
    "Arayüz dili değişti.": "Interface language changed.",
    # çeviri servisleri
    "Google Translate (anahtarsız)": "Google Translate (no key)",
    "Bilgisayarımdaki model (Ollama)": "A model on my computer (Ollama)",
    "Başka bir servis (OpenAI uyumlu)": "Another service (OpenAI compatible)",
    "Google beklenmeyen bir yanıt döndürdü": "Google returned an unexpected response",
    "Ayarlar'da adres ve model doldurulmalı": "The address and the model must be filled in under Settings",
    "API beklenmeyen bir yanıt döndürdü": "The API returned an unexpected response",
    "Boş çeviri döndü": "The translation came back empty",
    # oyun dışı çeviri
    "Kapalı": "Off",
    "Kapat": "Close",
    "Kopyala": "Copy",
    "Yerine yaz": "Replace",
    "✔ panoya kopyalandı (Ctrl+V ile yapıştırın)": "✔ copied (paste it with Ctrl+V)",
    "✔ panoda (Ctrl+V ile yapıştırın)": "✔ on the clipboard (paste it with Ctrl+V)",
    "[çeviri] sen": "[translate] you",
    "Önce bir metin seçin, sonra kısayola basın.": "Select some text first, then press the hotkey.",
    "Yerine yazılamadı; çeviri panoda, Ctrl+V ile yapıştırın.":
        "Could not replace the text; the translation is on the clipboard, paste it with Ctrl+V.",
    "{} kısayolu başka bir program tarafından kullanılıyor; Ayarlar'dan başka bir kısayol seçin.":
        "The {} hotkey is used by another program; choose another one in Settings.",
    "Oyun dışında da çevirir: herhangi bir programda metni seçip {} tuşlarına basın.":
        "Translates outside the game too: select text in any program and press {}.",
}


# Fork: German interface. Keys are the Turkish source texts as in EN; a missing entry shows the English one.
DE = {
    "Ayarlar": "Einstellungen",
    "Oyundaki kanal": "Kanal im Spiel",
    "Grup": "Gruppe",
    "Lonca": "Gilde",
    "Genel": "Allgemein",
    "Fısıltı…": "Flüstern…",
    "Fısıltı: ": "Flüstern: ",
    "Kime?": "An wen?",
    "Ad en çok iki kelime olabilir (Ad Soyad).": "Ein Name darf höchstens zwei Wörter haben (Vorname Nachname).",
    "Ayarlar (diller, çeviri servisi, anahtar)...": "Einstellungen (Sprachen, Übersetzungsdienst, Schlüssel)...",
    "Temizle": "Leeren",
    "Tanılama görüntüsü kaydet": "Diagnosebild speichern",
    "Ayar dosyasını aç": "Einstellungsdatei öffnen",
    "Gizle (arka planda çalışır)": "Ausblenden (läuft im Hintergrund weiter)",
    "Tamamen kapat": "Beenden",
    "Windows açılınca başlat (oyun açılınca görünür)": "Mit Windows starten (erscheint, wenn das Spiel startet)",
    "Windows açılınca başlayacak; oyun açılınca pencere görünür.":
        "Startet künftig mit Windows; das Fenster erscheint, wenn das Spiel startet.",
    "Windows açılışından kaldırıldı.": "Aus dem Windows-Autostart entfernt.",
    "Yeni sürüm çıkınca haber ver": "Bescheid geben, wenn es eine neue Version gibt",
    "Report a bug...": "Fehler melden...",
    "Suggest an improvement...": "Verbesserung vorschlagen...",
    "Pencere oyunun sol üst köşesini örtüyordu; eklentinin istekleri orada okunduğu için biraz aşağı alındı.":
        "Das Fenster verdeckte die linke obere Ecke des Spiels. Dort werden die Anfragen des Addons gelesen, "
        "deshalb wurde es etwas nach unten geschoben.",
    "Yeni sürüm çıkınca burada haber verilecek.": "Eine neue Version wird hier gemeldet.",
    "Yeni sürüm denetimi kapatıldı.": "Die Suche nach neuen Versionen ist ausgeschaltet.",
    "Yeni sürüm var: {} (sizdeki {}). Kurulumu indirip çalıştırın; köprüyü kapatmanız gerekmez, ayarlar korunur.":
        "Neue Version verfügbar: {} (installiert: {}). Setup herunterladen und starten; das Programm muss nicht "
        "geschlossen werden, die Einstellungen bleiben erhalten.",
    "İndirme sayfasını açmak için tıklayın": "Klicken, um die Download-Seite zu öffnen",
    "Windows başlangıç ayarı değiştirilemedi.": "Die Autostart-Einstellung von Windows ließ sich nicht ändern.",
    "Masaüstüne ve Başlat menüsüne kısayol ekle": "Verknüpfungen auf dem Desktop und im Startmenü anlegen",
    "Kısayol oluşturulamadı.": "Die Verknüpfungen ließen sich nicht anlegen.",
    "Kısayol eklendi: masaüstünde ve Başlat menüsünde Polyglot Chat Translator. Programı kapattıktan sonra oradan açabilirsiniz.":
        "Verknüpfungen angelegt: Polyglot Chat Translator auf dem Desktop und im Startmenü. Von dort lässt sich das "
        "Programm nach dem Schließen wieder öffnen.",
    "Bu pencere arka planda açık kalmalı; çeviriler oyunun içinde görünür.\n"
    "✕ gizler, — küçültür. Oyunda sohbetteki Masaüstü düğmesi ya da minimap düğmesine sağ "
    "tık geri çağırır. Yazmak için alttaki kutuya tıklayın; Enter gönderir, Ctrl+Enter yalnızca "
    "çevirip panoya koyar, Esc vazgeçer.":
        "Dieses Fenster muss im Hintergrund offen bleiben; die Übersetzungen erscheinen im Spiel.\n"
        "✕ blendet es aus, — klappt es ein. Der Desktop-Knopf im Chat oder ein Rechtsklick auf den "
        "Minikarten-Knopf holt es zurück. Zum Schreiben unten ins Feld klicken; Enter sendet, Strg+Enter "
        "übersetzt nur und kopiert, Esc bricht ab.",
    "Oyun penceresi bulunamadı.": "Spielfenster nicht gefunden.",
    "Ekran görüntüsü alınamadı.": "Der Bildschirm ließ sich nicht aufnehmen.",
    "Kaydedildi: {}": "Gespeichert: {}",
    "Eski kopyanın ayarları alındı: {}": "Einstellungen der alten Kopie übernommen: {}",
    "Çeviri ({}): yapay zekâ ({}); yanıt vermezse Google.": "Übersetzung ({}): KI ({}); Google, falls sie nicht antwortet.",
    "Çeviri ({}): Google Translate. Yapay zekâ için Ayarlar'dan anahtar girin.":
        "Übersetzung ({}): Google Translate. Für einen KI-Dienst in den Einstellungen einen Schlüssel eintragen.",
    "Çeviri ({}): Google Translate.": "Übersetzung ({}): Google Translate.",
    "Ayarlar kaydedildi.": "Einstellungen gespeichert.",
    "Ayarlar kaydedilemedi (config.json yazılamadı).":
        "Die Einstellungen ließen sich nicht speichern (config.json ist nicht beschreibbar).",
    "config.json okunamadı (yazım hatası olabilir); eski ayarlar kullanılıyor.":
        "config.json ließ sich nicht lesen (vielleicht ein Tippfehler); die bisherigen Einstellungen bleiben.",
    "Ayarlar yeniden yüklendi.": "Einstellungen neu geladen.",
    "✔ Oyun bağlantısı çalışıyor.": "✔ Verbindung zum Spiel steht.",
    "Yapay zekâ servisi yanıt vermedi, Google kullanıldı: ": "Der KI-Dienst hat nicht geantwortet, Google wurde verwendet: ",
    "(çeviri yapılamadı: {})": "(Übersetzung fehlgeschlagen: {})",
    "Köprü hatası: ": "Programmfehler: ",
    "✔ gönderildi": "✔ gesendet",
    "Oyuna yazılamadı; panoda — oyunda Enter, Ctrl+V, Enter":
        "Ließ sich nicht ins Spiel schreiben; liegt in der Zwischenablage — im Spiel Enter, Strg+V, Enter",
    "[hazır mesaj]": "[fertige Nachricht]",
    "Çeviri yapılamadı: ": "Übersetzung fehlgeschlagen: ",
    "✔ oyuna yazıldı": "✔ ins Spiel geschrieben",
    "✔ panoda — oyunda Enter, Ctrl+V, Enter": "✔ in der Zwischenablage — im Spiel Enter, Strg+V, Enter",
    "  (uyarı: sohbet sınırı olan 255 karakterden uzun)": "  (Achtung: länger als die 255 Zeichen, die der Chat erlaubt)",
    "Panoya kopyalanamadı; elle kopyalayın.": "Ließ sich nicht in die Zwischenablage kopieren; bitte von Hand kopieren.",
    "sen": "du",
    "[elle] sen": "[getippt] du",
    "[elle {}] sen": "[getippt {}] du",
    "Polyglot Chat Translator ayarları": "Polyglot Chat Translator – Einstellungen",
    "Arayüz dili": "Sprache der Oberfläche",
    "Diller": "Sprachen",
    "Diller oyundaki eklentiden alındı.": "Sprachen vom Addon im Spiel übernommen.",
    "Çeviri servisi": "Übersetzungsdienst",
    "Servis": "Dienst",
    "Konuşma tarzı": "Sprachstil",
    "Günlük (oyuncu dili)": "Alltäglich (Spielersprache)",
    "Sade (kolay anlaşılır)": "Schlicht (leicht verständlich)",
    "Kibar": "Höflich",
    "Model": "Modell",
    "Adres": "Adresse",
    "göster": "anzeigen",
    "Anahtar al: ": "Schlüssel holen: ",
    "Bilgisayarınızda çalışan bir model (Ollama gibi). Anahtar gerekmez; model adını siz yazın.":
        "Ein Modell, das auf deinem Rechner läuft (etwa Ollama). Kein Schlüssel nötig; den Modellnamen selbst eintragen.",
    "Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar boşsa ya da "
    "servis yanıt vermezse çeviriyi Google Translate yapar.":
        "Der Schlüssel wird nur in config.json auf diesem Rechner gespeichert. Ist er leer oder antwortet der "
        "Dienst nicht, übersetzt Google Translate.",
    "Deneme cümlesi": "Testsatz",
    "Dene": "Testen",
    "deneniyor...": "wird getestet...",
    " (anahtar girilmedi)": " (kein Schlüssel eingetragen)",
    "Hata: ": "Fehler: ",
    "Kaydet": "Speichern",
    "Vazgeç": "Abbrechen",
    "Arayüz dili değişti.": "Sprache der Oberfläche geändert.",
    "Google Translate (anahtarsız)": "Google Translate (ohne Schlüssel)",
    "Bilgisayarımdaki model (Ollama)": "Ein Modell auf meinem Rechner (Ollama)",
    "Başka bir servis (OpenAI uyumlu)": "Ein anderer Dienst (OpenAI-kompatibel)",
    "Google beklenmeyen bir yanıt döndürdü": "Google hat eine unerwartete Antwort geliefert",
    "Ayarlar'da adres ve model doldurulmalı": "In den Einstellungen müssen Adresse und Modell ausgefüllt sein",
    "API beklenmeyen bir yanıt döndürdü": "Die API hat eine unerwartete Antwort geliefert",
    "Boş çeviri döndü": "Die Übersetzung kam leer zurück",
    "Kapalı": "Aus",
    "Kapat": "Schließen",
    "Kopyala": "Kopieren",
    "Yerine yaz": "Ersetzen",
    "✔ panoya kopyalandı (Ctrl+V ile yapıştırın)": "✔ kopiert (mit Strg+V einfügen)",
    "✔ panoda (Ctrl+V ile yapıştırın)": "✔ in der Zwischenablage (mit Strg+V einfügen)",
    "[çeviri] sen": "[Übersetzung] du",
    "Önce bir metin seçin, sonra kısayola basın.": "Erst einen Text markieren, dann das Tastenkürzel drücken.",
    "Yerine yazılamadı; çeviri panoda, Ctrl+V ile yapıştırın.":
        "Der Text ließ sich nicht ersetzen; die Übersetzung liegt in der Zwischenablage, mit Strg+V einfügen.",
    "{} kısayolu başka bir program tarafından kullanılıyor; Ayarlar'dan başka bir kısayol seçin.":
        "Das Tastenkürzel {} wird von einem anderen Programm benutzt; in den Einstellungen ein anderes wählen.",
    "Oyun dışında da çevirir: herhangi bir programda metni seçip {} tuşlarına basın.":
        "Übersetzt auch außerhalb des Spiels: in einem beliebigen Programm Text markieren und {} drücken.",
}
# Texts added by this fork: the source text is English (also shown as is for Turkish).
DE.update({
    'Built-in local AI (no internet)': 'Eingebaute lokale KI (ohne Internet)',
    'Large: Gemma 3 12B (better, about 8 GB RAM)': 'Groß: Gemma 3 12B (besser, ca. 8 GB Arbeitsspeicher)',
    'Small: Gemma 3 4B (about 3 GB RAM)': 'Klein: Gemma 3 4B (ca. 3 GB Arbeitsspeicher)',
    '{name} (about {ram} GB memory, download {size} GB)': '{name} (ca. {ram} GB Speicher, Download {size} GB)',
    '.': ',',
    'Processor only (no graphics memory)': 'Nur Prozessor (kein Grafikspeicher)',
    'up to {} GB graphics memory': 'bis zu {} GB Grafikspeicher',
    'Low ({} threads): the game stays smooth, translations take longer': 'Niedrig ({} Threads): das Spiel bleibt flüssig, Übersetzungen dauern länger',
    'Medium ({} threads)': 'Mittel ({} Threads)',
    'High ({} threads): faster translations, the game may stutter': 'Hoch ({} Threads): schnellere Übersetzungen, das Spiel kann ruckeln',
    'Compare models': 'Modelle vergleichen',
    'The translation came back unchanged': 'Die Übersetzung kam unverändert zurück',
    'The translation came back much too long': 'Die Übersetzung kam viel zu lang zurück',
    'Take my character from Total RP 3 (automatic)': 'Charakter aus Total RP 3 übernehmen (automatisch)',
    'Role or background': 'Rolle oder Hintergrund',
    'Any graphics card (Vulkan)': 'Jede Grafikkarte (Vulkan)',
    'NVIDIA card: CUDA, usually faster (one download of about {} MB)': 'NVIDIA-Karte: CUDA, meist schneller (einmal ca. {} MB laden)',
    '{} saved, {} corrected by you': '{} gespeichert, {} von dir korrigiert',
    'Correct translation…': 'Übersetzung korrigieren …',
    'Correct translation': 'Übersetzung korrigieren',
    'Original: {}\n\nYour translation (used from now on):': 'Original: {}\n\nDeine Übersetzung (wird ab jetzt immer genommen):',
    '✔ Saved. "{}" is translated as "{}" from now on.': '✔ Gespeichert. „{}“ wird ab jetzt als „{}“ übersetzt.',
    '{} saved': '{} gespeichert',
    'not available': 'nicht verfügbar',
    'Clear': 'Leeren',
    'Translate only': 'Nur übersetzen',
    'Translate only (nothing goes into the game)': 'Nur übersetzen (nichts geht ins Spiel)',
    'Translate into': 'Übersetzen in',
    'Your character is not known yet: write one RP message in the game, then it is remembered.': 'Dein Charakter ist noch nicht bekannt: Schreib einmal im Spiel eine RP-Nachricht, dann merkt ihn sich das Programm.',
    'Automatic (my language ↔ game language)': 'Automatisch (meine Sprache ↔ Spielsprache)',
    'RP mode (in character)': 'RP-Modus (in der Rolle)',
    'Translate text...': 'Text übersetzen...',
    'Translate text': 'Text übersetzen',
    'Text (any language):': 'Text (beliebige Sprache):',
    'Into:': 'Nach:',
    'Translate': 'Übersetzen',
    'Into my language': 'In meine Sprache',
    'Ctrl+Enter translates.': 'Strg+Enter übersetzt.',
    'Copy translation': 'Übersetzung kopieren',
    'Translating…': 'Übersetze …',
    'Translated from {}.': 'Übersetzt aus: {}.',
    'Done.': 'Fertig.',
    'Translation failed: {}': 'Übersetzung fehlgeschlagen: {}',
    'Copied.': 'Kopiert.',
    'Translate with:': 'Übersetzen mit:',
    'Local AI (on this computer)': 'Lokale KI (auf diesem PC)',
    'Same service as the chat': 'Gleicher Dienst wie im Chat',
    'The local AI is not downloaded yet (Settings, local AI).': 'Die lokale KI ist noch nicht heruntergeladen (Einstellungen, lokale KI).',
    '{name}: did not run ({error})': '{name}: lief nicht ({error})',
    '{name}: {seconds} s per line, {speed} words per second': '{name}: {seconds} s pro Zeile, {speed} Wörter pro Sekunde',
    'Suggestion for incoming messages: {}': 'Vorschlag für eingehende Nachrichten: {}',
    'None is fast enough for incoming messages here. An online service is better.': 'Keines ist hier schnell genug für eingehende Nachrichten. Ein Online-Dienst ist besser.',
    'Suggestion for own messages: {}': 'Vorschlag für eigene Nachrichten: {}',
    'Entered above; press Save to keep it.': 'Oben eingetragen; mit Speichern übernehmen.',
    'No model is downloaded yet.': 'Es ist noch kein Modell heruntergeladen.',
    'Comparing {} models. This takes a few minutes; translations pause meanwhile.': 'Vergleiche {} Modelle. Das dauert ein paar Minuten; so lange pausieren die Übersetzungen.',
    'Trying {} ({} of {})…': 'Probiere {} ({} von {})…',
    'Graphics memory: as much as is free (automatic)': 'Grafikspeicher: so viel wie frei ist (automatisch)',
    'Online: {} (needs your own key, sends only what you write)': 'Online: {} (braucht deinen eigenen Schlüssel, schickt nur, was du schreibst)',
    'Key for own messages:': 'Schlüssel für eigene Nachrichten:',
    'Claude is not available in this version of the program': 'Claude ist in dieser Version des Programms nicht verfügbar',
    'Claude: the key was not accepted': 'Claude: Der Schlüssel wurde nicht angenommen',
    'Claude: too many requests or no credit left': 'Claude: zu viele Anfragen oder kein Guthaben mehr',
    'Claude: no connection': 'Claude: keine Verbindung',
    'Claude declined the message': 'Claude hat die Nachricht abgelehnt',
    'Role or background (optional)': 'Rolle oder Hintergrund (freiwillig)',
    'For example: an old blacksmith who loves his axe. Race, class and gender come from the game by themselves.': 'Zum Beispiel: ein alter Schmied, der seine Axt liebt. Volk, Klasse und Geschlecht kommen von selbst aus dem Spiel.',
    'Neutral (no particular manner)': 'Neutral (keine besondere Art)',
    'Friendly and warm': 'Freundlich und herzlich',
    'Gruff and unfriendly': 'Grimmig und unfreundlich',
    'Noble and courtly': 'Edel und höfisch',
    'Rough and plain-spoken': 'Derb und geradeheraus',
    'Mysterious and solemn': 'Geheimnisvoll und feierlich',
    'Hearty dwarf': 'Polternder Zwerg',
    'Graceful elf': 'Anmutige Elfe',
    'Proud orc': 'Stolzer Ork',
    'Dark undead': 'Finsterer Untoter',
    'Same model as for incoming messages': 'Gleiches Modell wie für eingehende Nachrichten',
    'Memory in use: about {} GB.': 'Arbeitsspeicher: etwa {} GB.',
    'That is too much next to the game on this computer. Choose smaller models.': 'Das ist neben dem Spiel zu viel für diesen Rechner. Wähle kleinere Modelle.',
    'Too little free memory for the model for your own messages. The chat model answers instead. Choose a smaller one in the settings.': 'Zu wenig freier Arbeitsspeicher für das Modell für eigene Nachrichten. Das Chat-Modell antwortet stattdessen. Wähle in den Einstellungen ein kleineres.',
    'The model for your own messages took too long. The chat model answered instead. Choose a smaller one in the settings.': 'Das Modell für eigene Nachrichten hat zu lange gebraucht. Das Chat-Modell hat stattdessen geantwortet. Wähle in den Einstellungen ein kleineres.',
    'Not set up yet. Downloads llama.cpp and the language model once; after that everything runs on this computer.': 'Noch nicht eingerichtet. Lädt einmalig llama.cpp und das Sprachmodell; danach läuft alles auf diesem Rechner.',
    'Set up local AI (downloads about {} MB once)': 'Lokale KI einrichten (lädt einmalig ca. {} MB)',
    'Remove local AI': 'Lokale KI entfernen',
    'Local AI is set up.': 'Lokale KI ist eingerichtet.',
    'Not set up yet. Downloads llama.cpp and the language model once; after that everything runs on this computer, on the processor only.': 'Noch nicht eingerichtet. Lädt einmalig llama.cpp und das Sprachmodell; danach läuft alles auf diesem Rechner, nur auf dem Prozessor.',
    'Downloading llama.cpp… {} %': 'llama.cpp wird geladen… {} %',
    'Downloading the language model… {} %': 'Sprachmodell wird geladen… {} %',
    'Setup failed: {}': 'Einrichten fehlgeschlagen: {}',
    'You can close this window; the download goes on.': 'Du kannst dieses Fenster schließen, der Download läuft weiter.',
    'The local AI is still downloading. It starts by itself when the download is done.': 'Die lokale KI wird noch heruntergeladen. Sie startet von selbst, sobald der Download fertig ist.',
    'Downloading the local AI in the background (about {} MB). You can keep playing; it starts by itself.': 'Die lokale KI wird im Hintergrund heruntergeladen (etwa {} MB). Du kannst weiterspielen, sie startet danach von selbst.',
    'Try again: Settings > Translator > Set up local AI. The download continues where it stopped.': 'Noch einmal versuchen: Einstellungen > Übersetzer > Lokale KI einrichten. Der Download macht dort weiter, wo er aufgehört hat.',
    '✔ Local AI downloaded.': '✔ Lokale KI heruntergeladen.',
    'First steps': 'Erste Schritte',
    'First steps...': 'Erste Schritte...',
    'The setup of Polyglot Chat Translator is still running. Finish it first; the program starts afterwards.': 'Das Setup von Polyglot Chat Translator läuft noch. Bitte erst abschließen, danach startet das Programm.',
    'Install or update the game addon...': 'Addon fürs Spiel installieren oder aktualisieren...',
    'Check for a new version now': 'Jetzt nach neuer Version suchen',
    'The version could not be checked. Is the internet reachable?': 'Die Version ließ sich nicht prüfen. Ist das Internet erreichbar?',
    'The program is up to date ({}).': 'Das Programm ist aktuell ({}).',
    'New version {} (you have {}). Your settings are kept.': 'Neue Version {} (du hast {}). Deine Einstellungen bleiben erhalten.',
    '▶ Click here to update now': '▶ Hier klicken, um jetzt zu aktualisieren',
    '▶ Click here to update the program and the game addon now': '▶ Hier klicken: Programm und Spiel-Addon jetzt aktualisieren',
    'Game folder not found: the addon was not updated (menu: install the addon).': 'Spielordner nicht gefunden: Das Addon wurde nicht aktualisiert (Menü: Addon installieren).',
    'Updating the game addon…': 'Aktualisiere das Spiel-Addon …',
    'If the game is running: type /reload in the chat, or restart the game if the addon asks for it.': 'Läuft das Spiel: im Chat /reload eingeben, oder das Spiel neu starten, wenn das Addon darum bittet.',
    'The addon could not be updated; the program update goes on.': 'Das Addon ließ sich nicht aktualisieren; das Programm wird trotzdem aktualisiert.',
    'Checking for a new version…': 'Suche nach neuer Version…',
    'Downloading the new version…': 'Neue Version wird heruntergeladen…',
    'Downloading the new version… {} %': 'Neue Version wird heruntergeladen… {} %',
    'Starting the setup. Windows asks once for permission (if it says "Windows protected your PC": More info, then Run anyway); the program restarts by itself.': 'Das Setup startet. Windows fragt einmal nach Erlaubnis (meldet es „Der Computer wurde durch Windows geschützt“: Weitere Informationen, dann Trotzdem ausführen), danach startet das Programm von selbst neu.',
    'The update did not work: {}': 'Das Update hat nicht geklappt: {}',
    'The game addon is not installed yet.': 'Das Addon ist im Spiel noch nicht installiert.',
    'The game addon is older ({}) than the newest version ({}).': 'Das Addon im Spiel ist älter ({}) als die neueste Version ({}).',
    '▶ Click here to install the addon now': '▶ Hier klicken, um das Addon jetzt zu installieren',
    'The game folder was not found. Please choose the folder "World of Warcraft".': 'Der Spielordner wurde nicht gefunden. Bitte wähle den Ordner „World of Warcraft“.',
    'Choose the folder "World of Warcraft"': 'Ordner „World of Warcraft“ wählen',
    'No game version was found in that folder.': 'In diesem Ordner wurde keine Spielversion gefunden.',
    'Downloading the game addon…': 'Addon wird heruntergeladen…',
    '✔ Addon {} installed in: {}': '✔ Addon {} installiert in: {}',
    'If the game is running: close it completely and start it again.': 'Falls das Spiel läuft: ganz beenden und neu starten.',
    'Could not write to: {} (start the program once as administrator, or use CurseForge)': 'Kein Schreibzugriff auf: {} (Programm einmal als Administrator starten oder CurseForge benutzen)',
    'The addon could not be installed: {}': 'Das Addon ließ sich nicht installieren: {}',
    'Something went wrong in the program: ': 'Im Programm ist etwas schiefgegangen: ',
    '1. Leave this program running while you play. It may stay in the background.': '1. Lass dieses Programm laufen, während du spielst. Es darf im Hintergrund bleiben.',
    '2. Start World of Warcraft and switch on the addon "Polyglot Chat Translator".': '2. Starte World of Warcraft und schalte das Addon „Polyglot Chat Translator“ ein.',
    '3. That is all: chat in other languages is translated by itself. Test in game: /pct test': '3. Das war es: Chat in anderen Sprachen wird von selbst übersetzt. Test im Spiel: /pct test',
    'How do you want to translate?': 'Wie möchtest du übersetzen?',
    'Start right away (Google Translate, free)': 'Sofort loslegen (Google Übersetzer, kostenlos)',
    'Nothing to set up. Needs internet.': 'Nichts einzurichten. Braucht Internet.',
    'Without internet (built-in AI, downloads about {} GB once)': 'Ohne Internet (eingebaute KI, lädt einmalig etwa {} GB)',
    'Better translations, nothing leaves your computer. Until the download is done, Google Translate is used. Needs about 6 GB of free memory.': 'Bessere Übersetzungen, nichts verlässt deinen Rechner. Bis der Download fertig ist, übersetzt Google. Braucht etwa 6 GB freien Arbeitsspeicher.',
    'All set. Start World of Warcraft; translations appear in the game chat.': 'Fertig. Starte World of Warcraft, die Übersetzungen erscheinen im Chat des Spiels.',
    'From now on the local AI translates, without internet.': 'Ab jetzt übersetzt die lokale KI, ohne Internet.',
    'Loading the local AI… (takes a moment after the start)': 'Lokale KI wird geladen… (dauert nach dem Start einen Moment)',
    'The local AI is loaded once your character is in the game world, or when you translate something here.': 'Die lokale KI wird geladen, sobald deine Figur in der Spielwelt ist oder wenn du hier etwas übersetzt.',
    '✔ Local AI ready.': '✔ Lokale KI bereit.',
    'The local AI could not be started: {}': 'Die lokale KI ließ sich nicht starten: {}',
    'The local AI is not set up yet: Settings > Translation service > Set up local AI.': 'Die lokale KI ist noch nicht eingerichtet: Einstellungen > Übersetzungsdienst > Lokale KI einrichten.',
    'Download incomplete': 'Download unvollständig',
    'The llama.cpp archive is damaged': 'Das llama.cpp-Archiv ist beschädigt',
    'llama-server.exe is missing from the archive': 'llama-server.exe fehlt im Archiv',
    'The model file is too small': 'Die Modelldatei ist zu klein',
    'The local AI is not set up': 'Die lokale KI ist nicht eingerichtet',
    'llama.cpp does not answer': 'llama.cpp antwortet nicht',
    "Translate locally only (no internet, no Google fallback)": "Nur lokal übersetzen (kein Internet, kein Ersatz durch Google)",
    "Translation ({}): local model ({}), no internet.": "Übersetzung ({}): lokales Modell ({}), ohne Internet.",
})
DE.update({                                          # fork: the program's new look
    'Write in {} here, Enter sends it in {}': 'Hier auf {} schreiben, Enter sendet auf {}',
    'Write in {} here, Enter copies it in {}': 'Hier auf {} schreiben, Enter kopiert es auf {}',
    'Write or paste here, Enter translates and copies': 'Hier schreiben oder einfügen, Enter übersetzt und kopiert',
    'Connected to the game': 'Mit dem Spiel verbunden',
    'Looking for the game': 'Wartet auf das Spiel',
    'This is a test version. An update replaces it and the test addon with the published version.': 'Das hier ist eine Testversion. Ein Update ersetzt sie und das Test-Addon durch die veröffentlichte Version.',
    'for Windows': 'für Windows',
    'Version {}': 'Version {}',
    'Translator': 'Übersetzer',
    'Who should translate?': 'Wer soll übersetzen?',
    'Languages': 'Sprachen',
    'Own messages': 'Eigene Nachrichten',
    'Choose the translator': 'Übersetzer wählen',
    'Look': 'Aussehen',
    'Program': 'Programm',
    'Help': 'Hilfe',
    'AI on this PC': 'KI auf diesem PC',
    'No internet needed. What you write stays on your PC.': 'Kein Internet nötig. Was du schreibst, bleibt auf deinem PC.',
    'Google Translate': 'Google Übersetzer',
    'Free and ready at once. Needs internet.': 'Kostenlos und sofort startklar. Braucht Internet.',
    'Online AI with your own key': 'Online-KI mit eigenem Schlüssel',
    'For example ChatGPT, Gemini, Claude or Groq. Needs internet.': 'Zum Beispiel ChatGPT, Gemini, Claude oder Groq. Braucht Internet.',
    'Incoming messages stay on this PC. What you write goes to {}.': 'Fremde Nachrichten bleiben auf deinem PC. Was du schreibst, geht an {}.',
    'AI model': 'KI-Modell',
    'Graphics card': 'Grafikkarte',
    'Runs with': 'Läuft mit',
    'Processor': 'Prozessor',
    'Key': 'Schlüssel',
    'hide': 'verbergen',
    'Never use Google when this service does not answer': 'Nie Google nehmen, wenn dieser Dienst nicht antwortet',
    'Test the translation': 'Übersetzung testen',
    'My language (incoming messages)': 'Meine Sprache (fremde Nachrichten)',
    'I write in (outgoing messages)': 'Ich schreibe auf (eigene Nachrichten)',
    'The game addon sets these two: type /pct in the game.': 'Diese beiden stellst du im Spiel ein: /pct in den Chat tippen.',
    'This program': 'Dieses Programm',
    'Remembered translations': 'Gemerkte Übersetzungen',
    'Remember translations': 'Übersetzungen merken',
    'Repeated lines come at once, without the AI.': 'Wiederholte Zeilen kommen sofort, ohne KI.',
    'Who translates what I write?': 'Wer übersetzt, was ich schreibe?',
    'What you write goes to this service. Incoming messages stay on this PC.': 'Was du schreibst, geht an diesen Dienst. Fremde Nachrichten bleiben auf deinem PC.',
    'A larger model writes better, but needs memory of its own.': 'Ein größeres Modell schreibt besser, braucht aber zusätzlichen Speicher.',
    'Load this model only while I write': 'Dieses Modell nur laden, wenn ich schreibe',
    'Frees its memory after 5 minutes.': 'Gibt den Speicher nach 5 Minuten wieder frei.',
    'Only one model at a time': 'Immer nur ein Modell',
    'While the model for own messages is loaded, it translates everything and the chat model is unloaded. Saves memory.': 'Solange das Modell für eigene Nachrichten geladen ist, übersetzt es alles, und das Chat-Modell wird entladen. Spart Speicher.',
    'The same service as for incoming messages. A model of its own for them is only possible with the AI on this PC (page Translator).': 'Derselbe Dienst wie bei fremden Nachrichten. Ein eigenes Modell dafür gibt es nur mit der KI auf diesem PC (Seite Übersetzer).',
    'Roleplay (/pct rp in the game)': 'Rollenspiel (/pct rp im Spiel)',
    'Manner of my character': 'Art meiner Figur',
    'Your active profile is the role: name, race, class, personality.': 'Dein aktives Profil ist die Rolle: Name, Volk, Klasse, Persönlichkeit.',
    'Only used if Total RP 3 is not installed.': 'Wird nur benutzt, wenn Total RP 3 nicht installiert ist.',
    'Night blue': 'Nachtblau',
    'Dark gray with gold': 'Dunkelgrau mit Gold',
    'A click shows the color at once in every window of the program. The menu in the game has the same choice.': 'Ein Klick zeigt die Farbe sofort in allen Fenstern des Programms. Im Menü im Spiel gibt es dieselbe Auswahl.',
    'Start with Windows': 'Mit Windows starten',
    'Waits in the background and appears when the game starts.': 'Wartet im Hintergrund und erscheint, wenn das Spiel startet.',
    'Nothing is installed without your click.': 'Ohne deinen Klick wird nichts installiert.',
    'Translate in other programs': 'In anderen Programmen übersetzen',
    'Keyboard shortcut': 'Tastenkürzel',
    'Mark a text in any program and press these keys.': 'Text in einem beliebigen Programm markieren und diese Tasten drücken.',
    'Install and update': 'Installieren und aktualisieren',
    'New version': 'Neue Version',
    'The answer appears in the main window.': 'Die Antwort steht danach im Hauptfenster.',
    'Look now': 'Jetzt suchen',
    'Game addon': 'Addon fürs Spiel',
    'Installs or updates the addon in your game folder.': 'Installiert oder aktualisiert das Addon im Spielordner.',
    'Install': 'Installieren',
    'Shortcuts': 'Verknüpfungen',
    'On the desktop and in the Start menu.': 'Auf dem Desktop und im Startmenü.',
    'Create': 'Anlegen',
    'Three steps and the choice of a translator.': 'Drei Schritte und die Wahl des Übersetzers.',
    'Show': 'Zeigen',
    'Open': 'Öffnen',
    'A window for any text, also without the game.': 'Ein Fenster für beliebigen Text, auch ohne das Spiel.',
    'Something does not work': 'Etwas geht nicht',
    'Opens a form on GitHub. Nothing is sent by itself.': 'Öffnet ein Formular auf GitHub. Von selbst wird nichts gesendet.',
    'Report a bug': 'Fehler melden',
    'An idea': 'Eine Idee',
    'Opens a form on GitHub, too.': 'Öffnet ebenfalls ein Formular auf GitHub.',
    'Suggest': 'Vorschlagen',
    'Diagnostic image': 'Diagnosebild',
    'Shows what the program sees of the game. It stays on this PC.': 'Zeigt, was das Programm vom Spiel sieht. Es bleibt auf deinem PC.',
    'Files of the program': 'Dateien des Programms',
    'Settings and logs. The settings file contains your keys: do not pass it on.': 'Einstellungen und Protokolle. In der Einstellungsdatei stehen deine Schlüssel: nicht weitergeben.',
    'Welcome to Polyglot': 'Willkommen bei Polyglot',
    'You can change this at any time in the settings.': 'Das lässt sich jederzeit in den Einstellungen ändern.',
    'To use it: Settings > Translator > AI on this PC, then Save.': 'Zum Benutzen: Einstellungen > Übersetzer > KI auf diesem PC, dann Speichern.',
})
LANGUAGE_NAMES_DE = {
    "tr": "Türkisch", "en": "Englisch", "de": "Deutsch", "fr": "Französisch", "es": "Spanisch", "pt": "Portugiesisch",
    "it": "Italienisch", "ru": "Russisch", "pl": "Polnisch", "nl": "Niederländisch", "sv": "Schwedisch",
    "da": "Dänisch", "no": "Norwegisch", "fi": "Finnisch", "cs": "Tschechisch", "hu": "Ungarisch",
    "ro": "Rumänisch", "bg": "Bulgarisch", "el": "Griechisch", "uk": "Ukrainisch", "sr": "Serbisch",
    "hr": "Kroatisch", "az": "Aserbaidschanisch", "kk": "Kasachisch", "ar": "Arabisch", "fa": "Persisch",
    "he": "Hebräisch", "hi": "Hindi", "id": "Indonesisch", "vi": "Vietnamesisch", "th": "Thailändisch",
    "zh-CN": "Chinesisch (vereinfacht)", "zh-TW": "Chinesisch (traditionell)", "ja": "Japanisch", "ko": "Koreanisch",
}


def system_language() -> str:
    """Windows arayüz dili Türkçeyse "tr", Almancaysa "de", değilse "en"."""
    try:
        primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
    except (AttributeError, OSError):
        return "en"
    return {0x1F: "tr", 0x07: "de"}.get(primary, "en")


def set_language(code: str | None) -> str:
    """Arayüz dilini ayarlar; tanınmayan ya da boş değer için sistem dili kullanılır."""
    global _language
    _language = code if code in ("tr", "en", "de") else system_language()
    return _language


def language() -> str:
    return _language


def tr(text: str) -> str:
    if _language == "de":
        return DE.get(text) or EN.get(text, text)
    return EN.get(text, text) if _language == "en" else text


def language_name(code: str, turkish: str, english: str) -> str:
    """Name of a translation language in the interface language."""
    if _language == "de":
        return LANGUAGE_NAMES_DE.get(code, english)
    return english if _language == "en" else turkish
