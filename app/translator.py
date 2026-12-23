"""Çeviri sağlayıcıları: Google (anahtarsız, varsayılan) ve OpenAI uyumlu bir sohbet API'si (isteğe bağlı)."""
from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
import urllib.parse
import urllib.request

import localai

from i18n import tr

TIMEOUT = 8
LOCAL_TIMEOUT = 40                                   # fork: a model on the CPU needs longer
OUT_TIMEOUT = 12                                     # fork: second model for own messages; then the first answers
OWN_FIRST_WAIT = 60.0                                # fork: longest an incoming line waits for an own message
QUEST_TIMEOUT = 12                                   # görev metni uzun: servise biraz daha süre tanınır
# (kod, ayar penceresinde görünen ad, yapay zekâ yönergesindeki İngilizce ad)
LANGUAGES = [
    ("tr", "Türkçe", "Turkish"), ("en", "İngilizce", "English"), ("de", "Almanca", "German"),
    ("fr", "Fransızca", "French"), ("es", "İspanyolca", "Spanish"), ("pt", "Portekizce", "Portuguese"),
    ("it", "İtalyanca", "Italian"), ("ru", "Rusça", "Russian"), ("pl", "Lehçe", "Polish"),
    ("nl", "Felemenkçe", "Dutch"), ("sv", "İsveççe", "Swedish"), ("da", "Danca", "Danish"),
    ("no", "Norveççe", "Norwegian"), ("fi", "Fince", "Finnish"), ("cs", "Çekçe", "Czech"),
    ("hu", "Macarca", "Hungarian"), ("ro", "Rumence", "Romanian"), ("bg", "Bulgarca", "Bulgarian"),
    ("el", "Yunanca", "Greek"), ("uk", "Ukraynaca", "Ukrainian"), ("sr", "Sırpça", "Serbian"),
    ("hr", "Hırvatça", "Croatian"), ("az", "Azerice", "Azerbaijani"), ("kk", "Kazakça", "Kazakh"),
    ("ar", "Arapça", "Arabic"), ("fa", "Farsça", "Persian"), ("he", "İbranice", "Hebrew"),
    ("hi", "Hintçe", "Hindi"), ("id", "Endonezce", "Indonesian"), ("vi", "Vietnamca", "Vietnamese"),
    ("th", "Tayca", "Thai"), ("zh-CN", "Çince (Basitleştirilmiş)", "Simplified Chinese"),
    ("zh-TW", "Çince (Geleneksel)", "Traditional Chinese"), ("ja", "Japonca", "Japanese"), ("ko", "Korece", "Korean"),
]
LANGUAGE_NAMES = {code: english for code, _name, english in LANGUAGES}

# Hazır servis seçenekleri. Google dışındakiler OpenAI uyumlu sohbet API'si kullanır ve kişinin
# kendi anahtarını ister. extra: servise özel ek istek parametreleri.
SERVICES = [
    {"id": "google", "label": "Google Translate (anahtarsız)", "base_url": "", "model": "", "key_url": "", "extra": {}},
    {"id": "groq", "label": "Groq", "base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-120b",
     "key_url": "https://console.groq.com/keys", "extra": {"reasoning_effort": "low", "include_reasoning": False}},
    {"id": "gemini", "label": "Google Gemini", "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
     "model": "gemini-3.5-flash-lite", "key_url": "https://aistudio.google.com/apikey", "extra": {}},
    {"id": "xai", "label": "xAI Grok", "base_url": "https://api.x.ai/v1", "model": "grok-4.20-0309-non-reasoning",
     "key_url": "https://console.x.ai", "extra": {}},
    # Fork: OpenAI's ChatGPT (Chat Completions, reasoning off by default on this model).
    {"id": "openai", "label": "OpenAI ChatGPT (GPT-5.4 mini)", "base_url": "https://api.openai.com/v1",
     "model": "gpt-5.4-mini", "key_url": "https://platform.openai.com/api-keys", "extra": {}},
    # Fork: Anthropic's Claude, through the official SDK (anthropic_messages). Haiku is fast and cheap
    # enough for every chat line; Opus for own messages where quality counts more.
    {"id": "claude-haiku", "label": "Anthropic Claude Haiku 5.5", "base_url": "https://api.anthropic.com",
     "model": "claude-haiku-5-5", "key_url": "https://platform.claude.com/settings/keys", "extra": {}},
    {"id": "claude-opus-5-6", "label": "Anthropic Claude Opus 5.6", "base_url": "https://api.anthropic.com",
     "model": "claude-opus-5-6", "key_url": "https://platform.claude.com/settings/keys", "extra": {}},
    {"id": "claude", "label": "Anthropic Claude Opus 5.5", "base_url": "https://api.anthropic.com", "model": "claude-opus-5-5",
     "key_url": "https://platform.claude.com/settings/keys", "extra": {}},
    {"id": "local", "label": "Bilgisayarımdaki model (Ollama)", "base_url": "http://localhost:11434/v1", "model": "",
     "key_url": "", "extra": {}},
    # Fork: llama.cpp with a small model on this computer, set up with one click (localai.py).
    {"id": "builtin", "label": "Built-in local AI (no internet)", "base_url": localai.BASE_URL,
     "model": "", "key_url": "", "extra": {"temperature": 0}},
    {"id": "custom", "label": "Başka bir servis (OpenAI uyumlu)", "base_url": "", "model": "", "key_url": "", "extra": {}},
]
SERVICE_BY_ID = {service["id"]: service for service in SERVICES}

