"""PolyglotChatTranslator masaüstü köprüsü: oyundan gelen kareleri çevirir, sonucu oyuna geri yazar
ya da kendi penceresinde gösterir. Arka planda açık kalmalıdır; ✕ pencereyi yalnızca gizler."""
from __future__ import annotations

import ctypes
import glob
import json
import logging
import logging.handlers
import os
import queue
import re
import sys
import threading
import winreg
import time
import tkinter as tk
import webbrowser
import winsound
from concurrent.futures import ThreadPoolExecutor
from ctypes import wintypes
from tkinter import ttk

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if getattr(sys, "frozen", False):                    # tek dosyalık .exe: ayarlar ve günlükler exe'nin yanında durur
    ROOT_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    ROOT_DIR = os.path.dirname(APP_DIR)
sys.path.insert(0, APP_DIR)

# Kurulum programıyla (Program Files ya da kullanıcının Programs klasörü) kurulduysa exe'nin klasörü
# yazılamaz olabilir: ayarlar, günlükler ve tanılama görüntüsü kullanıcının AppData klasörüne yazılır.
# Zip'ten çıkarılan (taşınabilir) kopya eskisi gibi her şeyi exe'nin yanında tutar.
UNINSTALLER = "unins000.exe"                         # Inno Setup kurulumun yanına koyar
INSTALLED = getattr(sys, "frozen", False) and os.path.exists(os.path.join(ROOT_DIR, UNINSTALLER))
if INSTALLED:
    DATA_DIR = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "PolyglotChatTranslator")
    # Fork: the program was called TranslateForever before; its settings, memory and log move over once.
    _OLD_DATA_DIR = os.path.join(os.path.dirname(DATA_DIR), "TranslateForever")
    if not os.path.isdir(DATA_DIR) and os.path.isdir(_OLD_DATA_DIR):
        try:
            import shutil
            shutil.copytree(_OLD_DATA_DIR, DATA_DIR)
        except OSError:
            pass
    os.makedirs(DATA_DIR, exist_ok=True)
else:
    DATA_DIR = ROOT_DIR

import bridge  # noqa: E402
import chatlog  # noqa: E402
import hotkey  # noqa: E402
import i18n  # noqa: E402
import localai  # noqa: E402
import popup  # noqa: E402
import quicktranslate  # noqa: E402
import tmemory  # noqa: E402
import settings  # noqa: E402
import shortcut  # noqa: E402
import theme  # noqa: E402
import translator  # noqa: E402
import addoninstall  # noqa: E402
import updates  # noqa: E402
import welcome  # noqa: E402
from i18n import tr  # noqa: E402
from translator import TranslationError, Translator  # noqa: E402

CONFIG_PATH = os.path.join(DATA_DIR, "config.json")
LOG_PATH = os.path.join(DATA_DIR, "app.log")
TRACE_PATH = os.path.join(DATA_DIR, "bridge.log")    # sorun ayıklama: hangi kare geldi, ne oldu (metin yazılmaz)
SHOW_FLAG = os.path.join(DATA_DIR, "show.flag")      # ikinci kez başlatılınca pencereyi geri çağırır
MUTEX_NAME = "PolyglotChatTranslatorBridgeSingleInstance"
# Kurulum programı bu olayı işaretleyince köprü ayarlarını kaydedip kapanır (güncelleme ve kaldırma).
QUIT_EVENT_NAME = "PolyglotChatTranslatorBridgeQuit"
# Fork: the setup holds this mutex while it runs. A program started meanwhile would lock the file the
# setup is replacing ("access denied"), so it does not start; the copy the setup itself starts at its
# end (AFTER_SETUP_ARG) waits until the setup is gone.
SETUP_MUTEX_NAME = "PolyglotChatTranslatorSetup"
AFTER_SETUP_ARG = "--after-setup"
DEFAULT_CONFIG = {
    "my_language": "de",                             # fork: Almanca (özgün programda "tr")
    "game_language": "en",
    "ui_language": "",                               # "de" / "en" / "tr"; boşsa Windows'un diline göre
    "local_model": "large",                          # fork: model of the built-in local AI (a key of localai.MODELS)
    "local_cpu": "medium",                           # fork: low / medium / high: processor threads for the local AI
    "local_gpu_gb": 99,                              # fork: GB of graphics memory the local AI may use (0: none,
                                                     # 99: all that is free); never more than is free at the start
    "local_model_out": "",                           # fork: second model for own messages ("" = the same one)
    "openai_out": None,                              # fork: its service settings, written by the settings window
    "out_service": "",                               # fork: online service for own messages ("" = local)
    "out_api_key": "",                               # fork: its key (only in config.json on this computer)
    "rp_character": "neutral",                       # fork: the character's manner in RP mode
    "rp_custom": "",
    "rp_from_trp3": True,                            # fork: the role comes from Total RP 3 when it sends one                                 # fork: the player's own description ("custom")
    "rp_last_profile": "",                           # fork: the last character the addon sent, for RP without the game
    "rp_last_game": "",                              # fork: its race, class and sex in the game ("Orc:WARRIOR:m")
    "local_out_exclusive": False,                    # fork: while the second model is loaded it translates all, the chat model is unloaded
    "local_out_on_demand": True,                     # fork: load the second model only while own messages are written
    "local_pending": False,                          # fork: local AI chosen at the first start, still downloading
    "offline": False,                                # fork: translate locally only, nothing to the internet
    "provider": "google",
    "service": "google",
    "openai": {"base_url": "", "model": "", "api_key": "", "extra": {}},
    "sound": True,
    "opacity": 0.94,
    "theme": theme.DEFAULT,                          # fork: colors of the program: night / graphite
    "font_size": 11,
    "game_window_title": "World of Warcraft",
    "mini_button": False,                            # fork: shrink to a small button on the screen, not to the taskbar
    "window_auto_send": True,
    "translation_db": True,
    "local_gpu_card": "",                            # fork: name of the card the local AI runs on ("" = automatic)
    "local_gpu_kind": "auto",                        # fork: auto (Vulkan) or nvidia (CUDA)                          # fork: known lines come from translations.db
    "translate_only_target": "",                     # fork: "translate only": "" = my <-> game language
    "translate_only_rp": False,                      # fork: "translate only" writes in character (RP)
    "window_channel": "",                            # pencereden yazılan mesajın kanalı ("" oyundaki kanal)
    "recent_whispers": [],                           # kanal menüsündeki son fısıltı alıcıları
    "style": "everyday",                             # yapay zekâ çevirisinin tarzı: everyday · plain · polite
    "hotkey": hotkey.DEFAULT,                        # oyun dışı çeviri kısayolu; boşsa kapalı
    "update_check": True,                            # GitHub'da yeni sürüm çıkınca pencerede haber ver
    "intro_shown": False,                            # tanıtım notları gösterildi mi (yalnızca ilk açılışta)
    "window": {"x": 40, "y": 420, "w": 560, "h": 340},
}
# Ayar penceresinin ya da elle düzenlemenin değiştirdiği anahtarlar (yeniden okunurken bunlar alınır).
SETTINGS_KEYS = ("ui_language", "my_language", "game_language", "provider", "service", "openai", "sound",
                 "window_auto_send", "style", "hotkey", "update_check", "offline", "local_model", "local_gpu_gb", "local_cpu",
                 "local_model_out", "openai_out", "local_out_on_demand", "local_out_exclusive", "out_service",
                 "out_api_key", "rp_character", "rp_custom", "rp_from_trp3", "translation_db", "local_gpu_kind", "theme",
                 "mini_button", "local_gpu_card")
EVERYDAY_MAX_CHARS = 5000                            # oyun dışı çeviride en uzun metin
CHAT_BYTE_LIMIT = 255
LANGUAGE_TARGET = "my:lang"                          # eklenti isteği: kendi dilime çevir, dilin kodunu da söyle
# İstek numarasının sonundaki işaret: yeni eklenti (dilleri kendisi seçer) yanıtta iki dili de ister,
# "[[TF:12L:tr>ru]]". Eski köprü numarayı olduğu gibi geri yazar ("12L:tr"); eski eklenti işareti koymaz.
LANGS_FLAG = "L"
AUTO_MIN_SECONDS, AUTO_MAX_SECONDS = 0.20, 5.0       # eklenti köprünün yazmasını 6 sn bekler
# Fork: this fork's addon says in its languages frame how long it waits for an own message (25 s, a local
# model needs that); the program then types up to OWN_MARGIN seconds before that instead of after 5.
OWN_MARGIN = 3.0
# Eklenti geri dönüşü 6,5 sn bekler ve karesini 2,5 sn'de bir kez yineler (1.6.10 ve öncesi 4 sn, yinelemez):
# çeviri, isteğin karesi okunduktan en geç 3,3 sn sonra yapıştırılır; daha geç gelen eklentinin beklemediği yere düşerdi.
RETURN_MIN_SECONDS, RETURN_MAX_SECONDS = 0.10, 3.3
FORK_MARK = "push"                                   # "[ping]" yanıtında dil yerine: program bu çatalın sürümü
AUTO_TARGET = "my:auto"                              # fork: automatic translation; may answer "@wait"
# Fork: push. A finished translation is delivered without the addon asking: the program presses the
# addon's key, waits for its "ready" frame and pastes "[[TFP:<line>:<language>]]text" (no Enter).
PUSH_MARK = "[[TFP:{}:{}]]"
PUSH_READY_SECONDS = 0.6                             # how long the "ready" frame is awaited after the key
SEND_READY_SECONDS = 0.6                             # how long the addon's "chat" frame is awaited
SEND_RETRY_SECONDS = 0.7                             # the player is typing: asked again this much later
HOLD_LEAD = 2.0                                      # a "hold" frame comes 5 s before the addon's limit,
                                                     # the program stops OWN_MARGIN (3 s) before it
PUSH_RETRY_SECONDS = 1.5                             # game not in front, the player types: tried again
PUSH_KEEP_SECONDS = 60.0                             # a translation older than this is not delivered any more
PUSH_BATCH = 4                                       # translations pasted together at most
PREFETCH_WAIT_SECONDS = 1.0                          # fork: how long an "auto" request waits for its prefetch
FIX_TARGET = "fix:"                                   # fork: "fix:de" = correct the spelling, do not translate
RP_TARGET = "rp:"                                     # fork: "rp:de" = rewrite as roleplay speech (RP mode)
TO_TARGET = "to:"                                    # fork: "to:da" = bu dile çevir (oyun dilinden bağımsız)
QUEST_TARGET = "quest"                               # eklentinin görev çevirisi isteği (parçalar halinde gelir)
QUEST_RETURN_MAX_SECONDS = 14.0                      # eklenti görev çevirisini 15 sn bekler
PART_KEEP_SECONDS = 30                               # tamamlanmayan parçalı istek bu kadar sonra unutulur
RETRY_MARK = "↻ "                                # eklenti giden mesajın ya da isteğin karesini yinelerken etiketin başına koyar
CANCEL_KEEP_SECONDS = 30                             # fork: a given up request is remembered this long
RETRY_KEEP_SECONDS = 15                              # yinelenen kare, aynı mesaj bu süre içinde alındıysa atlanır
LINE_BREAK = "<br>"                                  # görev çevirisinde satır sonu (alıcı kutusu tek satırlıdır)

# Sağ tık menüsü; None ayraçtır. Dil değişince aynı sırayla yeniden adlandırılır.
STARTUP_LABEL = "Windows açılınca başlat (oyun açılınca görünür)"
SHORTCUT_LABEL = "Masaüstüne ve Başlat menüsüne kısayol ekle"
UPDATE_LABEL = "Yeni sürüm çıkınca haber ver"
SHORTCUT_KEY = "shortcut_for"                        # config.json: kısayolların yazıldığı exe
ADDON_LABEL = "Install or update the game addon..."
CHECK_LABEL = "Check for a new version now"
MENU_LABELS = ("Ayarlar (diller, çeviri servisi, anahtar)...", "Translate text...", "Setup...", ADDON_LABEL, CHECK_LABEL, None,
               "Temizle", "Tanılama görüntüsü kaydet",
               "Ayar dosyasını aç", None, "Report a bug...", "Suggest an improvement...", None, STARTUP_LABEL, UPDATE_LABEL, SHORTCUT_LABEL, "Gizle (arka planda çalışır)",
               "Tamamen kapat")

# Windows açılışında başlatma: kullanıcının "Run" kaydı (yönetici izni gerekmez). Bu yolla başlayan
# köprü gizli bekler; oyun penceresi bulununca görünür, oyun kapanınca yine gizlenir.
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "PolyglotChatTranslator"
WITH_GAME_ARG = "--with-game"
GAME_GONE_SECONDS = 5                                # fork: the game counts as closed after this long


def startup_command() -> str:
    """Windows açılışında çalışacak komut: exe ya da (kaynaktan çalışırken) pythonw ile main.pyw."""
    if getattr(sys, "frozen", False):
        return f'"{os.path.abspath(sys.executable)}" {WITH_GAME_ARG}'
    python = sys.executable
    pythonw = os.path.join(os.path.dirname(python), "pythonw.exe")
    if os.path.exists(pythonw):
        python = pythonw
    return f'"{python}" "{os.path.abspath(__file__)}" {WITH_GAME_ARG}'


def shortcut_target() -> tuple[str, str, str]:
    """Kısayolun açacağı: program, argümanlar ve simge (exe ya da kaynaktan çalışırken pythonw)."""
    if getattr(sys, "frozen", False):
        exe = os.path.abspath(sys.executable)
        return exe, "", exe
    python = sys.executable
    pythonw = os.path.join(os.path.dirname(python), "pythonw.exe")
    return (pythonw if os.path.exists(pythonw) else python), f'"{os.path.abspath(__file__)}"', ""


def startup_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, RUN_NAME)
        return True
    except OSError:
        return False


def set_startup(on: bool) -> None:
    """Windows açılışında başlatmayı açar/kapatır. Hata olursa OSError fırlatır."""
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if on:
            winreg.SetValueEx(key, RUN_NAME, 0, winreg.REG_SZ, startup_command())
        else:
            try:
                winreg.DeleteValue(key, RUN_NAME)
            except FileNotFoundError:
                pass


def placeholder(config: dict) -> str:
    """Fork: says in the empty text field what Enter does with the languages and the channel chosen now."""
    names = {code: i18n.language_name(code, turkish, english) for code, turkish, english in translator.LANGUAGES}
    mine, other = names.get(config.get("my_language"), "?"), names.get(config.get("game_language"), "?")
    if saved_channel(config) == ONLY_TRANSLATE:
        return tr("Write or paste here, Enter translates and copies")
    if not config.get("window_auto_send"):
        return tr("Write in {} here, Enter copies it in {}").format(mine, other)
    return tr("Write in {} here, Enter sends it in {}").format(mine, other)