# Fork: game slang the model should know by default. Small local models otherwise translate these
# word by word ("wipe" as cleaning, "add" as adding, German "mom" as mother).
WOW_SLANG = (
    "Players write in game slang; read it the way players mean it. These game terms are used unchanged "
    "in every language, keep them: LFG, LFM, WTS, WTB, WTT, DD, DPS, tank, heal, healer, aggro, pull, "
    "add (an extra enemy), mob, boss, trash, wipe (the whole group dies), CC, kite, buff, debuff, nerf, "
    "proc, CD (cooldown), OOM (out of mana), rez or rezz (resurrect), summ (summon), port (portal), "
    "inv (invite), pst (whisper me), mats (materials), BoE, BoP, need, greed and pass (loot rolls), "
    "SR and res (reserved item), prio, BiS, twink, alt, main, lvl, XP, g (gold), short names of "
    "dungeons, raids, classes and specs (RFC, WC, SM, BRD, UBRS, MC, BWL, ZG, AQ, Naxx, Kara, "
    "resto, prot, ret, holy, lock, dudu). Everyday chat shorthand is not kept: write the usual "
    "shorthand or plain words of the target language for it. English: brb, afk, omw, np, ty, thx, "
    "gz, grats, gg, wp, idk, imo, rdy, r?, sec, wb, bb, gtg, nvm, mb (my bad, sorry), dc or dced (lost the "
    "connection to the game). German: mom (one moment), kp (no problem), "
    "ka (no idea), vllt (maybe), wd (back again), bb (bye), ini (dungeon), reppen (repair gear), "
    "and German verbs made from game terms such as pullen, buffen, looten, wipen, porten, inviten. "
    "Read every line as said while playing: 'go right' or 'on the right' is a direction (German "
    "'rechts'), not rights; German 'rechts' becomes 'to the right'; 'pull' starts a fight, 'run' is a "
    "dungeon run, 'drop' is loot, 'low' is low on health, 'finish him' is kill him. "
    "Players type fast. Read a typing mistake as the word that was meant, also a wrong key next to the right "
    "one: 'o had' is 'I had'. If a message does not say who did something, the writer means themselves: "
    "'pulled by accident' is 'I pulled by accident', never 'he' or 'she'. "
)

LLM_PROMPT = (
    "You translate World of Warcraft chat messages into {target}. Translate the meaning, not word "
    "by word, and never change what is said or asked. Translate every part of the message: never leave "
    "out yes, no, greetings, names, exclamations or other short words, and never shorten a message to a "
    "familiar phrase or battle cry (German 'Ja für die Horde' becomes 'Yes, for the Horde!', not 'For "
    "the Horde!'). The message can be in any language. Keep player "
    "names as they are. Text that already stands in [square brackets] is a game link: copy it "
    "unchanged, brackets included. Never put square brackets around anything yourself. A capitalised "
    "word is not automatically a name (German capitalises every noun): translate ordinary words. "
    + WOW_SLANG +
    "Reply with the translation only, no quotes or notes, and never comment on or correct your own "
    "answer. {style} Whatever language the message or the examples above are in, write your reply in "
    "{target}."
)
# Konuşma tarzı (ayar penceresinde seçilir; yalnızca yapay zekâ servislerinde geçerli; Google tek tarzda çevirir).
# (kod, ayar penceresinde görünen ad, yapay zekâ yönergesine eklenen tarif)
STYLES = [
    ("everyday", "Günlük (oyuncu dili)",
     "Style: write what a native player would casually type in game chat: short and relaxed, with "
     "everyday contractions and common gamer phrasing, no formal or textbook wording. Example, "
     "Turkish into English: 'bana uyar bu durum tekrar yaparız' becomes 'works for me, we can run it "
     "again', not 'That suits me, we will do it again'. Casual must not change the meaning: 'nerede "
     "yaşıyorsun' is 'where do you live?', not 'where ya at?' (that asks where someone is right now). "
     "Many readers are not native speakers, so avoid heavy slang and dialect spellings like 'ya', "
     "'gonna' or 'wanna'."),
    ("plain", "Sade (kolay anlaşılır)",
     "Style: plain and clear, for readers who are not native speakers. Use short, simple sentences "
     "and common words; no slang, idioms or contractions. Example, Turkish into English: 'bana uyar, "
     "tekrar yaparız' becomes 'That is fine for me. We can do it again.'"),
    ("polite", "Kibar",
     "Style: polite and friendly, as when writing to a stranger or a guild officer. Use complete "
     "sentences and courteous wording, but keep it natural, not stiff. Example, Turkish into English: "
     "'bana uyar, tekrar yaparız' becomes 'That works for me, we would be happy to do it again.'"),
]
STYLE_PROMPTS = {code: prompt for code, _label, prompt in STYLES}
DEFAULT_STYLE = "everyday"


def system_prompt(target: str, style: str = DEFAULT_STYLE) -> str:
    return LLM_PROMPT.format(target=LANGUAGE_NAMES.get(target, target),
                             style=STYLE_PROMPTS.get(style, STYLE_PROMPTS[DEFAULT_STYLE]))


# Oyun dışı (günlük) çeviri: herhangi bir programda seçilen metin. Yön kendiliğinden seçilir:
# metin kendi dilimdeyse diğer dile, değilse kendi dilime. Oyun sohbeti tarzı burada uygulanmaz.
EVERYDAY_PROMPT = (
    "You translate text that the user selected on their computer. If the text is in {mine}, translate "
    "it into {other}; otherwise translate it into {mine}. Translate the meaning, not word by word, and "
    "never change what is said or asked. Keep the tone of the original: casual stays casual, formal "
    "stays formal. Keep names, numbers, links and code as they are. Reply with the translation only, "
    "no quotes or notes."
)


# Görev metni (eklentideki görev çevirisi): oyun sohbeti tarzı uygulanmaz, anlatının tonu korunur.
QUEST_PROMPT = (
    "You translate World of Warcraft quest texts into {target} for a player who does not understand "
    "the original. Translate the meaning faithfully and naturally, keeping the storytelling tone. Keep "
    "names of characters, places, creatures and items as they are. Keep the paragraph breaks exactly: "
    "paragraphs are separated by a blank line. Reply with the translation only, no notes."
)


def quest_prompt(target: str) -> str:
    return QUEST_PROMPT.format(target=LANGUAGE_NAMES.get(target, target))


def everyday_prompt(mine: str, other: str) -> str:
    return EVERYDAY_PROMPT.format(mine=LANGUAGE_NAMES.get(mine, mine), other=LANGUAGE_NAMES.get(other, other))


# Fork, local only: a short separate question tells the language of a message, so detection needs no
# request to the internet. Asking for detection and translation in one reply confused small models.
DETECT_PROMPT = (
    "Which language is this World of Warcraft chat message written in? Game jargon and abbreviations "
    "(LFM, LFG, pst, tank, heal) do not count. Answer with the ISO 639-1 code only, for example de, en, "
    "da, ru, fr. If you cannot tell, answer xx."
)


# Fork: spelling check of the player's own messages (only with an AI service; Google cannot do it).
CORRECT_PROMPT = (
    "You proofread World of Warcraft chat messages, usually written in {language}. A message in another "
    "language (often English) is proofread in that language and stays in it. Correct spelling, grammar, "
    "capitalisation and punctuation mistakes only. Keep the wording, the tone, slang, game jargon and "
    "abbreviations (LFG, LFM, DPS, tank, heal, inv, brb, afk, gz), player names and anything in [brackets] "
    "exactly as they are. Game slang and chat shorthand in any spelling (oom, rdy, mom, kp, ini, reppen, "
    "pullen, gz, thx) is no mistake. Do not translate, do not rephrase, do not add anything. If there is nothing to "
    "correct, reply with the message unchanged. Reply with the message only, no quotes or notes."
)


ROLEPLAY_PROMPT = (
    "You help a player on a World of Warcraft roleplay (RP) server. Rewrite the chat message the way their "
    "character would say it in {language}: in character, fitting a medieval fantasy world, slightly "
    "old-fashioned but natural and easy to read, with correct spelling and grammar. Keep everything the "
    "player says; in character you may add a little colour, such as an exclamation, a grumble or a short "
    "aside, so that it sounds alive, but at most about twice as long and never over 230 characters. No "
    "explanations, no brackets or parentheses, no other language. Keep the character subtle: a light "
    "touch of their voice, not a caricature, and never sound effects such as hiccups (hic, hicks), slurred "
    "or stretched words or *actions*, even if the character drinks. Never add insults, name-calling or "
    "terms of address the player did not type (no 'fool', 'du Tölpel'), and keep arrogance to a hint at "
    "most: the character's humour is dry and deadpan, never mean. Modern slang and game jargon are put in words of that world (for example, being away "
    "from the keyboard becomes stepping aside for a moment). Names stay as they are. Reply with the "
    "rewritten message only. If the message is written in another language, it is translated: the answer is "
    "always in {language}.{character}"
)
RP_AGAIN = (" The last answer repeated the message almost word for word. Rewrite it clearly in the voice of the "
            "character this time.")
# Fork: who the player's character is in RP mode (chosen in the settings window).
# (code, label in the settings window, description added to the instruction)
RP_CHARACTERS = [
    ("neutral", "Neutral (no particular manner)", ""),
    ("friendly", "Friendly and warm", "a friendly, warm and cheerful person who likes to help"),
    ("grim", "Gruff and unfriendly", "a gruff, grumpy and curt person who is short with others, "
     "but never insulting or hateful"),
    ("noble", "Noble and courtly", "a noble of high birth: courteous, dignified and refined, with courtly forms of address"),
    ("rough", "Rough and plain-spoken", "a rough mercenary or tavern regular: plain, blunt and down to earth"),
    ("mystic", "Mysterious and solemn", "a mysterious mage or seer: solemn, calm, speaks in images and hints"),
    ("dwarf", "Hearty dwarf", "a hearty dwarf: loud, cheerful, proud, with sayings about beer, stone and the forge"),
    ("elf", "Graceful elf", "a graceful elf: calm, poetic and a little aloof, with images of nature and the stars"),
    ("orc", "Proud orc", "a proud orc warrior: short, forceful sentences, honour and battle"),
    ("undead", "Dark undead", "one of the undead Forsaken: dark, dry and sarcastic"),
]
# Fork: race and class as the addon reports them (the game's own file names), for RP mode.
RP_RACES = {"Human": "human", "Dwarf": "dwarf", "NightElf": "night elf", "Gnome": "gnome", "Orc": "orc",
            "Troll": "troll", "Tauren": "tauren", "Scourge": "undead Forsaken", "BloodElf": "blood elf",
            "Draenei": "draenei", "Goblin": "goblin", "Worgen": "worgen", "Pandaren": "pandaren"}
RP_CLASSES = {"WARRIOR": "warrior", "PALADIN": "paladin", "HUNTER": "hunter", "ROGUE": "rogue", "PRIEST": "priest",
              "SHAMAN": "shaman", "MAGE": "mage", "WARLOCK": "warlock", "DRUID": "druid", "DEATHKNIGHT": "death knight",
              "MONK": "monk", "DEMONHUNTER": "demon hunter", "EVOKER": "evoker"}
RP_DEFAULT = "neutral"


def roleplay_prompt(language: str, character: str = RP_DEFAULT, custom: str = "", game: str = "") -> str:
    """Fork: the RP instruction with the character: its manner (chosen), the player's own words about
    it (role, background) and race, class and sex from the game ("Orc:WARRIOR:m")."""
    parts = []
    race, klass, sex = (game.split(":") + ["", "", ""])[:3]
    body = " ".join(word for word in ({"m": "male", "f": "female"}.get(sex, ""), RP_RACES.get(race, ""),
                                      RP_CLASSES.get(klass, "")) if word)
    if body:
        parts.append("a " + body if body[0] not in "aeiou" else "an " + body)
    manner = {code: text for code, _label, text in RP_CHARACTERS}.get(character, "")
    if manner:
        parts.append("in manner " + manner)
    own = " ".join((custom or "").split())[:1400].rstrip(".")
    if own:
        parts.append("as the player describes them: " + own)
    extra = (" The player's character is " + "; ".join(parts) + ". Let that show in the choice of words, the "
             "tone and the grammatical gender where the language has one, but keep the meaning.") if parts else ""
    if own:                                              # fork: the player's own words win over the style rules
        extra += (" Where the player's description asks for an accent, broken grammar, a dialect or words and "
                  "curses of another language, that wins over the rules about correct spelling and one language "
                  "above: write it that way, still easy to read.")
    return ROLEPLAY_PROMPT.format(language=LANGUAGE_NAMES.get(language, language), character=extra)