RAW_MARK = "[[TF>]]"                                 # eklenti bu işareti silip metni çevirmeden gönderir
WHISPER_NAME_WORDS = {"/w": 1, "/whisper": 1, "/t": 1, "/tell": 1, "/cw": 2}
GWL_EXSTYLE, WS_EX_NOACTIVATE, GA_ROOT, SW_HIDE, SW_SHOWNOACTIVATE = -20, 0x08000000, 2, 0, 4
HWND_TOPMOST, SWP_NOSIZE, SWP_NOMOVE, SWP_NOZORDER, SWP_NOACTIVATE = -1, 0x0001, 0x0002, 0x0004, 0x0010
MIN_WIDTH, MIN_HEIGHT = 360, 190
WIDE_HEADER = 440                                    # fork: narrower windows show a sign instead of "Settings"


trace = logging.getLogger("bridge-trace")


def setup_trace() -> None:
    handler = logging.handlers.RotatingFileHandler(TRACE_PATH, maxBytes=200_000, backupCount=1, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s", "%H:%M:%S"))
    trace.addHandler(handler)
    trace.setLevel(logging.INFO)
    trace.propagate = False


def with_source(request_id: str, source: str) -> str:
    """Fork: mesajın algılanan dilini yanıtın başlığına ekler: "12L:de>en" -> "12L:de>en@ru".
    Dil yazılmayan başlığa (eski eklenti) dokunulmaz."""
    if not source:
        return request_id
    if ":" not in request_id or not request_id.split(":", 1)[1]:
        return request_id
    return request_id + "@" + source


def quest_line(text: str) -> str:
    """Görev çevirisini tek satıra çevirir: satır sonları LINE_BREAK olur, eklenti geri açar."""
    lines = [" ".join(line.split()) for line in text.replace("\r", "").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return LINE_BREAK.join(lines).strip()


def split_command(text: str) -> tuple[str, str]:
    """'/1 merhaba' -> ('/1', 'merhaba');  '/w Jaina selam' -> ('/w Jaina', 'selam');  önek yoksa ('', metin)."""
    words = text.split()
    if not words or not words[0].startswith("/"):
        return "", text
    take = 1 + WHISPER_NAME_WORDS.get(words[0].lower(), 0)
    if len(words) <= take:
        return "", text
    return " ".join(words[:take]), " ".join(words[take:])


# Pencerenin yazı kutusundan giden mesajın kanalı (config.json: window_channel), menüdeki sırayla.
# "" oyunun sohbet kutusunda o an seçili olan kanaldır. Fısıltı menüde ayrıca seçilir: "/w Ad" ya da
# iki kelimelik adlarda "/cw Ad Soyad". Elle yazılan önek yalnızca o mesaj için geçerlidir.
CHANNELS = (("", "Oyundaki kanal"), ("/s", "Say"), ("/p", "Grup"), ("/raid", "Raid"), ("/i", "Instance"),
            ("/g", "Lonca"), ("/1", "Genel"))
ONLY_TRANSLATE = "#translate"                       # fork: channel choice "translate only, do not send"
RECENT_WHISPERS = 5                                  # menüde gösterilen son fısıltı alıcıları
CHANNEL_LABEL_CHARS = 24                             # kanal düğmesinde en çok bu kadar harf


def whisper_prefix(name: str) -> str:
    """Alıcının fısıltı öneki: WoW Forever'da iki kelimelik adlar /cw ister (eklenti de böyle seçer)."""
    name = " ".join(name.split())
    if not name:
        return ""
    return ("/cw " if " " in name else "/w ") + name


def whisper_name(prefix: str) -> str:
    """'/w Jaina' -> 'Jaina';  '/cw Dark Mage' -> 'Dark Mage';  fısıltı değilse ''."""
    words = prefix.split()
    if len(words) > 1 and words[0].lower() in WHISPER_NAME_WORDS:
        return " ".join(words[1:])
    return ""


def recipient_from_text(text: str) -> str:
    """"Kime?" sorusuna yazılan ad; başına alışkanlıkla /w ya da /cw yazıldıysa atılır."""
    words = text.split()
    if words and words[0].lower() in WHISPER_NAME_WORDS:
        words = words[1:]
    return " ".join(words)


def channel_label(prefix: str, config: dict | None = None) -> str:
    """Kanal düğmesinin yazısı: 'Grup ▾', 'Fısıltı: Dark Mage ▾'."""
    name = whisper_name(prefix)
    if prefix == ONLY_TRANSLATE:
        label = tr("Translate only")
        config = config or {}
        target = config.get("translate_only_target") or ""
        if target:
            label += " → " + target.upper()
        if config.get("translate_only_rp"):
            label += " · RP"
    elif name:
        label = tr("Fısıltı: ") + name
    else:
        label = next((tr(text) for value, text in CHANNELS if value == prefix), prefix)
    if len(label) > CHANNEL_LABEL_CHARS:
        label = label[:CHANNEL_LABEL_CHARS - 1] + "…"
    return label + " ▾"


def saved_channel(config: dict) -> str:
    """Kaydedilmiş kanal; elle bozulmuşsa oyundaki kanal."""
    prefix = config.get("window_channel")
    if prefix == ONLY_TRANSLATE:
        return prefix
    if isinstance(prefix, str) and (prefix == "" or prefix.startswith("/")):
        return " ".join(prefix.split())
    return ""


def remember_recipient(recent, name: str) -> list[str]:
    """Son alıcılar: en yenisi başta, aynı ad (büyük-küçük harf farkı gözetilmez) bir kez, en fazla 5."""
    name = " ".join(name.split())
    rest = [n for n in (recent if isinstance(recent, list) else [])
            if isinstance(n, str) and n.strip() and n.lower() != name.lower()]
    return ([name] + rest if name else rest)[:RECENT_WHISPERS]


imported_from = ""                                   # kurulu kopya eski zip kopyasının ayarlarını aldıysa yolu


def _old_config_rank(path: str) -> tuple[bool, bool, float]:
    """Önce API anahtarı girilmiş, sonra yapay zekâ servisi seçilmiş, sonra en son değişen kopya.
    Yeni sürüm ayrı bir klasöre çıkarılıp hiç ayarlanmadıysa varsayılanları eski ayarların önüne geçmez."""
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
        openai = saved.get("openai") if isinstance(saved, dict) else None
        has_key = isinstance(openai, dict) and bool(openai.get("api_key"))
        custom = isinstance(saved, dict) and saved.get("service", "google") != "google"
        return has_key, custom, os.path.getmtime(path)
    except (OSError, ValueError):
        return False, False, 0.0


def find_old_config() -> str:
    """Zip'ten çıkarılmış eski kopyanın config.json'u (İndirilenler, Masaüstü, Belgeler)."""
    home = os.path.expanduser("~")
    found = []
    for base in ("Downloads", "Desktop", "Documents", os.path.join("OneDrive", "Desktop"),
                 os.path.join("OneDrive", "Documents")):
        for depth in ("", "*", os.path.join("*", "*")):
            found += glob.glob(os.path.join(home, base, depth, "PolyglotChatTranslator", "config.json"))
    found = [path for path in set(found) if os.path.isfile(path)]
    return max(found, key=_old_config_rank) if found else ""


def import_old_config() -> dict | None:
    """Kurulumdan sonraki ilk açılış: eski kopyanın dilleri, servisi ve anahtarı yeniden girilmesin."""
    global imported_from
    path = find_old_config()
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(saved, dict):
        return None
    saved.pop(SHORTCUT_KEY, None)                    # kısayolları artık kurulum programı yönetir
    imported_from = path
    return saved


def read_config() -> dict | None:
    """config.json'u varsayılanların üzerine okur. Dosya bozuksa (yazım hatası) None döner."""
    config = json.loads(json.dumps(DEFAULT_CONFIG))
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            saved = json.load(f)
    except FileNotFoundError:
        saved = import_old_config() if INSTALLED else None
        if saved:
            for key, value in saved.items():
                if isinstance(value, dict) and isinstance(config.get(key), dict):
                    config[key].update(value)
                else:
                    config[key] = value
        save_config(config)
        return config
    except (OSError, ValueError):
        return None
    for key, value in saved.items():
        if isinstance(value, dict) and isinstance(config.get(key), dict):
            config[key].update(value)
        else:
            config[key] = value
    return config


def load_config() -> dict:
    config = read_config()
    if config is None:
        logging.error("config.json okunamadı; varsayılan ayarlar kullanılıyor")
        config = json.loads(json.dumps(DEFAULT_CONFIG))
    return config


def apply_fork_defaults(config: dict, system: str) -> bool:
    """Fork: once, on the first start with a German interface. On a German Windows an English interface
    (German did not exist before) becomes German; after that the user's own choice stands.
    Returns True when the settings were changed."""
    if config.get("fork_ui"):
        return False
    config["fork_ui"] = True
    if system == "de" and config.get("ui_language") in ("", "en", None):
        config["ui_language"] = "de"
    return True


def config_mtime() -> float:
    try:
        return os.path.getmtime(CONFIG_PATH)
    except OSError:
        return 0.0


def save_config(config: dict) -> None:
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


# ---- pano ----------------------------------------------------------------------------
_user32, _kernel32 = bridge.user32, bridge.kernel32
_user32.OpenClipboard.argtypes = [wintypes.HWND]
_user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
_user32.SetClipboardData.restype = wintypes.HANDLE
_user32.GetClipboardData.argtypes = [wintypes.UINT]
_user32.GetClipboardData.restype = wintypes.HANDLE
_user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
_kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
_kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
_kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
_kernel32.GlobalLock.restype = ctypes.c_void_p
_kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
_kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.CreateMutexW.restype = wintypes.HANDLE
_kernel32.OpenMutexW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.OpenMutexW.restype = wintypes.HANDLE
_kernel32.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
_kernel32.CreateEventW.restype = wintypes.HANDLE
_kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
_kernel32.WaitForSingleObject.restype = wintypes.DWORD
INFINITE, WAIT_OBJECT_0 = 0xFFFFFFFF, 0
_user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND] + [ctypes.c_int] * 4 + [wintypes.UINT]
_user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
VK_LBUTTON = 0x01
MARKER_GAP = 12                                      # köprü penceresi oyunun kare alanından bu kadar aşağıda durur
CF_UNICODETEXT, GMEM_MOVEABLE, ERROR_ALREADY_EXISTS = 13, 0x0002, 183


def enter_world(app) -> None:
    """Fork: called for every frame of the addon. Addons only run with a character in the game world, so the
    first frame is the moment to load the local AI (the game's window is there much earlier)."""
    hwnd = getattr(getattr(app, "reader", None), "hwnd", None)
    if not hwnd or getattr(app, "game_world", None) == hwnd:
        return
    known, app.game_world = getattr(app, "game_world", None), hwnd
    if known is None and app.config.get("service") == "builtin":
        trace.info("in the game world: loading the local AI")
        app._start_local_ai()


def leave_world(app, missing: int = 0) -> int:
    """Fork: called every few seconds. The game counts as closed when its window no longer exists twice in a
    row; a minimized game still has one. Returns how often it was missing so far."""
    hwnd = getattr(app, "game_world", None)
    if not hwnd or bridge.user32.IsWindow(hwnd):
        return 0
    if missing < 1:
        return missing + 1
    app.game_world, localai.KEEP = None, False
    trace.info("the game was closed")
    return 0


def remember_rp(app, key: str, value: str) -> None:
    """Fork: keeps what the addon said about the character, so RP works while the game is closed, too."""
    if app.config.get(key, "") == value:
        return
    app.config[key] = value
    try:
        save_config(app.config)
        app._config_mtime = config_mtime()
    except OSError:
        trace.exception("config not saved")


def rp_profile_part(parts: dict, text: str):
    """Fork: the addon sends the Total RP 3 character as "part/total\ntext" frames. Returns the whole
    profile once every part is there (a frame without the header is a whole profile), else None."""
    head, _, body = text.partition("\n")
    number, _, total = head.partition("/")
    if not (number.isdigit() and total.isdigit() and 1 <= int(number) <= int(total) <= 8):
        parts.clear()
        return text.strip()
    if int(number) == 1:
        parts.clear()
    parts[int(number)] = body
    if len(parts) < int(total) or any(n not in parts for n in range(1, int(total) + 1)):
        return None
    whole = "".join(parts[n] for n in range(1, int(total) + 1)).strip()
    parts.clear()
    return whole


def split_chat(text: str, limit: int) -> list[str]:
    """Fork: cuts text into pieces of at most limit UTF-8 bytes, at the end of a sentence where it can,
    else between words, else between characters. Game links ("|H...|h[...]|h") are never cut."""
    text = " ".join(text.split())
    parts = []
    while len(text.encode("utf-8")) > limit:
        cut = 0
        for index in range(1, len(text) + 1):            # longest prefix that fits
            if len(text[:index].encode("utf-8")) > limit:
                break
            cut = index
        window = text[:cut]
        opened = window.rfind("|H")
        if opened > 0 and window.find("|h", window.find("|h", opened + 2) + 2) == -1:
            window = window[:opened]                     # a link that would be cut goes to the next piece
        best = max(window.rfind(". "), window.rfind("! "), window.rfind("? "), window.rfind("… "))
        if best >= len(window) // 3:
            piece = window[:best + 1]
        elif window.rfind(" ") > 0:
            piece = window[:window.rfind(" ")]
        else:
            piece = window or text[:cut]
        parts.append(piece.strip())
        text = text[len(piece):].strip()
    if text:
        parts.append(text)
    return parts


def _open_clipboard() -> bool:
    for _ in range(10):
        if _user32.OpenClipboard(None):
            return True
        time.sleep(0.02)
    return False


def set_clipboard(text: str) -> bool:
    data = text.encode("utf-16-le") + b"\0\0"
    if not _open_clipboard():
        return False
    try:
        _user32.EmptyClipboard()
        handle = _kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
        pointer = _kernel32.GlobalLock(handle)
        if not pointer:
            return False
        ctypes.memmove(pointer, data, len(data))
        _kernel32.GlobalUnlock(handle)
        return bool(_user32.SetClipboardData(CF_UNICODETEXT, handle))
    finally:
        _user32.CloseClipboard()


def get_clipboard() -> str | None:
    """Panodaki metni döndürür; metin yoksa None."""
    if not _user32.IsClipboardFormatAvailable(CF_UNICODETEXT) or not _open_clipboard():
        return None
    try:
        handle = _user32.GetClipboardData(CF_UNICODETEXT)
        pointer = _kernel32.GlobalLock(handle) if handle else None
        if not pointer:
            return None
        try:
            return ctypes.wstring_at(pointer)
        finally:
            _kernel32.GlobalUnlock(handle)
    finally:
        _user32.CloseClipboard()


class App:
    def __init__(self, with_game: bool = False):
        self.with_game = with_game                       # Windows açılışından: oyunla birlikte görün/gizlen
        self._show_with_game = with_game                 # fork: the next start of the game shows the window
        self._game_seen = False                          # fork: the game ran since the window was last put away
        self._game_gone = None                           # fork: since when the game is missing (monotonic)
        self.config = load_config()
        if apply_fork_defaults(self.config, i18n.system_language()):
            try:
                save_config(self.config)
            except OSError:
                pass
        self.data_dir = DATA_DIR                         # fork: opened from the settings (page Help)
        self.version = updates.current_version()         # pencere başlığında ve sürüm denetiminde kullanılır
        i18n.set_language(self.config.get("ui_language"))
        self.translator = Translator(self.config)
        try:                                             # fork: translations kept on disk
            self.translator.db = tmemory.TranslationDB(os.path.join(DATA_DIR, "translations.db"))
        except Exception:  # noqa: BLE001 - without the database everything still works
            logging.exception("translation database")
        self.game_found = False
        self.pool = ThreadPoolExecutor(max_workers=2)
        self.prefetch_pool = ThreadPoolExecutor(max_workers=1)   # fork: lines translated ahead, one at a time
        self._inflight: dict[tuple[str, str], threading.Event] = {}
        self._push_items: list[tuple[str, float]] = []    # fork: (text to paste, time it was ready)
        self._push_wake = threading.Event()
        self._cancelled: dict[str, float] = {}           # fork: requests the addon gave up: number -> when
        self._no_enter = False                            # the addon takes pasted answers without Enter
        self._chat_ready = threading.Event()              # the addon opened an empty chat box for an own message
        self._own_hold = 0.0                              # the addon waits for own messages until then (monotonic)
        # the addon has the key that opens the chat box; remembered, so a restarted program never types blind
        self.asks_first = bool(self.config.get("addon_asks_first", False))
        self.translator.rp_profile = self.config.get("rp_last_profile") or ""   # known before the game starts
        self.rp_game = self.config.get("rp_last_game") or ""
        self._push_ready = threading.Event()              # the addon's "ready" frame was seen
        self._push_halt = threading.Event()
        threading.Thread(target=self._push_loop, daemon=True, name="push").start()
        self.events: queue.Queue = queue.Queue()
        self.delivery_lock = threading.Lock()            # pano ve tuş gönderimi sırayla yapılır
        self._parts: dict[str, dict] = {}                 # parçalı istekler (görev çevirisi), no -> parçalar
        self._last_auto: tuple[str, float] | None = None  # son giden mesaj (önek + metin) ve alındığı an
        self._recent_requests: dict[tuple, float] = {}   # yakında alınan istekler (no, hedef, metin) -> an
        self.languages_from_game = False                 # bu oturumda eklenti dilleri gönderdi: ayarlarda kilitli
        self.collapsed = False
        self.taskbar = None                              # fork: the button in the taskbar while the window is shrunk
        self.hidden = False
        self._ticks = 0
        self._config_mtime = config_mtime()
        self._asking_name = False                        # yazı kutusu fısıltı alıcısının adını soruyor

        self.root = root = tk.Tk()
        # Fork: an error in a button or timer must not vanish (a windowed exe has no console): it goes to
        # the log file and, once the window is built, into the window.
        root.report_callback_exception = self._callback_error
        root.title(f"Polyglot Chat Translator {updates.version_text(self.version)}".strip())
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-alpha", float(self.config["opacity"]))
        theme.use(self.config.get("theme"))
        theme.dress(root)
        theme.paint(root, lambda: root.configure(bg=theme.color("edge")))      # one pixel of edge
        w = self.config["window"]
        self.expanded_height = max(MIN_HEIGHT, int(w["h"]))
        self.expanded_width = max(MIN_WIDTH, int(w["w"]))
        root.geometry(f"{self.expanded_width}x{self.expanded_height}+{w['x']}+{w['y']}")
        root.update_idletasks()
        self.hwnd = _user32.GetAncestor(root.winfo_id(), GA_ROOT)
        self._set_activatable(False)                     # tıklanınca klavyeyi oyundan almaz
        theme.paint_title_bar(root, corners=True)

        # Fork: the window in the program's own look (theme.py): head, conversation, text field.
        px, size = theme.px, int(self.config["font_size"])
        self.body = body = ttk.Frame(root, style="TF.TFrame")
        body.pack(fill="both", expand=True, padx=1, pady=1)

        self.header = header = ttk.Frame(body, style="TF.Rail.TFrame", padding=(px(14), px(7), px(10), px(8)))
        header.pack(fill="x")
        logo = ttk.Label(header, image=theme.emblem(root, px(36)), style="TF.Rail.TLabel")
        logo.pack(side="left", padx=(0, px(10)))
        ttk.Button(header, style="TF.Close.TButton", command=self.hide, takefocus=False).pack(side="right")
        self.collapse_button = ttk.Button(header, style="TF.Shrink.TButton", command=self.shrink,
                                          takefocus=False)
        self.collapse_button.pack(side="right", padx=(px(8), px(4)))
        self.gear = ttk.Button(header, style="TF.Rail.TButton", command=self.open_settings, takefocus=False)
        self.gear.pack(side="right")
        names = ttk.Frame(header, style="TF.Rail.TFrame")
        names.pack(side="left", fill="x")
        title = ttk.Label(names, text="Polyglot", style="TF.Rail.Brand.TLabel")
        title.pack(anchor="w")
        self.status = ttk.Label(names, compound="left", style="TF.Rail.Hint.TLabel")
        self.status.pack(anchor="w")
        header.bind("<Configure>", lambda _e: self._show_gear())
        for widget in (header, names, logo, title, self.status):
            widget.bind("<ButtonPress-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag_move)
            widget.bind("<Double-Button-1>", lambda _e: self.shrink())

        # Küçültülmüş hâl: yalnızca küçük bir düğme (amblem ve ●). Tıklayınca açılır, sürükleyince taşınır.
        self.mini = mini = ttk.Frame(body, style="TF.Rail.TFrame", cursor="hand2", padding=(px(6), px(5)))
        mini_title = ttk.Label(mini, image=theme.emblem(root, px(28)), style="TF.Rail.TLabel")
        mini_title.pack(side="left")
        self.mini_dot = ttk.Label(mini, style="TF.Rail.TLabel")
        self.mini_dot.pack(side="left", padx=(px(6), px(2)))
        for widget in (mini, mini_title, self.mini_dot):
            widget.bind("<ButtonPress-1>", self._drag_start)
            widget.bind("<B1-Motion>", self._drag_move)
            widget.bind("<ButtonRelease-1>", self._mini_release)

        self.bottom = bottom = ttk.Frame(body, style="TF.Rail.TFrame", padding=(px(14), px(10), px(14), px(10)))
        bottom.pack(fill="x", side="bottom")
        # Kanal düğmesi: yazı kutusundan giden mesajın kanalını gösterir, tıklanınca seçtirir.
        self.channel_button = ttk.Button(bottom, style="TF.Rail.TButton", takefocus=False)
        self.channel_button.pack(side="left", padx=(0, px(10)))
        self.channel_button.bind("<ButtonRelease-1>", self._open_channel_menu)
        self.channel_menu = theme.paint_menu(tk.Menu(root, tearoff=0))
        self.channel_var = tk.StringVar(value=saved_channel(self.config))
        self.entry = ttk.Entry(bottom, style="TF.Rail.TEntry", font=(theme.BODY_FONT, size))
        self.entry.pack(fill="x", expand=True)
        # Fork: what to do here lies over the empty field and is never part of its text
        self.hint = ttk.Label(bottom, style="TF.Rail.Hint.TLabel", cursor="xterm")
        self.hint.bind("<Button-1>", self._start_typing)
        self.entry.bind("<Button-1>", self._start_typing)
        self.entry.bind("<FocusOut>", self._stop_typing)
        self.entry.bind("<Escape>", lambda _e: self._leave_typing())
        self.entry.bind("<Return>", self._entry_submit)
        self.entry.bind("<Control-Return>", self._entry_translate_only)
        grip = ttk.Label(bottom, text="◢", style="TF.Grip.TLabel", cursor="size_nw_se")
        grip.place(relx=1.0, rely=1.0, x=px(12), y=px(9), anchor="se")
        grip.bind("<ButtonPress-1>", self._drag_start)
        grip.bind("<B1-Motion>", self._resize)

        self.log = chatlog.ChatLog(body, size)
        self.log.pack(fill="both", expand=True)
        # Fork: one-click actions in the log (download page, update the program, install the addon).
        self.log.on_click("link", lambda: webbrowser.open(updates.RELEASES_URL))
        self.log.on_click("do_update", self.update_now)
        self.log.on_click("do_addon", self.install_addon)
        self._show_channel()
        self._show_hint()
        theme.paint(root, self._show_status)

        self.menu = tk.Menu(root, tearoff=0)
        self.menu.add_command(label=tr(MENU_LABELS[0]), command=self.open_settings)
        self.menu.add_command(label=tr(MENU_LABELS[1]), command=self.open_translate)
        self.menu.add_command(label=tr(MENU_LABELS[2]), command=self.open_welcome)
        self.menu.add_command(label=tr(MENU_LABELS[3]), command=self.install_addon)
        self.menu.add_command(label=tr(MENU_LABELS[4]), command=self.check_now)
        self.menu.add_separator()
        self.menu.add_command(label=tr(MENU_LABELS[6]), command=self._clear)
        self.menu.add_command(label=tr(MENU_LABELS[7]), command=self._save_diagnostic)
        self.menu.add_command(label=tr(MENU_LABELS[8]), command=lambda: os.startfile(CONFIG_PATH))
        self.menu.add_separator()                        # fork: reporting is two clicks away
        self.menu.add_command(label=tr(MENU_LABELS[10]),
                              command=lambda: webbrowser.open(updates.report_url("bug", self.version)))
        self.menu.add_command(label=tr(MENU_LABELS[11]),
                              command=lambda: webbrowser.open(updates.report_url("idea")))
        self.menu.add_separator()
        self.startup_var = tk.BooleanVar(value=startup_enabled())
        self.menu.add_checkbutton(label=tr(MENU_LABELS[13]), variable=self.startup_var, command=self._toggle_startup)
        self.update_var = tk.BooleanVar(value=bool(self.config.get("update_check", True)))
        self.menu.add_checkbutton(label=tr(MENU_LABELS[14]), variable=self.update_var, command=self._toggle_updates)
        self.menu.add_command(label=tr(MENU_LABELS[15]), command=self._create_shortcuts)
        self.menu.add_command(label=tr(MENU_LABELS[16]), command=self.hide)
        self.menu.add_command(label=tr(MENU_LABELS[17]), command=self.quit)
        for widget in (self.log.canvas, header, names, logo, title, self.status, mini, mini_title, self.mini_dot):
            widget.bind("<Button-3>", self._right_click)
        theme.paint_menu(self.menu)

        first_start = not self.config.get("intro_shown")
        if first_start:                                  # tanıtım yalnızca ilk açılışta; sonra kalabalık etmez
            self._write([(tr("Bu pencere arka planda açık kalmalı; çeviriler oyunun içinde görünür.\n"
                             "✕ gizler, — küçültür. Oyunda sohbetteki Masaüstü düğmesi ya da minimap düğmesine sağ "
                             "tık geri çağırır. Yazmak için alttaki kutuya tıklayın; Enter gönderir, Ctrl+Enter "
                             "yalnızca çevirip panoya koyar, Esc vazgeçer."), "note")])

        self._write([self._provider_note()])
        localai.ON_LOAD = lambda: self.events.put(("done", lambda: self._write(
            [(tr("Loading the local AI… (takes a moment after the start)"), "note")])))
        self._start_local_ai()
        threading.Thread(target=self._watch_local_ai, daemon=True, name="local-ai-idle").start()
        if imported_from:
            self._write([(tr("Eski kopyanın ayarları alındı: {}").format(imported_from), "note")])
        self._auto_shortcuts()
        self.hotkey = None
        self.popup = None
        self._start_hotkey(announce=first_start)
        if first_start:
            root.after(800, lambda: self.open_welcome(True))   # fork: the setup, only at the very first start
            self.config["intro_shown"] = True
            try:
                save_config(self.config)
                self._config_mtime = config_mtime()
            except OSError:
                logging.exception("Ayarlar kaydedilemedi")
        self._update_told = ""                           # haber verilen son sürüm (aynısı tekrar yazılmaz)
        self._addon_told = ""                            # fork: addon state that was already said
        self._busy = set()                               # fork: "update" / "addon" while a download runs
        root.after(5000, self._check_updates)
        self.reader = bridge.BridgeReader(
            on_frame=lambda frame: self.events.put(("frame", frame)),
            on_status=lambda found: self.events.put(("status", found)),
            title=self.config["game_window_title"],
        )
        self.reader.start()
        if self.with_game:                               # oyun açılana kadar gizli bekler
            self.hide()
        root.after(40, self._drain)

    # ---- pencere -------------------------------------------------------------------
    def _drag_start(self, event):
        self._drag = (event.x_root, event.y_root, self.root.winfo_x(), self.root.winfo_y(),
                      self.root.winfo_width(), self.root.winfo_height())

    def _drag_move(self, event):
        x0, y0, wx, wy, _w, _h = self._drag
        self.root.geometry(f"+{wx + event.x_root - x0}+{wy + event.y_root - y0}")

    def _resize(self, event):
        x0, y0, _wx, _wy, w, h = self._drag
        self.expanded_height = max(MIN_HEIGHT, h + event.y_root - y0)
        self.root.geometry(f"{max(MIN_WIDTH, w + event.x_root - x0)}x{self.expanded_height}")

    def _mini_release(self, event):
        """Küçük düğmeye tıklandıysa (sürüklenmediyse) pencereyi açar."""
        x0, y0 = self._drag[0], self._drag[1]
        if abs(event.x_root - x0) < 4 and abs(event.y_root - y0) < 4:
            self.toggle_collapse()

    def shrink(self):
        """Fork: "—" puts the window into the taskbar, nothing stays on the screen. The small button on the
        screen is a setting and exists only during the game."""
        if self.config.get("mini_button") and self.game_found:
            self.toggle_collapse()
            return
        self.hide()
        self.taskbar = button = tk.Toplevel(self.root)   # the window itself has no frame and so no taskbar button
        button.withdraw()
        button.title("Polyglot Chat Translator")
        theme.dress(button)
        button.attributes("-alpha", 0.0)                 # never seen: its only job is the button
        button.geometry("1x1")
        button.protocol("WM_DELETE_WINDOW", self.hide)
        button.iconify()

    def _leave_taskbar(self):
        button, self.taskbar = self.taskbar, None
        if button is not None:
            button.destroy()

    def toggle_collapse(self):
        """Pencereyi küçük bir "TF ●" düğmesine küçültür ya da eski boyutuna getirir. Sol üst köşe
        yerinde kalır: düğme başlığın ("PolyglotChatTranslator") olduğu yerde durur. Açılırken pencere ekranın
        sağından taşacaksa sola kaydırılır."""
        x, y = self.root.winfo_x(), self.root.winfo_y()
        if self.collapsed:
            self.mini.pack_forget()
            self.header.pack(fill="x")
            self.bottom.pack(fill="x", side="bottom")
            self.log.pack(fill="both", expand=True)
            screen = self.root.winfo_screenwidth()
            if x < screen:                               # ana ekrandaysa sağdan taşmasın
                x = max(0, min(x, screen - self.expanded_width))
            self.root.geometry(f"{self.expanded_width}x{self.expanded_height}+{x}+{y}")
            self.log.to_end()
        else:
            self.expanded_width, self.expanded_height = self.root.winfo_width(), self.root.winfo_height()
            self.log.pack_forget()
            self.bottom.pack_forget()
            self.header.pack_forget()
            self.mini.pack(fill="both", expand=True)
            self.root.update_idletasks()
            w, h = self.mini.winfo_reqwidth() + 2, self.mini.winfo_reqheight() + 2
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.collapsed = not self.collapsed

    def _set_activatable(self, on: bool):
        """Pencere normalde odak almaz; yalnızca yazı kutusuna tıklanınca klavyeyi alır."""
        style = _user32.GetWindowLongPtrW(self.hwnd, GWL_EXSTYLE)
        style = style & ~WS_EX_NOACTIVATE if on else style | WS_EX_NOACTIVATE
        _user32.SetWindowLongPtrW(self.hwnd, GWL_EXSTYLE, style)

    def _follow_game(self, found: bool):
        """Oyun açılınca görün, kapanınca gizlen. Oyun açıkken ✕ ile gizlenen pencereye dokunulmaz.
        Fork: for every start of the program, not only the one with Windows. Without the game the window is
        open only when the player opened it; a window put away by hand stays away in the next game, too."""
        if not found:
            if self._game_seen and self._game_gone is None:
                self._game_gone = time.monotonic()       # _put_away hides it, unless the game comes back
            return
        self._game_gone = None
        if self._game_seen:
            return
        self._game_seen = True
        if self._show_with_game:
            self._show_with_game = False
            if self.hidden and self.taskbar is None:     # shrunk by hand: it stays in the taskbar
                self.show()

    def _put_away(self):
        """Fork: hides the window once the game has been closed for a few seconds."""
        if self._game_gone is None or time.monotonic() - self._game_gone < GAME_GONE_SECONDS:
            return
        self._game_gone, self._game_seen = None, False
        self._show_with_game = self.with_game or not self.hidden
        if self.hidden or _user32.GetForegroundWindow() == self.hwnd:    # somebody is typing in it right now
            return
        trace.info("the game was closed: window hidden")
        self.hide()

    def _toggle_startup(self):
        want = bool(self.startup_var.get())
        try:
            set_startup(want)
        except OSError:
            logging.exception("Windows başlangıç ayarı değiştirilemedi")
            self.startup_var.set(startup_enabled())
            self._write([(tr("Windows başlangıç ayarı değiştirilemedi."), "error")])
            return
        self._write([(tr("Windows açılınca başlayacak; oyun açılınca pencere görünür.") if want
                      else tr("Windows açılışından kaldırıldı."), "note")])

    def _toggle_updates(self):
        want = bool(self.update_var.get())
        self.config["update_check"] = want
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self._write([(tr("Yeni sürüm çıkınca burada haber verilecek.") if want
                      else tr("Yeni sürüm denetimi kapatıldı."), "note")])
        if want:
            self._check_updates(schedule=False)

    # ---- yeni sürüm ----------------------------------------------------------------
    def _check_updates(self, schedule: bool = True, asked: bool = False):
        """GitHub'daki son sürümü arka planda sorar; daha yeniyse _drain pencereye yazar. Günde bir tekrarlar."""
        if schedule:
            self.root.after(updates.CHECK_EVERY_SECONDS * 1000, self._check_updates)
        if not asked and (not self.config.get("update_check", True) or not self.version):
            return
        self._asked_version = asked

        def work():
            try:
                latest = updates.latest_version()
            except Exception as exc:                     # ağ yok, GitHub yanıt vermedi: sessizce geç
                trace.info("sürüm denetimi yapılamadı: %s", type(exc).__name__)
                if asked:
                    self._say(tr("The version could not be checked. Is the internet reachable?"), "error")
                return
            self.events.put(("update", latest))
            self._look_at_addon(latest, asked)

        threading.Thread(target=work, daemon=True, name="update-check").start()

    def _on_update(self, latest: str):
        asked, self._asked_version = getattr(self, "_asked_version", False), False
        if not updates.is_newer(latest, self.version):
            if asked:
                self._write([(tr("The program is up to date ({}).").format(self.version or latest), "note")])
            return
        if latest == self._update_told and not asked:
            return
        self._update_told = latest
        if updates.test_build():                         # fork: an update must not take the test version away unnoticed
            self._write([(tr("This is a test version. An update replaces it and the test addon with the published "
                             "version."), "note")])
        trace.info("yeni sürüm var: %s (bu: %s)", latest, self.version)
        if updates.installed_by_setup():                 # fork: one click downloads and installs it
            self._write([(tr("New version {} (you have {}). Your settings are kept.").format(latest, self.version), "note"),
                         (tr("▶ Click here to update the program and the game addon now"), "do_update")])
            return
        self._write([(tr("Yeni sürüm var: {} (sizdeki {}). Kurulumu indirip çalıştırın; köprüyü kapatmanız "
                         "gerekmez, ayarlar korunur.").format(latest, self.version), "note"),
                     (tr("İndirme sayfasını açmak için tıklayın"), "link")])

    # ---- fork: update and addon with one click ---------------------------------------
    def _say(self, text: str, tag: str = "note") -> None:
        """Writes a line from any thread."""
        self.events.put(("done", lambda: self._write([(text, tag)])))

    def check_now(self):
        self._write([(tr("Checking for a new version…"), "note")])
        self._check_updates(schedule=False, asked=True)

    def _percent(self, text: str):
        """A progress callback that writes one line per 25 percent."""
        shown = {"mark": -1}

        def progress(pct: int) -> None:
            mark = pct // 25
            if mark != shown["mark"]:
                shown["mark"] = mark
                self._say(tr(text).format(mark * 25))
        return progress

    def update_now(self):
        """Downloads the new setup and starts it. The setup closes this program and starts the new one."""
        if "update" in self._busy:
            return
        self._busy.add("update")
        self._write([(tr("Downloading the new version…"), "note")])

        def work():
            try:
                release = updates.latest_release()
                self._update_addon_too(release)          # fork: one click updates both
                path = updates.download(updates.pick(release, "setup"), os.path.join(DATA_DIR, "update"),
                                        self._percent("Downloading the new version… {} %"))
                self._say(tr("Starting the setup. Windows asks once for permission (if it says \"Windows protected your PC\": More info, then Run anyway); the program restarts by itself."))
                updates.run_setup(path)
            except Exception as exc:
                logging.exception("update failed")
                why = type(exc).__name__                  # the name "exc" is gone when the lambda runs
                self.events.put(("done", lambda: self._write([
                    (tr("The update did not work: {}").format(why), "error"),
                    (tr("İndirme sayfasını açmak için tıklayın"), "link")])))
            finally:
                self._busy.discard("update")

        threading.Thread(target=work, daemon=True, name="update").start()

    def _update_addon_too(self, release: dict) -> None:
        """Fork, part of the update: puts the addon of the same release into every game folder found.
        It never stops the program update; a folder that cannot be written is only reported."""
        try:
            folders = addoninstall.game_folders(self._game_paths())
            if not folders:
                self._say(tr("Game folder not found: the addon was not updated (menu: install the addon)."))
                return
            self._say(tr("Updating the game addon…"))
            path = updates.download(updates.pick(release, "addon"), os.path.join(DATA_DIR, "update"))
            for folder in folders:
                try:
                    addoninstall.install(path, folder)
                    self._say(tr("✔ Addon {} installed in: {}").format(release["version"], folder))
                except OSError:
                    logging.exception("addon install failed: %s", folder)
                    self._say(tr("Could not write to: {} (start the program once as administrator, or use CurseForge)")
                              .format(folder), "error")
            self._addon_told = ""
            self._say(tr("If the game is running: type /reload in the chat, or restart the game if the addon asks for it."))
        except Exception:  # noqa: BLE001 - the program update goes on without the addon
            logging.exception("addon update during program update")
            self._say(tr("The addon could not be updated; the program update goes on."), "error")

    def _game_paths(self) -> list[str]:
        """Hints for where the game is: the running game's program and the folder remembered earlier."""
        hints = [self.config.get("game_folder") or ""]
        try:
            hints.append(bridge.game_exe_path(self.config["game_window_title"]))
        except Exception:
            pass
        return [h for h in hints if h]

    def _look_at_addon(self, latest: str, asked: bool = False) -> None:
        """Background: says once when the addon is missing in the game or older than the newest version."""
        folders = addoninstall.game_folders(self._game_paths())
        if not folders:
            return
        versions = [addoninstall.installed_version(f) for f in folders]
        have = [v for v in versions if v]
        if have and not any(updates.is_newer(latest, v) for v in have):
            return
        if have and updates.test_build() and not asked:  # fork: the addon on test here stays
            return
        state = "missing" if not have else "old:" + latest
        if state == self._addon_told and not asked:
            return
        self._addon_told = state
        line = (tr("The game addon is not installed yet.") if not have else
                tr("The game addon is older ({}) than the newest version ({}).").format(min(have, key=updates.parse), latest))
        self.events.put(("done", lambda: self._write([(line, "note"), (tr("▶ Click here to install the addon now"), "do_addon")])))

    def install_addon(self):
        """Downloads the addon of the newest version and puts it into every game folder found."""
        if "addon" in self._busy:
            return
        folders = addoninstall.game_folders(self._game_paths())
        if not folders:
            from tkinter import filedialog
            self._write([(tr("The game folder was not found. Please choose the folder \"World of Warcraft\"."), "note")])
            chosen = filedialog.askdirectory(parent=self.root, title=tr("Choose the folder \"World of Warcraft\""))
            folders = addoninstall.game_folders([chosen]) if chosen else []
            if not folders:
                if chosen:
                    self._write([(tr("No game version was found in that folder."), "error")])
                return
            self.config["game_folder"] = os.path.dirname(folders[0])
            try:
                save_config(self.config)
                self._config_mtime = config_mtime()
            except OSError:
                logging.exception("Ayarlar kaydedilemedi")
        self._busy.add("addon")
        self._write([(tr("Downloading the game addon…"), "note")])

        def work():
            try:
                release = updates.latest_release()
                path = updates.download(updates.pick(release, "addon"), os.path.join(DATA_DIR, "update"))
                done, failed = [], []
                for folder in folders:
                    try:
                        addoninstall.install(path, folder)
                        done.append(folder)
                    except OSError:
                        logging.exception("addon install failed: %s", folder)
                        failed.append(folder)
                lines = [(tr("✔ Addon {} installed in: {}").format(release["version"], folder), "note") for folder in done]
                if done:
                    lines.append((tr("If the game is running: close it completely and start it again."), "note"))
                    self._addon_told = ""
                lines += [(tr("Could not write to: {} (start the program once as administrator, or use CurseForge)")
                           .format(folder), "error") for folder in failed]
                self.events.put(("done", lambda: self._write(lines)))
            except Exception as exc:
                logging.exception("addon download failed")
                why = type(exc).__name__
                self.events.put(("done", lambda: self._write([
                    (tr("The addon could not be installed: {}").format(why), "error"),
                    (tr("İndirme sayfasını açmak için tıklayın"), "link")])))
            finally:
                self._busy.discard("addon")

        threading.Thread(target=work, daemon=True, name="addon-install").start()

    def _create_shortcuts(self) -> bool:
        """Program kapatılınca yeniden açmak için masaüstüne ve Başlat menüsüne kısayol koyar.
        Klasör taşındıysa yeniden seçmek kısayolu yeni yere günceller."""
        target, arguments, icon = shortcut_target()
        try:
            shortcut.create(target, arguments, ROOT_DIR, icon, "Polyglot Chat Translator")
        except Exception:                                # pencereli exe'de yakalanmayan hata sessizce kaybolur
            logging.exception("Kısayol oluşturulamadı")
            self._write([(tr("Kısayol oluşturulamadı."), "error")])
            return False
        self._remember_shortcuts(target)
        self._write([(tr("Kısayol eklendi: masaüstünde ve Başlat menüsünde Polyglot Chat Translator. "
                         "Programı kapattıktan sonra oradan açabilirsiniz."), "note")])
        return True

    def _remember_shortcuts(self, target: str) -> None:
        """Kısayolun hangi exe için yazıldığını saklar; aynı exe bir daha kendiliğinden yazmaz."""
        self.config[SHORTCUT_KEY] = target
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")

    def _auto_shortcuts(self):
        """İlk açılışta (ya da klasör taşınınca) kısayolları kendiliğinden ekler. Kullanıcı sonra
        silerse aynı exe yeniden eklemez; menüdeki seçenekle her zaman yeniden eklenebilir."""
        if not getattr(sys, "frozen", False):            # kaynaktan çalışırken masaüstüne bir şey konmaz
            return
        if INSTALLED:                                    # kısayolları kurulum programı koydu, kaldırınca siler
            return
        if self.config.get(SHORTCUT_KEY) != shortcut_target()[0]:
            self._create_shortcuts()

    def hide(self):
        self._leave_taskbar()
        self.hidden = True
        _user32.ShowWindow(self.hwnd, SW_HIDE)

    def show(self):
        self._leave_taskbar()
        if self.collapsed and not (self.game_found and self.config.get("mini_button")):
            self.toggle_collapse()                       # fork: the small button is for the game only
        self.hidden = False
        _user32.ShowWindow(self.hwnd, SW_SHOWNOACTIVATE)    # oyunun klavye odağına dokunmaz
        _user32.SetWindowPos(self.hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)

    def quit(self):
        self.reader.stop()
        if self.hotkey:
            self.hotkey.stop()
        fresh = read_config()                            # elle yapılan son düzenlemeyi ezme
        if fresh is not None:
            for key in SETTINGS_KEYS:
                self.config[key] = fresh[key]
        x, y, w, h = self.root.winfo_x(), self.root.winfo_y(), self.root.winfo_width(), self.root.winfo_height()
        if self.collapsed:                               # açık hâlin yeri ve boyutu kaydedilir
            w, h = self.expanded_width, self.expanded_height
        self.config["window"] = {"x": x, "y": y, "w": w, "h": h}
        try:
            save_config(self.config)
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.prefetch_pool.shutdown(wait=False, cancel_futures=True)
        self._push_halt.set()
        self._push_wake.set()
        localai.stop()                                   # fork: llama.cpp ends with the program
        self.root.destroy()

    # ---- günlük --------------------------------------------------------------------
    def _write(self, parts):
        self.log.write(parts)

    # ---- fork: correct a translation by hand; the database keeps it for good ----------
    def _fixable_tags(self, text: str, result: str, target: str, tag: str):
        """Tags of a translated line: right-click on it offers "Correct translation…"."""
        db = getattr(self.translator, "db", None)
        if not (target and result and db is not None and db.key("plain", target, text)):
            return tag
        self._fix_count = getattr(self, "_fix_count", 0) + 1
        name = f"fix{self._fix_count}"
        fixables = self.__dict__.setdefault("_fixables", {})
        fixables[name] = (text, result, target)
        if len(fixables) > 300:                          # lines that scrolled out of the log
            for old in list(fixables)[:100]:
                fixables.pop(old, None)
        return (tag, name)

    def _right_click(self, event):
        """Right-click: on a translated line "Correct translation…", elsewhere the window menu."""
        if event.widget is self.log.canvas:
            for name in self.log.tags_at(event.x, event.y):
                found = getattr(self, "_fixables", {}).get(name)
                if found:
                    return self._fix_menu(event, *found)
        self.menu.tk_popup(event.x_root, event.y_root)

    def _fix_menu(self, event, text: str, result: str, target: str):
        menu = theme.paint_menu(tk.Menu(self.root, tearoff=0))
        menu.add_command(label=tr("Correct translation…"), command=lambda: self._fix(text, result, target))
        menu.add_command(label=tr("Copy translation"), command=lambda: set_clipboard(result))
        menu.tk_popup(event.x_root, event.y_root)
        return "break"                                   # not the window menu as well

    def _fix(self, text: str, result: str, target: str):
        better = popup.ask(self.root, tr("Correct translation"),
                           tr("Original: {}\n\nYour translation (used from now on):").format(text), result)
        if not better or better == result:
            return
        if self.translator.db.fix(target, text, better):
            self.translator.clear_cache()
            self._write([(tr("✔ Saved. \"{}\" is translated as \"{}\" from now on.").format(text, better.strip()), "note")])

    def _clear(self):
        self.log.clear()

    def _save_diagnostic(self):
        hwnd = bridge.find_game_window(self.config["game_window_title"])
        if not hwnd:
            self._write([(tr("Oyun penceresi bulunamadı."), "error")])
            return
        pixels = bridge.Capture().grab(*bridge.client_origin(hwnd))
        if pixels is None:
            self._write([(tr("Ekran görüntüsü alınamadı."), "error")])
            return
        path = os.path.join(DATA_DIR, "tanilama.bmp")
        bridge.save_bmp(path, pixels)
        self._write([(tr("Kaydedildi: {}").format(path), "note")])

    # ---- olaylar -------------------------------------------------------------------
    def _drain(self):
        try:
            while True:
                kind, data = self.events.get_nowait()
                if kind == "status":
                    self.game_found = bool(data)
                    self._show_status()
                    self._follow_game(bool(data))
                elif kind == "frame":
                    self._on_frame(data)
                elif kind == "done":
                    data()
                elif kind == "hotkey":
                    self._on_hotkey()
                elif kind == "update":
                    self._on_update(data)
                elif kind == "quit":                     # kurulum programı kapanmasını istedi
                    trace.info("kurulum programı kapattı")
                    self.quit()
                    return
        except queue.Empty:
            pass
        self._ticks += 1
        if self.taskbar is not None and self.taskbar.state() == "normal":    # fork: its button was clicked
            self.show()
        if self._ticks % 12 == 0 and os.path.exists(SHOW_FLAG):     # Baslat.bat yeniden çalıştırıldı
            try:
                os.remove(SHOW_FLAG)
            except OSError:
                pass
            self.show()
        if self._ticks % 25 == 0:
            self._put_away()
        if self._ticks % 25 == 0 and self.game_found and not self.hidden:
            self._keep_marker_clear()
        if self._ticks % 25 == 0 and config_mtime() != self._config_mtime:    # ayar dosyası düzenlendi
            self._reload_config()
        self.root.after(40, self._drain)

    def _keep_marker_clear(self):
        """Eklenti istekleri oyun penceresinin sol üst köşesinde renkli bir kare olarak gösterir; köprü
        o bölgeyi ekrandan okur. Köprünün penceresi oraya sürüklenirse kareleri göremez ve eklenti
        "masaüstü programı çalışmıyor" der. Pencere o bölgeyi örtüyorsa hemen altına alınır."""
        game = self.reader.hwnd
        if not game or _user32.IsIconic(game) or _user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000:
            return                                       # oyun küçük ya da pencere şu an sürükleniyor
        gx, gy = bridge.client_origin(game)
        rect = wintypes.RECT()
        if not _user32.GetWindowRect(self.hwnd, ctypes.byref(rect)):
            return
        covers = (rect.left < gx + bridge.WIDTH and rect.right > gx and
                  rect.top < gy + bridge.HEIGHT and rect.bottom > gy)
        if not covers:
            return
        top = gy + bridge.HEIGHT + MARKER_GAP
        _user32.SetWindowPos(self.hwnd, None, rect.left, top, 0, 0, SWP_NOSIZE | SWP_NOACTIVATE | SWP_NOZORDER)
        trace.info("pencere kare alanını örtüyordu, aşağı alındı")
        self._write([(tr("Pencere oyunun sol üst köşesini örtüyordu; eklentinin istekleri orada okunduğu "
                         "için biraz aşağı alındı."), "note")])

    def _provider_note(self) -> tuple[str, str]:
        pair = f"{self.config['my_language']} ↔ {self.config['game_language']}"
        if self.translator.uses_llm():
            model = self.config["openai"].get("model")
            if self.translator.offline():
                return tr("Translation ({}): local model ({}), no internet.").format(pair, model), "note"
            return tr("Çeviri ({}): yapay zekâ ({}); yanıt vermezse Google.").format(pair, model), "note"
        if self.config.get("provider") == "openai":
            return tr("Çeviri ({}): Google Translate. Yapay zekâ için Ayarlar'dan anahtar girin.").format(pair), "note"
        return tr("Çeviri ({}): Google Translate.").format(pair), "note"

    def _apply_language(self):
        """Arayüz dili değişince sabit yazıları (başlık, menü, yazı kutusu) yeniler."""
        i18n.set_language(self.config.get("ui_language"))
        self._show_status()
        self._show_gear()
        for index, label in enumerate(MENU_LABELS):
            if label:
                self.menu.entryconfigure(index, label=tr(label))
        self._show_channel()                             # dil ya da "oyuna gönder" ayarı değişmiş olabilir
        self._show_hint()
        if theme.known(self.config.get("theme")) != theme.NAME:
            theme.use(self.config.get("theme"), self.root)

    # ---- fork: the parts of the window that change while it is open ------------------------
    def _show_status(self):
        state = theme.dot(self.root, "good" if self.game_found else "dim")
        self.status.configure(image=state, text="  " + tr("Connected to the game" if self.game_found
                                                         else "Looking for the game"))
        self.mini_dot.configure(image=state)

    def _show_gear(self):
        """The settings button says so when there is room, else it shows a sign."""
        wide = self.header.winfo_width() >= theme.px(WIDE_HEADER)
        self.gear.configure(text=tr("Ayarlar") if wide else "⚙")

    def _show_hint(self):
        """What Enter does, shown over the empty text field while nobody types there."""
        if self.entry.get() or self._asking_name or str(self.root.tk.call("focus")) == str(self.entry):
            self.hint.place_forget()
            return
        self.hint.configure(text=placeholder(self.config))
        self.hint.place(in_=self.entry, x=theme.px(10), rely=0.5, anchor="w", relwidth=1.0, width=-theme.px(20))

    def open_settings(self, page: str = "translator", way: str = ""):
        settings.open_settings(self, page, way)

    def config_saved(self):
        """Ayar penceresinden Kaydet'e basıldı: dosyaya yaz, önbelleği boşalt, durumu göster."""
        try:
            save_config(self.config)
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
            self._write([(tr("Ayarlar kaydedilemedi (config.json yazılamadı)."), "error")])
            return
        self._config_mtime = config_mtime()
        self.translator.clear_cache()
        try:
            self._apply_language()
        except Exception:  # noqa: BLE001 - a label that cannot be redrawn must not stop the save
            logging.exception("apply language")
        if self.config.get("local_pending"):             # fork: Save is the newer decision than the first start
            self.config["local_pending"] = False
            try:
                save_config(self.config)
                self._config_mtime = config_mtime()
            except OSError:
                logging.exception("Ayarlar kaydedilemedi")
        self._write([(tr("Ayarlar kaydedildi."), "note"), self._provider_note()])
        self._start_local_ai()
        self._start_hotkey()

    def _local_choice(self):
        """Fork: hands the saved choices for the built-in local AI to localai (models, graphics memory,
        processor load). "One at a time" is set first: the second model's name carries its graphics memory."""
        level = self.config.get("local_cpu")
        localai.CPU_LEVEL = level if level in localai.CPU_LEVELS else "medium"
        kind = self.config.get("local_gpu_kind")
        localai.GPU_KIND = kind if kind in localai.GPU_KINDS else "auto"
        localai.CARD = str(self.config.get("local_gpu_card") or "")
        localai.GPU_SCALE, localai._speeds[:] = 1.0, []   # a new choice is tried in full again
        localai.OUT_EXCLUSIVE = bool(self.config.get("local_out_on_demand", True)
                                     and self.config.get("local_out_exclusive"))
        localai.select(self.config.get("local_model"), self.config.get("local_gpu_gb"),
                       self.config.get("local_model_out"))

    def _start_local_ai(self):
        """Fork: when the built-in local AI is chosen, start llama.cpp in the background (or stop it)."""
        if self.config.get("local_pending") and self.config.get("service") != "builtin":
            # Fork: the local AI was chosen at the first start; until it is downloaded the old service translates
            self._local_choice()
            if not localai.installed_all():
                if not localai.setup_running():
                    self.local_setup()
                return
            self._use_local()
        if self.config.get("service") != "builtin" or self.config.get("provider") != "openai":
            localai.KEEP = False
            localai.stop()
            return
        self._local_choice()
        self.config["local_pending"] = False
        localai.OUT_ON_DEMAND = bool(self.config.get("local_out_on_demand", True))
        # On demand: the translator asks before every own message whether the second model is loaded
        self.translator.out_ready = localai.out_ready if localai.OUT_ON_DEMAND else None
        # One at a time (only with loading on demand): the second model translates all while it is loaded
        localai.OUT_EXCLUSIVE = bool(localai.OUT_ON_DEMAND and self.config.get("local_out_exclusive"))
        self.translator.chat_moved = localai.chat_moved if localai.OUT_EXCLUSIVE else None
        chat_only = False
        if not localai.installed_all():
            # Fork: fetch what is missing in the background; the AI starts by itself afterwards
            if localai.setup_running():
                self._write([(tr("The local AI is still downloading. It starts by itself when the download is done."), "note")])
            else:
                self.local_setup()
            if not localai.installed():
                return
            chat_only = True                             # the chat model is there: it translates meanwhile
        # Only a character in the game world keeps the AI loaded (enter_world starts it then). Until then
        # it takes no memory; a text typed here loads it for a while (localai.need).
        localai.KEEP = bool(getattr(self, "game_world", None))
        if not localai.KEEP:
            self._write([(tr("The local AI is loaded once your character is in the game world, or when you translate something here."), "note")])
            threading.Thread(target=localai.rest, daemon=True, name="local-ai").start()
            return
        self._write([(tr("Loading the local AI… (takes a moment after the start)"), "note")])

        def work():
            try:
                localai.start(second=False) if chat_only else localai.start()
                message = (tr("✔ Local AI ready.") + " " + tr("It runs on: {}.").format(
                    localai.ON_CARD or tr("the processor")), "note")
                if localai.CARD_MISSING:                 # fork: usually its driver is missing
                    lost = (tr("The chosen graphics card {} was not found. Is its driver installed?").format(localai.CARD), "error")
                    self.events.put(("done", lambda: self._write([lost])))
            except Exception as exc:  # noqa: BLE001
                logging.warning("local AI: %s", exc)
                if not localai.KEEP:                     # the game was closed while it was loading
                    return
                message = (tr("The local AI could not be started: {}").format(tr(str(exc))), "error")
            self.events.put(("done", lambda: self._write([message])))

        threading.Thread(target=work, daemon=True, name="local-ai").start()

    def _watch_local_ai(self):
        """Fork: unloads the local AI when the game is closed, or some minutes after the last text that
        was translated without the game."""
        missing = 0
        while True:
            time.sleep(5)
            try:
                missing = leave_world(self, missing)
                gone = localai.tidy()
                if gone:
                    trace.info("local AI: %s", "second model unloaded (no own message for a while)" if gone == "second"
                               else "unloaded (the game is closed or nothing was translated for a while)")
            except Exception:  # noqa: BLE001 - the watch must go on
                logging.exception("local AI watch")

    def open_translate(self):
        try:
            quicktranslate.open_window(self)
        except Exception:  # noqa: BLE001 - a broken window must never stop the program
            logging.exception("translate window")

    def open_welcome(self, first: bool = False):
        try:
            welcome.open_welcome(self, first)
        except Exception:  # noqa: BLE001 - a broken welcome window must never stop the program
            logging.exception("welcome window")

    def choose_online(self) -> None:
        """Fork, setup: Google Translate, which is the default and needs nothing."""
        if self.config.get("provider") != "google" or self.config.get("local_pending"):
            # the same as choosing it in the settings: the choices for own messages belong to the local AI
            self.config.update(service="google", provider="google", offline=False, local_pending=False,
                               local_model_out="", out_service="", openai_out=None)
            try:
                save_config(self.config)
                self._config_mtime = config_mtime()
            except OSError:
                logging.exception("Ayarlar kaydedilemedi")
            self.translator.clear_cache()
            self._start_local_ai()                       # stops it
        self._write([(tr("All set. Start World of Warcraft; translations appear in the game chat."), "note")])

    def choose_local(self, model: str) -> None:
        """Fork, setup: download the local AI in the background and switch to it when it is there. Where the
        local AI is in use already, only the model changes; graphics memory and own messages stay."""
        self.config["local_model"] = model
        if self.config.get("service") == "builtin" and self.config.get("provider") == "openai":
            self._local_choice()
            self.config["openai"] = localai.settings()
            if localai.OUT_KEY:
                self.config["openai_out"] = localai.settings(True)
            self.translator.clear_cache()
        else:
            self.config["local_gpu_gb"] = DEFAULT_CONFIG["local_gpu_gb"]
            self.config["local_model_out"] = ""
            self.config["local_pending"] = True
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self._start_local_ai()

    def test_models(self, keys: list, on_progress, on_done) -> None:
        """Fork: measures downloaded models in the background (setup and settings). on_progress(number,
        title) and on_done(results) are called in the window's thread; then the chosen model comes back."""
        def later(action):
            self.events.put(("done", action))

        def work():
            results = []
            try:
                results = localai.benchmark(translator.system_prompt("en"), keys=keys, progress=lambda number, title:
                                            later(lambda: on_progress(number, title)))
            except Exception as exc:  # noqa: BLE001 - said in the window instead of waiting forever
                logging.exception("speed test")
                results = [{"key": key, "title": localai.MODELS[key]["title"], "seconds": None, "per_second": None,
                            "error": str(exc) or type(exc).__name__} for key in keys]
            finally:
                later(self._start_local_ai)
                later(lambda: on_done(results))
        threading.Thread(target=work, daemon=True, name="local-ai-bench").start()

    def _use_local(self) -> None:
        """Switches the translation service to the downloaded local AI."""
        self.config.update(service="builtin", provider="openai", openai=localai.settings(), openai_out=None,
                           offline=True, local_pending=False)   # as in the settings: nothing goes to Google then
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self.translator.clear_cache()
        self._write([(tr("From now on the local AI translates, without internet."), "note")])

    def local_setup(self) -> bool:
        """Fork: downloads the local AI in the background. The settings window may be closed meanwhile."""
        shown = {"mark": -1}

        def progress(step, pct):
            mark = pct // 10                               # one line per ten percent of the model
            if step != "model" or mark == shown["mark"]:
                return
            shown["mark"] = mark
            line = (tr("Downloading the language model… {} %").format(mark * 10), "note")
            self.events.put(("done", lambda: self._write([line])))

        def done(error):
            self.events.put(("done", lambda: self._local_setup_done(error)))

        if not localai.setup_start(progress, done):
            return False
        self._write([(tr("Downloading the local AI in the background (about {} MB). You can keep playing; it starts by itself.")
                      .format(localai.missing_mb()), "note")])
        return True

    def _local_setup_done(self, error: str) -> None:
        if error:
            self._write([(tr("Setup failed: {}").format(tr(error)), "error"),
                         (tr("Try again: Settings > Translator > Set up local AI. The download continues where it stopped."), "note")])
            return
        self._write([(tr("✔ Local AI downloaded."), "note")])
        if self.config.get("local_pending"):
            self._start_local_ai()
            return
        chosen = (localai.MODEL_KEY, localai.OUT_KEY or "")
        saved = (self.config.get("local_model") or localai.MODEL_KEY, self.config.get("local_model_out") or "")
        if self.config.get("service") == "builtin" and self.config.get("provider") == "openai" and chosen == saved:
            self._start_local_ai()
        else:
            self._write([(tr("To use it: Settings > Translator > AI on this PC, then Save."), "note")])

    def _reload_config(self):
        """config.json elle düzenlenince köprüyü yeniden başlatmaya gerek kalmadan yeni ayarları alır."""
        self._config_mtime = config_mtime()
        fresh = read_config()
        if fresh is None:
            self._write([(tr("config.json okunamadı (yazım hatası olabilir); eski ayarlar kullanılıyor."), "error")])
            return
        for key in SETTINGS_KEYS:
            self.config[key] = fresh[key]
        self.update_var.set(bool(self.config.get("update_check", True)))
        self.translator.clear_cache()
        self._apply_language()
        self._write([(tr("Ayarlar yeniden yüklendi."), "note"), self._provider_note()])
        self._start_hotkey()

    # ---- oyun dışı çeviri ------------------------------------------------------------
    def _start_hotkey(self, announce: bool = False):
        """Ayardaki kısayolu kaydeder (değiştiyse eskisini bırakır). Başka bir program kullanıyorsa söyler."""
        combo = self.config.get("hotkey") or ""
        if self.hotkey and self.hotkey.combo == combo and self.hotkey.registered:
            return
        if self.hotkey:
            self.hotkey.stop()
            self.hotkey.join(1.0)
            self.hotkey = None
        if not combo:
            return
        self.hotkey = hotkey.start(combo, lambda: self.events.put(("hotkey", None)))
        if not self.hotkey.registered:
            self._write([(tr("{} kısayolu başka bir program tarafından kullanılıyor; Ayarlar'dan başka bir "
                             "kısayol seçin.").format(hotkey.label(combo)), "error")])
        elif announce:
            self._write([(tr("Oyun dışında da çevirir: herhangi bir programda metni seçip {} tuşlarına basın.")
                          .format(hotkey.label(combo)), "note")])

    def _on_hotkey(self):
        """Kısayola basıldı: öndeki programda seçili metni alır, çevirir ve küçük pencerede gösterir.
        Oyun öndeyse hiçbir şey yapmaz (oyunun içinde eklenti çevirir)."""
        window = _user32.GetAncestor(_user32.GetForegroundWindow(), GA_ROOT)
        game = self.reader.hwnd or bridge.find_game_window(self.config["game_window_title"])
        if not window or window == game:
            trace.info("günlük çeviri: oyun önde, yok sayıldı")
            return
        own = window == self.hwnd or (self.popup is not None and self.popup.winfo_exists()
                                      and window == _user32.GetAncestor(self.popup.winfo_id(), GA_ROOT))
        if own:
            return
        my, other = self.config["my_language"], self.config["game_language"]

        def work():
            with self.delivery_lock:
                previous = get_clipboard()
                copied = bridge.copy_selection(window)
                text = get_clipboard() if copied else None
                if copied and previous is not None:
                    set_clipboard(previous)              # seçilen metin panoda kalmasın
            text = (text or "").strip()
            if not text:
                trace.info("günlük çeviri: %s", "seçili metin yok" if not copied else "boş")
                self.events.put(("done", lambda: self._show_popup(
                    "", "", tr("Önce bir metin seçin, sonra kısayola basın."), window)))
                return
            text = text[:EVERYDAY_MAX_CHARS]
            result = error = None
            try:
                result = self.translator.translate_either(text, my, other)
            except TranslationError as exc:
                error = str(exc)
            if self.translator.last_fallback:
                trace.info("yapay zekâ servisi hatası, Google'a dönüldü: %s", self.translator.last_fallback[:150])
                self.translator.last_fallback = ""
            trace.info("günlük çeviri: %s", "tamam" if result else "hata")
            self.events.put(("done", lambda: self._show_popup(text, result or "", error or "", window)))

        self._submit(work)

    def _show_popup(self, original: str, result: str, error: str, window: int):
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.destroy()

        def copy(line: str):
            set_clipboard(line)

        def replace(line: str):
            def work():
                with self.delivery_lock:
                    set_clipboard(line)
                    pasted = bridge.paste_into(window)
                trace.info("günlük çeviri yerine yaz: %s", "tamam" if pasted else "olmadı (" + bridge.last_failure + ")")
                if not pasted:
                    self.events.put(("done", lambda: self._write(
                        [(tr("Yerine yazılamadı; çeviri panoda, Ctrl+V ile yapıştırın."), "error")])))
            self._submit(work)

        can_replace = bool(original) and bool(window) and _user32.IsWindow(window)
        self.popup = popup.show(self.root, original, result, error, copy, replace if can_replace else None)

    def _entry_translate_only(self, _event):
        """Yazı kutusunda Ctrl+Enter: oyuna göndermeden çevirir, sonucu panoya koyar."""
        text = self.entry.get().strip()
        if self._asking_name:                            # "Kime?" sorusunda Ctrl+Enter de adı kaydeder
            return self._recipient_entered(text)
        if not text:
            return "break"
        self.entry.delete(0, "end")
        my, other = self.config["my_language"], self.config["game_language"]
        target, rp = self.config.get("translate_only_target") or "", bool(self.config.get("translate_only_rp"))

        def work():
            result = error = None
            try:
                if rp:                                   # fork: in character, in the chosen language
                    result = self.translator.roleplay(text, target or my, getattr(self, "rp_game", ""))
                elif target:
                    result = self.translator.translate(text, target)
                else:
                    result = self.translator.translate_either(text, my, other)
            except TranslationError as exc:
                error = str(exc)
            self.translator.last_fallback = ""
            copied = bool(result) and set_clipboard(result)
            # fork: without a chosen language the translator picks the direction and does not say which
            kind = "typed" if not target and not rp else "outgoing" if (target or my) != my else \
                "own" if rp else "incoming"
            parts = [(tr("[çeviri] sen"), "meta"), (text, ("original", kind))]
            if error:
                parts.append((tr("Çeviri yapılamadı: ") + error, "error"))
            else:
                parts.append((result, kind))
                if rp and not (self.config.get("rp_last_profile") or self.config.get("rp_custom")):
                    parts.append((tr("Your character is not known yet: write one RP message in the game, "
                                     "then it is remembered."), "note"))
                parts.append((tr("✔ panoda (Ctrl+V ile yapıştırın)") if copied
                              else tr("Panoya kopyalanamadı; elle kopyalayın."), "note" if copied else "error"))
            self.events.put(("done", lambda: self._write(parts)))

        self._submit(work)
        return "break"                                   # Enter'ın oyuna gönderme işi çalışmasın

    def _on_frame(self, frame: bridge.Frame):
        enter_world(self)
        my, game = self.config["my_language"], self.config["game_language"]
        trace.info("kare tür=%d sıra=%d uzunluk=%d", frame.kind, frame.seq, len(frame.text))
        if frame.kind == bridge.KIND_READY and frame.text == "chat":   # fork: chat box open for an own message
            self._chat_ready.set()
        elif frame.kind == bridge.KIND_READY:            # fork: the addon holds the keyboard for a pushed text
            self._no_enter = True
            self._push_ready.set()
        elif frame.kind == bridge.KIND_HOLD:             # fork: the player is typing, the addon waits longer
            seconds = float(frame.text) if frame.text.isdigit() else 0.0
            self._own_hold = time.monotonic() + seconds + HOLD_LEAD
        elif frame.kind == bridge.KIND_PING:
            self._write([(tr("✔ Oyun bağlantısı çalışıyor."), "note")])
            self._push(PUSH_MARK.format(0, "hello"))     # fork: tells the addon that this program pushes
        elif frame.kind == bridge.KIND_APP_TOGGLE:
            command = frame.text.strip()
            if command == "settings":                    # oyundaki "Çeviri servisi" düğmesi
                self.show()
                self.open_settings()
                return
            want = {"show": True, "hide": False}.get(command, self.hidden)
            self.show() if want else self.hide()
        elif frame.kind == bridge.KIND_INCOMING:
            label, author, text = (frame.text.split("\n", 2) + ["", ""])[:3]
            self._translate(text, my, f"[{label}] {author}".strip(), "incoming")
        elif frame.kind == bridge.KIND_OUTGOING:
            label, text = (frame.text.split("\n", 1) + [""])[:2]
            self._translate(text, game, f"[{label}] " + tr("sen"), "clipboard")
        elif frame.kind == bridge.KIND_OUTGOING_AUTO:
            label, prefix, text = (frame.text.split("\n", 2) + ["", ""])[:3]
            now, key = time.monotonic(), prefix + "\n" + text
            if label.startswith(RETRY_MARK):            # eklenti yanıt alamayınca kareyi yineledi
                label = label[len(RETRY_MARK):]
                last = self._last_auto
                if last and last[0] == key and now - last[1] < RETRY_KEEP_SECONDS:
                    trace.info("yinelenen kare atlandı (mesaj zaten alınmıştı)")
                    return
            self._last_auto = (key, now)
            self._translate(text, game, f"[{label}] " + tr("sen"), "auto", prefix=prefix)
        elif frame.kind == bridge.KIND_PREFETCH:           # fork: translate ahead, the addon fetches later
            meta, text = (frame.text.split("\n", 1) + [""])[:2]
            line = meta.split("|", 1)[0] if "|" in meta else ""    # fork: the addon's line number (push)
            self._prefetch(text.strip(), my, line if line.isdigit() else "")
        elif frame.kind == bridge.KIND_OUTGOING_TO:
            # Fork: hedef dil karede yazar (fısıltıda oyuncunun dili). Gerisi KIND_OUTGOING_AUTO gibidir.
            to, label, prefix, text = (frame.text.split("\n", 3) + ["", "", ""])[:4]
            fix = to.startswith(FIX_TARGET)              # fork: spelling check of a message in my language
            rp = to.startswith(RP_TARGET)                # fork: RP mode, rewritten in character
            if rp:                                       # fork: "rp:de:Orc:WARRIOR:m" (race, class, sex)
                self.rp_game = ":".join(to.split(":")[2:5])
                remember_rp(self, "rp_last_game", self.rp_game)
            if fix or rp:
                to = translator.language_code(to.split(":")[1]) or my
            else:
                to = translator.language_code(to) or game
            now, key = time.monotonic(), to + "\n" + prefix + "\n" + text
            if label.startswith(RETRY_MARK):
                label = label[len(RETRY_MARK):]
                last = self._last_auto
                if last and last[0] == key and now - last[1] < RETRY_KEEP_SECONDS:
                    trace.info("yinelenen kare atlandı (mesaj zaten alınmıştı)")
                    return
            self._last_auto = (key, now)
            mode = "fix-auto" if fix else "rp-auto" if rp else "auto"
            self._translate(text, to, f"[{label}] " + tr("sen"), mode, prefix=prefix, outgoing=True)
        elif frame.kind == bridge.KIND_TYPE:
            self._type_ready_line(frame.text.strip())
        elif frame.kind == bridge.KIND_LANGS:
            self._apply_game_languages(frame.text)
        elif frame.kind == bridge.KIND_RP_PROFILE:       # fork: the character from Total RP 3
            whole = rp_profile_part(self.__dict__.setdefault("_rp_parts", {}), frame.text)
            if whole is not None:
                self.translator.rp_profile = whole
                remember_rp(self, "rp_last_profile", whole)
                trace.info("RP profile from Total RP 3: %d characters", len(whole))
        elif frame.kind == bridge.KIND_PART:
            whole = self._collect_part(frame.text)
            if whole is not None:
                self._on_frame(bridge.Frame(bridge.KIND_REQUEST, frame.seq, whole))
        elif frame.kind == bridge.KIND_CANCEL:           # fork
            self._cancel_requests(frame.text.split())
        elif frame.kind == bridge.KIND_REQUEST:
            request_id, target, meta, text = (frame.text.split("\n", 3) + ["", "", ""])[:4]
            # Eklenti yanıt alamayınca isteğin karesini bir kez daha gösterir (etiketin başında RETRY_MARK).
            # İlk kare alındıysa bu ikincisi atlanır: çeviri iki kez yapıştırılmaz.
            now, key = time.monotonic(), (request_id, target, text)
            recent = self._recent_requests
            for old in [k for k, at in recent.items() if now - at > RETRY_KEEP_SECONDS]:
                del recent[old]
            if meta.startswith(RETRY_MARK):
                meta = meta[len(RETRY_MARK):]
                if key in recent:
                    trace.info("yinelenen istek atlandı (istek zaten alınmıştı)")
                    return
            recent[key] = now
            if request_id.endswith(LANGS_FLAG):          # dilleri seçen eklenti: iki dil de yazılsın
                request_id = f"{request_id}:{my}>{game}"   # (yanlışsa dilleri yeniden gönderir)
            elif target in (LANGUAGE_TARGET, QUEST_TARGET):  # yeni eklenti: yanıtta "kendi dilim" de yazılsın
                request_id = f"{request_id}:{my}"        # ([TR] yerine [RU] gibi etiket için; eskisi "my" yollar)
            if target == QUEST_TARGET:
                self._translate(text, my, meta, "quest", request_id)
                return
            if meta == "[ping]":                         # eklenti "çalışıyor musun" diye soruyor: çevirmeden yanıtla
                request_id = with_source(request_id, FORK_MARK)   # fork: bu programın yeni kareleri tanıdığını bildirir
                started = time.monotonic()
                self._submit(lambda: self._return_to_game(request_id, "ok cancel", started))
                return
            if target.startswith(TO_TARGET):             # fork: açıkça yazılan hedef dil ("to:da")
                to = translator.language_code(target[len(TO_TARGET):]) or game
                self._translate(text, to, meta, "return", request_id, outgoing=True)
                return
            # Fork: kendi dilime çevrilen mesajın algılanan dili de yanıta yazılır ("@ru")
            if target == "game":
                self._translate(text, game, meta, "return", request_id)
            else:
                self._translate(text, my, meta, "detect-auto" if target == AUTO_TARGET else "detect", request_id)

    def _prefetch(self, text: str, target: str, line: str = ""):
        """Fork: translates an incoming line ahead. With the addon's line number the translation is then
        delivered on its own (push); without one the addon's later request is answered from the cache."""
        key = (text, target)
        if not text or (key in self._inflight and not line):
            return
        done = self._inflight.get(key)
        if done is None:
            done = self._inflight[key] = threading.Event()
        trace.info("ön çeviri başladı (%s)", target)

        def work():
            started = time.monotonic()
            try:
                result, source = self.translator.translate_detect(text, target)
                trace.info("ön çeviri: tamam, %.2f sn", time.monotonic() - started)
                if line:
                    same = (source and translator.same_language(source, target)) or \
                        " ".join(result.split()).casefold() == " ".join(text.split()).casefold()
                    if same:
                        trace.info("push: satır %s zaten %s, gönderilmedi", line, target)
                    else:
                        self._push(PUSH_MARK.format(line, source or "") + " ".join(result.split()))
            except Exception as exc:  # noqa: BLE001 - the line keeps its link in the game
                trace.info("ön çeviri: hata: %s", str(exc)[:150])
            finally:
                done.set()
                threading.Timer(60, lambda: self._inflight.pop(key, None)).start()

        self.prefetch_pool.submit(work)

    def _push(self, payload: str):
        """Fork: queues a text for delivery to the addon (see _push_loop)."""
        self._push_items.append((payload, time.monotonic()))
        self._push_wake.set()

    def _push_loop(self):
        """Fork: delivers queued texts. Each try: put the text on the clipboard, press the addon's key, wait
        for its "ready" frame, paste, restore the clipboard. When the game is not in front, the player
        holds a modifier key or is typing (no "ready" frame), it is tried again a little later."""
        while not self._push_halt.is_set():
            self._push_wake.wait()
            if self._push_halt.is_set():
                return
            now = time.monotonic()
            self._push_items[:] = [item for item in self._push_items if now - item[1] <= PUSH_KEEP_SECONDS]
            if not self._push_items:
                self._push_wake.clear()
                continue
            batch = self._push_items[:PUSH_BATCH]
            if self._push_once("".join(text for text, _at in batch)):
                del self._push_items[:len(batch)]
                trace.info("push: %d satır oyuna yazıldı", len(batch))
            else:
                trace.info("push: olmadı (%s), yeniden denenecek", bridge.last_failure)
                self._push_halt.wait(PUSH_RETRY_SECONDS)

    def _push_once(self, text: str) -> bool:
        hwnd = self.reader.hwnd
        with self.delivery_lock:
            self._push_ready.clear()
            if not bridge.press_push_key(hwnd):
                return False
            if not self._push_ready.wait(PUSH_READY_SECONDS):
                bridge.last_failure = "eklenti hazır değil"
                return False
            previous = get_clipboard()
            if not set_clipboard(text):
                bridge.last_failure = "pano"
                return False
            pasted = bridge.paste_only(hwnd)
            time.sleep(0.15)                             # the game reads the clipboard
            set_clipboard(previous if previous is not None else "")
            return pasted

    def _apply_game_languages(self, text: str):
        """Eklentide seçilen diller ("benim dilim\noyun dili"). Diller oyundan seçilir: ayar buna göre
        düzeltilip kaydedilir, ayar penceresindeki dil kutuları bu oturumda kilitlenir."""
        my, game, wait, per, most, asks = (text.split("\n") + ["", "", "", "", "", ""])[:6]
        self.asks_first = asks == "1"                    # fork: see _open_chat
        if bool(self.config.get("addon_asks_first", False)) != self.asks_first:   # remembered for the next start
            self.config["addon_asks_first"] = self.asks_first
            try:
                save_config(self.config)
            except OSError:
                trace.exception("config not saved")
        self.own_wait = float(wait) if wait.isdigit() else 0.0      # fork: see OWN_MARGIN
        # A longer message gets more time: one second per `per` bytes, at most `most` (see _own_limit).
        self.own_per = float(per) if per.isdigit() and int(per) > 0 else 0.0
        self.own_max = float(most) if most.isdigit() else 0.0
        if my not in translator.LANGUAGE_NAMES or game not in translator.LANGUAGE_NAMES:
            trace.info("oyundan gelen diller tanınmadı: %r", text[:40])
            return
        self.languages_from_game = True
        if (my, game) == (self.config["my_language"], self.config["game_language"]):
            return
        self.config["my_language"], self.config["game_language"] = my, game
        trace.info("diller oyundan: %s > %s", my, game)
        try:
            save_config(self.config)
            self._config_mtime = config_mtime()
        except OSError:
            logging.exception("Ayarlar kaydedilemedi")
        self._write([(tr("Diller oyundaki eklentiden alındı."), "note"), self._provider_note()])
        self._show_hint()
        # Fork: a language was just chosen, so an own message is about to come: load the model for own
        # messages now and let it read its instruction, instead of when the message is already waiting.
        threading.Thread(target=self.translator.warm, args=(game,), daemon=True, name="warm").start()

    def _collect_part(self, text: str) -> str | None:
        """Parçalı isteğin bir parçasını saklar; hepsi gelince birleşik isteği döndürür."""
        request_id, index, total, piece = (text.split("\n", 3) + ["", "", ""])[:4]
        try:
            index, total = int(index), int(total)
        except ValueError:
            return None
        if not 1 <= index <= total <= 64:
            return None
        now = time.monotonic()
        for key in [k for k, v in self._parts.items() if now - v["at"] > PART_KEEP_SECONDS]:
            del self._parts[key]
        entry = self._parts.get(request_id)
        if entry is None or entry["total"] != total:
            entry = self._parts[request_id] = {"total": total, "pieces": {}, "at": now}
        entry["pieces"][index] = piece
        entry["at"] = now
        if len(entry["pieces"]) < total:
            return None
        del self._parts[request_id]
        return "".join(entry["pieces"][i] for i in range(1, total + 1))

    def _translate(self, text: str, target: str, meta: str, mode: str, request_id: str = "", prefix: str = "",
                   outgoing: bool | None = None):
        """mode: incoming (yalnızca burada göster) · clipboard (panoya koy) · auto (sohbet kutusuna
        yapıştırıp gönder) · manual (bu pencereden yazıldı) · return (çeviriyi eklentiye geri yaz) ·
        detect (return gibi; mesajın algılanan dili de yanıta yazılır: "@ru") ·
        quest (görev metni: paragraflar korunur, eklentiye geri yazılır)."""
        text = text.strip()
        if not text:
            return
        started = time.monotonic()
        if outgoing is None:
            outgoing = target == self.config["game_language"]
        if mode in ("auto", "fix-auto", "rp-auto"):      # fork: this message's time limit, as the addon counts it
            self.own_now = self._own_limit(prefix + "\n" + text)
            self.translator.own_budget = max(0.0, self.own_now - OWN_MARGIN - 1.0)
        else:
            self.translator.own_budget = 0.0

        def work():
            nonlocal request_id
            result = error = delivery = None
            try:
                if mode == "quest":
                    result = self.translator.translate_quest(text, target)
                elif mode == "fix-auto":
                    result = self.translator.correct(text, target)
                elif mode == "rp-auto":
                    result = self.translator.roleplay(text, target, getattr(self, "rp_game", ""))
                elif mode in ("detect", "detect-auto"):
                    pending = self._inflight.get((text, target))
                    if pending is not None and not pending.wait(PREFETCH_WAIT_SECONDS) and mode == "detect-auto":
                        # fork: the prefetch is still running; tell the addon to fetch again later
                        trace.info("ön çeviri sürüyor: eklenti sonra yeniden soracak")
                        self._return_to_game(with_source(request_id, "wait"), "…", time.monotonic())
                        return
                    result, source = self.translator.translate_detect(text, target)
                    request_id = with_source(request_id, source)
                elif outgoing and self.config.get("openai_out"):
                    result = self.translator.translate(text, target, outgoing=True)   # fork: second model
                else:
                    result = self.translator.translate(text, target)
            except TranslationError as exc:
                error = str(exc)
            except Exception as exc:  # beklenmeyen hata pencereyi düşürmesin
                logging.exception("Çeviri hatası")
                error = repr(exc)
            trace.info("çeviri (%s, %s): %s, %.2f sn", mode, target,
                       "tamam" if result else "hata: " + str(error)[:150], time.monotonic() - started)
            if getattr(self.translator, "out_failed", "") or localai.out_note():   # fork: second model left out
                short = not getattr(self.translator, "out_failed", "")
                self.translator.out_failed = ""
                trace.info("local AI: second model %s, first model answered",
                           "not loaded (too little free memory)" if short else "too slow or failed")
                note = (tr("Too little free memory for the model for your own messages. The chat model answers instead. Choose a smaller one in the settings.")
                        if short else
                        tr("The model for your own messages took too long. The chat model answered instead. Choose a smaller one in the settings."))
                self.events.put(("done", lambda: self._write([(note, "error")])))
            if self.translator.last_fallback:             # yapay zekâ servisi çalışmadı, Google kullanıldı
                reason = self.translator.last_fallback[:150]
                self.translator.last_fallback = ""
                trace.info("yapay zekâ servisi hatası, Google'a dönüldü: %s", reason)
                self.events.put(("done", lambda: self._write(
                    [(tr("Yapay zekâ servisi yanıt vermedi, Google kullanıldı: ") + reason, "error")])))
            if mode in ("return", "detect", "detect-auto"):
                answer = result if result else tr("(çeviri yapılamadı: {})").format(error[:120])
                delivery = self._return_to_game(request_id, answer, started)
            elif mode == "quest":
                answer = quest_line(result) if result else tr("(çeviri yapılamadı: {})").format(error[:120])
                delivery = self._return_to_game(request_id, answer, started, QUEST_RETURN_MAX_SECONDS)
            elif result and mode != "incoming":
                delivery = self._deliver(result, "auto" if mode in ("fix-auto", "rp-auto") else mode, started, prefix)
            plain = target if mode not in ("quest", "fix-auto", "rp-auto") else ""   # fork: can be corrected
            kind = "outgoing" if outgoing else "incoming"      # fork: which side is the player's own language
            if mode in ("fix-auto", "rp-auto") and target == self.config["my_language"]:
                kind = "own"
            self.events.put(("done", lambda: self._show(text, result, error, meta, kind, delivery, plain)))

        self._submit(work)

    def _callback_error(self, kind, value, traceback_) -> None:
        logging.error("window callback", exc_info=(kind, value, traceback_))
        try:
            trace.info("HATA (pencere): %r", value)
            self._write([(tr("Something went wrong in the program: ") + repr(value), "error")])
        except Exception:  # noqa: BLE001 - the window is not built yet or already gone
            pass

    def _submit(self, work):
        """İşi arka planda çalıştırır; beklenmeyen hata sessizce kaybolmaz, günlüğe ve pencereye yazılır."""
        def guarded():
            try:
                work()
            except Exception as exc:
                logging.exception("Arka plan işi başarısız")
                trace.info("HATA: %r", exc)
                line = (tr("Köprü hatası: ") + repr(exc), "error")   # fork: exc is gone when the lambda runs
                self.events.put(("done", lambda: self._write([line])))

        self.pool.submit(guarded)

    def _own_limit(self, body: str) -> float:
        """Fork: seconds the addon waits for this own message. Both sides compute it from the message,
        so the program never types after the addon has given up. 0 with the original addon."""
        wait, per = getattr(self, "own_wait", 0.0), getattr(self, "own_per", 0.0)
        if not wait or not per:
            return wait
        return min(getattr(self, "own_max", 0.0) or wait, wait + len(body.encode("utf-8")) // per)

    def _type_line(self, line: str, started: float) -> bool:
        """Satırı oyunun sohbet kutusuna yazıp gönderir (kilit altında çağrılır). Olmazsa False."""
        if len(line.encode("utf-8")) > CHAT_BYTE_LIMIT or not set_clipboard(line):
            return False
        time.sleep(max(0.0, AUTO_MIN_SECONDS - (time.monotonic() - started)))   # sohbet kutusu kapansın
        limit = getattr(self, "own_now", 0.0) or getattr(self, "own_wait", 0.0)
        until = started + max(AUTO_MAX_SECONDS, limit - OWN_MARGIN)
        if getattr(self, "asks_first", False):
            # Fork: never type into a box the player is using. The addon opens the chat box and says so;
            # while the player types it stays silent and this is tried again, until the addon gives up.
            typed = False
            while not typed and time.monotonic() <= max(until, self._own_hold):
                typed = self._open_chat() and bridge.paste_and_enter(self.reader.hwnd)
                if not typed:
                    time.sleep(SEND_RETRY_SECONDS)
                    set_clipboard(line)                  # the player may have copied something meanwhile
            trace.info("sohbete yaz: %s", "tamam" if typed else "olmadı (" + bridge.last_failure + ")")
            time.sleep(0.15)
            return typed
        if time.monotonic() > until:
            return False
        typed = bridge.type_into_chat(self.reader.hwnd)
        trace.info("sohbete yaz: %s", "tamam" if typed else "olmadı (" + bridge.last_failure + ")")
        time.sleep(0.15)                                 # oyun panoyu okusun
        return typed

    def _open_chat(self) -> bool:
        """Fork: asks the addon to open an empty chat box. False while the player is typing."""
        self._chat_ready.clear()
        if not bridge.press_send_key(self.reader.hwnd):
            return False
        if not self._chat_ready.wait(SEND_READY_SECONDS):
            bridge.last_failure = "oyuncu yazıyor"
            return False
        return True

    def _chat_lines(self, head: str, text: str) -> list[str]:
        """Fork: the game sends at most CHAT_BYTE_LIMIT bytes per line. A longer translation becomes several
        lines, each with the channel command in front. Only with an addon that is asked before each line
        (asks_first); the original addon would translate the second line again."""
        line = head + text
        if len(line.encode("utf-8")) <= CHAT_BYTE_LIMIT or not getattr(self, "asks_first", False):
            return [line]
        return [head + part for part in split_chat(text, CHAT_BYTE_LIMIT - len(head.encode("utf-8")))]

    def _deliver(self, result: str, mode: str, started: float, prefix: str = "") -> str:
        """Giden çeviriyi oyuna ulaştırır (iş parçacığında çalışır). Dönen: sent · clipboard · failed."""
        with self.delivery_lock:
            lines = []
            if mode == "auto":
                # Kanalı oyunun kendi komutu seçer: "/1 Hello". Eklenti bu mesajı bekliyor, dokunmaz.
                lines = self._chat_lines(prefix + " " if prefix else "", result)
            elif mode == "manual" and self.config.get("window_auto_send"):
                # Eklenti bu mesajı beklemiyor: işaret, "çevirme, olduğu gibi gönder" demektir.
                lines = self._chat_lines((prefix + " " if prefix else "") + RAW_MARK, result)
            sent = bool(lines)
            for number, line in enumerate(lines):
                # fork: each further part gets its own time to be typed
                if not self._type_line(line, started if number == 0 else time.monotonic()):
                    sent = False
                    if number:
                        result = " ".join(lines[number:])   # what is left goes to the clipboard
                    break
                if len(lines) > 1:
                    trace.info("teil %d von %d gesendet", number + 1, len(lines))
            if not set_clipboard(result):
                return "sent" if sent else "failed"
            if sent:
                return "sent"
        if self.config.get("sound"):
            winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
        return "clipboard"

    def _type_ready_line(self, line: str):
        """Hazır mesaj: çeviri yok, satır doğrudan oyunun sohbetine yazılır."""
        if not line:
            return
        started = time.monotonic()

        def work():
            with self.delivery_lock:
                previous = get_clipboard()
                sent = self._type_line(line, started)
                if sent and previous is not None:
                    set_clipboard(previous)              # başarısızsa satır panoda kalır
            note = tr("✔ gönderildi" if sent else "Oyuna yazılamadı; panoda — oyunda Enter, Ctrl+V, Enter")
            self.events.put(("done", lambda: self._write([(tr("[hazır mesaj]"), "meta"), (line, "outgoing"),
                                                          (note, "note" if sent else "error")])))

        self._submit(work)

    def _cancel_requests(self, numbers: list[str]):
        """Fork: the addon gave these requests up (a fight started, Esc, a text box was clicked): its box no
        longer waits. The translation is still shown in this window, but no key is sent to the game."""
        now = time.monotonic()
        for old in [n for n, at in self._cancelled.items() if now - at > CANCEL_KEEP_SECONDS]:
            del self._cancelled[old]
        for number in numbers:
            self._cancelled[number] = now
            self._parts.pop(number, None)
        trace.info("request cancelled by the addon: %s", " ".join(numbers))

    def _is_cancelled(self, request_id: str, started: float) -> bool:
        """Did the cancel come after the request started? (Numbers begin again after a /reload.)"""
        at = self._cancelled.get(re.match(r"\d*", request_id).group())
        return at is not None and at >= started

    def _return_to_game(self, request_id: str, answer: str, started: float,
                        max_seconds: float = RETURN_MAX_SECONDS) -> str:
        """Çeviriyi eklentinin alıcı kutusuna yapıştırır, sonra panoyu eski haline getirir.
        Dönen: returned · overlay (oyuna yazılamadı, bu pencerede gösterilecek) · cancelled (fork: the
        addon gave up; the window does not open by itself)."""
        line = " ".join(answer.split())
        with self.delivery_lock:
            if self._is_cancelled(request_id, started):
                return "cancelled"
            previous = get_clipboard()
            if not set_clipboard(f"[[TF:{request_id}]]{line}"):
                return "overlay"
            time.sleep(max(0.0, RETURN_MIN_SECONDS - (time.monotonic() - started)))
            on_time = time.monotonic() - started <= max_seconds
            paste = bridge.paste_replace if self._no_enter else bridge.paste_and_enter
            returned = on_time and paste(self.reader.hwnd, lambda: not self._is_cancelled(request_id, started))
            trace.info("oyuna geri yaz: %s", "tamam" if returned else
                       "olmadı (" + (bridge.last_failure if on_time else "çeviri geç geldi") + ")")
            time.sleep(0.15)                             # oyun panoyu okusun
            set_clipboard(previous if previous is not None else line)
        if not returned and self._is_cancelled(request_id, started):
            return "cancelled"
        return "returned" if returned else "overlay"

    def _show(self, text, result, error, meta, kind, delivery, target=""):
        """kind: incoming, outgoing or own (chatlog.SIDES)."""
        parts = [(meta, "meta"), (text, ("original", kind))]
        if error:
            parts.append((tr("Çeviri yapılamadı: ") + error, "error"))
        else:
            parts.append((result, self._fixable_tags(text, result, target, kind)))
        if delivery == "sent":
            parts.append((tr("✔ gönderildi"), "note"))
        elif delivery == "returned":
            parts.append((tr("✔ oyuna yazıldı"), "note"))
        elif delivery == "clipboard":
            note = tr("✔ panoda — oyunda Enter, Ctrl+V, Enter")
            if len(result.encode("utf-8")) > CHAT_BYTE_LIMIT:
                note += tr("  (uyarı: sohbet sınırı olan 255 karakterden uzun)")
            parts.append((note, "note"))
        elif delivery == "failed":
            parts.append((tr("Panoya kopyalanamadı; elle kopyalayın."), "error"))
        self._write(parts)
        # Fork: only during the game; a late answer must not bring the window back after it was closed
        if delivery in (None, "overlay", "clipboard", "failed") and self.hidden and self.game_found \
                and self.taskbar is None:
            self.show()                                  # sonuç yalnızca burada görünüyor

    # ---- elle yazma kutusu ---------------------------------------------------------
    def _start_typing(self, _event=None):
        """Yazı kutusuna tıklandı: pencere klavyeyi alır."""
        self._set_activatable(True)
        _user32.SetForegroundWindow(self.hwnd)
        self.entry.focus_force()
        self.hint.place_forget()

    def _stop_typing(self, _event=None):
        self._set_activatable(False)
        if self._asking_name:                            # ad yazılmadan çıkıldı: alıcı değişmez
            self._asking_name = False
            self.entry.delete(0, "end")
            self._show_channel()
        self.root.after_idle(self._show_hint)            # the field has lost the keyboard by then

    def _leave_typing(self):
        """Yazma modundan çıkar ve klavyeyi oyuna geri verir."""
        self.body.focus_set()
        self._stop_typing()
        bridge.focus_window(self.reader.hwnd)

    def _entry_submit(self, _event):
        text = self.entry.get().strip()
        if self._asking_name:
            return self._recipient_entered(text)
        if saved_channel(self.config) == ONLY_TRANSLATE and not text.startswith("/"):
            return self._entry_translate_only(_event)    # fork: the box is a plain translator then
        if text:
            self.entry.delete(0, "end")
            typed, message = split_command(text)
            if whisper_name(typed):                      # elle yazılan fısıltı: son alıcılara girer
                self.config["recent_whispers"] = remember_recipient(self.config.get("recent_whispers"),
                                                                    whisper_name(typed))
                self._save_channel()
            chosen = saved_channel(self.config) if self.config.get("window_auto_send") else ""  # panoya: kanal yok
            if chosen == ONLY_TRANSLATE:
                chosen = ""
            prefix = typed or chosen                     # elle yazılan önek yalnızca bu mesaj için
            meta = tr("[elle {}] sen").format(prefix) if prefix else tr("[elle] sen")
            self._translate(message, self.config["game_language"], meta, "manual", prefix=prefix)
        self._leave_typing()

    # ---- yazı kutusunun kanalı -------------------------------------------------------
    def _show_channel(self):
        """Kanal düğmesi seçili kanalı yazar. Pencereden yazılan oyuna gönderilmiyorsa (yalnızca pano)
        kanal kullanılmaz: düğme sönük görünür."""
        if self._asking_name:
            text, used = tr("Kime?"), True
        else:
            text = channel_label(saved_channel(self.config), self.config)
            used = bool(self.config.get("window_auto_send") or saved_channel(self.config) == ONLY_TRANSLATE)
        self.channel_button.configure(text=text, style="TF.Rail.TButton" if used else "TF.RailOff.TButton")

    def _open_channel_menu(self, event):
        menu = self.channel_menu
        menu.delete(0, "end")
        self.channel_var.set(saved_channel(self.config))
        menu.add_radiobutton(label=tr("Translate only (nothing goes into the game)"), value=ONLY_TRANSLATE,
                             variable=self.channel_var, command=lambda: self._set_channel(ONLY_TRANSLATE))
        self._add_translate_only_options(menu)
        menu.add_separator()
        for prefix, label in CHANNELS:
            menu.add_radiobutton(label=tr(label) + (f"   {prefix}" if prefix else ""), value=prefix,
                                 variable=self.channel_var, command=lambda p=prefix: self._set_channel(p))
        menu.add_separator()
        menu.add_command(label=tr("Fısıltı…"), command=self._ask_recipient)
        for name in remember_recipient(self.config.get("recent_whispers"), ""):
            prefix = whisper_prefix(name)
            menu.add_radiobutton(label=tr("Fısıltı: ") + name, value=prefix, variable=self.channel_var,
                                 command=lambda p=prefix: self._set_channel(p))
        menu.tk_popup(event.x_root, event.y_root)

    def _add_translate_only_options(self, menu):
        """Fork: language and RP mode for "translate only", right below it in the channel menu."""
        languages = theme.paint_menu(tk.Menu(menu, tearoff=0))
        self.only_target_var = tk.StringVar(value=self.config.get("translate_only_target") or "")
        languages.add_radiobutton(label=tr("Automatic (my language ↔ game language)"), value="",
                                  variable=self.only_target_var, command=lambda: self._set_translate_only(target=""))
        for code, turkish, english in translator.LANGUAGES:
            languages.add_radiobutton(label=i18n.language_name(code, turkish, english), value=code,
                                      variable=self.only_target_var,
                                      command=lambda c=code: self._set_translate_only(target=c))
        menu.add_cascade(label="      " + tr("Translate into"), menu=languages)
        self.only_rp_var = tk.BooleanVar(value=bool(self.config.get("translate_only_rp")))
        menu.add_checkbutton(label="      " + tr("RP mode (in character)"), variable=self.only_rp_var,
                             command=lambda: self._set_translate_only(rp=self.only_rp_var.get()))

    def _set_translate_only(self, target=None, rp=None):
        if target is not None:
            self.config["translate_only_target"] = target
        if rp is not None:
            self.config["translate_only_rp"] = bool(rp)
        self._set_channel(ONLY_TRANSLATE)               # choosing an option also switches to translate only

    def _set_channel(self, prefix: str):
        self.config["window_channel"] = prefix
        if whisper_name(prefix):
            self.config["recent_whispers"] = remember_recipient(self.config.get("recent_whispers"),
                                                                whisper_name(prefix))
        self._show_channel()
        self._show_hint()
        self._save_channel()

    def _ask_recipient(self):
        """Menüde "Fısıltı…": yazı kutusu alıcının adını sorar. Enter adı kaydeder, mesaj göndermez."""
        self._start_typing()
        self._asking_name = True
        self.entry.delete(0, "end")
        self._show_channel()

    def _recipient_entered(self, text: str):
        self._asking_name = False
        self.entry.delete(0, "end")
        name = recipient_from_text(text)
        if len(name.split()) > 2:
            self._write([(tr("Ad en çok iki kelime olabilir (Ad Soyad)."), "error")])
            name = ""
        if name:
            self._set_channel(whisper_prefix(name))      # yazma sürer: sıradaki mesaj bu kişiye gider
            return "break"
        self._show_channel()
        self._leave_typing()
        return "break"

    def _save_channel(self):
        """Kanal seçimini ve son alıcıları hemen kaydeder. config.json elle düzenlendiyse önce o alınır;
        dosya bozuksa yazılmaz (seçim kapanışta kaydedilir)."""
        if config_mtime() != self._config_mtime:
            self._reload_config()
        fresh = read_config()
        if fresh is None:
            return
        fresh["window_channel"] = saved_channel(self.config)
        for key in ("translate_only_target", "translate_only_rp"):
            fresh[key] = self.config.get(key, DEFAULT_CONFIG[key])
        fresh["recent_whispers"] = remember_recipient(self.config.get("recent_whispers"), "")
        try:
            save_config(fresh)
        except OSError:
            logging.exception("Kanal seçimi kaydedilemedi")
            return
        self._config_mtime = config_mtime()


def watch_quit_event(app: App) -> None:
    """Kurulum programının "kapan" isteğini bekler: güncelleme ya da kaldırma sırasında köprü,
    kullanıcıya sorulmadan ayarlarını kaydedip kapanır."""
    event = _kernel32.CreateEventW(None, False, False, QUIT_EVENT_NAME)
    if not event:
        return

    def wait():
        if _kernel32.WaitForSingleObject(event, INFINITE) == WAIT_OBJECT_0:
            app.events.put(("quit", None))

    threading.Thread(target=wait, daemon=True, name="quit-event").start()


def setup_running() -> bool:
    handle = _kernel32.OpenMutexW(0x00100000, False, SETUP_MUTEX_NAME)      # SYNCHRONIZE
    if handle:
        _kernel32.CloseHandle(handle)
    return bool(handle)


def wait_for_setup(after_setup: bool, running=None, sleep=time.sleep, tell=None) -> bool:
    """False: a setup is running and this copy must not start (the user is told). The copy started by
    the setup waits up to a minute for it to end and then starts anyway."""
    running = running or setup_running
    if not running():
        return True
    if not after_setup:
        (tell or (lambda text: _user32.MessageBoxW(None, text, "Polyglot Chat Translator", 0x40)))(
            tr("The setup of Polyglot Chat Translator is still running. Finish it first; the program starts afterwards."))
        return False
    for _ in range(60):
        if not running():
            break
        sleep(1.0)
    return True


SELFTEST_CLAUDE_ARG = "--selftest-claude"


def selftest_claude(path: str) -> None:
    """Fork: used by the build. The frozen program sends one Claude request to a closed local port, which
    proves that the SDK and everything it imports made it into the exe. Writes the outcome to path."""
    outcome = "ok"
    for model in ("claude-haiku-5-5", "claude-opus-5-5", "claude-opus-5-6"):     # plain and beta request
        settings = {"base_url": "http://127.0.0.1:9", "model": model, "api_key": "test"}
        try:
            translator.anthropic_messages("Hallo", "Translate.", settings, 5)
            outcome = "unexpected answer"
        except translator.TranslationError as exc:
            if exc.__cause__ is None or "anthropic" not in type(exc.__cause__).__module__:
                outcome = "%s: %s" % (model, exc)
        except Exception as exc:                         # noqa: BLE001 - reported to the build
            outcome = "%s: %s: %s" % (model, type(exc).__name__, exc)
        if outcome != "ok":
            break
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(outcome)


def main():
    if SELFTEST_CLAUDE_ARG in sys.argv[1:-1]:
        selftest_claude(sys.argv[sys.argv.index(SELFTEST_CLAUDE_ARG) + 1])
        return
    logging.basicConfig(filename=LOG_PATH, level=logging.WARNING, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(message)s")
    if not wait_for_setup(AFTER_SETUP_ARG in sys.argv[1:]):
        return
    mutex = _kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if mutex and ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        with open(SHOW_FLAG, "w", encoding="utf-8"):     # çalışan kopya penceresini gösterir
            pass
        return
    try:
        setup_trace()
        trace.info("köprü başladı")
        bridge.enable_dpi_awareness()
        app = App(with_game=WITH_GAME_ARG in sys.argv[1:])
        watch_quit_event(app)
        app.root.mainloop()
    except Exception:
        logging.exception("Uygulama beklenmedik şekilde kapandı")
        raise


if __name__ == "__main__":
    main()