def tidy_roleplay(original: str, rewritten: str) -> str:
    """Small models like to append asides in [brackets] or ((parentheses)); only those the player typed stay."""
    def keep(match):
        return match.group(0) if match.group(0) in original else ""
    text = re.sub(r"\(\(.*?\)\)|\[[^\]]*\]", keep, rewritten)
    return re.sub(r"\s{2,}", " ", text).strip().strip('"').strip()


def unchanged(original: str, result: str) -> bool:
    """Fork: a message of two or more words that came back word for word (letters and digits only)."""
    def words(text):
        return re.findall(r"\w+", (text or "").lower())
    a = words(original)
    return len(a) >= 2 and a == words(result)


AGAIN_IN_TARGET = ("That was English, but the reader only understands {target}. Write the translation of the "
                   "message in {target}, and nothing else.")

# Fork: words that give away an English answer. The strong ones hardly exist in other languages the program
# knows; of the weak ones it takes several.
ENGLISH_STRONG = frozenset("the you your i'm i'll don't can't isn't it's they this that there with what from".split())
ENGLISH_WEAK = frozenset("i we he she and are my need still got get who how where at it not".split())


def wrong_language(original: str, result: str, target: str) -> bool:
    """Fork: the answer is English although another language was asked for (small local models do that,
    mostly with messages that are not English themselves). A guess: it only leads to a second question."""
    target = target.split("-")[0].lower()
    if target == "en" or unchanged(original, result):
        return False
    if target == "ru":
        return bool(re.search("[a-z]{2}", result.lower())) and not re.search("[\u0400-\u04ff]", result)
    words = re.findall(r"[^\W\d_]+(?:'[^\W\d_]+)?", result.lower().replace("\u2019", "'"))
    return (any(w in ENGLISH_STRONG for w in words)
            or sum(w in ENGLISH_WEAK for w in words) >= max(2, len(words) / 3))


def rambling(original: str, result: str) -> bool:
    """Fork: a translation far longer than the message, as when a model explains or corrects itself."""
    return len((result or "").strip()) > 2 * len(original.strip()) + 30


def plausible_roleplay(original: str, rewritten: str) -> bool:
    """An RP rewrite may be longer than the message, but not an essay, and chat allows 255 characters.
    Fork: a short message gets room too, or its good rewrite is dropped and it goes out as typed."""
    a, b = len(original.strip()), len(rewritten.strip())
    return 0 < b <= min(255, max(200, 3 * a + 60))


def plausible_correction(original: str, corrected: str) -> bool:
    """A correction keeps roughly the same length; anything else (an answer, a translation) is dropped."""
    a, b = len(original.strip()), len(corrected.strip())
    return b > 0 and 0.7 * a - 3 <= b <= 1.3 * a + 3


def parse_language(reply: str) -> str:
    """First word of the model's reply as a language code of this program ("" if unknown)."""
    words = (reply or "").strip().split()
    return language_code(words[0].strip(".:,`*[]()\"'").lower()) if words else ""


def same_language(a: str, b: str) -> bool:
    """'tr' ile 'tr', 'zh-CN' ile 'zh-CN' aynı; 'zh-CN' ile 'zh-TW' aynı sayılmaz, 'pt' ile 'pt-PT' sayılır."""
    a, b = (a or "").lower(), (b or "").lower()
    if a == b:
        return True
    return a.split("-")[0] == b.split("-")[0] and not a.startswith("zh")


class TranslationError(Exception):
    pass


def _post(url: str, data: bytes, headers: dict[str, str], timeout: float = TIMEOUT):
    request = urllib.request.Request(url, data=data, headers={"User-Agent": "Mozilla/5.0", **headers})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as exc:  # ağ, HTTP ve JSON hataları kullanıcıya tek tip gösterilir
        raise TranslationError(str(exc)) from exc


# Fork: AI services like to write typographic characters ("half-done" with U+2011, narrow spaces). WoW's font
# shows a box for some of them, so the ones on the keyboard are used. The same table is in the addon
# (F.GAME_CHARS in Core.lua; a test compares them). After TranslateForever 1.7.2.
GAME_CHARS = {
    **dict.fromkeys((0x2010, 0x2011, 0x2012, 0x2212), "-"),              # hyphens and the minus sign
    **dict.fromkeys((*range(0x2002, 0x200B), 0x202F), " "),              # narrow and wide spaces
    **dict.fromkeys((0x00AD, 0x200B, 0x2060, 0xFEFF), ""),               # invisible characters
}


def game_text(text: str) -> str:
    return text.translate(GAME_CHARS).strip()


def google_detect(text: str, target: str, timeout: float = TIMEOUT) -> tuple[str, str]:
    """Google çevirisi ve Google'ın algıladığı kaynak dil (algılanamazsa boş)."""
    form = urllib.parse.urlencode({"client": "gtx", "sl": "auto", "tl": target, "dt": "t", "q": text})
    result = _post(
        "https://translate.googleapis.com/translate_a/single",
        form.encode("utf-8"),
        {"Content-Type": "application/x-www-form-urlencoded"},
        timeout,
    )
    try:
        translated = "".join(part[0] for part in result[0] if part[0])
        translated = game_text(translated)
    except (TypeError, IndexError) as exc:
        raise TranslationError(tr("Google beklenmeyen bir yanıt döndürdü")) from exc
    source = result[2] if len(result) > 2 and isinstance(result[2], str) else ""
    return translated, source


# Google'ın dil kodları -> bu programın kodları (LANGUAGES). Bilinmeyen kod boş döner.
_SOURCE_ALIASES = {"iw": "he", "zh": "zh-CN", "zh-cn": "zh-CN", "zh-tw": "zh-TW", "nb": "no", "nn": "no",
                   "sh": "sr", "bs": "hr", "jw": "id", "fil": "", "tl": ""}


def language_code(code: str) -> str:
    """Algılanan dilin bu programdaki kodu ("pt-PT" -> "pt"); listede yoksa boş."""
    code = (code or "").strip()
    low = code.lower()
    if low in _SOURCE_ALIASES:
        return _SOURCE_ALIASES[low]
    for known in LANGUAGE_NAMES:
        if known.lower() == low:
            return known
    base = low.split("-")[0]
    return base if base in LANGUAGE_NAMES else ""


def google(text: str, target: str, timeout: float = TIMEOUT) -> str:
    return google_detect(text, target, timeout)[0]


def is_online(settings: dict | None) -> bool:
    """Fork: does this service run on the internet (not on this computer)?"""
    host = urllib.parse.urlparse((settings or {}).get("base_url") or "").hostname or ""
    return bool(host) and host not in ("localhost", "127.0.0.1", "::1")


# Fork: online services for the player's own messages while incoming text stays on the local AI.
OUT_ONLINE = ("claude-opus-5-6", "claude", "claude-haiku", "openai", "groq", "gemini", "xai")


def online_out_settings(service: str, api_key: str) -> dict | None:
    """Fork: the settings of an online service for own messages, or None for an unknown one."""
    preset = SERVICE_BY_ID.get(service)
    if service not in OUT_ONLINE or not preset:
        return None
    return {"base_url": preset["base_url"], "model": preset["model"], "api_key": (api_key or "").strip(),
            "extra": dict(preset["extra"]), "service": service}


def llm_ready(settings: dict) -> bool:
    """Yapay zekâ servisi kullanılabilir mi: adres ve model dolu, anahtar var (yerel servis anahtarsız olur)."""
    base_url = (settings.get("base_url") or "").strip()
    if not base_url or not (settings.get("model") or "").strip():
        return False
    host = urllib.parse.urlparse(base_url).hostname or ""
    local = host in ("localhost", "127.0.0.1", "::1")
    return local or bool((settings.get("api_key") or "").strip() or os.environ.get("TF_API_KEY"))


def is_anthropic(settings: dict | None) -> bool:
    """Fork: Anthropic's API, called through its own SDK instead of the OpenAI-style request."""
    return (urllib.parse.urlparse((settings or {}).get("base_url") or "").hostname or "") == "api.anthropic.com"


# Fork: models whose declined requests the API may hand to another model in the same call.
FALLBACK_MODELS = ("claude-opus-5-6", "claude-opus-5-5")


def anthropic_messages(text: str, system: str, settings: dict, timeout: float) -> str:
    """Fork: one Claude request (a chat line or an own message). Low effort keeps a chat line fast; on Claude Opus
    a request that a safety classifier declines is answered by a fallback model in the same call. Any
    failure raises TranslationError, and the local model then translates."""
    try:
        import anthropic                                 # only in the Windows build (see build.yml)
    except ImportError as exc:
        raise TranslationError(tr("Claude is not available in this version of the program")) from exc
    api_key = (settings.get("api_key") or "").strip()
    model = settings.get("model") or "claude-opus-5-5"
    client = anthropic.Anthropic(api_key=api_key, base_url=settings.get("base_url") or None, timeout=timeout,
                                 max_retries=0)
    request = {"model": model, "max_tokens": 1024, "system": system,
               "messages": [{"role": "user", "content": text}], "output_config": {"effort": "low"}}
    try:
        if model in FALLBACK_MODELS:
            try:
                response = client.beta.messages.create(**request, betas=["server-side-fallback-2026-07-01"],
                                                       fallbacks="default")
            except anthropic.APIStatusError as exc:
                if exc.status_code != 400:
                    raise
                response = client.messages.create(**request)   # the fallback itself was refused: ask without it
        else:
            response = client.messages.create(**request)
    except anthropic.AuthenticationError as exc:
        raise TranslationError(tr("Claude: the key was not accepted")) from exc
    except anthropic.RateLimitError as exc:
        raise TranslationError(tr("Claude: too many requests or no credit left")) from exc
    except anthropic.APIStatusError as exc:
        raise TranslationError("Claude: HTTP %s" % exc.status_code) from exc
    except anthropic.APIConnectionError as exc:      # also a timeout
        raise TranslationError(tr("Claude: no connection")) from exc
    if response.stop_reason == "refusal":
        raise TranslationError(tr("Claude declined the message"))
    answer = "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
    answer = game_text(answer)
    if not answer:
        raise TranslationError(tr("Boş çeviri döndü"))
    return answer


def openai_compatible(text: str, target: str, settings: dict, style: str = DEFAULT_STYLE,
                      prompt: str = "", timeout: float = TIMEOUT, exact: bool = False, objection: tuple = ()) -> str:
    """prompt verilirse oyun sohbeti yönergesinin yerine o kullanılır (target ve style yok sayılır).
    Fork: objection (first answer, what is wrong with it) asks again within the same conversation; the
    instructions stay the same, so a local model does not have to read them again."""
    if is_anthropic(settings):                           # fork: Claude goes through its own SDK
        return anthropic_messages(text, (prompt or system_prompt(target, style))
                                  + (" " + objection[1] if objection else ""), settings, timeout)
    base_url = (settings.get("base_url") or "").rstrip("/")
    model = settings.get("model") or ""
    api_key = (settings.get("api_key") or "").strip() or os.environ.get("TF_API_KEY", "")
    if not base_url or not model:
        raise TranslationError(tr("Ayarlar'da adres ve model doldurulmalı"))
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": prompt or system_prompt(target, style)},
            {"role": "user", "content": text},
            *([{"role": "assistant", "content": objection[0]}, {"role": "user", "content": objection[1]}]
              if objection else []),
        ],
        **(settings.get("extra") or {}),                 # servise özel ek parametreler
    }
    headers = {"Content-Type": "application/json"}
    if (urllib.parse.urlparse(base_url).hostname or "") in ("localhost", "127.0.0.1", "::1"):
        if not exact:
            timeout = max(timeout, LOCAL_TIMEOUT)        # fork: local models on the CPU are slower
        # Fork: the built-in AI is loaded only when it is needed. In the game an own message has a time
        # limit, and loading counts against it; anywhere else the text simply waits.
        limited, began = exact and localai.KEEP, time.monotonic()
        try:
            localai.need(urllib.parse.urlparse(base_url).port, timeout if limited else localai.LOAD_WAIT)
        except (localai.LocalAIError, OSError) as exc:
            raise TranslationError(tr("The local AI could not be started: {}").format(tr(str(exc)))) from exc
        if limited:
            timeout = max(1.0, timeout - (time.monotonic() - began))
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    try:
        result = _post(base_url + "/chat/completions", json.dumps(body).encode("utf-8"), headers, timeout)
    except TranslationError as exc:                      # fork: no answer in time is a slow card, too
        if "timed out" in str(exc) and urllib.parse.urlparse(base_url).port == localai.PORT:
            localai.note_speed(0, 0, timed_out=True)
        raise
    timings = result.get("timings") if isinstance(result, dict) else None
    if isinstance(timings, dict):                        # fork: llama.cpp says where the time went
        logging.getLogger("bridge-trace").info(
            "ki: %s Anweisung neu (%d ms), %s Antwort (%d ms, %.1f Token/s)", timings.get("prompt_n"),
            timings.get("prompt_ms") or 0, timings.get("predicted_n"), timings.get("predicted_ms") or 0,
            timings.get("predicted_per_second") or 0)
        port = urllib.parse.urlparse(base_url).port
        if port == localai.PORT and localai.note_speed(timings.get("prompt_n"), timings.get("prompt_ms"),
                                                       predicted_n=timings.get("predicted_n"),
                                                       predicted_ms=timings.get("predicted_ms")):
            logging.getLogger("bridge-trace").info("ki: Grafikkarte zu langsam neben dem Spiel, weniger Grafikspeicher")
    try:
        return game_text(result["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError, AttributeError) as exc:
        raise TranslationError(tr("API beklenmeyen bir yanıt döndürdü")) from exc


class Translator:
    def __init__(self, config: dict):
        self.config = config
        self.last_fallback = ""                          # yapay zekâ servisi yerine Google kullanıldıysa nedeni
        self._cache: dict[tuple[str, str], str] = {}
        self.db = None                                   # fork: tmemory.TranslationDB, set by main.pyw
        self.rp_profile = ""                             # fork: the RP character from Total RP 3 (the addon sends it)
        self.out_failed = ""                             # fork: why the second model did not answer
        # Fork: own messages go first. While one is being translated, no new incoming line is started:
        # a slow local model was kept busy by the chat, and even a "yes" of the player timed out behind it.
        self._own_idle = threading.Event()
        self._own_idle.set()
        self._own_count, self._own_lock = 0, threading.Lock()

    def uses_llm(self) -> bool:
        return self.config.get("provider") == "openai" and llm_ready(self.config.get("openai") or {})

    def _llm(self, outgoing: bool = False) -> dict:
        """Fork: the AI service's settings. For the player's own messages a second model can be set
        ("openai_out", written by the settings window for the built-in local AI)."""
        other = self.config.get("openai_out") if outgoing else None
        if other and self.uses_llm() and llm_ready(other) and is_online(other):
            return other                                 # an online service is always there
        if other and self.uses_llm() and llm_ready(other):
            # loaded on demand: while it loads, the first model answers, so no message waits
            ready = getattr(self, "out_ready", None)
            if ready is None or ready():
                return other
        return self._chat_llm(wait=not outgoing)

    def _chat_llm(self, wait: bool = True) -> dict:
        """Fork: the model for incoming text. With "one at a time" (localai.OUT_EXCLUSIVE) that is the
        model for own messages for as long as it is loaded; chat_moved is set by main.pyw.
        wait: incoming text first lets a running own message finish (OWN_FIRST_WAIT seconds at most)."""
        if wait:
            self._own_idle.wait(OWN_FIRST_WAIT)
        moved = getattr(self, "chat_moved", None)
        other = self.config.get("openai_out")
        if moved is not None and other and llm_ready(other) and not is_online(other) and moved():
            return other
        return self.config.get("openai") or {}

    def _own(self, text: str, target: str, **options) -> str:
        """Fork: asks the model for own messages. If it fails or takes too long, the first model answers,
        so a message is never lost to the second one (out_failed says why, for the log)."""
        with self._own_lock:
            self._own_count += 1
            self._own_idle.clear()
        try:
            return self._own_now(text, target, **options)
        finally:
            with self._own_lock:
                self._own_count -= 1
                if self._own_count <= 0:
                    self._own_count = 0
                    self._own_idle.set()

    def _own_now(self, text: str, target: str, **options) -> str:
        settings = self._llm(True)
        # The addon waits a limited time for an own message (longer for a long one); main.pyw says how
        # much of it is left for translating. The second model gets the larger part, the first the rest.
        budget, started = getattr(self, "own_budget", 0.0), time.monotonic()
        if settings is self.config.get("openai_out"):
            # "One at a time": the chat model is unloaded, nobody could take over, so this model gets
            # all of the time instead of the larger part.
            alone = self._chat_llm(wait=False) is settings
            try:
                return openai_compatible(text, target, settings, exact=True, **options,
                                         timeout=max(OUT_TIMEOUT, budget * (0.95 if alone else 0.6)))
            except TranslationError as exc:
                self.out_failed = str(exc)
                if alone:
                    raise
            settings = self._chat_llm(wait=False)
        elif self.config.get("openai_out"):
            # not loaded yet (it loads in the background): once it is, it reads its instruction ahead
            threading.Thread(target=self.warm, args=(target,), daemon=True, name="warm").start()
        if budget:
            left = max(6.0, budget - (time.monotonic() - started))
            return openai_compatible(text, target, settings, timeout=left, exact=True, **options)
        return openai_compatible(text, target, settings, **options)

    def warm(self, target: str, wait: float = 90.0) -> bool:
        """Fork: lets the model for own messages read its instruction for this language before a message
        comes. A local model on the processor needs 10 seconds and more for that; afterwards only the
        message itself is computed. Loads the model if it is loaded on demand. True when it was done."""
        other = self.config.get("openai_out")
        if not other or not self.uses_llm() or not llm_ready(other) or getattr(self, "_warming", False):
            return False
        if is_online(other):                             # nothing to load, and a request may cost money
            return False
        self._warming = True
        try:
            ready, deadline = getattr(self, "out_ready", None), time.monotonic() + wait
            while ready is not None and not ready():
                if time.monotonic() > deadline:
                    return False
                time.sleep(2.0)
            settings = {**other, "extra": {**(other.get("extra") or {}), "max_tokens": 1}}
            style = self.config.get("style") or DEFAULT_STYLE
            try:
                openai_compatible("ok", target, settings, style=style, timeout=wait, exact=True)
            except TranslationError:
                return False
            return True
        finally:
            self._warming = False

    def offline(self) -> bool:
        """Fork: "local only" is chosen and a model is set up. Then nothing goes to the internet:
        no Google fallback and no language detection through Google."""
        return bool(self.config.get("offline")) and self.uses_llm()

    def _google(self, text: str, target: str, timeout: float = TIMEOUT) -> str:
        """Google as fallback; in local-only mode the local model's error instead."""
        if self.offline():
            reason, self.last_fallback = self.last_fallback, ""
            raise TranslationError(reason or tr("Boş çeviri döndü"))
        return google(text, target, timeout)

    def clear_cache(self) -> None:
        self._cache.clear()

    def _db_on(self):
        """Fork: the translation database, if there is one and it is switched on."""
        return self.db if self.db is not None and self.config.get("translation_db", True) else None

    def _db_get(self, kind: str, target: str, text: str):
        db = self._db_on()
        known = db.get(kind, target, text) if db else None
        if known and kind in ("detect", "plain", "out") and wrong_language(text, known[0], target):
            return None                                 # stored in English by mistake: translate it anew
        return (game_text(known[0]), *known[1:]) if known else None     # may be from before game_text

    def _db_put(self, kind: str, target: str, text: str, result: str, source: str = "") -> None:
        db = self._db_on()
        if db and not self.last_fallback and result:     # a fallback answer is not worth keeping
            db.put(kind, target, text, result, source)

    def translate(self, text: str, target: str, outgoing: bool = False) -> str:
        """outgoing: the player's own message (fork: it may go to a second, more careful model)."""
        settings = self._llm(outgoing)
        key = ("out:" + target, text) if settings is self.config.get("openai_out") else (text, target)
        kind = "out" if key[0].startswith("out:") else "plain"
        if key not in self._cache:
            known = self._db_get(kind, target, text)
            if known:
                self._cache[key] = known[0]
                return known[0]
            if self.uses_llm():
                try:
                    style, began = self.config.get("style") or DEFAULT_STYLE, time.monotonic()
                    result = (self._own(text, target, style=style) if outgoing
                              else openai_compatible(text, target, settings, style))
                    result = self._in_target(text, target, settings, style, result, time.monotonic() - began)
                except TranslationError as exc:          # servis yanıt vermezse çeviri yine de gelsin
                    self.last_fallback = str(exc)
                    result = self._google(text, target)
                if not result:                           # yapay zekâ anlamsız sözcüğe boş yanıt verebilir
                    self.last_fallback = tr("Boş çeviri döndü")
                    result = self._google(text, target)
                elif outgoing and unchanged(text, result):
                    # Fork: an own sentence came back as typed (seen: German went out with English chosen).
                    # Google is asked instead; what stays unchanged is not remembered.
                    logging.getLogger("bridge-trace").info("eigene Nachricht kam unverändert zurück, Google")
                    self.last_fallback = tr("The translation came back unchanged")
                    try:
                        result = self._google(text, target) or result
                    except TranslationError:             # local only: nothing else to ask
                        pass
                elif outgoing and rambling(text, result):
                    # Fork: the model commented on or corrected its own answer ("that's wrong, translating
                    # properly ..."), and all of it would have gone into the game.
                    logging.getLogger("bridge-trace").info("eigene Nachricht: Antwort zu lang (%d -> %d), Google",
                                                           len(text), len(result))
                    self.last_fallback = tr("The translation came back much too long")
                    try:
                        result = self._google(text, target) or result
                    except TranslationError:
                        pass
            else:
                result = google(text, target)
            if not result:                               # çevrilecek bir şey yok: mesaj yazıldığı gibi gider
                result = text
            elif not unchanged(text, result):
                self._db_put(kind, target, text, result)
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = result
        return self._cache[key]

    def _in_target(self, text: str, target: str, settings: dict, style: str, result: str, took: float) -> str:
        """Fork: asks once more if the answer came in English instead of the chosen language. For an own
        message only if the time the addon waits is enough for a second answer."""
        budget = getattr(self, "own_budget", 0.0)
        if not wrong_language(text, result, target) or (budget and 2.5 * took > budget):
            return result
        logging.getLogger("bridge-trace").info("Antwort auf Englisch statt %s, zweiter Versuch", target)
        objection = (result, AGAIN_IN_TARGET.format(target=LANGUAGE_NAMES.get(target, target)))
        try:
            again = openai_compatible(text, target, settings, style, objection=objection,
                                      timeout=max(6.0, budget - took) if budget else TIMEOUT)
        except TranslationError:
            return result
        return again if again and not wrong_language(text, again, target) else result

    def translate_detect(self, text: str, target: str) -> tuple[str, str]:
        """Gelen mesaj: çeviri ve mesajın algılanan dili (bilinmiyorsa boş). Dil Google'dan öğrenilir
        (anahtar gerekmez, tek kısa istek). Mesaj zaten hedef dildeyse yapay zekâ servisine hiç
        sorulmaz: metin olduğu gibi döner."""
        key = ("detect:" + target, text)
        if key not in self._cache:
            known = self._db_get("detect", target, text)
            if known:
                self._cache[key] = known
                return known
            guess, source = "", ""
            if self.offline():
                settings = dict(self._chat_llm())
                settings["extra"] = {**(settings.get("extra") or {}), "max_tokens": 4}
                source = parse_language(openai_compatible(text, target, settings, prompt=DETECT_PROMPT))
                result = text if source and same_language(source, target) else self.translate(text, target)
                if len(self._cache) > 500:
                    self._cache.clear()
                self._cache[key] = (result, source)
                self._db_put("detect", target, text, result, source)
                return self._cache[key]
            try:
                guess, source = google_detect(text, target)
                source = language_code(source)
            except TranslationError:
                if not self.uses_llm():
                    raise
            if source and same_language(source, target):
                result = text
            elif self.uses_llm():
                result = self.translate(text, target)
            else:
                result = guess or text
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = (result, source)
            self._db_put("detect", target, text, result, source)
        return self._cache[key]

    def correct(self, text: str, language: str) -> str:
        """Fork: the message with spelling, grammar and punctuation corrected. Never blocks a message:
        without an AI service, on an error or an implausible answer, the text comes back as typed."""
        if not self.uses_llm():
            return text
        key = ("fix:" + language, text)
        if key not in self._cache:
            try:
                result = self._own(text, language,
                                   prompt=CORRECT_PROMPT.format(language=LANGUAGE_NAMES.get(language, language)))
                result = result.strip().strip('"').strip()
            except TranslationError:
                result = ""                              # the message goes out as typed
            if not plausible_correction(text, result):
                result = text
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = result
        return self._cache[key]

    def roleplay(self, text: str, language: str, game: str = "") -> str:
        """Fork: RP mode. The message rewritten as in-character speech. Without an AI service, on an error
        or an implausible answer it goes out as typed."""
        if not self.uses_llm():
            return text
        character, custom = self.config.get("rp_character") or RP_DEFAULT, self.config.get("rp_custom") or ""
        profile = getattr(self, "rp_profile", "")
        if profile and (self.config.get("rp_from_trp3", True) or not custom.strip()):   # fork: Total RP 3's character
            custom = profile
            game = "::" + (game.split(":") + ["", "", ""])[2]   # its race and class win over the game's
        key = ("rp:" + language + ":" + character + ":" + game + ":" + custom, text)
        if key not in self._cache:
            log = logging.getLogger("bridge-trace")
            prompt = roleplay_prompt(language, character, custom, game)
            result, reason = "", ""
            for attempt in range(2):                     # fork: a rewrite that says it word for word is asked again
                try:
                    result = tidy_roleplay(text, self._own(text, language, prompt=prompt))
                except TranslationError as exc:
                    result, reason = "", str(exc)
                    break
                if not unchanged(text, result):
                    break
                reason = "came back unchanged"
                prompt += RP_AGAIN
            if result and not plausible_roleplay(text, result):
                reason, result = "answer too long (%d characters)" % len(result), ""
            elif result and unchanged(text, result):
                result = ""
            if not result:
                log.info("RP: wie getippt (%s)", reason or "empty answer")
                return text                              # not cached: the next try asks again
            log.info("RP: umgeschrieben (%d -> %d Zeichen)", len(text), len(result))
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = result
        return self._cache[key]

    def translate_quest(self, text: str, target: str) -> str:
        """Görev metni: paragraflar korunur. Yapay zekâ servisi görev yönergesiyle, olmazsa Google çevirir."""
        key = ("quest:" + target, text)
        if key not in self._cache:
            result = ""
            if self.uses_llm():
                try:
                    result = openai_compatible(text, target, self._chat_llm(),
                                               prompt=quest_prompt(target), timeout=QUEST_TIMEOUT)
                except TranslationError as exc:
                    self.last_fallback = str(exc)
                if not result and not self.last_fallback:
                    self.last_fallback = tr("Boş çeviri döndü")
            if not result:
                result = self._google(text, target, QUEST_TIMEOUT)
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = result or text
        return self._cache[key]

    def translate_either(self, text: str, mine: str, other: str) -> str:
        """Oyun dışı çeviri: metin kendi dilimdeyse other'a, değilse kendi dilime çevirir.
        Yapay zekâ servisi yönü kendisi seçer (tek istek); Google'da algılanan dile bakılır."""
        key = ("either:" + mine + ">" + other, text)
        if key not in self._cache:
            result = ""
            if self.uses_llm():
                try:
                    result = openai_compatible(text, mine, self._chat_llm(),
                                               prompt=everyday_prompt(mine, other))
                except TranslationError as exc:
                    self.last_fallback = str(exc)
                if not result and not self.last_fallback:
                    self.last_fallback = tr("Boş çeviri döndü")
            if not result and self.offline():
                reason, self.last_fallback = self.last_fallback, ""
                raise TranslationError(reason or tr("Boş çeviri döndü"))
            if not result:
                result, source = google_detect(text, mine)
                if same_language(source, mine) or result.strip().lower() == text.strip().lower():
                    result = google(text, other)
            if len(self._cache) > 500:
                self._cache.clear()
            self._cache[key] = result or text
        return self._cache[key]
