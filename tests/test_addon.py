"""Eklentiyi sahte bir WoW API'siyle gerçek Lua 5.1'de çalıştırır ve ürettiği pikselleri
masaüstü çözücüsüyle okur.  Gereken: pip install lupa.   Çalıştırma: python tests/test_addon.py
"""
import json
import os
import random
import sys

from lupa import lua51

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _toc_files():
    """TOC'taki yükleme sırası (Bindings.xml oyun tarafından ayrıca yüklenir)."""
    with open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", "PolyglotChatTranslator.toc"), encoding="utf-8") as f:
        return tuple(line.strip() for line in f if line.strip().endswith(".lua") and not line.startswith("#"))


ADDON_FILES = _toc_files()
sys.path.insert(0, os.path.join(ROOT, "app"))
import bridge  # noqa: E402

WOW_STUBS = r"""
bit = {}
local function norm(x) return x % 4294967296 end
local function bitop(a, b, f)
    local r, p = 0, 1
    a, b = norm(a), norm(b)
    for _ = 1, 32 do
        local x, y = a % 2, b % 2
        if f(x, y) then r = r + p end
        a, b, p = (a - x) / 2, (b - y) / 2, p * 2
    end
    return r
end
function bit.band(a, b) return bitop(a, b, function(x, y) return x == 1 and y == 1 end) end
function bit.bxor(a, b) return bitop(a, b, function(x, y) return x ~= y end) end
function bit.lshift(a, n) return norm(a * 2 ^ n) end
function bit.rshift(a, n) return math.floor(norm(a) / 2 ^ n) end

-- Bilinmeyen her yöntem çağrılabilir ve yine sahte bir nesne döndürür.
local Mock
Mock = function(t) return setmetatable(t, { __index = function() return function() return Mock({}) end end }) end

FRAMES, TEXTURES, PRINTS, TIMERS, CHATLINES, FONTSTRINGS = {}, {}, {}, {}, {}, {}
RELOADS = 0
function ReloadUI() RELOADS = RELOADS + 1 end
NOW, COMBAT, FOCUS = 1000, false, nil

function CreateFrame(_, name)
    local f = Mock({ shown = true, scripts = {}, hooks = {}, scale = 1, w = 0, h = 0, text = "", checked = false })
    function f:Show() self.shown = true end
    function f:Hide() self.shown = false end
    function f:IsShown() return self.shown end
    function f:SetScript(n, fn) self.scripts[n] = fn end
    function f:HookScript(n, fn) self.hooks[n] = fn end
    f.events = {}
    function f:RegisterEvent(e) self.events[e] = true end
    function f:UnregisterEvent(e) self.events[e] = nil end
    function f:UnregisterAllEvents() self.events = {} end
    function f:SetSize(w, h) self.w, self.h = w, h end
    function f:SetScale(s) self.scale = s end
    function f:SetPoint(_, _, _, x, y) if type(x) == "number" then self.cx, self.cy = x, y end end
    function f:GetCenter() return self.cx or 0, self.cy or 0 end
    function f:GetPoint() return "BOTTOMLEFT", nil, "BOTTOMLEFT", self.cx or 0, self.cy or 0 end
    function f:GetLeft() return self.cx or 0 end
    function f:GetBottom() return self.cy or 0 end
    function f:GetRight() return (self.cx or 0) + self.w end
    function f:GetEffectiveScale() return 0.64 * self.scale end
    function f:GetText() return self.text end
    function f:SetText(t) self.text = t end
    function f:SetFocus() FOCUS = self end
    function f:ClearFocus() if FOCUS == self then FOCUS = nil end end
    function f:HasFocus() return FOCUS == self end
    function f:SetChecked(v) self.checked = v end
    function f:GetChecked() return self.checked end
    function f:IsMouseOver() return self.mouseOver == true end
    function f:CreateFontString()
        local fs = Mock({ text = "" })
        function fs:SetText(t) self.text = t end
        function fs:GetText() return self.text end
        function fs:GetStringWidth() return 40 end
        function fs:GetStringHeight() return 14 end
        FONTSTRINGS[#FONTSTRINGS + 1] = fs
        return fs
    end
    function f:CreateTexture()
        local t = Mock({ shown = false, x = 0, y = 0, r = 0, g = 0, b = 0, size = 0, owner = name or "" })
        function t:SetColorTexture(r, g, b) self.r, self.g, self.b = r, g, b end
        function t:SetPoint(_, _, _, x, y) self.x, self.y = x, y end
        function t:SetSize(w) self.size = w end
        function t:Show() self.shown = true end
        function t:Hide() self.shown = false end
        TEXTURES[#TEXTURES + 1] = t
        return t
    end
    if name then _G[name] = f end
    FRAMES[#FRAMES + 1] = f
    return f
end

UIParent = Mock({})
function UIParent:GetEffectiveScale() return 0.64 end
Minimap = Mock({})
function Minimap:GetWidth() return 140 end
function Minimap:GetCenter() return 900, 900 end
function Minimap:GetEffectiveScale() return 1 end
ChatFontNormal = Mock({})
function ChatFontNormal:GetFont() return "Fonts\\ARIALN.TTF", 14, "" end
GameTooltip = Mock({})
function CreateFont() return Mock({}) end
UISpecialFrames = {}
StaticPopupDialogs, POPUPS, YES, NO = {}, {}, "Yes", "No"
function StaticPopup_Show(name, text) POPUPS[#POPUPS + 1] = { name = name, text = text } end
function GetPhysicalScreenSize() return 2560, 1440 end
CURSOR_X, CURSOR_Y = 640, 640
function GetCursorPosition() return CURSOR_X, CURSOR_Y end
function UnitGUID() return "Player-1-ME" end
function GetTime() return NOW end
function InCombatLockdown() return COMBAT end
BINDINGS = {}
function SetOverrideBindingClick(owner, priority, key, button) BINDINGS[key] = button end
function GetCurrentKeyBoardFocus() return FOCUS end
function strlenutf8(s) local _, n = s:gsub("[^\128-\191]", "") return n end
SHIFT, IN_GROUP, IN_RAID, IN_GUILD, SENT, BINDINGS = false, false, false, false, {}, {}
function IsShiftKeyDown() return SHIFT end
function IsControlKeyDown() return false end
function IsAltKeyDown() return false end
function IsInGroup() return IN_GROUP end
function IsInRaid() return IN_RAID end
function IsInGuild() return IN_GUILD end
function GetChannelName(id) if id == 1 then return 1, "General" end return 0 end
function GetBindingKey(action) return BINDINGS[action] end
function SetBinding(key, action) if action then BINDINGS[action] = key else for a, k in pairs(BINDINGS) do if k == key then BINDINGS[a] = nil end end end end
function SaveBindings() end
function GetCurrentBindingSet() return 1 end
C_ChatInfo = { SendChatMessage = function(text, chatType, _, target) SENT[#SENT + 1] = { text = text, chatType = chatType, target = target } end }
function FCFDock_SelectWindow() end
Settings = {}
function Settings.RegisterCanvasLayoutCategory(frame, name) return { name = name, GetID = function() return 7 end } end
function Settings.RegisterAddOnCategory(category) REGISTERED_CATEGORY = category.name end
function Settings.OpenToCategory(id) OPENED_CATEGORY = id end
function hooksecurefunc(owner, name, hook)
    if type(owner) ~= "table" then owner, name, hook = _G, owner, name end
    local original = owner[name]
    owner[name] = function(...) original(...) hook(...) end
end
DEFAULT_CHAT_FRAME = { AddMessage = function(_, msg) PRINTS[#PRINTS + 1] = msg end }
CHAT_FRAME = { AddMessage = function(_, msg) CHATLINES[#CHATLINES + 1] = msg end }
C_Timer = { After = function(_, fn) TIMERS[#TIMERS + 1] = fn end }
SlashCmdList = {}
EventRegistry = { callbacks = {} }
function EventRegistry:RegisterCallback(event, fn, owner) self.callbacks[event] = function(...) return fn(owner, ...) end end
LinkUtil = { handlers = {} }
function LinkUtil.IsLinkHandlerRegistered(t) return LinkUtil.handlers[t] ~= nil end
function LinkUtil.RegisterLinkHandler(t, fn) LinkUtil.handlers[t] = fn end
ChatFrameUtil = { filters = {} }
function ChatFrameUtil.AddMessageEventFilter(event, fn) ChatFrameUtil.filters[event] = fn end
function ChatFrameUtil.ActivateChat(box) box.active = true; FOCUS = box end
function ChatFrameUtil.GetActiveWindow() return ACTIVE end      -- açık sohbet yazma kutusu (yoksa nil)
function ChatFrameUtil.DeactivateChat(box) box.active = false; ACTIVE = nil; DEACTIVATED = box end

-- Olayı, onu kaydetmiş (RegisterEvent) çerçevelere iletir.
function FireEvent(event, ...)
    for _, f in ipairs(FRAMES) do
        if f.events[event] and f.scripts.OnEvent then f.scripts.OnEvent(f, event, ...) end
    end
end

function RunTimers()
    local pending = TIMERS
    TIMERS = {}
    for _, fn in ipairs(pending) do fn() end
end

function NewEditBox(chatType, tellTarget)
    local box = Mock({ text = "", chatType = chatType, tellTarget = tellTarget, active = false, hooks = {} })
    function box:GetText() return self.text end
    function box:SetText(t) self.text = t end
    function box:GetChatType() return self.chatType end
    function box:SetChatType(t) self.chatType = t end
    function box:GetTellTarget() return self.tellTarget end
    function box:SetTellTarget(t) self.tellTarget = t end
    function box:GetAttribute(name) return rawget(self, name) end
    function box:HookScript(n, fn) self.hooks[n] = fn end
    return box
end
function ChatFrameUtil.ChooseBoxForSend()
    SENDBOX = SENDBOX or NewEditBox("SAY")
    return SENDBOX
end
function ChatFrameUtil.OpenChat(text)
    OPENED = NewEditBox("SAY")
    OPENED.text, OPENED.active = text, true
    return OPENED
end

-- Kullanıcının kutuya yazması / uygulamanın yapıştırması: metin değişir, kanca çalışır.
function TypeInto(box, text)
    box.text = text
    if box.hooks.OnTextChanged then box.hooks.OnTextChanged(box, true) end
    return box.text
end
function PreSend(box) EventRegistry.callbacks["ChatFrame.OnEditBoxPreSendText"](box) end
function FocusLost(box) EventRegistry.callbacks["ChatFrame.OnEditBoxFocusLost"](box) end
function Filter(event, msg, author, lineID, guid)
    return ChatFrameUtil.filters[event]({}, event, msg, author, "", "2. Trade - City", "", "", 0, 2, "Trade", 0, lineID, guid)
end
KNOWN_LANGUAGES = { { "Orcish", 1 }, { "Taurahe", 3 } }      -- karakterin bildiği diller (Tauren)
function GetNumLanguages() return #KNOWN_LANGUAGES end
function GetLanguageByIndex(i) return KNOWN_LANGUAGES[i][1], KNOWN_LANGUAGES[i][2] end
function FilterLanguage(event, msg, author, lineID, language, languageID)
    return ChatFrameUtil.filters[event]({}, event, msg, author, language, "", "", "", 0, 0, "", languageID,
        lineID, "Player-1-OTHER")
end
function Click(lineID) LinkUtil.handlers.tforever("tforever:" .. lineID, "[TR]", nil, { frame = CHAT_FRAME }) end
function ReceiverType(text)
    local r = PolyglotChatTranslatorReceiver
    r.text = text
    r.scripts.OnTextChanged(r, true)
    return r.text
end
function ReceiverPaste(text)                      -- uygulamanın Ctrl+V ve Enter'ı
    local r = PolyglotChatTranslatorReceiver
    r.text = text
    r.scripts.OnTextChanged(r, true)
    r.scripts.OnEnterPressed(r)
end
function ReceiverFocused() return FOCUS == PolyglotChatTranslatorReceiver end
"""


def boot(toast=False, translate_all=True, language="tr", strip=False, secrets=False, saved="", client=None):
    """language: "tr" / "en" kayıtlı dil; None ise hiç kaydı olmayan yeni kurulum.
    strip: geniş ekran (2560 piksel); testlerin çoğu dar ekranla çalışır. Kare her iki durumda da sol üstte.
    secrets: gizli değerleri olan istemci (Forever, Retail); SECRET gizli bir değerdir.
    saved: önceki oturumdan kalan kayıt alanları (Lua), örneğin 'bridgeMy = "tr"'."""
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(WOW_STUBS)
    if client:                                       # the game client's language, e.g. "deDE"
        lua.execute('function GetLocale() return "%s" end' % client)
    if secrets:
        lua.execute("SECRET = {}; function issecretvalue(v) return v == SECRET end")
    if not strip:
        lua.execute("function GetPhysicalScreenSize() return 1000, 1440 end")
    if language:
        # forkDefaults: the fork's one-time switch to German is already done; autoIn off: the older tests
        # were written for lines that are only translated on a click.
        fork = "" if "forkDefaults" in saved else "forkDefaults = 1, autoIn = false, windowDefault = 1, "
        # programSeen: the Windows program answered before; without it the addon works on its own
        seen = "" if "programSeen" in saved else "programSeen = true, "
        lua.execute('PolyglotChatTranslatorDB = { uiLanguage = "%s", %s%s%s }' % (language, seen, fork, saved))
    load = lua.eval("function(src, name) return assert(loadstring(src, name)) end")
    for name in ADDON_FILES:
        with open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", name), encoding="utf-8") as f:
            load(f.read(), "@" + name)("PolyglotChatTranslator", lua.table())
    g = lua.globals()
    lua.execute("NOTES = {}; PolyglotChatTranslator.rethrow = true")     # eklenti hataları testte gizlenmesin
    if not toast:
        lua.execute('PolyglotChatTranslator.On("notify", function(message) NOTES[#NOTES + 1] = message end)')
    for frame in g.FRAMES.values():
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, "ADDON_LOADED", "PolyglotChatTranslator")
    for frame in list(g.FRAMES.values()):
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, "PLAYER_LOGIN")
    if translate_all:                                # testlerin çoğu "her mesajı çevir" açıkken yazıldı
        lua.execute('PolyglotChatTranslator.SetSetting("auto", true)')
    return lua, g


def screen(g, noise_seed=1):
    """Sahte dokulardan, oyun ekranının sol üst köşesini BGRA olarak üretir."""
    rng = random.Random(noise_seed)
    pixels = bytearray(rng.randrange(256) for _ in range(bridge.WIDTH * bridge.HEIGHT * 4))
    if not g.PolyglotChatTranslatorBridge.shown:
        return pixels
    for tex in g.TEXTURES.values():
        if not tex.shown or tex.owner != "PolyglotChatTranslatorBridge":
            continue
        x0, y0, size = int(tex.x), int(-tex.y), int(tex.size)
        color = bytes((int(tex.b) * 255, int(tex.g) * 255, int(tex.r) * 255, 255))
        for y in range(y0, y0 + size):
            start = (y * bridge.WIDTH + x0) * 4
            pixels[start:start + size * 4] = color * size
    return pixels


def advance(g, seconds):
    frame = g.PolyglotChatTranslatorBridge
    if frame.shown:
        frame.scripts.OnUpdate(frame, seconds)


def drain(g):
    for _ in range(50):
        advance(g, 10)


def lines(table):
    return list(table.values())


def slash(g, text):
    g.SlashCmdList.POLYGLOTCHAT(text)


# ---- piksel köprüsü ---------------------------------------------------------------------
def test_scale_is_one_physical_pixel():
    _, g = boot()
    slash(g, "kare")
    assert abs(g.PolyglotChatTranslatorBridge.scale * 0.64 * 1440 / 768 - 1) < 1e-9


def test_ping_and_idle():
    _, g = boot()
    assert bridge.decode(screen(g)) is None, "boşta kare görünmemeli"
    slash(g, "kare")
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_PING, 1, "ping")
    advance(g, 4.9)
    assert bridge.decode(screen(g)) is not None, "tanılama karesi 5 sn kalmalı"
    advance(g, 0.2)
    assert bridge.decode(screen(g)) is None


def test_queue_shows_frames_in_order():
    _, g = boot()
    for i, text in enumerate(("bir", "iki", "üç")):
        g.Filter("CHAT_MSG_SAY", text, "A", 100 + i, "Player-1-OTHER")
        g.Click(100 + i)
    seen = []
    for _ in range(40):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 0.05)
    assert [f.text.split("\n")[3] for f in seen] == ["bir", "iki", "üç"], seen
    assert [f.seq for f in seen] == [1, 2, 3]
    assert not g.PolyglotChatTranslatorBridge.shown


def test_long_utf8_message_is_cut_cleanly():
    _, g = boot()
    text = "ş" * 127 + "x"                           # 255 bayt, WoW'un sohbet sınırı
    g.Filter("CHAT_MSG_GUILD", text, "Uzun İsimli Oyuncu", 9, "Player-1-OTHER")
    g.Click(9)
    frame = bridge.decode(screen(g))
    assert frame and frame.text == "1L\nmy:lang\n[Guild] Uzun İsimli Oyuncu\n" + text, frame
    assert g.PolyglotChatTranslatorBridge.h <= bridge.HEIGHT
    assert g.PolyglotChatTranslator.Utf8Cut("ab" + "ş" * 10, 5) == "abş"   # 5. bayt bir 'ş'nin ortası


def test_corruption_is_rejected():
    _, g = boot()
    slash(g, "kare")
    pixels = screen(g)
    col = len(bridge.LOCATOR) + 5                    # bir veri hücresinin rengini boz
    o = ((bridge.CELL // 2) * bridge.WIDTH + col * bridge.CELL + bridge.CELL // 2) * 4
    pixels[o] ^= 0xFF
    assert bridge.decode(pixels) is None
    for seed in range(200):                          # rastgele oyun görüntüsü kare sanılmamalı
        rng = random.Random(seed)
        assert bridge.decode(bytes(rng.randrange(256) for _ in range(bridge.WIDTH * bridge.HEIGHT * 4))) is None


def test_decoder_tolerates_washed_out_colors():
    _, g = boot()
    slash(g, "kare")
    pixels = bytearray(60 + v * 150 // 255 for v in screen(g))   # siyah 60, beyaz 210
    assert bridge.decode(pixels) == bridge.Frame(bridge.KIND_PING, 1, "ping")


# ---- gelen mesajlar ---------------------------------------------------------------------
def test_incoming_click_round_trip():
    _, g = boot()
    discard, msg, author = g.Filter(
        "CHAT_MSG_PARTY", "need |cffa335ee|Hitem:19019::::::::60:::::|h[Thunderfury]|h|r pls ||", "Thrall-Realm", 4242,
        "Player-1-OTHER")[:3]
    assert discard is False and author == "Thrall-Realm"
    assert (msg.endswith("TR]|h|r") and "|Htforever:0:4242|h[" in msg), msg

    g.Click(4242)
    frame = bridge.decode(screen(g))
    assert frame == bridge.Frame(bridge.KIND_REQUEST, 1, "1L\nmy:lang\n[Party] Thrall-Realm\nneed [Thunderfury] pls |"), frame
    assert g.ReceiverFocused(), "çeviri beklenirken alıcı kutusu odakta olmalı"

    g.ReceiverPaste("[[TF:1]][Thunderfury] lazım | lütfen")
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Thrall-Realm:|r [Thunderfury] lazım || lütfen"]
    assert not g.ReceiverFocused() and not g.PolyglotChatTranslatorReceiver.shown, "odak geri verilmeli"

    # kanal mesajında kanal adı etiket olur
    drain(g)
    g.Filter("CHAT_MSG_CHANNEL", "WTS [Arcanite Bar] x5", "Seller", 77, "Player-1-OTHER")
    g.Click(77)
    assert bridge.decode(screen(g)).text == "2L\nmy:lang\n[2. Trade - City] Seller\nWTS [Arcanite Bar] x5"


def test_old_chat_history_line_is_translated_from_the_line_itself():
    lua, g = boot()
    # önceki oturumdan kalan sohbet geçmişi: bağlantının oturum numarası başka, satır bellekte değil
    lua.execute(r"""
        HISTORY = {
            "|Hplayer:Kotsuni-Realm:3:SAY|h[Kotsuni Uru]|h says: inv |cff5fb4d6|Htforever:999:3|h[TR]|h|r",
            "|Hplayer:Yunoh-Realm:12:SAY|h[|cffc0c0ffYunoh Dedale|r]|h says: no boss for me yet |cff5fb4d6|Htforever:999:12|h[TR]|h|r",
        }
        CHAT_FRAME.GetNumMessages = function() return #HISTORY end
        CHAT_FRAME.GetMessageInfo = function(_, i) return HISTORY[i] end
    """)
    g.Filter("CHAT_MSG_SAY", "new message", "Bob", 12, "Player-1-OTHER")   # bu oturumda da 12 numaralı satır var
    g.LinkUtil.handlers.tforever("tforever:999:12", "[TR]", None, lua.eval("{ frame = CHAT_FRAME }"))
    frame = bridge.decode(screen(g))
    assert frame and frame.text == "1L\nmy:lang\n[Say] Yunoh Dedale\nno boss for me yet", frame
    assert not [n for n in lines(g.NOTES) if "bellekte" in n]


def test_message_in_a_language_the_character_does_not_know_is_not_sent():
    _, g = boot()
    # karşı fraksiyonun Common dili: oyun asıl sözcükleri göndermez, uydurma sözcükler gösterir
    msg = g.FilterLanguage("CHAT_MSG_SAY", "Aesire endirvis tiras majis majis ve agol :U", "Alli", 41, "Common", 7)[1]
    assert (msg.endswith("TR]|h|r") and "|Htforever:0:41|h[" in msg), msg
    g.Click(41)
    assert bridge.decode(screen(g)) is None, "köprüye istek gitmemeli"
    assert not g.ReceiverFocused() and not lines(g.CHATLINES)
    assert lines(g.NOTES)[-1] == ("Bu mesaj Common dilinde. Karakteriniz bu dili bilmediği için oyun asıl yazıyı "
                                  "göstermiyor; çevrilemez."), lines(g.NOTES)

    # bildiği başka bir dil (Taurahe), herkesin anladığı Universal ve dilsiz kanal mesajı çevrilir
    for line_id, language, language_id in ((42, "Taurahe", 3), (43, "Universal", 0), (44, "", 0)):
        drain(g)
        text = "the weather is weird %d" % line_id       # her biri ayrı: bellekten yanıtlanmasın
        g.FilterLanguage("CHAT_MSG_SAY", text, "Bob", line_id, language, language_id)
        g.Click(line_id)
        frame = bridge.decode(screen(g))
        assert frame and frame.kind == bridge.KIND_REQUEST and frame.text.endswith(text), (language, frame)
        g.ReceiverPaste("[[TF:%s]]merhaba" % frame.text.split("\n")[0])


def test_chat_hidden_by_the_game_is_explained_once():
    # battleground maçında ve boss savaşında oyun sohbet yazısını gizli değer yapar ve eklentinin
    # filtresini hiç çağırmaz: dil bağlantısı eklenemez. Oyuncuya nedeni oturumda bir kez söylenir.
    _, g = boot(secrets=True)
    hidden = ("Oyun şu an sohbet yazılarını eklentilerden gizliyor (battleground maçı ya da boss savaşı gibi). "
              "Bu sürede gelen mesajlarda [TR] bağlantısı olmaz ve mesajlar çevrilemez; maç ya da savaş bitince "
              "yeniden çalışır.")
    g.FireEvent("CHAT_MSG_INSTANCE_CHAT", "inc mid", "Bob")          # açık mesaj: açıklama yok
    assert lines(g.NOTES) == []
    g.PolyglotChatTranslator.SetSetting("marker", False)                   # dil bağlantısı kapalı: söylenecek bir şey yok
    g.FireEvent("CHAT_MSG_INSTANCE_CHAT", g.SECRET, g.SECRET)
    assert lines(g.NOTES) == []
    g.PolyglotChatTranslator.SetSetting("marker", True)
    g.FireEvent("CHAT_MSG_INSTANCE_CHAT", g.SECRET, g.SECRET)
    assert lines(g.NOTES) == [hidden], lines(g.NOTES)
    g.FireEvent("CHAT_MSG_SAY", g.SECRET, g.SECRET)
    assert len(g.NOTES) == 1, "oturumda bir kez"

    _, en = boot(secrets=True, language="en")
    en.FireEvent("CHAT_MSG_SAY", en.SECRET, en.SECRET)
    assert lines(en.NOTES)[-1].startswith("The game is hiding chat text from addons right now"), lines(en.NOTES)

    _, classic = boot()                                              # gizli değer yok (Classic Era)
    assert not [f for f in classic.FRAMES.values() if f.events["CHAT_MSG_SAY"]]


def test_outgoing_frame_is_shown_again_once_if_the_bridge_missed_it():
    lua, g = boot()
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    first = bridge.decode(screen(g))
    assert first.kind == bridge.KIND_OUTGOING_AUTO and first.text == "Say\n/s\nkale kapısında buluşalım"
    drain(g)
    g.RunTimers()                                    # 2,5 sn'de kare yinelenir; 7 sn'de hâlâ yanıt yok
    again = bridge.decode(screen(g))
    assert again.kind == bridge.KIND_OUTGOING_AUTO and again.text == "↻ Say\n/s\nkale kapısında buluşalım", again
    assert g.OPENED.text != "", "kaybolmasın: (çevrimdışı çevrilip) sohbet kutusuna geri konur"


def test_unanswered_request_frame_is_shown_again_once():
    # Köprü isteğin karesini kaçırdıysa (ekranın sol üstünü bir şey örttüyse) kare 2,5 sn'de bir kez daha
    # gösterilir; tek kaçan kare köprüyü bir dakikalığına "kapalı" saydırıp mesajı sözlüğe bırakmaz.
    lua, g = boot()
    run_first_timer = lua.eval("function() local t = table.remove(TIMERS, 1); t() end")   # yalnızca yineleme
    g.Filter("CHAT_MSG_SAY", "zork me and tip what you want", "Mauri", 1, "Player-1-OTHER")
    lua.execute("TIMERS = {}")                       # açılıştan kalan zamanlayıcılar
    g.Click(1)
    first = bridge.decode(screen(g))
    assert first == bridge.Frame(bridge.KIND_REQUEST, 1, "1L\nmy:lang\n[Say] Mauri\nzork me and tip what you want")
    advance(g, 0.5)
    assert bridge.decode(screen(g)) == first, "istek karesi giden mesajınki gibi 0,6 sn görünür"
    advance(g, 0.2)
    assert bridge.decode(screen(g)) is None
    run_first_timer()                                # 2,5 sn: yanıt yok, alıcı odakta ve boş
    again = bridge.decode(screen(g))
    assert again == bridge.Frame(bridge.KIND_REQUEST, 2, "1L\nmy:lang\n↻ [Say] Mauri\nzork me and tip what you want"), again
    assert g.ReceiverFocused()
    g.ReceiverPaste("[[TF:1:tr]]bana yaz, ne istersen bahşiş ver")
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Mauri:|r bana yaz, ne istersen bahşiş ver"]
    g.RunTimers()                                    # 6,5 sn: yanıt gelmişti, zaman aşımı yok
    assert lines(g.NOTES) == [] and not g.PolyglotChatTranslator.BridgeKnownDown()

    # yanıt yinelemeden önce geldiyse kare yinelenmez
    drain(g)
    g.Filter("CHAT_MSG_SAY", "zork for blorpmines", "Bob", 2, "Player-1-OTHER")
    g.Click(2)
    g.ReceiverPaste("[[TF:2]]ölü madenlere gelen var mı")
    drain(g)
    g.RunTimers()
    assert bridge.decode(screen(g)) is None and lines(g.NOTES) == []

    # köprü yapıştırmaya başladıysa ya da kullanıcı başka bir kutuya geçtiyse yinelenmez
    for setup in ("pasting", "typing"):
        lua2, g2 = boot()
        g2.Filter("CHAT_MSG_SAY", "zork for blorpmines", "Bob", 3, "Player-1-OTHER")
        lua2.execute("TIMERS = {}")
        g2.Click(3)
        drain(g2)
        if setup == "pasting":
            g2.PolyglotChatTranslatorReceiver.text = "[[TF:1]]ölü"
        else:
            lua2.execute("FOCUS = NewEditBox('SAY')")
        lua2.eval("function() local t = table.remove(TIMERS, 1); t() end")()
        assert bridge.decode(screen(g2)) is None, setup

    # ikinci deneme de yanıtsız kaldıysa eskisi gibi: köprü kapalı sayılır, sözlük denenir
    _, g3 = boot()
    g3.Filter("CHAT_MSG_SAY", "blorp", "Bob", 4, "Player-1-OTHER")
    g3.Click(4)
    g3.RunTimers()
    notes = lines(g3.NOTES)
    assert "Masaüstü programı yanıt vermiyor" in notes[0] and g3.PolyglotChatTranslator.BridgeKnownDown(), notes


def test_late_duplicate_answer_does_not_cancel_the_next_request():
    # eski köprü hem ilk kareyi hem yinelenenini çevirdiyse ikinci yanıt artık beklenmiyordur: yok sayılır
    _, g = boot()
    g.Filter("CHAT_MSG_SAY", "blorp tank", "Bob", 1, "Player-1-OTHER")
    g.Filter("CHAT_MSG_SAY", "flurb heal", "Bob", 2, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1]]tank lazım")
    drain(g)
    g.Click(2)
    g.ReceiverPaste("[[TF:1]]tank lazım")            # ilk isteğin geç kalan ikinci yanıtı
    assert g.ReceiverFocused(), "bekleyen ikinci istek iptal edilmemeli"
    g.ReceiverPaste("[[TF:2]]şifacı lazım")
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Bob:|r tank lazım",
                                  "|cff5fb4d6[TR]|r |cffffd100Bob:|r şifacı lazım"], lines(g.CHATLINES)


def test_tag_shows_my_language():
    _, g = boot()
    tf = g.PolyglotChatTranslator
    msg = g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Ivan", 501, "Player-1-OTHER")[1]
    assert (msg.endswith("TR]|h|r") and "|h[" in msg), "köprü dilini söylemeden önce sözlüğün dili"
    g.Click(501)
    g.ReceiverPaste("[[TF:1:ru]]привет")             # köprü: kendi dilim Rusça
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[RU]|r |cffffd100Ivan:|r привет"
    assert tf.GetSetting("bridgeMy") == "ru"
    msg = g.Filter("CHAT_MSG_SAY", "hi again", "Ivan", 502, "Player-1-OTHER")[1]
    assert (msg.endswith("RU]|h|r") and "|Htforever:0:502|h[" in msg), msg
    drain(g)
    g.Click(502)
    g.ReceiverPaste("[[TF:2:zh-CN]]你好")             # bölge eki etikette görünmez
    assert lines(g.CHATLINES)[-1].startswith("|cff5fb4d6[ZH]|r")
    slash(g, "offline")                              # her zaman çevrimdışı: sözlüğün dili (tr)
    msg = g.Filter("CHAT_MSG_SAY", "need tank", "Ivan", 503, "Player-1-OTHER")[1]
    assert (msg.endswith("TR]|h|r") and "|h[" in msg), msg


def test_incoming_falls_back_to_overlay_when_return_is_unsafe():
    for setup in ("combat", "typing", "keys_off"):
        lua, g = boot()
        if setup == "combat":
            lua.execute("COMBAT = true")
        elif setup == "typing":
            lua.execute("FOCUS = NewEditBox('SAY')")
        else:
            slash(g, "gonder")
        g.Filter("CHAT_MSG_SAY", "hello there", "Bob", 5, "Player-1-OTHER")
        g.Click(5)
        frame = bridge.decode(screen(g))
        assert frame == bridge.Frame(bridge.KIND_INCOMING, 1, "Say\nBob\nhello there"), (setup, frame)
        reason = {"combat": "savaştasınız", "typing": "bir yazı kutusu açık", "keys_off": "tuş gönderimi kapalı"}[setup]
        assert lines(g.NOTES)[-1] == "Çeviri masaüstü penceresinde (" + reason + ").", lines(g.NOTES)
        if setup != "typing":
            assert not g.ReceiverFocused(), setup


def test_unanswered_request_times_out_and_app_is_not_retried_for_a_while():
    lua, g = boot()
    g.Filter("CHAT_MSG_SAY", "blorp", "Bob", 1, "Player-1-OTHER")
    g.Filter("CHAT_MSG_SAY", "flurb", "Bob", 2, "Player-1-OTHER")
    g.Click(1)
    g.RunTimers()                                    # 6,5 sn doldu (kare 2,5 sn'de yinelendi), yanıt yok
    assert not g.ReceiverFocused(), "zaman aşımında klavye geri verilmeli"
    notes = lines(g.NOTES)
    assert "Masaüstü programı yanıt vermiyor" in notes[0], notes
    assert "github.com/Eifellayer/PolyglotChatTranslator" in notes[0], "nereden indirileceği yazmalı"
    assert notes[1:] == ["Çevrimdışı sözlükte bu mesajın karşılığı yok."], "sözlük denendi, karşılık yok"
    assert lines(g.PRINTS) == [], "bilgi mesajları sohbete yazılmamalı"

    drain(g)
    g.Click(2)                                       # uygulama kapalı sayılır: odak alınmaz
    assert bridge.decode(screen(g)).kind == bridge.KIND_INCOMING
    assert not g.ReceiverFocused()
    assert len(g.NOTES) == 3, "uzun uyarı tekrarlanmaz; yalnızca sözlüğün sonucu söylenir"

    drain(g)
    lua.execute("NOW = NOW + 61")
    g.Click(2)
    assert bridge.decode(screen(g)).kind == bridge.KIND_REQUEST


def test_return_that_lost_focus_is_not_blamed_on_a_missing_bridge():
    lua, g = boot()
    g.Filter("CHAT_MSG_SAY", "blorp", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    lua.execute("FOCUS = NewEditBox('SAY')")         # kullanıcı başka bir kutuya tıkladı
    g.RunTimers()
    assert lines(g.NOTES) == ["Çeviri oyuna ulaşmadı. Masaüstü köprüsü açık mı? (Çeviri orada görünüyor olabilir.)"]


def test_missing_bridge_puts_ready_messages_in_the_chat_box():
    lua, g = boot()
    tf = g.PolyglotChatTranslator
    assert tf.SendNow("Ready!") is True
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_TYPE, 1, "/s Ready!")
    g.RunTimers()                                    # 6 sn geçti, köprü satırı yazmadı
    assert g.OPENED.text == "Ready!", "mesaj kaybolmamalı: sohbet kutusuna konmalı"
    notes = lines(g.NOTES)
    assert len(notes) == 1 and "Masaüstü programı yanıt vermiyor" in notes[0] and "github.com" in notes[0], notes
    assert tf.BridgeKnownDown()
    assert len(g.SENT) == 0, "eklenti sohbete kendisi mesaj göndermemeli"

    drain(g)
    lua.execute("NOW = NOW + 3")
    assert tf.SendNow("Thanks!") is False            # köprü az önce yanıt vermedi: hiç kare gönderilmez
    assert bridge.decode(screen(g)) is None and g.OPENED.text == "Thanks!"
    assert lines(g.NOTES)[-1] == "Masaüstü programı yanıt vermiyor; mesaj sohbet kutusuna kondu, Enter ile gönderin."
    g.PreSend(g.OPENED)                              # Enter: olduğu gibi gider, çevrilmez
    assert g.OPENED.text == "Thanks!" and bridge.decode(screen(g)) is None

    lua.execute("NOW = NOW + 61")                    # bir dakika sonra köprü yeniden denenir
    assert tf.SendNow("Ready!") is True
    assert bridge.decode(screen(g)).kind == bridge.KIND_TYPE
    box = g.NewEditBox("SAY")
    box.text = "Ready!"                              # bu kez köprü yazdı
    g.PreSend(box)
    assert box.text == "Ready!" and not tf.BridgeKnownDown()
    g.RunTimers()
    assert g.OPENED.text == "Thanks!", "köprü yazdıysa mesaj ikinci kez kutuya konmamalı"


def test_missing_bridge_gives_back_the_outgoing_message():
    lua, g = boot()
    box = g.NewEditBox("PARTY")
    box.text = "tekrar merhaba"                       # sözlük cümlesi değil ama sözlük çevirebilir
    g.PreSend(box)
    assert box.text == ""
    g.RunTimers()                                    # köprü çeviriyi yazmadı
    # fork: with the channel in front (a whisper must not end up in the channel used last)
    assert g.OPENED.text == "/p again hello", "mesaj kaybolmamalı: sözlükle çevrilip kutuya konur"
    assert "github.com" in lines(g.NOTES)[-1]
    g.PreSend(g.OPENED)                              # Enter: kutudaki çeviri olduğu gibi gider
    assert g.OPENED.text == "/p again hello"

    drain(g)
    box.text = "tekrar"                              # köprü az önce yanıt vermedi: beklemeden sözlükle
    g.PreSend(box)
    assert box.text == "again" and bridge.decode(screen(g)) is None, "tamamı çevrildi: hemen gider"
    notes = len(g.NOTES)
    box.text = "Ahmet tekrar"                        # ad eksik sayılmaz: çevirisiyle hemen gider
    g.PreSend(box)
    assert box.text == "Ahmet again"
    assert len(g.NOTES) == notes, "çevrilen mesajda bildirim yok"
    unsent = "Çevrimdışı sözlükte karşılığı yok; mesajınız yazıldığı gibi gönderildi."
    box.text = "qwzx abcd tekrar"                    # çoğu bilinmiyor: yazıldığı gibi gider, bildirilir
    g.PreSend(box)
    assert box.text == "qwzx abcd tekrar", "ikinci Enter gerekmez"
    assert len(g.NOTES) == notes + 1 and lines(g.NOTES)[-1] == unsent
    box.text = "qwzx"                                # hiç karşılık yok: yazıldığı gibi, bildirilir
    g.PreSend(box)
    assert box.text == "qwzx" and len(g.NOTES) == notes + 2 and lines(g.NOTES)[-1] == unsent
    for quiet in ("Ahmet", "123", ":)", "hello, need tank"):   # ad, sayı, işaret ya da zaten oyun dilinde
        box.text = quiet
        g.PreSend(box)
        assert box.text == quiet and len(g.NOTES) == notes + 2, "bildirim yok: " + quiet

    _, none = boot()                                 # sözlükte hiç karşılık yoksa yazılan geri konur
    box = none.NewEditBox("PARTY")
    box.text = "qwzx"
    none.PreSend(box)
    none.RunTimers()
    assert none.OPENED.text == "/p qwzx"
    assert "Masaüstü programı yanıt vermiyor" in lines(none.NOTES)[-1]

    _, ok = boot()                                   # köprü zamanında yazdıysa geri konmaz
    box = ok.NewEditBox("SAY")
    box.text = "tekrar merhaba"                       # sözlük cümlesi değil ama sözlük çevirebilir
    ok.PreSend(box)
    box.text = "hello"
    ok.PreSend(box)
    ok.RunTimers()
    assert ok.OPENED is None and lines(ok.NOTES) == []


def _frames_until_idle(g):
    seen = []
    for _ in range(80):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 10)
    return seen


def test_enter_pressed_while_the_bridge_types_sends_again_then_puts_it_back():
    lua, g = boot()
    text = "kale kapısında buluşalım"
    box = g.NewEditBox("GUILD")
    box.text = text
    g.PreSend(box)
    g.FocusLost(box)                                 # gönderimin kendi kapanışı: sayılmaz
    lua.execute("NOW = NOW + 1")
    g.FocusLost(box)                                 # köprü yazarken Enter'a basıldı: kutu erken kapandı
    left = g.NewEditBox("GUILD")                     # köprünün son Enter'ı boş bir kutuyu açık bıraktı
    left.active = True
    g.ACTIVE = left
    drain(g)
    g.RunTimers()                                    # çeviri gelmedi
    assert left.active is False and g.ACTIVE is None, "boş kutu kapanmalı: köprünün Enter'ı kutuyu yeniden açabilsin"
    assert g.OPENED is None, "kutuya konmaz: köprü bir kez daha yazar"
    assert lines(g.NOTES) == [], "ilk denemede uyarı yok"
    last = _frames_until_idle(g)[-1]
    assert last.kind == bridge.KIND_OUTGOING_AUTO and last.text == "Guild\n/g\n" + text, last
    assert not g.PolyglotChatTranslator.BridgeKnownDown()

    lua.execute("NOW = NOW + 1")                     # ikinci yazmada da Enter'a basıldı
    g.FocusLost(box)
    g.RunTimers()
    assert g.OPENED.text == "/g " + text, "özgün mesaj kutuya geri konmalı"
    assert "Enter'a basıldı" in lines(g.NOTES)[-1]
    assert "yanıt vermiyor" not in "".join(lines(g.NOTES)), "köprü çalışıyor: uyarı yok"
    assert not g.PolyglotChatTranslator.BridgeKnownDown(), "çevrimdışına geçilmemeli"
    drain(g)
    g.PreSend(g.OPENED)                              # yeniden gönderilince yine köprüyle çevrilir
    assert g.OPENED.text == ""
    assert bridge.decode(screen(g)).kind == bridge.KIND_OUTGOING_AUTO

    lua, g = boot()                                  # o sırada yeni bir mesaj yazılıyorsa üstüne yazılmaz
    box = g.NewEditBox("GUILD")
    box.text = text
    g.PreSend(box)
    lua.execute("NOW = NOW + 1")
    g.FocusLost(box)
    typing = g.NewEditBox("GUILD")
    typing.text, typing.active = "yeni mesaj", True
    g.ACTIVE = typing
    g.RunTimers()
    assert typing.text == "yeni mesaj" and g.DEACTIVATED is None and g.OPENED is None
    assert lines(g.NOTES)[-1].endswith(text)


# ---- çevrimdışı çeviri ------------------------------------------------------------------
def test_offline_dictionary_translates_game_phrases():
    _, g = boot()
    offline = g.PolyglotChatTranslator.Offline
    tr = lambda text, a, b: offline.Translate(text, a, b)[:2]
    assert tr("selam, tank lazım", "tr", "en") == ("hello, need tank", 1)
    assert tr("tank ve healer lazım", "tr", "en") == ("need tank and healer", 1), "sözcük sırası kalıpla çevrilir"
    assert tr("Hazırım", "tr", "en") == ("Ready", 1), "büyük harf korunur"
    assert tr("hazirim", "tr", "en")[0] == "ready", "Türkçe harfsiz yazılan da tanınır"
    assert tr("need healer", "en", "tr") == ("healer lazım", 1)
    assert tr("where is the bank", "en", "tr") == ("banka nerede", 1), "tanım edatı atılır"
    assert tr("нужен танк", "ru", "tr") == ("tank lazım", 1)
    assert tr("hola, necesitamos tanque", "es", "tr") == ("selam, tank lazım", 1)
    assert tr("danke für die gruppe", "de", "en") == ("thanks for the group", 1)
    link = "|cff1eff00|Hitem:123::|h[Arcanite Bar]|h|r"
    result, coverage = tr("WTS " + link + " {skull}", "en", "tr")
    assert result == link + " {skull} satılık" and coverage == 1, "bağlantı ve işaret aynen kalır"
    assert tr("qwzx 123", "en", "tr") == (None, 0), "sözlükte hiçbir şey yoksa çeviri yok"
    result, coverage = tr("hello qwzx, need tank", "en", "tr")
    assert result == "selam qwzx, tank lazım" and 0 < coverage < 1, "bilinmeyen sözcük olduğu gibi kalır"
    assert tr("Adım Sabri", "tr", "en") == ("My name is Sabri", 1), "ad eksik sayılmaz"
    assert tr("hello Ahmet", "en", "tr") == ("selam Ahmet", 1)
    assert tr("isminiz nedir acaba", "tr", "en") == ("what's your name", 1)
    assert tr("как тебя зовут", "ru", "tr") == ("adın ne", 1)

    # Türkçe ekler, kısaltmalar, yer adları ve kalıplar
    assert tr("zindana gidelim mi", "tr", "en") == ("let's go to dungeon", 1), "ek atılınca isim bulunur"
    assert tr("bu görevi nerede bulabilirim", "tr", "en") == ("where can i find this quest", 1)
    assert tr("beni gruba davet et", "tr", "en") == ("invite me", 1)
    assert tr("нужно танков", "ru", "en") == ("need tank", 1), "Rusça ek de atılır"
    assert tr("invvvv plsss", "en", "tr") == ("beni davet et", 1), "uzatılmış yazım sadeleşir (inv pls)"
    assert tr("gg nooo", "en", "tr") == ("iyi oyundu hayır", 1), "iki harf (gg) olduğu gibi kalır"
    assert tr("lf2m tank sm cath", "en", "tr") == ("tank sm cath lazım", 1), "kısaltmalar olduğu gibi kalır"
    assert tr("кто идет в мертвые копи", "ru", "tr") == ("deadmines için gelen var mı", 1)
    assert tr("how do i get to ironforge from here", "en", "de") == ("wie komme ich nach eisenschmiede von hier", 1)
    result, coverage = tr("wts [Copper Bar] x20", "en", "tr")
    assert (result, coverage) == ("[Copper Bar] x20 satılık", 1), "elle yazılmış eşya adı bölünmez"
    assert tr("is this region dead", "en", "tr")[1] < 0.8, "bilinmeyen sözcükler kapsamayı düşürür"
    assert tr("need qwzx", "en", "tr")[1] < 1, "kalıbın içindeki bilinmeyen küçük harfli sözcük de eksik sayılır"
    assert tr("Ogrinmara portal up, tip or 50s", "en", "tr") == ("Orgrimmar portalı açık, bahşiş veya 50s", 1), \
        "yanlış yazılmış ve ek almış yer adı da tanınır"
    assert tr("hey selling [ogrinmar] portal 50s", "en", "tr") == ("selam [orgrimmar] portal 50s satılık", 1)
    assert tr("orgrimmara gidelim", "tr", "en") == ("let's go to orgrimmar", 1)
    assert tr("i'm fine", "en", "tr")[0] == "iyiyim" and tr("good", "en", "tr")[0] == "iyi"

    # Cümle başı büyük harfi Türkçe harflerle de doğru olmalı
    assert tr("Good game", "en", "tr")[0] == "İyi oyundu", "Türkçede i'nin büyüğü İ'dir (Iyi değil)"
    assert tr("Good night", "en", "tr")[0] == "İyi geceler"
    assert tr("Sorry", "en", "tr")[0] == "Özür dilerim" and tr("Now", "en", "tr")[0] == "Şimdi"
    assert tr("sorry", "en", "tr")[0] == "özür dilerim", "küçük harfle yazılan büyütülmez"
    assert tr("İyi oyundu", "tr", "en")[0] == "Good game", "İ, Ö, Ş ile başlayan cümle de büyük harfli sayılır"
    assert tr("Özür dilerim", "tr", "en")[0] == "Sorry" and tr("İyiyim", "tr", "en")[0] == "I'm fine"
    assert tr("Привет", "ru", "tr")[0] == "Selam" and tr("Hello", "en", "ru")[0] == "Привет"
    assert tr("Inv me", "en", "it")[0] == "Invitami", "İ yalnızca Türkçeye çevirirken kullanılır"
    assert tr("güle güle", "tr", "en") == ("bye", 1) and tr("Üzgünüm", "tr", "en") == ("Sorry", 1)
    assert tr("ağır ol", "tr", "en") == ("slow down", 1) and tr("ölüyüm", "tr", "en") == ("i died", 1)
    for text, want in (("aggro bende", "i have aggro"), ("1 kişi daha lazım", "need 1 more"),   # günlük oyun dili
                       ("5 dakikaya dönerim", "back in 5 min"), ("çantam dolu", "my bags are full"),
                       ("stormwind portalı açar mısın", "portal to stormwind please"), ("tank yok", "no tank"),
                       ("git başka yerde sat portalını", "go somewhere else sell portal"),
                       ("var mı portal isteyen", "anyone want portal"),             # soru eki önde de olur
                       ("portal isteyen var mı", "anyone want portal"), ("var mı tank", "any tank"),
                       ("var mı", "anyone"), ("su ister misin", "do you want water")):
        assert tr(text, "tr", "en") == (want, 1), (text, tr(text, "tr", "en"))
    assert tr("where can i buy food", "en", "tr") == ("yemek nereden alınır", 1)
    for text, frm, to, want in (                         # iki boşluklu kalıp: diller sözcük sırasını değiştirir
            ("lf1m healer for deadmines", "en", "tr", "deadmines için healer lazım"),
            ("LF tank for SM", "en", "tr", "SM için tank lazım"),
            ("any tank for sm", "en", "tr", "sm için tank var mı"),
            ("deadmines için healer lazım", "tr", "en", "need healer for deadmines"),
            ("need tank for sm", "en", "de", "suchen tank für sm"),
            ("wts portal to stormwind pst", "en", "tr", "stormwind portalı satılık bana yazın"),
            ("need 1 more dps", "en", "tr", "1 dps daha lazım"),
            ("1 kişi daha lazım", "tr", "en", "need 1 more")):
        assert tr(text, frm, to) == (want, 1), (text, tr(text, frm, to))
    # "üç" sadeleşince Undercity'nin "uc"suna eşit; yazıldığı gibi ayrılır
    assert tr("üç healer lazım", "tr", "en") == ("need three healer", 1)
    assert tr("UC nerede", "tr", "en") == ("Where is Undercity", 1) and tr("uc portalı açık", "tr", "en")[0] == "undercity portal up"
    assert tr("dont pull", "en", "tr") == ("pull yapma", 1) and tr("skull first", "en", "de") == ("totenkopf zuerst", 1)
    _, _, glosses, unknown, _, _ = offline.Translate("this region feels dead lol", "en", "tr")
    assert unknown == 2, "tanınmayan sözcük sayısı da döner (zone, feels)"
    assert [tuple(glosses[i].values()) for i in range(1, len(glosses) + 1)] == [("this", "bu"), ("dead", "ölü")], \
        "aynı yazılan (lol) anlam listesine girmez"

    # Kalıp boşluğu dışındaki bilinmeyen sözcük cümleyi bozar; boşluktaki çoğunlukla bir addır
    whole = lambda text: offline.Whole(offline.Translate(text, "en", "tr")[4])
    assert not whole("this mob hits hard lol"), "bu mob hits zor lol cümle olarak gösterilmez"
    assert whole("you need to go to crossroads") and whole("anyone know where the hogger is")
    assert whole("where are the gnoll camps"), "boşluktaki bilinmeyen sözcükler (gnoll) ad sayılır"
    for text, want in (("my bag is full", "çantam dolu"), ("where is the auction house", "müzayede nerede"),
                       ("this server is so laggy", "bu sunucu çok lag"), ("sorry i was afk", "kusura bakma, afk idim"),
                       ("LFM SM cath need heals", "SM cath için healer lazım"),
                       ("need 1 more dps for wc then go", "wc için 1 dps daha lazım sonra başlıyoruz"),
                       ("can someone help me with this quest", "bu görev için yardım edebilecek var mı"),
                       ("where can i train first aid", "ilk yardım nereden öğrenilir"),
                       ("who wants to group for quests", "görev için grup kurmak isteyen var mı"),
                       ("WTS [Linen Cloth] 5s each", "[Linen Cloth] satılık, tanesi 5s")):
        assert tr(text, "en", "tr") == (want, 1), (text, tr(text, "en", "tr"))
    assert tr("you need to go to crossroads", "en", "tr")[0] == "crossroads tarafına git"

    detect = offline.Detect
    assert detect("merci beaucoup", "tr") == "fr" and detect("obrigado", "tr") == "pt"
    assert detect("grazie mille", "tr") == "it" and detect("нужен танк", "tr") == "ru"
    assert detect("gg", "tr") == "tr", "her dilde aynı sözcükte kullanıcının dili seçilir"
    assert detect("qwzx", "tr") is None


def test_offline_mode_translates_without_the_bridge():
    lua, g = boot()
    tf = g.PolyglotChatTranslator
    assert tf.GetSetting("offlineMy") == "tr" and tf.GetSetting("offlineGame") == "en"
    assert tf.GetSetting("offlineAlways") is False
    slash(g, "offline")
    assert tf.GetSetting("offlineAlways") is True

    box = g.NewEditBox("PARTY")
    box.text = "selam, tank lazım"
    g.PreSend(box)
    assert box.text == "hello, need tank", "çeviri kutuya yazılır, oyun onu gönderir"
    assert bridge.decode(screen(g)) is None, "köprüye hiçbir şey gitmez"

    g.Filter("CHAT_MSG_SAY", "hola, necesitamos tanque", "Pepe", 9, "Player-1-OTHER")
    g.Click(9)
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[TR]|r |cffffd100Pepe:|r selam, tank lazım |cff999999(çevrimdışı ES>TR)|r"
    assert bridge.decode(screen(g)) is None and not g.ReceiverFocused()
    g.Filter("CHAT_MSG_SAY", "teşekkürler", "Ali", 10, "Player-1-OTHER")
    g.Click(10)
    assert lines(g.NOTES)[-1] == "Bu mesaj zaten sizin dilinizde görünüyor."
    g.Filter("CHAT_MSG_SAY", "this region feels dead lol", "Bob", 11, "Player-1-OTHER")
    g.Click(11)
    assert lines(g.CHATLINES)[-1] == ("|cff5fb4d6[TR]|r |cffffd100Bob:|r this = bu, dead = ölü "
                                      "|cff999999(çevrimdışı, sözcükler EN>TR)|r"), "yarım çeviri yerine anlamlar"

    box.text = "gözlük satan var mı"                   # kalıba girse de bilinmeyen Türkçe sözcük gönderilmez
    g.PreSend(box)
    assert box.text == "gözlük satan var mı"
    always = "\"Her zaman çevrimdışı çevir\" açık, masaüstü programı kullanılmıyor. Kapatmak için: /tf offline"
    assert lines(g.NOTES)[-1] == always, "masaüstü programının neden kullanılmadığı söylenir"
    box.text = "bu yer çok kötü qwzx"                 # yarısı bilinmiyor: yazıldığı gibi gider
    g.PreSend(box)
    assert box.text == "bu yer çok kötü qwzx"
    assert lines(g.NOTES).count(always) == 1, "hatırlatma oturumda bir kez"
    assert lines(g.NOTES)[-1] == "Çevrimdışı sözlükte karşılığı yok; mesajınız yazıldığı gibi gönderildi.", \
        "çevrilmeden giden mesaj bildirilir"
    notes = len(g.NOTES)
    for typed, sent in (("Güle güle", "Bye"), ("merhaba dostlar", "hello guys"), ("Herkese selam", "Hello everyone"),
                        ("grup kuralım", "let's group up"), ("tank var mı", "any tank"), ("hazır mısınız", "are you ready"),
                        ("var mı portal isteyen", "anyone want portal")):
        box.text = typed                                 # sözlükte var: çevrilir, bildirim yok
        g.PreSend(box)
        assert box.text == sent and len(g.NOTES) == notes, typed

    assert tf.SendNow("Ready!") is False and g.OPENED.text == "Ready!", "hazır mesaj kutuya konur, Enter size kalır"
    assert bridge.decode(screen(g)) is None

    result = []
    tf.TranslateOutgoing("bekleyin lütfen", lambda r, how=None: result.append((r, how)))
    assert result == [("wait please", "offline")]

    slash(g, "add hazırım")
    replies = tf.GetReplies()
    assert replies[len(replies)].text == "ready" and replies[len(replies)].label == "hazırım"

    prints = len(g.PRINTS)                               # /tf sözlük: sözlük kendi penceresinde açılır
    slash(g, "sözlük")
    window = g.PolyglotChatTranslatorDictionary
    assert window.shown and len(g.PRINTS) == prints, "sohbete hiçbir şey yazılmaz"
    rows = [window.rows[i] for i in range(1, len(window.rows) + 1)]
    shown = lambda: [(r.left.text, r.right.text) for r in rows if r.shown]
    assert shown()[0] == ("selam", "hello") and len(shown()) == 16
    tabs = [window.tabs[i] for i in range(1, 5)]
    assert tabs[0].text.startswith("İfadeler (") and tabs[1].text.startswith("İsimler (")
    assert window.myLanguage.text == "Benim dilim: Türkçe" and window.gameLanguage.text == "Oyun dili: İngilizce"
    assert window.position.text.startswith("1-16 / ") and not window.previous.on and window.next.on
    window.next.scripts.OnClick(window.next, "LeftButton")         # sonraki sayfa
    assert window.position.text.startswith("17-32 / ") and window.previous.on
    tabs[2].scripts.OnClick(tabs[2], "LeftButton")                 # kalıplar: %s yerine "..."
    text = " ".join(left + " " + right for left, right in shown())
    assert "... lazım" in text and "%s" not in text and "%1" not in text
    g.OPENED = None
    rows[0].scripts.OnClick(rows[0], "LeftButton")                 # kalıp sohbete yazılmaz
    assert g.OPENED is None
    tabs[0].scripts.OnClick(tabs[0], "LeftButton")
    rows[0].scripts.OnClick(rows[0], "LeftButton")                 # satıra tık: karşılığı sohbet kutusuna
    assert g.OPENED.text == "hello"

    slash(g, "sozluk kaçtım")                            # arama: eşleşen yazılış ve karşılığı
    assert shown() == [("kaçtım", "gtg")]
    slash(g, "sözlük BYE")                               # oyun dilinde de aranır
    assert ("görüşürüz", "bye") in shown()
    slash(g, "sözlük portal")
    assert window.section == "phrases" and ("portal açık", "portal up") in shown()
    slash(g, "sözlük qwzx")
    assert shown() == [] and window.empty.text == "Sözlükte bulunamadı: qwzx" and window.position.text == "0-0 / 0"
    slash(g, "sözlük")                                   # aramasız komut pencereyi kapatır
    assert not window.shown
    slash(g, "dict")
    assert window.shown and window.query == ""
    window.search.text = "tank"                          # arama kutusu: yazdıkça süzülür
    window.search.scripts.OnTextChanged(window.search, True)
    assert any("tank" in left + " " + right for left, right in shown())
    tabs[1].scripts.OnClick(tabs[1], "LeftButton")
    assert ("tank", "tank") in shown()
    swap = [f for f in g.FRAMES.values() if f.text == "Değiştir"][0]
    swap.scripts.OnClick(swap, "LeftButton")             # listelenen diller yer değiştirir, liste yenilenir
    assert window.myLanguage.text == "Benim dilim: İngilizce" and window.leftHeader.text == "İngilizce"
    assert tf.GetSetting("offlineMy") == "tr" and tf.GetSetting("offlineGame") == "en", "çeviri dilleri değişmez"
    swap.scripts.OnClick(swap, "LeftButton")

    slash(g, "offline de en")
    assert tf.GetSetting("offlineMy") == "de" and lines(g.NOTES)[-1] == "Diller: Almanca > İngilizce"
    slash(g, "offline zh-cn EN")                         # programın dilleri de, büyük/küçük harf fark etmez
    assert tf.GetSetting("offlineMy") == "zh-CN" and tf.GetSetting("offlineGame") == "en"
    slash(g, "offline xx en")
    assert lines(g.NOTES)[-1].startswith("Kullanım: ") and tf.GetSetting("offlineMy") == "zh-CN"


def test_offline_languages_can_be_changed_in_the_options():
    _, g = boot()
    slash(g, "ayar")
    bubble = g.PolyglotChatTranslatorFrame.myLanguage
    assert bubble.language.text == "Türkçe"
    bubble.scripts.OnClick(bubble, "LeftButton")                 # dil listesi açılır
    items = {f.code: f for f in g.FRAMES.values() if isinstance(f.code, str)}
    assert len(items) == 35 and items["tr"].label.text.endswith("Türkçe|r"), "seçili dil işaretli"
    assert "8c8c8c" in items["ja"].label.text and "8c8c8c" not in items["pt"].label.text, "sözlükte olmayan gri"
    items["pt"].scripts.OnClick(items["pt"], "LeftButton")
    assert g.PolyglotChatTranslator.GetSetting("offlineMy") == "pt" and bubble.language.text == "Portekizce"
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_LANGS, 1, "pt\nen\n25\n4\n60\n1"), "masaüstü programına gider"



def _frames_of(g, kind):
    """Kuyruktaki karelerden bu türde olanların metinleri (kuyruk boşalana kadar)."""
    return [f.text for f in _collect_frames(g) if f.kind == kind]


def test_languages_are_chosen_in_the_addon_and_the_program_follows():
    lua, g = boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    assert db.languagesSet is None and (db.offlineMy, db.offlineGame) == ("tr", "en")
    tf.ProgramCheck = lambda *a: None                   # fork: the check after login would ask a "[ping]" first
    g.FireEvent("PLAYER_ENTERING_WORLD")
    g.RunTimers()
    assert _frames_of(g, bridge.KIND_LANGS) == [], "diller seçilmeden programa gönderilmez"

    # Önceki sürümden gelen: diller ilk yanıtta masaüstü programından alınır
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert bridge.decode(screen(g)).text.startswith("1L\nmy:lang\n"), "istek iki dili de ister"
    g.ReceiverPaste("[[TF:1L:ru>de]]привет")
    drain(g)
    assert (db.offlineMy, db.offlineGame, db.languagesSet, db.bridgeFollows) == ("ru", "de", True, True)
    assert lines(g.NOTES)[-1] == ("Diller masaüstü programından alındı: Rusça > Almanca. Artık oyunda seçilir: "
                                  "Polyglot Chat Translator penceresi > Ayarlar.")

    # Oyunda seçilen dil programa gider (kaçırılmasın diye bir kez daha)
    tf.SetLanguages("tr", "en")
    assert db.bridgeMy == "tr", "program yeni dile geçer: etiket de"
    assert _frames_of(g, bridge.KIND_LANGS) == ["tr\nen\n25\n4\n60\n1"]
    g.RunTimers()
    assert _frames_of(g, bridge.KIND_LANGS) == ["tr\nen\n25\n4\n60\n1"]
    assert tf.SetLanguages("tr", "xx") is False and db.offlineGame == "en"

    # Program başka dille yanıt verdi (kareyi kaçırdı): diller yeniden gönderilir, en çok 10 sn'de bir
    g.Filter("CHAT_MSG_SAY", "my cat ate the quest item", "Bob", 2, "Player-1-OTHER")
    g.Click(2)
    g.ReceiverPaste("[[TF:2L:ru>de]]пока")
    assert _frames_of(g, bridge.KIND_LANGS) == ["tr\nen\n25\n4\n60\n1"]
    assert (db.offlineMy, db.offlineGame) == ("tr", "en"), "oyundaki seçim geçerlidir"
    g.Filter("CHAT_MSG_SAY", "see you at the old mill tomorrow", "Bob", 3, "Player-1-OTHER")
    g.Click(3)
    g.ReceiverPaste("[[TF:3L:ru>de]]до встречи")
    assert _frames_of(g, bridge.KIND_LANGS) == []

    # Girişte (ping'den sonra) programa gönderilir
    _, again = boot()
    again.PolyglotChatTranslator.SetLanguages("de", "fr")
    drain(again)
    again.RunTimers()
    drain(again)
    again.PolyglotChatTranslator.ProgramCheck = lambda *a: None      # fork: see above
    again.FireEvent("PLAYER_ENTERING_WORLD")
    again.RunTimers()
    sent = _collect_frames(again)
    assert [f.kind for f in sent] == [bridge.KIND_PING, bridge.KIND_LANGS] and sent[1].text == "de\nfr\n25\n4\n60\n1", sent


def test_old_desktop_program_is_told_once_to_update():
    _, g = boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    tf.SetLanguages("tr", "ru")
    drain(g)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1L:tr]]merhaba")               # eski program: numarayı olduğu gibi, yalnızca kendi dilim
    assert db.bridgeFollows is False and lines(g.CHATLINES)[-1].endswith("merhaba")
    assert lines(g.NOTES)[-1].startswith("Masaüstü programı eski sürüm: oyunda seçtiğiniz dilleri bilmiyor")
    count = len(g.NOTES)
    g.Filter("CHAT_MSG_SAY", "my cat ate the quest item", "Bob", 2, "Player-1-OTHER")
    g.Click(2)
    g.ReceiverPaste("[[TF:2L::s]]güle güle")               # eski program, şerit işaretiyle
    assert len(g.NOTES) == count, "bir kez söylenir"
    assert lines(g.CHATLINES)[-1].endswith("güle güle")

    box = g.NewEditBox("SAY")                            # program uymuyor: giden mesaj sözlükten gitmez
    box.text = "selam"
    g.PreSend(box)
    assert box.text == "" and _frames_of(g, bridge.KIND_OUTGOING_AUTO) == ["Say\n/s\nselam"]



def test_chat_tag_follows_the_chosen_language_at_once():
    _, g = boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    db.bridgeMy, db.bridgeFollows = "tr", False           # eski programın son yanıtından kalan
    tf.SetLanguages("bg", "el")
    msg = g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")[1]
    assert (msg.endswith("BG]|h|r") and "[" in msg), msg
    drain(g)
    g.RunTimers()
    drain(g)
    g.Click(1)
    g.ReceiverPaste("[[TF:1L:tr]]bugün hava tuhaf")       # program eski: kendi dilini bildirir, etiket düzelir
    msg = g.Filter("CHAT_MSG_SAY", "my cat ate the quest item", "Bob", 2, "Player-1-OTHER")[1]
    assert (msg.endswith("TR]|h|r") and "[" in msg), msg

    # Sonraki oturum: diller önceden seçilmişse etiket açılışta seçilen dille başlar
    _, later = boot(saved='languagesSet = true, offlineMy = "bg", offlineGame = "el", bridgeMy = "tr"')
    msg = later.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")[1]
    assert (msg.endswith("BG]|h|r") and "[" in msg), msg
    _, old = boot(saved='languagesSet = true, offlineMy = "bg", bridgeMy = "tr", bridgeFollows = false')
    msg = old.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")[1]
    assert (msg.endswith("TR]|h|r") and "[" in msg), "eski program kendi dilinde çevirir: " + msg

def test_outgoing_shortcuts_when_the_program_follows_the_addon():
    _, g = boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    tf.SetLanguages("tr", "en")
    drain(g)
    g.RunTimers()
    drain(g)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    g.ReceiverPaste("[[TF:1L:tr>en]]merhaba")            # program eklentinin dillerine uyuyor
    drain(g)
    assert db.bridgeFollows is True

    box = g.NewEditBox("PARTY")
    box.text = "selam, tank lazım"                       # sözlük cümlesi: servise sorulmadan hemen gider
    g.PreSend(box)
    assert box.text == "hello, need tank" and bridge.decode(screen(g)) is None

    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"                # sözlükte yok: program çevirir
    g.PreSend(box)
    assert box.text == "" and bridge.decode(screen(g)).kind == bridge.KIND_OUTGOING_AUTO
    box.text = "let's meet at the castle gate"           # program yazdı
    g.PreSend(box)
    drain(g)
    assert db.memory.entries["out:tr>en:kale kapısında buluşalım"] == "let's meet at the castle gate"
    box.text = "Kale kapısında buluşalım"                # aynı mesaj: bellekten
    g.PreSend(box)
    assert box.text == "let's meet at the castle gate" and bridge.decode(screen(g)) is None

    got = []                                             # pencereden çevirmek de bellekten
    assert tf.TranslateOutgoing("kale kapısında buluşalım", lambda result, *rest: got.append(result)) == "offline"
    assert got == ["let's meet at the castle gate"]

    tf.SetLanguages("tr", "ru")                          # oyun dili değişti: İngilizce çeviri kullanılmaz
    drain(g)
    g.RunTimers()
    drain(g)
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert box.text == "" and bridge.decode(screen(g)).kind == bridge.KIND_OUTGOING_AUTO


def test_language_missing_from_the_dictionary_is_explained():
    _, g = boot()
    tf = g.PolyglotChatTranslator
    tf.SetLanguages("ja", "en")
    slash(g, "offline")                                  # her zaman çevrimdışı
    box = g.NewEditBox("SAY")
    box.text = "selam"
    g.PreSend(box)
    assert box.text == "selam", "yazıldığı gibi gider"
    assert lines(g.NOTES)[-1] == "Japonca çevrimdışı sözlükte yok; mesajınız yazıldığı gibi gönderildi."
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert lines(g.NOTES)[-1] == ("Japonca çevrimdışı sözlükte yok; gelen mesajlar yalnızca masaüstü programıyla "
                                  "çevrilir.")

    slash(g, "dict")                                     # sözlük penceresi sözlükteki bir dille açılır
    assert g.PolyglotChatTranslatorDictionary.myLanguage.text == "Benim dilim: İngilizce"


def test_addon_languages_match_the_desktop_program():
    main = _bridge_main()
    lua, g = boot()
    tf = g.PolyglotChatTranslator
    count = lua.eval("#PolyglotChatTranslator.LANGUAGES")
    codes = [tf.LANGUAGES[i] for i in range(1, count + 1)]
    assert codes == [code for code, _, _ in main.translator.LANGUAGES], "aynı diller, aynı sırada"
    assert [tf.LanguageName(c) for c in codes] == [name for _, name, _ in main.translator.LANGUAGES]
    g.PolyglotChatTranslatorDB.uiLanguage = "en"
    assert [tf.LanguageName(c) for c in codes] == [english for _, _, english in main.translator.LANGUAGES]
    assert tf.LanguageCode("ZH-tw") == "zh-TW" and tf.LanguageCode("xx") is None


def test_bridge_takes_the_languages_from_the_addon():
    import types
    main = _bridge_main()
    main.i18n.set_language("tr")
    saved, written, calls = [], [], []
    main.save_config = lambda config: saved.append((config["my_language"], config["game_language"]))
    main.config_mtime = lambda: 1
    fake = types.SimpleNamespace(config={"my_language": "tr", "game_language": "en"}, _parts={},
                                 translator=types.SimpleNamespace(warm=lambda target: False),
                                 _show_hint=lambda: None,
                                 _recent_requests={}, languages_from_game=False,
                                 _translate=lambda *args: calls.append(args),
                                 _write=lambda parts: written.extend(parts), _provider_note=lambda: ("çeviri", "note"))
    for name in ("_on_frame", "_collect_part", "_apply_game_languages"):
        setattr(fake, name, getattr(main.App, name).__get__(fake))

    fake._on_frame(bridge.Frame(bridge.KIND_LANGS, 1, "ru\nde"))
    assert (fake.config["my_language"], fake.config["game_language"]) == ("ru", "de") and fake.languages_from_game
    assert saved == [("ru", "de")] and written == [("Diller oyundaki eklentiden alındı.", "note"), ("çeviri", "note")]
    fake._on_frame(bridge.Frame(bridge.KIND_LANGS, 2, "ru\nde"))     # aynı diller: yeniden kaydedilmez
    fake._on_frame(bridge.Frame(bridge.KIND_LANGS, 3, "xx\nen"))     # tanınmayan dil: alınmaz
    assert saved == [("ru", "de")] and fake.config["my_language"] == "ru"

    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 4, "5L\nmy:lang\n[x]\nhello"))
    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 5, "6L\ngame\n[x]\nhi"))
    fake._on_frame(bridge.Frame(bridge.KIND_PART, 6, "7\n1\n1\n7L\nquest\n[q]\ntext"))
    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 7, "8\nmy:lang\n[x]\nhey"))       # eski eklenti
    assert [(c[1], c[-1]) for c in calls] == [("ru", "5L:ru>de"), ("de", "6L:ru>de"), ("ru", "7L:ru>de"),
                                              ("ru", "8:ru")], calls

def test_desktop_button_says_when_the_program_is_not_running():
    lua, g = boot()
    tf = g.PolyglotChatTranslator
    tf.ToggleApp()
    drain(g)
    g.RunTimers()                                    # köprü "[ping]"e yanıt vermedi
    assert lines(g.NOTES)[-1].startswith("Masaüstü programı çalışmıyor, pencere açılamadı."), lines(g.NOTES)
    count = len(g.NOTES)
    tf.ToggleApp("show")                             # kapalı olduğu biliniyor: hemen söylenir, soru yok
    assert len(g.NOTES) == count + 1 and not g.ReceiverFocused()
    tf.ToggleApp("hide")                             # gizlerken sorulmaz
    assert len(g.NOTES) == count + 1

    _, ok = boot()                                   # köprü yakın zamanda yanıt verdiyse hiç sorulmaz
    ok.Filter("CHAT_MSG_SAY", "hi", "Bob", 1, "Player-1-OTHER")
    ok.Click(1)
    ok.ReceiverPaste("[[TF:1]]selam")
    drain(ok)
    ok.PolyglotChatTranslator.ToggleApp()
    advance(ok, 0.35)
    assert bridge.decode(screen(ok)) is None and lines(ok.NOTES) == []


def test_receiver_swallows_typing_and_enter_cancels():
    _, g = boot()
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert g.ReceiverType("w") == "" and g.ReceiverType("ş") == "", "yazılan harfler yutulmalı"
    r = g.PolyglotChatTranslatorReceiver
    r.scripts.OnEnterPressed(r)                      # kullanıcı Enter'a bastı
    assert not g.ReceiverFocused()
    assert lines(g.CHATLINES) == []


def test_stray_return_in_chat_box_is_never_sent():
    _, g = boot()
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    box = g.NewEditBox("GUILD")
    box.text = "taslak [[TF:1]]selam"                # yanıt, kullanıcının açtığı sohbet kutusuna düştü
    g.PreSend(box)
    assert box.text == "", "çeviri sohbete gönderilmemeli"
    assert lines(g.CHATLINES) == ["|cff5fb4d6[TR]|r |cffffd100Bob:|r selam"]
    g.RunTimers()
    assert g.OPENED.text == "taslak ", "taslak sohbet kutusuna geri konmalı"

    stale = g.NewEditBox("SAY")                      # bekleyen istek yokken de gönderilmez
    stale.text = "[[TF:999]]eski yanıt"
    g.PreSend(stale)
    assert stale.text == ""


def test_own_messages_are_not_marked():
    _, g = boot()
    assert g.Filter("CHAT_MSG_SAY", "selam", "Ben", 5, "Player-1-ME") is False


def test_marker_can_be_disabled():
    _, g = boot()
    slash(g, "etiket")
    assert g.Filter("CHAT_MSG_SAY", "hello", "Other", 6, "Player-1-OTHER") is False


# ---- giden mesajlar ---------------------------------------------------------------------
def test_outgoing_is_typed_by_the_bridge_with_channel_prefix():
    cases = [
        ("WHISPER", {"tellTarget": "Jaina"}, "Whisper > Jaina\n/w Jaina\n"),
        ("WHISPER", {"tellTarget": "Dark Mage"}, "Whisper > Dark Mage\n/cw Dark Mage\n"),
        ("CHANNEL", {"channelTarget": 1}, "Channel\n/1\n"),
        ("PARTY", {}, "Party\n/p\n"),
        ("SAY", {}, "Say\n/s\n"),
    ]
    for chat_type, attrs, head in cases:
        _, g = boot()
        box = g.NewEditBox(chat_type)
        for key, value in attrs.items():
            box[key] = value
        box.text = "selam, nasılsın? şğüöçıİ"
        g.PreSend(box)
        assert box.text == "", "Türkçe mesaj gönderilmemeli"
        frame = bridge.decode(screen(g))
        assert frame == bridge.Frame(bridge.KIND_OUTGOING_AUTO, 1, head + "selam, nasılsın? şğüöçıİ"), frame
        assert not box.active, "kutuyu eklenti açmaz; köprü Enter ile açar"

        box.text = "hi, how are you?"                # köprü yazdı ve Enter'a bastı
        g.PreSend(box)
        assert box.text == "hi, how are you?", "köprünün yazdığı çeviri olduğu gibi gitmeli"
        box.text = "kale kapısında buluşalım"                 # sonraki mesaj yine yakalanır
        g.PreSend(box)
        assert box.text == ""


def test_pass_window_expires():
    lua, g = boot()
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    lua.execute("NOW = NOW + 7")                     # köprü 6 sn içinde yazmadı
    box.text = "tekrar merhaba"
    g.PreSend(box)
    assert box.text == "", "süre dolunca sıradaki mesaj yine çevrilmeli"


def test_clipboard_mode_when_key_sending_is_off():
    _, g = boot()
    slash(g, "gonder")
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_OUTGOING, 1, "Say\nkale kapısında buluşalım")
    box.text = "hello"                               # kullanıcı Enter, Ctrl+V, Enter yaptı
    g.PreSend(box)
    assert box.text == "hello", "elle yapıştırılan çeviri olduğu gibi gitmeli"


def test_item_and_quest_links_are_not_translated():
    item = "|cff0070dd|Hitem:15210::::::::12:::::::|h[Speedsteel Rapier]|h|r"
    quest = "|cnIQ1:|Hquest:783:1|h[A Threat Within]|h|r"
    _, g = boot()
    box = g.NewEditBox("GUILD")
    box.text = item                                  # yalnızca bağlantı: çevrilmeden olduğu gibi gider
    g.PreSend(box)
    assert box.text == item
    assert screen(g) is None or bridge.decode(screen(g)) is None, "köprüye istek gitmemeli"

    box.text = "bu kılıç kimde var " + item + " ve " + quest + " görevi"
    g.PreSend(box)
    assert box.text == ""
    frame = bridge.decode(screen(g))
    assert "[Speedsteel Rapier]" in frame.text and "|H" not in frame.text, frame
    box.text = "who has this sword [Speedsteel Rapier] and the [A Threat Within] quest"
    g.PreSend(box)                                   # köprünün yazdığı çeviri: adlar yine bağlantı olur
    assert box.text == "who has this sword " + item + " and the " + quest + " quest", box.text

    tf = g.PolyglotChatTranslator
    assert tf.RestoreLinks("[Speedsteel Rapier] lazım", item + " needed") == item + " lazım"
    assert tf.RestoreLinks("translated name", item) == "translated name"

    # Gelen mesaj: yalnızca bağlantıysa dil bağlantısı eklenmez, metin varsa eklenir.
    assert g.Filter("CHAT_MSG_GUILD", item, "Bob", 51, "Player-1-OTHER") is False
    assert g.Filter("CHAT_MSG_GUILD", "selling " + item, "Bob", 52, "Player-1-OTHER") is not False


def test_raw_prefix_auto_off_and_non_chat_types():
    _, g = boot()
    box = g.NewEditBox("SAY")
    box.text = "!gg"
    g.PreSend(box)
    assert box.text == "gg"

    other = g.NewEditBox("VOICE_TEXT")
    other.text = "merhaba"
    g.PreSend(other)
    assert other.text == "merhaba"

    slash(g, "auto")
    box.text = "merhaba"
    g.PreSend(box)
    assert box.text == "merhaba", "auto kapalıyken dokunulmamalı"
    assert bridge.decode(screen(g)) is None


# ---- pencere ve komutlar ----------------------------------------------------------------
def test_window_builds_and_toggles():
    _, g = boot()
    slash(g, "")
    frame = g.PolyglotChatTranslatorFrame
    assert frame.shown and frame.scale == 1
    assert frame.toChat.on is False, "çeviri yokken Sohbete yaz pasif olmalı"
    slash(g, "")
    assert not g.PolyglotChatTranslatorFrame.shown
    assert lines(g.UISpecialFrames) == ["PolyglotChatTranslatorFrame"]
    g.PolyglotChatTranslator_OnAddonCompartmentClick()
    assert g.PolyglotChatTranslatorFrame.shown


def test_window_translate_and_put_in_chat():
    _, g = boot()
    got = []
    how = g.PolyglotChatTranslator.TranslateOutgoing("bir dakika bekleyin", lambda result: got.append(result))
    assert how == "request"
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_REQUEST, 1, "1L\ngame\n[pencere] sen\nbir dakika bekleyin")
    g.ReceiverPaste("[[TF:1]]wait a minute")
    assert got == ["wait a minute"]

    g.PolyglotChatTranslator.PutInChat("wait a minute")    # "Sohbete yaz": gönderirken yeniden çevrilmez
    box = g.OPENED
    g.PreSend(box)
    assert box.text == "wait a minute"


def test_dictionary_sentences_skip_the_service_only_when_incoming():
    _, g = boot()
    offline = g.PolyglotChatTranslator.Offline
    phrase = lambda text, a="tr", b="en": offline.Translate(text, a, b)[5]
    for text in ("selam", "selam, nasılsın", "teşekkürler", "inv atar mısın", "çantam dolu", "tank ve healer lazım"):
        assert phrase(text), text
    assert phrase("need tank for sm", "en", "tr") and phrase("ty", "en", "tr")
    for text in ("ben çok iyi", "bir dakika bekleyin", "tekrar merhaba", "Ahmet gel", "kale kapısında buluşalım"):
        assert not phrase(text), "sözcük sözcük dizilen ya da bilinmeyen sözcüklü çeviri: " + text

    # giden: köprü açıkken sözlük kullanılmaz. Oyun dilini köprü seçer ve eklenti onu bilmez: köprüde
    # Rusça seçiliyken sözlüğün oyun dili (İngilizce) "selam"ı "hello" diye gönderiyordu.
    assert g.PolyglotChatTranslator.GetSetting("offlineGame") == "en"
    box = g.NewEditBox("PARTY")
    box.text = "selam, nasılsın"
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert box.text == "" and frame.kind == bridge.KIND_OUTGOING_AUTO and frame.text.endswith("\n/p\nselam, nasılsın"), frame
    box.text = "привет, как дела"                     # köprü kendi oyun diline çevirip yazdı
    g.PreSend(box)
    assert box.text == "привет, как дела"
    drain(g)

    # gelen: tıklanınca köprüye sorulmaz (hedef kendi dilim; köprü onu bildirir)
    g.Filter("CHAT_MSG_SAY", "need tank for sm", "Bob", 31, "Player-1-OTHER")
    g.Click(31)
    assert bridge.decode(screen(g)) is None and not g.ReceiverFocused()
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[TR]|r |cffffd100Bob:|r sm için tank lazım |cff999999(sözlük)|r"

    # pencere ve hazır mesaj da köprüye gider
    got = []
    assert g.PolyglotChatTranslator.TranslateOutgoing("teşekkürler", lambda result, *rest: got.append(result)) == "request"
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_REQUEST and frame.text.split("\n")[1:4:2] == ["game", "teşekkürler"], frame
    g.ReceiverPaste("[[TF:%s]]спасибо" % frame.text.split("\n")[0])
    drain(g)
    assert got == ["спасибо"]

    # köprünün "kendi dilim"i sözlükte yoksa gelen sözlük cümlesi de köprüye gider
    g.PolyglotChatTranslator.SetSetting("bridgeMy", "ja")
    g.Filter("CHAT_MSG_SAY", "need tank for sm", "Bob", 32, "Player-1-OTHER")
    g.Click(32)
    assert bridge.decode(screen(g)).kind == bridge.KIND_REQUEST


def test_bridge_translations_are_kept_in_the_memory():
    _, g = boot()
    tf = g.PolyglotChatTranslator
    plain = "kale kapısında buluşalım"
    box = g.NewEditBox("SAY")
    box.text = plain
    g.PreSend(box)
    assert box.text == "" and bridge.decode(screen(g)).text == "Say\n/s\n" + plain
    box.text = "let's meet at the castle gate"     # köprü yazdı
    g.PreSend(box)
    assert tf.MemoryCount() == 1
    drain(g)

    # Giden mesaj bellekten gelmez: köprünün oyun dili o arada değişmiş olabilir (İngilizce saklanan
    # çeviri, köprüde Rusça seçiliyken yine İngilizce giderdi). Köprü yeniden çevirir, bellek güncellenir.
    box.text = "Kale  kapısında buluşalım "          # büyük harf ve boşluk farkı aynı mesajdır
    g.PreSend(box)
    assert box.text == "" and bridge.decode(screen(g)).kind == bridge.KIND_OUTGOING_AUTO, "köprüye gider"
    box.text = "встретимся у ворот замка"
    g.PreSend(box)
    assert tf.MemoryCount() == 1
    drain(g)

    # gelen mesaj: köprünün çevirisi saklanır, aynı mesaj başka satırda bellekten gelir
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 41, "Player-1-OTHER")
    g.Click(41)
    g.ReceiverPaste("[[TF:1]]bugün hava tuhaf")
    drain(g)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Ann", 42, "Player-1-OTHER")
    g.Click(42)
    assert bridge.decode(screen(g)) is None
    assert lines(g.CHATLINES)[-1] == "|cff5fb4d6[TR]|r |cffffd100Ann:|r bugün hava tuhaf |cff999999(bellek)|r"
    assert tf.MemoryCount() == 2

    # pencereden çevrilen de saklanır; yeniden çevrilince yine köprüye gider
    got = []
    tf.TranslateOutgoing("akşam baskına katılacak mısın", lambda result, *rest: got.append(result))
    g.ReceiverPaste("[[TF:2]]will you join the raid tonight")
    drain(g)
    assert tf.TranslateOutgoing("akşam baskına katılacak mısın", lambda result, *rest: got.append(result)) == "request"
    g.ReceiverPaste("[[TF:3]]will you join the raid tonight")
    drain(g)
    assert got == ["will you join the raid tonight"] * 2 and tf.MemoryCount() == 3

    # bağlantı içeren mesaj saklanmaz
    link = "|cff1eff00|Hitem:123::|h[Arcanite Bar]|h|r"
    box.text = "kalede " + link + " satan var mı acaba ki"
    g.PreSend(box)
    box.text = "anyone selling " + link
    g.PreSend(box)
    assert tf.MemoryCount() == 3

    # pencerenin Ayarlar sekmesinde sayısı ve iki tıklamayla temizleme
    slash(g, "")
    frame = g.PolyglotChatTranslatorFrame
    frame.RefreshPages()
    assert frame.memory.text == "Kayıtlı: 3 çeviri"
    frame.clearMemory.scripts.OnClick(frame.clearMemory, "LeftButton")
    assert tf.MemoryCount() == 3, "tıklama yalnızca onay penceresini açar"
    popup = g.POPUPS[len(g.POPUPS)]
    assert popup.name == "TRANSLATEFOREVER_CLEAR_MEMORY" and "3 çeviri silinsin mi?" in popup.text
    g.StaticPopupDialogs[popup.name].OnAccept()
    assert tf.MemoryCount() == 0 and frame.memory.text == "Kayıtlı: 0 çeviri"

    # pencere açıkken yeni çeviri kaydedilince sayaç kendiliğinden güncellenir
    box.text = plain
    g.PreSend(box)
    box.text = "let's meet at the castle gate"
    g.PreSend(box)
    assert frame.memory.text == "Kayıtlı: 1 çeviri"


def test_memory_can_be_added_to_the_dictionary():
    _, g = boot()
    tf = g.PolyglotChatTranslator
    plain = "kale kapısında buluşalım"
    box = g.NewEditBox("SAY")
    box.text = plain
    g.PreSend(box)
    box.text = "let's meet at the castle gate"     # köprü yazdı
    g.PreSend(box)
    drain(g)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 41, "Player-1-OTHER")
    g.Click(41)
    g.ReceiverPaste("[[TF:1]]bugün hava tuhaf")
    drain(g)
    assert tf.MemoryCount() == 2

    slash(g, "")
    frame = g.PolyglotChatTranslatorFrame
    frame.addMemory.scripts.OnClick(frame.addMemory, "LeftButton")
    assert tf.UserPhraseCount() == 2 and tf.MemoryCount() == 2, "bellek de kalır"
    assert frame.memory.text.startswith("Kayıtlı: 2 çeviri") and "sözlükte: 2" in frame.memory.text
    frame.addMemory.scripts.OnClick(frame.addMemory, "LeftButton")
    assert tf.UserPhraseCount() == 2, "aynısı iki kez eklenmez"

    # bellek temizlense de sözlükten çevrilir (masaüstü programı kapalıyken de)
    tf.ClearMemory()
    offline = tf.Offline
    assert offline.Translate("Kale kapısında buluşalım", "tr", "en")[0] == "Let's meet at the castle gate"
    assert offline.Incoming("the weather is weird today", "tr")[0] == "bugün hava tuhaf"
    assert any(item[1] == plain for item in lines(offline.List("tr", "en", "kale kapısında").phrases))

    # kayıt yeniden yüklenince de sözlükte (SavedVariables)
    saved = g.PolyglotChatTranslatorDB.userPhrases
    offline.SetUserPhrases(None)
    assert offline.Translate(plain, "tr", "en")[0] != "let's meet at the castle gate"
    offline.SetUserPhrases(saved)
    assert offline.Translate(plain, "tr", "en")[0] == "let's meet at the castle gate"


def test_test_command_and_app_toggle():
    _, g = boot()
    slash(g, "test")
    assert bridge.decode(screen(g)).text == "1L\nmy:lang\n[test]\nThe connection works."
    g.ReceiverPaste("[[TF:1]]Bağlantı çalışıyor.")
    assert any("Bağlantı çalışıyor" in p for p in lines(g.NOTES))

    drain(g)
    slash(g, "uygulama")
    assert bridge.decode(screen(g)).kind == bridge.KIND_APP_TOGGLE


def test_raw_mark_from_desktop_window_is_sent_untranslated():
    for auto in (True, False):
        _, g = boot()
        if not auto:
            slash(g, "auto")
        box = g.NewEditBox("CHANNEL")
        box.text = "[[TF>]]Hello everyone"            # köprünün yazdığı hazır çeviri
        g.PreSend(box)
        assert box.text == "Hello everyone", (auto, box.text)
        assert bridge.decode(screen(g)) is None, "yeniden çeviriye gitmemeli"


def test_split_command():
    _, g = boot()
    split = g.PolyglotChatTranslator.SplitCommand
    assert split("/1 merhaba dünya") == ("/1", "merhaba dünya")
    assert split("/w Jaina selam nasılsın") == ("/w Jaina", "selam nasılsın")
    assert split("/cw Dark Mage selam") == ("/cw Dark Mage", "selam")
    assert split("  merhaba ") == (None, "merhaba")
    assert split("/dance") == (None, "/dance")


def test_ready_message_is_typed_by_the_bridge_into_the_current_channel():
    lua, g = boot()
    send = g.PolyglotChatTranslator.SendNow
    box = g.ChatFrameUtil.ChooseBoxForSend()

    def typed():
        frame = bridge.decode(screen(g))
        drain(g)
        lua.execute("NOW = NOW + 20")                # spam koruması: gönderimler arasında zaman geçer
        return frame and (frame.kind, frame.text)

    box.chatType = "PARTY"                           # grupta değilken Say'e düşer
    assert send("Ready!") is True and typed() == (bridge.KIND_TYPE, "/s Ready!")
    lua.execute("IN_GROUP = true")
    send("Ready!")
    assert typed() == (bridge.KIND_TYPE, "/p Ready!")
    box.chatType, box.channelTarget = "CHANNEL", 1
    send("Hello zone")
    assert typed() == (bridge.KIND_TYPE, "/1 Hello zone")
    box.chatType, box.tellTarget = "WHISPER", "Dark Mage"
    send("hi")
    assert typed() == (bridge.KIND_TYPE, "/cw Dark Mage hi")
    box.chatType = "BN_WHISPER"                      # öneki olmayan tür: oyundaki son kanala
    send("hey")
    chat = g.NewEditBox("SAY")                       # köprünün yazdığı satır yeniden çevrilmez
    chat.text = "hey"
    g.PreSend(chat)
    assert chat.text == "hey"
    assert typed() == (bridge.KIND_TYPE, "hey")
    assert bridge.decode(screen(g)) is None and len(g.SENT) == 0, "eklenti sohbete kendisi mesaj göndermemeli"

    lua.execute("FOCUS = NewEditBox('SAY')")         # bir şey yazılırken: sohbet kutusuna konur
    assert send("Ready!") is False and g.OPENED.text == "Ready!" and typed() is None
    lua.execute("FOCUS = nil")
    slash(g, "gonder")                               # tuş gönderimi kapalıyken de öyle
    assert send("Thanks!") is False and g.OPENED.text == "Thanks!"


def test_replies_can_be_added_and_removed():
    _, g = boot()
    tf = g.PolyglotChatTranslator
    assert len(tf.GetReplies()) == 8 and tf.GetReplies()[2].text == "Ready!"

    slash(g, "ekle tank hazır mı?")                  # İngilizcesi köprüden gelir
    assert bridge.decode(screen(g)).text == "1L\ngame\n[hazır mesaj]\ntank hazır mı?"
    g.ReceiverPaste("[[TF:1]]is the tank ready?")
    assert tf.GetReplies()[9].label == "tank hazır mı?" and tf.GetReplies()[9].text == "is the tank ready?"

    tf.RemoveReply(1)
    assert len(tf.GetReplies()) == 8 and tf.GetReplies()[1].text == "Ready!"
    assert tf.AddReply("a", "b") and tf.AddReply("c", "d")
    assert tf.AddReply("e", "f") is False, "en fazla 10 hazır mesaj"


def test_wheel_hold_sweep_release_and_click():
    lua, g = boot()

    def cursor(dx, dy):                              # çark merkezine göre, arayüz biriminde
        lua.execute(f"CURSOR_X, CURSOR_Y = {(1000 + dx) * 0.64}, {(1000 + dy) * 0.64}")

    def typed():
        frame = bridge.decode(screen(g))
        drain(g)
        lua.execute("NOW = NOW + 20")                # spam koruması: gönderimler arasında zaman geçer
        return frame and frame.text

    cursor(0, 0)
    g.PolyglotChatTranslator_Wheel("down")                 # tuşa basıldı: çark imlecin olduğu yerde açılır
    wheel = g.PolyglotChatTranslatorWheel
    items = wheel["items"]                           # lupa: .items Python yöntemiyle çakışır
    assert wheel.shown and sum(1 for item in items.values() if item.shown) == 8
    cursor(0, 100)                                   # fare yukarı çekildi: 1. mesaj
    wheel.scripts.OnUpdate(wheel, 0.02)
    assert wheel.aimed == 1
    g.PolyglotChatTranslator_Wheel("up")
    assert not wheel.shown and typed() == "/s Hello!"

    cursor(0, 0)
    g.PolyglotChatTranslator_Wheel("down")
    g.PolyglotChatTranslator_Wheel("up")                   # fare oynamadan bırakıldı: tıklama bekler
    assert wheel.shown and typed() is None
    cursor(100, 0)                                   # sağ: 8 mesajda 3. sıra
    wheel.scripts.OnMouseUp(wheel, "LeftButton")
    assert not wheel.shown and typed() == "/s One sec, brb"

    g.PolyglotChatTranslator_Wheel("down", "click")        # düğmeden açıldı (imleç sağda kaldı: merkez orası)
    cursor(100, 100)
    wheel.scripts.OnMouseUp(wheel, "RightButton")    # sağ tık vazgeçer
    assert not wheel.shown and typed() is None
    g.PolyglotChatTranslator_Wheel("down", "click")
    wheel.scripts.OnMouseUp(wheel, "LeftButton")     # fare oynamadan ortadaki X'e tık vazgeçer
    assert not wheel.shown and typed() is None
    g.PolyglotChatTranslator_Wheel("down")
    g.PolyglotChatTranslator_Wheel("down")                 # tuşa yeniden basmak kapatır
    assert not wheel.shown


def test_wheel_uses_the_game_wheel_art_with_eight_fixed_slots():
    lua, g = boot()
    lua.execute("C_Texture = { GetAtlasInfo = function() return {} end }")     # çizimler istemcide var
    tf = g.PolyglotChatTranslator
    for _ in range(3):
        tf.RemoveReply(8 - _)                        # 5 mesaj kalsın: 6-8. dilimler boş
    lua.execute("CURSOR_X, CURSOR_Y = 640, 640")
    g.PolyglotChatTranslator_Wheel("down", "click")
    wheel = g.PolyglotChatTranslatorWheel
    assert wheel.native is True and wheel.count == 5

    def aim(dx, dy):
        lua.execute(f"CURSOR_X, CURSOR_Y = {(1000 + dx) * 0.64}, {(1000 + dy) * 0.64}")
        wheel.scripts.OnUpdate(wheel, 0.02)
        return rawget(wheel, "aimed")                # sahte nesnede olmayan alan işlev döner; ham oku

    rawget = lua.eval("rawget")
    assert aim(0, 30) is None, "ortadaki geniş alan hiçbir şey seçmez"
    assert aim(0, 120) == 1 and aim(120, 0) == 3 and aim(0, -120) == 5
    assert aim(-120, 0) is None, "boş dilim seçilmez"
    wheel.scripts.OnMouseUp(wheel, "LeftButton")     # boş dilime tık vazgeçer
    assert not wheel.shown and bridge.decode(screen(g)) is None

    tf.AddReply("a", "b"); tf.AddReply("c", "d"); tf.AddReply("e", "f"); tf.AddReply("g", "h")
    g.PolyglotChatTranslator_Wheel("down", "click")        # 9 mesaj: sekiz dilime sığmaz, sade düzen
    assert wheel.native is False and wheel.count == 9


def test_window_reply_buttons():
    lua, g = boot()
    slash(g, "")
    buttons = g.PolyglotChatTranslatorFrame.replyButtons
    assert [buttons[i].shown for i in range(1, 11)] == [True] * 8 + [False] * 2
    buttons[1].scripts.OnClick(buttons[1], "LeftButton")
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_TYPE, 1, "/s Hello!")
    drain(g)
    lua.execute("SHIFT = true")
    buttons[1].scripts.OnClick(buttons[1], "LeftButton")          # Shift+tık: sohbet kutusuna
    assert g.OPENED.text == "Hello!" and bridge.decode(screen(g)) is None
    buttons[1].scripts.OnClick(buttons[1], "RightButton")         # Shift+sağ tık: sil
    assert len(g.PolyglotChatTranslator.GetReplies()) == 7 and not buttons[8].shown
    for i in (1, 2):
        buttons[i].hooks.OnEnter(buttons[i])                      # ipucu hatasız açılmalı
        buttons[i].hooks.OnLeave(buttons[i])


def test_ready_messages_are_throttled_against_spam():
    lua, g = boot()
    send = g.PolyglotChatTranslator.SendNow
    assert send("Ready!") is True
    drain(g)
    assert send("Ready!") is False and bridge.decode(screen(g)) is None, "aynı mesaj art arda gitmemeli"
    lua.execute("NOW = NOW + 1")
    assert send("Thanks!") is False and bridge.decode(screen(g)) is None, "iki mesaj arasında en az 2 sn"
    lua.execute("NOW = NOW + 2")
    assert send("Thanks!") is True
    drain(g)
    lua.execute("NOW = NOW + 10")
    assert send("Ready!") is True, "başka bir mesajdan sonra eski mesaj yeniden gönderilebilir"
    drain(g)
    lua.execute("NOW = NOW + 16")
    assert send("Ready!") is True, "15 sn sonra aynı mesaj yeniden gönderilebilir"
    assert len(g.NOTES) == 2


def test_replies_can_be_edited_reordered_and_given_icons():
    _, g = boot()
    tf = g.PolyglotChatTranslator
    assert tf.ReplyIcon(1).endswith("Spell_Holy_WordFortitude") and tf.ReplyIcon(2).endswith("Ability_Warrior_BattleShout")
    tf.UpdateReply(1, "label", "Merhaba")
    tf.UpdateReply(1, "text", "Hi there!")
    tf.UpdateReply(1, "icon", tf.ICONS[41])
    first = tf.GetReplies()[1]
    assert (first.label, first.text) == ("Merhaba", "Hi there!") and first.icon.endswith("UI-RaidTargetingIcon_1")
    tf.UpdateReply(1, "text", "")                    # boş değer yazılmaz
    assert tf.GetReplies()[1].text == "Hi there!"

    tf.MoveReply(1, 1)                               # simge mesajla birlikte taşınır
    assert tf.GetReplies()[2].label == "Merhaba" and tf.ReplyIcon(2).endswith("UI-RaidTargetingIcon_1")
    assert tf.GetReplies()[1].label == "Hazırım" and tf.ReplyIcon(1).endswith("Ability_Warrior_BattleShout")
    tf.MoveReply(1, -1)                              # sınırın dışına taşınmaz
    assert tf.GetReplies()[1].label == "Hazırım"


def test_options_page_is_registered_and_edits_the_wheel():
    lua, g = boot()
    assert g.REGISTERED_CATEGORY == "Polyglot Chat Translator", "Options > AddOns listesine kaydolmalı"
    signpost = g.PolyglotChatTranslatorOptions
    signpost.scripts.OnShow(signpost)                # fork: the game's page only leads to the addon's window
    signpost.open.scripts.OnClick(signpost.open, "LeftButton")
    window = g.PolyglotChatTranslatorFrame
    assert window.shown and window.selected == "start"
    slash(g, "ayar")
    assert window.shown and g.OPENED_CATEGORY is None, "stays open, and nothing opens in a second place"

    boxes = [box for row in window.replyRows.values() for box in (row.label, row.text)]
    assert boxes[0].text == "Selam" and boxes[1].text == "Hello!" and boxes[2].text == "Hazırım"

    boxes[0].text = "  Selamlar  "                   # yazıyı değiştirip Enter
    boxes[0].scripts.OnEnterPressed(boxes[0])
    assert g.PolyglotChatTranslator.GetReplies()[1].label == "Selamlar"
    boxes[1].text = "Greetings!"                     # kutudan çıkınca da kaydedilir
    boxes[1].scripts.OnEditFocusLost(boxes[1])
    assert g.PolyglotChatTranslator.GetReplies()[1].text == "Greetings!"
    boxes[1].text = "yarım"
    boxes[1].scripts.OnEscapePressed(boxes[1])       # Esc vazgeçer
    assert boxes[1].text == "Greetings!" and g.PolyglotChatTranslator.GetReplies()[1].text == "Greetings!"

    g.PolyglotChatTranslator_Wheel("down", "click")        # çark yeni yazıyı gösterir
    assert g.PolyglotChatTranslatorWheel["items"][1].label.text == "Selamlar"


def test_chat_box_font_without_turkish_letters_is_replaced():
    lua, g = boot()
    assert g.PolyglotChatTranslator.GetSetting("fixFont") is True, "varsayılan: açık"
    lua.execute(r"""
        function FontBox(file)
            local box = NewEditBox("SAY")
            box.font = { file, 12, "" }
            function box:GetFont() return unpack(self.font) end
            function box:SetFont(f, size, flags) self.font = { f, size, flags } end
            return box
        end
        FRIZ, ROBOTO = "Fonts\\FRIZQT__.TTF", "Interface/AddOns/FlareUI/Media/Fonts/RobotoCondensed-Regular.ttf"
        ChatFrame1EditBox = FontBox(FRIZ)
        ChatFrame1EditBox.header = FontBox(FRIZ)
        ChatFrame2EditBox = FontBox(ROBOTO)
        -- konuşma balonu: yazı tipi ailesi; aile kendi yazı tipini vermez, Latin metni "roman" üyesi çizer
        BUBBLE_ROMAN, BUBBLE_KOREAN = FontBox(FRIZ), FontBox("Fonts\\2002.TTF")
        BUBBLE_ROMAN.font[2] = 13
        ChatBubbleFont = FontBox(FRIZ)
        function ChatBubbleFont:GetFont() return nil end
        function ChatBubbleFont:GetFontObjectForAlphabet(alphabet)
            return alphabet == "roman" and BUBBLE_ROMAN or BUBBLE_KOREAN
        end
    """)
    font = lua.eval("function(box) return table.concat(box.font, '|') end")
    box, header, other = g.ChatFrame1EditBox, g.ChatFrame1EditBox.header, g.ChatFrame2EditBox

    g.PolyglotChatTranslator.SetSetting("fixFont", True)   # kutular yeniden taranır
    assert font(box) == "Fonts\\ARIALN.TTF|12|", "ş, ğ içermeyen yazı tipi sohbet yazı tipiyle değişmeli"
    assert font(header) == "Fonts\\ARIALN.TTF|12|", "baştaki 'Say:' yazısı da"
    assert font(other) == g.ROBOTO + "|12|", "Türkçe harfleri olan yazı tipine dokunulmaz"
    assert font(g.BUBBLE_ROMAN) == "Fonts\\ARIALN.TTF|13|", "konuşma balonunun Latin yazı tipi de"
    assert font(g.BUBBLE_KOREAN) == "Fonts\\2002.TTF|12|", "öteki alfabelerin yazı tipine dokunulmaz"

    box.SetFont(box, g.FRIZ, 14, "OUTLINE")          # arayüz eklentisi yazı tipini yeniden verir
    assert font(box) == "Fonts\\ARIALN.TTF|14|OUTLINE", "boyut ve kenarlık korunur"
    other.SetFont(other, g.ROBOTO, 13, "")
    assert font(other) == g.ROBOTO + "|13|"

    g.PolyglotChatTranslator.SetSetting("fixFont", False)  # kapatılınca özgün yazı tipi geri gelir
    assert font(box) == g.FRIZ + "|14|OUTLINE" and font(header) == g.FRIZ + "|12|"
    assert font(g.BUBBLE_ROMAN) == g.FRIZ + "|13|"
    box.SetFont(box, g.FRIZ, 12, "")
    assert font(box) == g.FRIZ + "|12|"


def test_by_default_enter_sends_as_typed_and_shift_enter_translates():
    lua, g = boot(translate_all=False)
    assert g.PolyglotChatTranslator.GetSetting("auto") is False
    assert g.PolyglotChatTranslatorChatBar.autoToggle.label.text == "Çevirmen: açık"   # fork: main switch
    box = g.NewEditBox("PARTY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)                                   # Enter: olduğu gibi gider
    assert box.text == "kale kapısında buluşalım" and bridge.decode(screen(g)) is None

    lua.execute("SHIFT = true")
    g.PreSend(box)                                   # Shift+Enter: çevrilir
    assert box.text == ""
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_OUTGOING_AUTO, 1, "Party\n/p\nkale kapısında buluşalım")
    box.text = "hello"                               # köprü yazdı; Shift hâlâ basılı olsa da yeniden çevrilmez
    g.PreSend(box)
    assert box.text == "hello"

    box.text = "!gg"                                 # "!" çevrilecek mesajı da olduğu gibi gönderir
    g.PreSend(box)
    assert box.text == "gg"


def test_upgrade_turns_translate_all_off_once():
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(WOW_STUBS)
    lua.execute("PolyglotChatTranslatorDB = { auto = true, marker = true, autosend = true }")   # önceki sürümün kaydı
    load = lua.eval("function(src, name) return assert(loadstring(src, name)) end")
    for name in ADDON_FILES:
        with open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", name), encoding="utf-8") as f:
            load(f.read(), "@" + name)("PolyglotChatTranslator", lua.table())
    g = lua.globals()
    events = [f for f in g.FRAMES.values() if f.scripts.OnEvent]
    for frame in events:
        frame.scripts.OnEvent(frame, "ADDON_LOADED", "PolyglotChatTranslator")
    assert g.PolyglotChatTranslatorDB.auto is False, "geçişte bir kez kapatılır"
    g.PolyglotChatTranslatorDB.auto = True                 # kullanıcı sonradan açarsa
    for frame in events:
        frame.scripts.OnEvent(frame, "ADDON_LOADED", "PolyglotChatTranslator")
    assert g.PolyglotChatTranslatorDB.auto is True, "sonraki girişlerde kullanıcının seçimi korunur"


def test_shift_enter_sends_untranslated():
    lua, g = boot()
    box = g.NewEditBox("SAY")
    lua.execute("SHIFT = true")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert box.text == "kale kapısında buluşalım" and bridge.decode(screen(g)) is None
    lua.execute("SHIFT = false")
    g.PreSend(box)
    assert box.text == "", "Shift olmadan çevrilir"


def test_chat_bar_translate_toggle():
    _, g = boot()
    # Fork: the first chat button is the translator's main switch (the language buttons choose
    # whether and into what your messages are translated).
    toggle = g.PolyglotChatTranslatorChatBar.autoToggle
    assert toggle.label.text == "Çevirmen: açık"
    toggle.scripts.OnClick(toggle, "LeftButton")
    assert g.PolyglotChatTranslator.Active() is False and toggle.label.text == "Çevirmen: kapalı"
    assert g.PolyglotChatTranslator.GetSetting("auto") is True, "the chosen reply language is kept"
    box = g.NewEditBox("SAY")
    box.text = "kale kapısında buluşalım"
    g.PreSend(box)
    assert box.text == "kale kapısında buluşalım", "kapalıyken ne yazılırsa o gider"
    toggle.scripts.OnClick(toggle, "LeftButton")
    g.PreSend(box)
    assert box.text == "" and toggle.label.text == "Çevirmen: açık"


def test_chat_buttons_can_be_unlocked_moved_and_reset():
    _, g = boot()
    tf, bar = g.PolyglotChatTranslator, g.PolyglotChatTranslatorChatBar
    lock = bar.lock
    assert tf.GetSetting("chatBarLocked") is True

    bar.cx, bar.cy = 300, 400                        # kilitliyken sürüklemek konumu kaydetmez
    lock.scripts.OnDragStart(lock)
    lock.scripts.OnDragStop(lock)
    assert not tf.GetSetting("chatBarPos")

    assert any("kilitli" in n for n in lines(g.NOTES)), "kilitliyken sürükleme denemesi nedenini söylemeli"

    lock.scripts.OnClick(lock, "LeftButton")         # kilidi aç
    assert tf.GetSetting("chatBarLocked") is False
    tab = bar.autoToggle                             # düğmenin kendisinden tutup sürükle
    tab.scripts.OnDragStart(tab)
    bar.cx, bar.cy = 300, 400
    tf.SetSetting("auto", True)                      # sürüklenirken yenileme yerinden oynatmaz
    assert (bar.cx, bar.cy) == (300, 400)
    tab.scripts.OnDragStop(tab)
    saved = tf.GetSetting("chatBarPos")
    assert (saved[1], saved[3], saved[4]) == ("BOTTOMLEFT", 300, 400)
    bar.cx, bar.cy = 0, 0
    tf.SetSetting("auto", True)                      # herhangi bir yenilemede kayıtlı konuma döner
    assert (bar.cx, bar.cy) == (300, 400)

    lock.scripts.OnClick(lock, "LeftButton")         # kilitle
    assert tf.GetSetting("chatBarLocked") is True
    lock.scripts.OnClick(lock, "RightButton")        # sağ tık: sohbet sekmelerinin yanına geri al
    assert not tf.GetSetting("chatBarPos")
    slash(g, "kilit")
    assert tf.GetSetting("chatBarLocked") is False


def test_chat_buttons_snap_to_the_chat_tabs_like_a_magnet():
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(WOW_STUBS)
    # gerçek bir sohbet sekmesi: sağ alt köşesi (400, 300), sohbet penceresi %80 ölçekte
    lua.execute("""
        PolyglotChatTranslatorDB = { uiLanguage = "tr", forkDefaults = 1 }
        ChatFrame1 = { isDocked = true }
        local tab = CreateFrame("Button", "ChatFrame1Tab")
        tab.cx, tab.cy, tab.w, tab.scale = 380, 300, 20, 0.8
    """)
    load = lua.eval("function(src, name) return assert(loadstring(src, name)) end")
    for name in ADDON_FILES:
        with open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", name), encoding="utf-8") as f:
            load(f.read(), "@" + name)("PolyglotChatTranslator", lua.table())
    g = lua.globals()
    lua.execute("NOTES = {}; PolyglotChatTranslator.rethrow = true")
    lua.execute('PolyglotChatTranslator.On("notify", function(message) NOTES[#NOTES + 1] = message end)')
    for event in ("ADDON_LOADED", "PLAYER_LOGIN"):
        for frame in list(g.FRAMES.values()):
            if frame.scripts.OnEvent:
                frame.scripts.OnEvent(frame, event, "PolyglotChatTranslator")
    tf, bar = g.PolyglotChatTranslator, g.PolyglotChatTranslatorChatBar
    assert abs(bar.scale - 0.8) < 1e-9, "yapışıkken sohbet sekmesinin ölçeğini alır"

    tf.SetSetting("chatBarLocked", False)
    tab = bar.autoToggle
    tab.scripts.OnDragStart(tab)
    bar.cx, bar.cy = 900, 700                        # sekmelerden uzağa bırakıldı: orada kalır
    tab.scripts.OnDragStop(tab)
    assert tf.GetSetting("chatBarPos")[3] == 900 and bar.scale == 1

    tab.scripts.OnDragStart(tab)
    bar.cx, bar.cy = 330, 245                        # sekmenin sağ alt köşesi ekranda (320, 240): yakına bırakıldı, yapışır
    tab.scripts.OnDragStop(tab)
    assert not tf.GetSetting("chatBarPos") and abs(bar.scale - 0.8) < 1e-9
    assert any("yapıştı" in n for n in g.NOTES.values())


TURKISH_LETTERS = set("çğıöşüÇĞİÖŞÜ")


def test_english_interface_has_no_untranslated_text():
    lua, g = boot(language="en", translate_all=False, saved='offlineMy = "en"')
    tf = g.PolyglotChatTranslator

    # arayüzün her parçasını kur ve her ipucunu aç
    slash(g, "")                                     # pencere
    panel = g.PolyglotChatTranslatorOptions
    panel.scripts.OnShow(panel)                      # ayar sayfası
    for page in list(g.PolyglotChatTranslatorFrame.pages):
        tf.OpenOptions(page)
    g.PolyglotChatTranslator_Wheel("down", "click")        # çark
    g.PolyglotChatTranslatorWheel.scripts.OnMouseUp(g.PolyglotChatTranslatorWheel, "RightButton")
    for frame in list(g.FRAMES.values()):
        hook = lua.eval("function(f) return rawget(f.hooks, 'OnEnter') end")(frame)
        if hook:
            hook(frame)

    # bildirim ve sohbet çıktısı veren yollar
    bar = g.PolyglotChatTranslatorChatBar
    for command in ("yardim", "kare", "errors", "add", "lang", "service", "keys", "keys", "marker", "marker",
                    "auto", "auto", "lock", "lock", "offline", "offline", "offline xx yy", "dict", "dict tank",
                    "dict qwzx", "offline tr en"):
        slash(g, command)
        drain(g)
    bar.autoToggle.scripts.OnDragStart(bar.autoToggle)               # kilitliyken sürükleme uyarısı
    bar.lock.scripts.OnClick(bar.lock, "LeftButton")
    bar.lock.scripts.OnClick(bar.lock, "LeftButton")
    slash(g, "test")
    g.RunTimers()                                    # köprü yanıt vermedi
    lua.execute("NOW = NOW + 100; COMBAT = true")
    g.Filter("CHAT_MSG_SAY", "hello", "Bob", 3, "Player-1-OTHER")
    g.Click(3)                                       # savaşta: çeviri masaüstü penceresinde
    g.FilterLanguage("CHAT_MSG_SAY", "Aesire tiras", "Alli", 4, "Common", 7)
    g.Click(4)                                       # karakterin bilmediği dil: çevrilemez
    lua.execute("COMBAT = false")
    drain(g)
    tf.AddReply("One", "one")
    tf.AddReply("Two", "two")
    tf.AddReply("Three", "three")                    # sınır aşıldı uyarısı
    tf.RemoveReply(1)
    send = tf.SendNow
    send("Thanks!"); send("Thanks!")                 # spam uyarısı
    slash(g, "add hello")                            # savaşta değil ama bekleyen çeviri: zaman aşımı
    g.RunTimers()
    slash(g, "dict")                                 # sözlük penceresi
    slash(g, "dict qwzx")

    shown = [fs.text for fs in g.FONTSTRINGS.values()]
    shown += [lua.eval("function(f) return rawget(f, 'text') end")(f) or "" for f in g.FRAMES.values()]
    shown += lines(g.NOTES) + lines(g.PRINTS)
    leftovers = sorted({str(text) for text in shown
                        if isinstance(text, str) and TURKISH_LETTERS & set(text.replace("Türkçe", ""))})
    assert not leftovers, leftovers
    assert len([s for s in shown if isinstance(s, str) and s.strip()]) > 120, "yeterince yazı toplanmadı"
    assert bar.autoToggle.label.text == "Translator: on" and tf.GetReplies()[1].label == "Ready"


def test_language_default_and_switch():
    _, english = boot(language=None, translate_all=False, client="enUS")
    tf = english.PolyglotChatTranslator
    # Fork: a new installation takes the game client's language and does not ask.
    assert tf.GetSetting("uiLanguage") == "en" and tf.GetSetting("offlineMy") == "en"
    assert tf.GetSetting("offlineGame") == "de"
    _, french = boot(language=None, translate_all=False, client="frFR")
    assert french.PolyglotChatTranslator.GetSetting("uiLanguage") == "en"
    assert french.PolyglotChatTranslator.GetSetting("offlineMy") == "fr"
    lua, g = boot(language=None, translate_all=False, client="deDE")                # yeni kurulum
    tf = g.PolyglotChatTranslator
    assert tf.GetSetting("uiLanguage") == "de" and not tf.GetSetting("askLanguage")
    assert tf.GetSetting("offlineMy") == "de" and tf.GetSetting("offlineGame") == "en"
    assert tf.GetReplies()[1].label == "Hallo" and tf.GetReplies()[1].text == "Hello!"
    assert tf.T("Çevir") == "Übersetzen" and tf.LanguageName("ru") == "Russisch"
    tf.SetLanguage("en")
    assert tf.GetSetting("uiLanguage") == "en" and g.RELOADS == 1
    lua.execute("RELOADS = 0")
    tf.GetReplies()[1].label = "Hello"               # (the German label is not switched back; set it for the checks below)

    tf.UpdateReply(2, "label", "My own label")
    tf.SetLanguage("tr")                             # dil değişir, arayüz yeniden yüklenir
    assert tf.GetSetting("uiLanguage") == "tr" and not tf.GetSetting("askLanguage") and g.RELOADS == 1
    assert tf.GetReplies()[1].label == "Selam", "hazır gelen etiket yeni dile çevrilir"
    assert tf.GetReplies()[2].label == "My own label", "kullanıcının değiştirdiği etikete dokunulmaz"
    tf.SetLanguage("tr")                             # aynı dil: yeniden yükleme yok
    assert g.RELOADS == 1

    slash(g, "lang en")
    assert tf.GetSetting("uiLanguage") == "en" and g.RELOADS == 2 and tf.GetReplies()[1].label == "Hello"

    _, old = boot(language="en", translate_all=False)
    assert old.PolyglotChatTranslator.T("Çevir") == "Translate"
    _, turkish = boot()                              # önceki sürümden gelen kayıt: Türkçe kalır
    assert turkish.PolyglotChatTranslator.GetSetting("uiLanguage") == "tr" and turkish.PolyglotChatTranslator.T("Çevir") == "Çevir"


def test_errors_are_caught_and_recorded():
    lua, g = boot()
    lua.execute("PolyglotChatTranslator.rethrow = false")
    broken = g.PolyglotChatTranslator.Safe(lua.eval("function() error('bozuk') end"), "yedek")
    assert broken() == "yedek"
    assert "bozuk" in g.PolyglotChatTranslatorDB.errors[1] and any("Hata" in n for n in lines(g.NOTES))


def test_timeout_reports_receiver_state():
    _, g = boot()
    slash(g, "test")
    g.RunTimers()
    assert any("alıcı odakta: evet, alıcıdaki metin: 0 bayt" in n for n in lines(g.NOTES)), lines(g.NOTES)


def test_notifications_use_the_toast_not_the_chat():
    _, g = boot(toast=True)
    slash(g, "etiket")
    slash(g, "kare")
    assert lines(g.PRINTS) == [], "bilgi mesajları sohbete yazılmamalı"
    slash(g, "yardim")                               # açıkça istenen yardım sohbete yazılır
    assert len(g.PRINTS) == 2


def test_chat_tab_shows_desktop_window_while_selected():
    _, g = boot()
    bar = g.PolyglotChatTranslatorChatBar
    assert bar.shown
    tab = bar.appTab
    tab.scripts.OnClick(tab, "LeftButton")
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_APP_TOGGLE, 1, "show")
    advance(g, 0.35)
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_REQUEST, 2, "1L\nmy:lang\n[ping]\nok"), "köprü soruluyor"
    g.ReceiverPaste("[[TF:1]]ok")                    # köprü yanıt verdi: uyarı yok
    assert lines(g.NOTES) == []
    drain(g)
    g.FCFDock_SelectWindow()                         # başka bir sohbet sekmesi seçildi
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_APP_TOGGLE, 3, "hide")
    drain(g)
    g.FCFDock_SelectWindow()                         # zaten seçili değilken yeniden kare yollanmaz
    assert bridge.decode(screen(g)) is None

    slash(g, "")                                     # "Sohbet sekmesi" ayarı kapatılınca gizlenir
    g.PolyglotChatTranslator.SetSetting("chatBar", False)
    assert not bar.shown


def test_update_check_compares_versions():
    import updates
    assert updates.parse("v1.6.10") == (1, 6, 10)
    assert updates.parse("1.6.0") == updates.parse("1.6")
    assert updates.is_newer("1.6.10", "1.6.9")
    assert updates.is_newer("v1.7", "1.6.2")
    assert not updates.is_newer("1.6.2", "1.6.2")
    assert not updates.is_newer("1.6.1", "1.6.2")
    assert not updates.is_newer("", "1.6.2") and not updates.is_newer("1.6.3", "")
    with open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", "PolyglotChatTranslator.toc"), encoding="utf-8") as f:
        toc = f.read()
    assert "## Version: " + updates.current_version() in toc, "kaynaktan çalışırken sürüm .toc'tan gelir"


# ---- sol üst kare --------------------------------------------------------------------------
def test_frames_are_always_the_top_left_block_even_on_wide_screens():
    _, g = boot(strip=True)
    assert g.PolyglotChatTranslatorStrip is None, "üst kenar şeridi yok"
    slash(g, "test")
    frame = bridge.decode(screen(g))
    assert frame and frame.text == "1L\nmy:lang\n[test]\nThe connection works."
    g.ReceiverPaste("[[TF:1:tr:s]]Bağlantı çalışıyor.")   # yeni köprünün şerit işareti bir şey değiştirmez
    assert any("Bağlantı çalışıyor" in p for p in lines(g.NOTES))
    drain(g)
    slash(g, "test")
    assert bridge.decode(screen(g)).text.startswith("2L\nmy:lang"), "ikinci istek de büyük kare"


def test_long_quest_parts_are_shown_as_blocks_one_after_another():
    lua, g = boot(strip=True)
    lua.execute('PolyglotChatTranslator.Request("quest", "[q]", string.rep("x", 1000), function() end)')
    seen = []
    for _ in range(100):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 0.05)
        if not g.PolyglotChatTranslatorBridge.shown:
            break
    assert len(seen) == 3 and all(f.kind == bridge.KIND_PART for f in seen), seen


def test_bridge_skips_a_repeated_outgoing_frame_it_already_took():
    import types
    main = _bridge_main()
    calls = []
    fake = types.SimpleNamespace(config={"my_language": "tr", "game_language": "en"}, _parts={},
                                 _last_auto=None, _translate=lambda *args, **kw: calls.append((args, kw)))
    auto = bridge.KIND_OUTGOING_AUTO
    main.App._on_frame(fake, bridge.Frame(auto, 1, "Say\n/s\nselam"))
    main.App._on_frame(fake, bridge.Frame(auto, 2, "↻ Say\n/s\nselam"))      # ilki alınmıştı: atlanır
    assert len(calls) == 1
    main.App._on_frame(fake, bridge.Frame(auto, 3, "↻ Say\n/s\nnasılsın"))   # ilki kaçırılmıştı: çevrilir
    assert len(calls) == 2 and calls[1][0][2] == "[Say] sen" and calls[1][1]["prefix"] == "/s"
    main.App._on_frame(fake, bridge.Frame(auto, 4, "Say\n/s\nselam"))              # aynı mesajı yeniden yazmak serbest
    assert len(calls) == 3


def test_bridge_skips_a_repeated_request_it_already_took():
    import types
    main = _bridge_main()
    calls, pings = [], []
    fake = types.SimpleNamespace(config={"my_language": "tr", "game_language": "en"}, _parts={},
                                 _recent_requests={}, _translate=lambda *args: calls.append(args),
                                 _submit=lambda work: pings.append(work), _return_to_game=lambda *args: None)
    request = bridge.KIND_REQUEST
    main.App._on_frame(fake, bridge.Frame(request, 1, "5\nmy:lang\n[Say] Bob\nhello"))
    main.App._on_frame(fake, bridge.Frame(request, 2, "5\nmy:lang\n↻ [Say] Bob\nhello"))   # ilki alınmıştı
    assert calls == [("hello", "tr", "[Say] Bob", "detect", "5:tr")], calls
    main.App._on_frame(fake, bridge.Frame(request, 3, "6\nmy:lang\n↻ [Say] Bob\nhi"))      # ilki kaçırılmıştı
    assert calls[-1] == ("hi", "tr", "[Say] Bob", "detect", "6:tr"), "işaret çeviriye ve pencereye gitmez"
    main.App._on_frame(fake, bridge.Frame(request, 4, "7\nmy:lang\n↻ [ping]\nok"))         # yinelenen "[ping]"
    assert len(pings) == 1 and len(calls) == 2, "ping çevrilmeden yanıtlanır"
    for key in fake._recent_requests:                # 15 sn geçti: aynı no ve metin yeni bir istektir
        fake._recent_requests[key] -= main.RETRY_KEEP_SECONDS + 1
    main.App._on_frame(fake, bridge.Frame(request, 5, "5\nmy:lang\n↻ [Say] Bob\nhello"))
    assert len(calls) == 3 and fake._recent_requests and len(fake._recent_requests) == 1, fake._recent_requests


# ---- görev çevirisi ----------------------------------------------------------------------
QUEST_SETUP = r"""
QuestFrame = CreateFrame("Frame", "QuestFrame")
QuestFrame.CloseButton = CreateFrame("Button")
local function QuestFS(name, font)
    local fs = QuestFrame:CreateFontString()
    fs.font = { font, 13, "" }
    function fs:GetFont() return unpack(self.font) end
    function fs:SetFont(f, size, flags) self.font = { f, size, flags } end
    _G[name] = fs
end
QuestFS("QuestInfoTitleHeader", "Fonts\\MORPHEUS.TTF")
QuestFS("QuestInfoDescriptionText", "Fonts\\FRIZQT__.TTF")
QuestFS("QuestInfoObjectivesText", "Fonts\\FRIZQT__.TTF")
QuestFS("QuestProgressTitleText", "Fonts\\MORPHEUS.TTF")
QuestFS("QuestProgressText", "Fonts\\FRIZQT__.TTF")
PLAYER, QUEST_ID = "Sabri", 176
QUEST_BODY = string.rep("Hogger and his gnolls have been raiding the farms of Elwynn. ", 14)
function UnitName() return PLAYER end
function GetQuestID() return QUEST_ID end
function GetTitleText() return "Wanted: Hogger" end
function GetQuestText() return QUEST_BODY .. "\n\nBring me his claw, " .. PLAYER .. "." end
function GetObjectiveText() return "Kill Hogger." end
function GetProgressText() return "Is Hogger dead yet?" end
function QuestInfo_Display()                      -- oyunun yaptığı gibi yazıları doldurur
    QuestInfoTitleHeader:SetText(GetTitleText())
    QuestInfoDescriptionText:SetText(GetQuestText())
    QuestInfoObjectivesText:SetText(GetObjectiveText())
end
"""
BODY_FONT = "Interface\\AddOns\\PolyglotChatTranslator\\Fonts\\Alegreya.ttf"
TITLE_FONT = "Interface\\AddOns\\PolyglotChatTranslator\\Fonts\\Metamorphous-Regular.ttf"


def _bridge_main():
    import importlib.machinery
    import importlib.util
    path = os.path.join(ROOT, "app", "main.pyw")
    loader = importlib.machinery.SourceFileLoader("tf_bridge_main", path)
    spec = importlib.util.spec_from_loader("tf_bridge_main", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


# ---- masaüstü penceresinin kanal seçicisi ------------------------------------------------
class _FakeEntry:
    def __init__(self):
        self.text = ""

    def get(self):
        return self.text

    def delete(self, *_):
        self.text = ""

    def insert(self, _index, text):
        self.text = text

    def configure(self, **_):
        pass


def _fake_window(main, **config):
    """App'in yazı kutusu ve kanal yöntemleri, Tk olmadan: gönderilenler sent'e yazılır."""
    import json
    import types
    fake = types.SimpleNamespace(config=json.loads(json.dumps(main.DEFAULT_CONFIG)), _asking_name=False,
                                 entry=_FakeEntry(), sent=[], written=[], saves=[], typing=[], button={})
    fake.config.update(config)
    fake.channel_button = types.SimpleNamespace(configure=lambda **kw: fake.button.update(kw))
    for name in ("_entry_submit", "_show_channel", "_set_channel", "_ask_recipient", "_recipient_entered",
                 "_stop_typing"):
        setattr(fake, name, getattr(main.App, name).__get__(fake))
    fake._translate = lambda text, _target, meta, mode, prefix="": fake.sent.append((prefix, text, meta, mode))
    fake._leave_typing = lambda: fake.typing.append("leave")
    fake._start_typing = lambda: fake.typing.append("start")
    fake._set_activatable = lambda _on: None
    fake._show_hint = lambda: None
    fake.root = types.SimpleNamespace(after_idle=lambda _fn: None)
    fake._write = lambda parts: fake.written.extend(parts)
    fake._save_channel = lambda: fake.saves.append((fake.config["window_channel"], list(fake.config["recent_whispers"])))
    return fake


def _submit(fake, text):
    fake.entry.text = text
    return fake._entry_submit(None)


def test_window_channel_helpers():
    main = _bridge_main()
    main.i18n.set_language("tr")
    assert main.whisper_prefix("  Dark   Mage ") == "/cw Dark Mage", "iki kelimelik ad /cw ister"
    assert main.whisper_prefix("Jaina") == "/w Jaina" and main.whisper_prefix("  ") == ""
    assert main.whisper_name("/cw Dark Mage") == "Dark Mage" and main.whisper_name("/W Jaina") == "Jaina"
    assert main.whisper_name("/p") == "" and main.whisper_name("/w") == "" and main.whisper_name("") == ""
    assert main.recipient_from_text("/cw Yunoh Dedale") == "Yunoh Dedale"
    assert main.recipient_from_text(" Yunoh  Dedale ") == "Yunoh Dedale"
    assert main.channel_label("") == "Oyundaki kanal ▾" and main.channel_label("/p") == "Grup ▾"
    assert main.channel_label("/cw Dark Mage") == "Fısıltı: Dark Mage ▾"
    assert main.channel_label("/w Averyveryverylongname") == "Fısıltı: Averyveryveryl… ▾"
    assert main.channel_label("/2") == "/2 ▾", "elle yazılmış başka kanal olduğu gibi gösterilir"
    assert main.saved_channel({"window_channel": "/g"}) == "/g"
    assert main.saved_channel({"window_channel": "hello"}) == "" and main.saved_channel({"window_channel": 3}) == ""
    assert main.saved_channel({}) == ""
    recent = main.remember_recipient(["Jaina", "dark mage", "A", "B", "C"], "Dark  Mage")
    assert recent == ["Dark Mage", "Jaina", "A", "B", "C"], "aynı ad bir kez, en yenisi başta"
    assert main.remember_recipient(recent, "Thrall") == ["Thrall", "Dark Mage", "Jaina", "A", "B"], "en fazla 5"
    assert main.remember_recipient("bozuk", "") == [] and main.remember_recipient([3, " ", "Bob"], "") == ["Bob"]
    main.i18n.set_language("en")
    try:
        assert main.channel_label("") == "Game's channel ▾" and main.channel_label("/g") == "Guild ▾"
        assert main.channel_label("/w Jaina") == "Whisper: Jaina ▾"
    finally:
        main.i18n.set_language("tr")


def test_window_sends_to_the_chosen_channel_and_remembers_it():
    main = _bridge_main()
    main.i18n.set_language("tr")
    win = _fake_window(main)
    win._show_channel()
    assert win.button == {"text": "Oyundaki kanal ▾", "style": "TF.Rail.TButton"}
    _submit(win, "selam")                                # seçim yok: oyundaki kanal (önek yok), bugünkü gibi
    assert win.sent[-1] == ("", "selam", "[elle] sen", "manual") and win.typing[-1] == "leave"

    win._set_channel("/p")
    assert win.button["text"] == "Grup ▾" and win.saves[-1] == ("/p", []), "seçim hemen kaydedilir"
    _submit(win, "tank hazır mı")
    assert win.sent[-1] == ("/p", "tank hazır mı", "[elle /p] sen", "manual")
    _submit(win, "/1 grup arıyoruz")                     # elle yazılan önek yalnızca bu mesaj için
    assert win.sent[-1][:2] == ("/1", "grup arıyoruz") and win.config["window_channel"] == "/p"
    _submit(win, "/cw Yunoh Dedale merhaba")             # elle fısıltı: son alıcılara girer, seçim değişmez
    assert win.sent[-1][:2] == ("/cw Yunoh Dedale", "merhaba")
    assert win.config["recent_whispers"] == ["Yunoh Dedale"] and win.config["window_channel"] == "/p"

    win._ask_recipient()                                 # menüde "Fısıltı…": kutu adı sorar
    assert win._asking_name and win.button["text"] == "Kime?" and win.typing[-1] == "start"
    sent = len(win.sent)
    assert _submit(win, "Dark Mage") == "break"
    assert len(win.sent) == sent, "ad yazılınca mesaj gönderilmez"
    assert not win._asking_name and win.typing[-1] == "start", "yazma sürer: sıradaki mesaj bu kişiye"
    assert win.config["window_channel"] == "/cw Dark Mage"
    assert win.config["recent_whispers"] == ["Dark Mage", "Yunoh Dedale"]
    assert win.button["text"] == "Fısıltı: Dark Mage ▾"
    _submit(win, "nasılsın")
    assert win.sent[-1][:2] == ("/cw Dark Mage", "nasılsın")

    win._ask_recipient()
    _submit(win, "Jaina")                                # tek kelimelik ad /w ile
    _submit(win, "hi")
    assert win.sent[-1][:2] == ("/w Jaina", "hi")

    win._ask_recipient()
    _submit(win, "Bir Iki Uc")                           # en çok iki kelime: alıcı değişmez
    assert win.config["window_channel"] == "/w Jaina" and win.written[-1][1] == "error"
    assert win.typing[-1] == "leave"
    win._ask_recipient()
    win._stop_typing()                                   # ad yazılmadan çıkıldı (Esc ya da oyuna tıklama)
    assert not win._asking_name and win.button["text"] == "Fısıltı: Jaina ▾"

    off = _fake_window(main, window_auto_send=False, window_channel="/g")
    off._show_channel()                                  # yalnızca pano: kanal kullanılmaz, düğme sönük
    assert off.button == {"text": "Lonca ▾", "style": "TF.RailOff.TButton"}
    _submit(off, "selam")
    assert off.sent[-1][:3] == ("", "selam", "[elle] sen")

    win._ask_recipient()                                 # Ctrl+Enter de adı kaydeder, çevirmez
    win._entry_translate_only = main.App._entry_translate_only.__get__(win)
    win.entry.text = "Thrall"
    assert win._entry_translate_only(None) == "break" and win.config["window_channel"] == "/w Thrall"


def _quest_boot():
    lua, g = boot()
    lua.execute(QUEST_SETUP)
    for frame in list(g.FRAMES.values()):            # sonradan yüklenen arayüz: düğmeler bağlanır
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, "ADDON_LOADED", "Blizzard_UIPanels_Game")
    return lua, g


def _fire(g, event):
    for frame in list(g.FRAMES.values()):
        if frame.scripts.OnEvent:
            frame.scripts.OnEvent(frame, event)


def _collect_frames(g):
    seen = []
    for _ in range(400):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1] != frame):
            seen.append(frame)
        advance(g, 0.05)
        if not g.PolyglotChatTranslatorBridge.shown:
            break
    return seen


def _assemble(frames):
    import types
    main = _bridge_main()
    fake = types.SimpleNamespace(_parts={})
    whole = None
    for frame in frames:
        whole = main.App._collect_part(fake, frame.text) or whole
    return main, fake, whole


ANSWER = ("Aranıyor: Hogger\n\nHogger ve gnollları |cff Elwynn çiftliklerine saldırıyor.\n\n"
          "Pençesini getir, Sabri.\n\nHogger'ı öldür.\n")


def test_quest_translation_replaces_the_quest_text_in_place():
    lua, g = _quest_boot()
    tf = g.PolyglotChatTranslator
    lua.execute("QuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    button = tf.QuestButtons[1]
    assert button.label.text == "[TR]"
    button.scripts.OnClick(button)
    assert button.label.text == "[...]", "beklerken düğme gösterir"
    assert tf.QuestPanel() is None, "yerinde çeviride panel açılmaz"
    assert g.ReceiverFocused(), "çeviri alıcı kutusuna geri yapıştırılacak"

    frames = _collect_frames(g)
    assert len(frames) == 3 and all(f.kind == bridge.KIND_PART for f in frames), frames
    main, fake, whole = _assemble(frames)
    request_id, target, meta, text = whole.split("\n", 3)
    assert (request_id, target, meta) == ("1L", "quest", "[görev]")
    assert text.startswith("Wanted: Hogger\n\nHogger and his gnolls")
    assert text.endswith("\n\nBring me his claw, Sabri.\n\nKill Hogger."), text[-80:]
    assert fake._parts == {}, "tamamlanan istek unutulur"

    answer = main.quest_line(ANSWER)
    assert answer == ("Aranıyor: Hogger<br><br>Hogger ve gnollları |cff Elwynn çiftliklerine saldırıyor.<br><br>"
                      "Pençesini getir, Sabri.<br><br>Hogger'ı öldür.")
    g.ReceiverPaste("[[TF:1:tr]]" + answer)
    title, body, goal = g.QuestInfoTitleHeader, g.QuestInfoDescriptionText, g.QuestInfoObjectivesText
    assert title.text == "Araniyor: Hogger", "oyunun yazı tipinde olmayan ı, ş, ğ en yakın harfle yazılır"
    assert title.font[1] == "Fonts\\MORPHEUS.TTF" and title.font[2] == 13, "başlık oyunun kendi yazı tipiyle"
    assert body.text == "Hogger ve gnolllari ||cff Elwynn çiftliklerine saldiriyor.\n\nPençesini getir, Sabri."
    assert body.font[1] == "Fonts\\FRIZQT__.TTF" and body.font[2] == 13, "metin oyunun kendi yazı tipiyle"
    assert goal.text == "Hogger'i öldür."
    assert button.label.text == "[TR]" and tf.QuestPanel() is None, "çeviri yerinde: panel açılmaz"
    assert not g.ReceiverFocused()

    entry = g.PolyglotChatTranslatorDB.quests.tr[176]          # görev kütüphanesi (hesap geneli)
    assert entry.title == "Aranıyor: Hogger" and entry.who == "Sabri"
    assert entry.objective == "Hogger'ı öldür."

    button.scripts.OnClick(button)                       # özgün metne dön
    assert title.text == "Wanted: Hogger" and goal.text == "Kill Hogger."
    assert body.font[1] == "Fonts\\FRIZQT__.TTF" and title.font[1] == "Fonts\\MORPHEUS.TTF"
    assert g.PolyglotChatTranslatorDB.questAuto is False

    button.scripts.OnClick(button)                       # yeniden: kütüphaneden, köprüye sorulmaz
    assert not g.PolyglotChatTranslatorBridge.shown and title.text == "Araniyor: Hogger"

    lua.execute('PLAYER = "Ali"; QuestInfo_Display()')   # başka karakter, aynı görev: çevrimdışı
    g.RunTimers()                                        # çeviri bir sonraki karede yazılır
    assert not g.PolyglotChatTranslatorBridge.shown
    assert body.text.endswith("Pençesini getir, Ali."), body.text
    assert title.text == "Araniyor: Hogger"

    lua.execute("QUEST_ID = 177; function GetTitleText() return 'Other quest' end; QuestInfo_Display()")
    g.RunTimers()
    assert title.text == "Other quest" and body.font[1] == "Fonts\\FRIZQT__.TTF", "bilinmeyen görev özgün kalır"

    lua.execute("QUEST_ID = 176; function GetTitleText() return 'Wanted: Hogger' end; QuestInfo_Display()")
    g.RunTimers()
    assert title.text == "Araniyor: Hogger"
    g.QuestFrame.hooks.OnHide(g.QuestFrame)              # pencere kapandı: özgün metin ve yazı tipi geri
    assert title.text == "Wanted: Hogger" and body.font[1] == "Fonts\\FRIZQT__.TTF"


def _translated_quest(lang="tr", setup=""):
    lua, g = _quest_boot()
    lua.execute(setup + "\nQuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    g.RunTimers()
    button = g.PolyglotChatTranslator.QuestButtons[1]
    button.scripts.OnClick(button)
    _collect_frames(g)
    g.ReceiverPaste("[[TF:1:" + lang + "]]" + _bridge_main().quest_line(ANSWER))
    return lua, g, button


def test_quest_library_is_only_used_for_the_same_text():
    lua, g, _ = _translated_quest()
    title, body = g.QuestInfoTitleHeader, g.QuestInfoDescriptionText
    assert title.text == "Araniyor: Hogger"
    lua.execute('QUEST_BODY = "The text changed in a patch."; QuestInfo_Display()')
    g.RunTimers()
    assert body.text.startswith("The text changed in a patch."), "başka metne eski çeviri yazılmaz"
    assert title.text == "Araniyor: Hogger", "metni değişmeyen başlığın çevirisi kalır"
    # köprü bu oturumda yanıt verdi: değişen bölüm ondan kendiliğinden istenir (başlık ve hedef gönderilmez)
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nThe text changed in a patch.\n\nBring me his claw, Sabri.")
    assert "Wanted: Hogger" not in frames[0].text and "Kill Hogger." not in frames[0].text
    lua.execute('QUEST_BODY = string.rep("Hogger and his gnolls have been raiding the farms of Elwynn. ", 14)')
    lua.execute('PLAYER = "Sabrina"; QuestInfo_Display()')
    g.RunTimers()
    assert body.text.endswith("Pençesini getir, Sabrina."), body.text


def test_quest_fonts_follow_my_language():
    _, g, _ = _translated_quest("ru")                     # Metamorphous'ta Kiril harfleri yok
    title, body = g.QuestInfoTitleHeader, g.QuestInfoDescriptionText
    assert title.text == "Aranıyor: Hogger" and title.font[1] == "Fonts\\MORPHEUS.TTF"
    assert body.font[1] == BODY_FONT
    _, g, _ = _translated_quest("ja")                     # Çince, Japonca...: oyunun yazı tipi kalır
    assert g.QuestInfoTitleHeader.font[1] == "Fonts\\MORPHEUS.TTF"
    assert g.QuestInfoDescriptionText.font[1] == "Fonts\\FRIZQT__.TTF"
    assert g.QuestInfoDescriptionText.text.startswith("Hogger ve gnollları")


def test_quest_title_decoration_is_kept_and_not_translated():
    deco = "|Hquest_decoration:1|h|A:questlog-questtypeicon-dungeon:16:16|a|h "
    lua, g, button = _translated_quest(setup="function GetTitleText() return '" + deco + "Wanted: Hogger' end")
    assert g.QuestInfoTitleHeader.text == deco + "Araniyor: Hogger"
    button.scripts.OnClick(button)
    assert g.QuestInfoTitleHeader.text == deco + "Wanted: Hogger"


def test_quest_translation_with_changed_paragraphs_opens_the_panel():
    lua, g = _quest_boot()
    tf = g.PolyglotChatTranslator
    lua.execute("QuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    button = tf.QuestButtons[1]
    button.scripts.OnClick(button)
    _collect_frames(g)
    g.ReceiverPaste("[[TF:1:tr]]Aranıyor: Hogger<br><br>Hepsi tek paragrafta.")
    panel = tf.QuestPanel()
    assert panel.shown and panel.text.text == "Aranıyor: Hogger\n\nHepsi tek paragrafta."
    assert g.QuestInfoTitleHeader.text == "Wanted: Hogger", "yerine yazılamayan çeviri pencereye dokunmaz"
    assert not g.PolyglotChatTranslatorDB.quests, "parçaları tutmayan çeviri saklanmaz"


def test_quest_progress_page_and_missing_bridge():
    lua, g = _quest_boot()
    tf = g.PolyglotChatTranslator
    _fire(g, "QUEST_PROGRESS")
    lua.execute("QuestProgressTitleText:SetText(GetTitleText()); QuestProgressText:SetText(GetProgressText())")
    button = tf.QuestButtons[1]
    button.scripts.OnClick(button)
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nWanted: Hogger\n\nIs Hogger dead yet?"), frames
    g.RunTimers()                                    # köprü yanıt vermedi
    panel = tf.QuestPanel()
    assert "PolyglotChatTranslator.exe" in panel.text.text, panel.text.text
    assert button.label.text == "[TR]"

    _fire(g, "QUEST_DETAIL")                         # yeni sayfa: eski not kapanır
    assert not panel.shown


def test_quest_page_with_a_part_missing_from_the_pack():
    """Pakette görevin başlığı var, ilerleme metni yok (95776): başlık yine çevrilir; eksik bölüm önce
    tıklamayla, köprü yanıt verdikten sonra kendiliğinden istenir ve kütüphaneye girer."""
    lua, g = _quest_boot()
    tf = g.PolyglotChatTranslator
    lua.execute("""
        PolyglotChatTranslatorQuestPacks = { tr = { Get = function(id)
            if id == 95776 or id == 95777 then return { title = "Tek İyi Brinescale...", reward = "Döndün." } end
        end } }
        QUEST_ID = 95776
        PROGRESS = "They are a foe worthy of my blade."
        function GetTitleText() return "The Only Good Brinescale..." end
        function GetProgressText() return PROGRESS end
    """)
    title, body = g.QuestProgressTitleText, g.QuestProgressText
    button = tf.QuestButtons[1]

    def open_page():
        _fire(g, "QUEST_PROGRESS")
        lua.execute("QuestProgressTitleText:SetText(GetTitleText()); QuestProgressText:SetText(GetProgressText())")
        g.RunTimers()                                # çeviri bir sonraki karede yazılır

    open_page()
    assert title.text == "Tek Iyi Brinescale...", "paketteki başlık, ilerleme metni olmasa da yazılır"
    assert body.text == "They are a foe worthy of my blade.", "çevirisi olmayan bölüm özgün kalır"
    assert not g.PolyglotChatTranslatorBridge.shown, "köprü yanıt vermediyse kendiliğinden istek gönderilmez"

    button.scripts.OnClick(button)                   # köprü hiç yanıt vermedi: tıklama özgün metne döner
    assert title.text == "The Only Good Brinescale..." and not g.PolyglotChatTranslatorBridge.shown
    button.scripts.OnClick(button)                   # çeviri yeniden açılır: yalnızca eksik bölüm istenir
    assert button.label.text == "[...]" and title.text == "Tek Iyi Brinescale..."
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nThey are a foe worthy of my blade."), frames
    assert "Brinescale" not in frames[0].text, "paketteki başlık yeniden çevirtilmez"
    g.ReceiverPaste("[[TF:1:tr]]Kılıcıma layık bir düşman.")
    assert body.text == "Kilicima layik bir düsman." and title.text == "Tek Iyi Brinescale..."
    entry = g.PolyglotChatTranslatorDB.quests.tr[95776]
    assert entry.progress == "Kılıcıma layık bir düşman." and entry.title is None, "yalnızca gelen bölüm saklanır"

    lua.execute("QuestFrame.hooks.OnHide(QuestFrame)")
    open_page()                                      # yeniden: başlık paketten, ilerleme kütüphaneden
    assert body.text == "Kilicima layik bir düsman." and title.text == "Tek Iyi Brinescale..."
    assert not g.PolyglotChatTranslatorBridge.shown
    button.scripts.OnClick(button)                   # tamamı çevrili: tıklama özgün metne döner
    assert body.text == "They are a foe worthy of my blade." and title.text == "The Only Good Brinescale..."
    button.scripts.OnClick(button)

    lua.execute('QUEST_ID = 95777; PROGRESS = "Is their leader dead?"')
    lua.execute("REAL_PENDING = PolyglotChatTranslator.ChatPending; PolyglotChatTranslator.ChatPending = function() return true end")
    open_page()                                      # köprü sohbete bir çeviri yazmak üzere: araya girilmez
    assert title.text == "Tek Iyi Brinescale..." and not g.PolyglotChatTranslatorBridge.shown
    lua.execute("PolyglotChatTranslator.ChatPending = REAL_PENDING; QuestFrame.hooks.OnHide(QuestFrame)")
    assert not tf.ChatPending()
    open_page()                                      # köprü artık yanıt verdi: eksik bölüm kendiliğinden istenir
    assert title.text == "Tek Iyi Brinescale..." and button.label.text == "[...]"
    frames = _collect_frames(g)
    assert len(frames) == 1 and frames[0].text.endswith("\nIs their leader dead?"), frames
    g.ReceiverPaste("[[TF:2:tr]]Liderleri öldü mü?")
    assert body.text == "Liderleri öldü mü?" and tf.QuestPanel() is None
    assert g.PolyglotChatTranslatorDB.quests.tr[95777].progress == "Liderleri öldü mü?"

    lua.execute('QUEST_ID = 95777; PROGRESS = "A third text."')
    open_page()
    _collect_frames(g)
    g.RunTimers()                                    # kendiliğinden istek yanıtsız kaldı: not paneli açılmaz
    assert tf.QuestPanel() is None and body.text == "A third text." and button.label.text == "[TR]"

    lua.execute('NOW = NOW + 61; PROGRESS = "A fourth text."')
    open_page()                                      # bekleme doldu ama köprü yanıt vermedi: kendiliğinden istek yok
    assert not g.PolyglotChatTranslatorBridge.shown and body.text == "A fourth text."
    assert not tf.BridgeAlive()
    button.scripts.OnClick(button)                   # köprü yanıt vermiyor: tıklama özgün metne döner
    assert title.text == "The Only Good Brinescale..." and not g.PolyglotChatTranslatorBridge.shown
    button.scripts.OnClick(button)                   # çeviri yeniden açılır, eksik bölüm istenir; köprü çeviremedi
    _collect_frames(g)
    g.ReceiverPaste("[[TF:4:tr]](çeviri yapılamadı: zaman aşımı)")
    assert body.text == "A fourth text.", "köprünün hata satırı görevin yerine yazılmaz"
    assert "zaman aşımı" in tf.QuestPanel().text.text, "hata, not panelinde gösterilir"
    assert g.PolyglotChatTranslatorDB.quests.tr[95777].progress == "Liderleri öldü mü?", "hata satırı kütüphaneye girmez"


def test_quest_texts_missing_from_the_pack_are_captured():
    """Toplayıcı: paketin bilmediği görev metni, karakter adı ayıklanarak kayda yazılır."""
    lua, g = _quest_boot()
    lua.execute("""
        PolyglotChatTranslatorQuestPacks = { tr = { Get = function(id)
            if id == 95776 then return { title = "Tek İyi Brinescale..." } end
            if id == 176 then return { title = "Aranıyor: Hogger", progress = "Hogger öldü mü?" } end
        end } }
        QUEST_ID = 95776
        PROGRESS = "They are a foe worthy of my blade, Sabri.\\r\\n\\r\\nReturn when it is done."
        function GetTitleText() return "The Only Good Brinescale..." end
        function GetProgressText() return PROGRESS end
        function GetRewardText() return "You have done well, Sabri." end
        function UnitClass() return "Warrior", "WARRIOR" end
        function UnitRace() return "Orc", "Orc" end
        function GetLocale() return "enUS" end
        function GetBuildInfo() return "1.60.1", "71346" end
    """)
    db = g.PolyglotChatTranslatorDB
    _fire(g, "QUEST_PROGRESS")
    entry = db.questTexts[95776]
    assert entry.progress.text == "They are a foe worthy of my blade, $N.\n\nReturn when it is done."
    assert entry.title is None, "paketin bildiği metin kaydedilmez"
    assert (entry.progress["class"], entry.progress.race) == ("Warrior", "Orc")
    assert (entry.progress.locale, entry.progress.build) == ("enUS", "1.60.1.71346")
    entry.progress.mark = True
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[95776].progress.mark, "aynı metin yeniden yazılmaz"
    _fire(g, "QUEST_COMPLETE")
    assert db.questTexts[95776].reward.text == "You have done well, $N."

    lua.execute('QUEST_ID = 176; PROGRESS = "Is Hogger dead yet?"')
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[176] is None, "paketin bildiği görev kaydedilmez"
    lua.execute('QUEST_ID = 95999; PolyglotChatTranslatorDB.questAuto = false')
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[95999] is None, "görev çevirisi kapalıyken toplanmaz"
    lua.execute('PolyglotChatTranslatorDB.questAuto = true; PolyglotChatTranslatorQuestPacks = nil')
    _fire(g, "QUEST_PROGRESS")
    assert db.questTexts[95999] is None, "paket yoksa neyin eksik olduğu bilinmez: toplanmaz"



def test_quest_command_without_open_quest():
    lua, g = _quest_boot()
    lua.execute("QuestFrame:Hide()")
    slash(g, "görev")
    assert "görev" in lines(g.NOTES)[-1].lower()


def test_bridge_drops_stale_or_broken_parts():
    import types
    main = _bridge_main()
    fake = types.SimpleNamespace(_parts={})
    assert main.App._collect_part(fake, "7\n2\n2\nworld") is None
    assert main.App._collect_part(fake, "7\nx\n2\nbad") is None
    assert main.App._collect_part(fake, "7\n3\n2\nbad") is None
    assert main.App._collect_part(fake, "7\n1\n2\nhello ") == "hello world"


def _load_quest_pack(lua, addon_name):
    """Gerçek LoadOnDemand görev paketini (Pack.lua + Data_*.lua) Lua 5.1 içinde yükler."""
    pack_dir = os.path.join(ROOT, "addon", addon_name)
    toc_path = os.path.join(pack_dir, addon_name + ".toc")
    ns = lua.table()
    with open(toc_path, encoding="utf-8") as f:
        files = [line.strip() for line in f if line.strip().endswith(".lua") and not line.startswith("#")]
    for fname in files:
        with open(os.path.join(pack_dir, fname), encoding="utf-8") as f:
            chunk = lua.eval("function(...) " + f.read() + "\nend")
            chunk(addon_name, ns)
    return True


def test_romanian_titles_use_the_gothic_font_with_a_close_letter():
    lua, g = _quest_boot()
    lua.execute("QuestInfo_Display()")
    _fire(g, "QUEST_DETAIL")
    g.RunTimers()
    button = g.PolyglotChatTranslator.QuestButtons[1]
    button.scripts.OnClick(button)
    _collect_frames(g)
    answer = "Țintă: Hogger\n\nP1 ț.\n\nP2, Sabri.\n\nUcide-l.\n"
    g.ReceiverPaste("[[TF:1:ro]]" + _bridge_main().quest_line(answer))
    title = g.QuestInfoTitleHeader
    assert title.text == "Ţintă: Hogger" and title.font[1] == TITLE_FONT, (title.text, title.font[1])
    assert g.QuestInfoDescriptionText.text.startswith("P1 ț."), "metin yazı tipinde ț var"


def test_missing_quest_pack_is_recommended_once():
    _, g, button = _translated_quest()                    # Türkçe paket kurulu değil: köprüye soruldu
    hint = [n for n in lines(g.NOTES) if "TranslateQuest Forever TR" in n]
    assert len(hint) == 1, lines(g.NOTES)
    button.scripts.OnClick(button)
    button.scripts.OnClick(button)
    assert len([n for n in lines(g.NOTES) if "TranslateQuest Forever" in n]) == 1, "oturumda bir kez"


def _toggle(window, name):
    """The switch with this name in the addon's window."""
    found = [t for t in window.toggles.values() if t.name == name]
    assert len(found) == 1, name
    return found[0]


def test_window_has_the_quest_option_and_opens_the_quest_settings():
    lua, g = boot()
    tf = g.PolyglotChatTranslator
    tf.ToggleWindow()
    window = g.PolyglotChatTranslatorFrame
    toggle = _toggle(window, "Görevleri kendiliğinden çevir")
    assert toggle.value is True, "pencerede, varsayılan açık"
    toggle.scripts.OnClick(toggle)
    assert g.PolyglotChatTranslatorDB.questAuto is False and toggle.value is False
    tf.SetSetting("questAuto", True)                     # görev penceresindeki düğme de aynı ayarı değiştirir
    assert toggle.value is True
    tf.OpenOptions("quests")
    assert window.selected == "quests" and window.pages.quests.shown and not window.pages.start.shown


def test_offline_quest_pack_respects_user_library_and_retail_guard():
    lua, g = _quest_boot()
    lua.execute("""
        PLAYER = "Sabri"
        function UnitClass() return "Warrior", "WARRIOR" end
        function UnitRace() return "Orc", "Orc" end
        function UnitSex() return 3 end
        PolyglotChatTranslatorQuestPacks = {
            tr = {
                flavors = { forever = true, classic = true },
                Get = function(id)
                    if id == 176 then
                        return {
                            title = "Paket Baslik",
                            description = "Selam {name}, {class} {race} $Gbay:bayan; $N!",
                            objective = "Paket Hedef",
                        }
                    end
                end,
            },
        }
        QuestInfo_Display()
    """)
    _fire(g, "QUEST_DETAIL")
    button = g.PolyglotChatTranslator.QuestButtons[1]
    button.scripts.OnClick(button)
    assert g.QuestInfoTitleHeader.text == "Paket Baslik"
    assert g.QuestInfoDescriptionText.text == "Selam Sabri, Warrior Orc bayan Sabri!"

    # Kullanıcının kendi kayıtlı çevirisi çevrimdışı paketten önceliklidir
    lua.execute("""
        PolyglotChatTranslatorDB.quests = { tr = { [176] = {
            title = "Kendi Cevirim",
            description = "Kendi Aciklamam",
            objective = "Kendi Hedefim",
            who = "Sabri",
        } } }
    """)
    g.PolyglotChatTranslator.QuestRefresh()
    assert g.QuestInfoTitleHeader.text == "Kendi Cevirim"

    # Retail istemcide Forever/Classic paketi kullanılmaz
    lua.execute("PolyglotChatTranslatorDB.quests = nil; WOW_PROJECT_ID = 1; WOW_PROJECT_MAINLINE = 1")
    assert g.PolyglotChatTranslator.QuestPack("tr") is None


# ---- fork: German default, recognised languages, automatic translation, reply languages -----------
FORK = 'forkDefaults = 1, windowDefault = 1, offlineMy = "de", offlineGame = "en", languagesSet = true'


def _alive(g):
    """The desktop program answers once, so lines may be translated on their own."""
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en]]ok")
    drain(g)
    g.NOTES, g.PRINTS, g.CHATLINES = g.lua_table(), g.lua_table(), g.lua_table()


def _fetch_after_prefetch(lua, g):
    """Fork: an incoming line is first sent to be translated ahead (no keyboard taken), the answer is
    asked for a moment later. Returns the frame of that later request."""
    frame = bridge.decode(screen(g))
    assert frame is not None and frame.kind == bridge.KIND_PREFETCH, frame
    drain(g)
    lua.execute("NOW = NOW + 2")
    g.RunTimers()
    return bridge.decode(screen(g))


def _fork_boot(extra=""):
    lua, g = boot(language="de", translate_all=False, saved=FORK + extra)
    g.lua_table = lua.table
    return lua, g


def _shown(g):
    return lines(g.CHATLINES) + lines(g.PRINTS)


def test_fork_first_start_makes_a_turkish_installation_german():
    lua = lua51.LuaRuntime(unpack_returned_tuples=True)
    lua.execute(WOW_STUBS)
    lua.execute('function GetLocale() return "deDE" end')
    lua.execute('PolyglotChatTranslatorDB = { uiLanguage = "tr", offlineMy = "tr", offlineGame = "en", bridgeMy = "tr", marker = true }')
    load = lua.eval("function(src, name) return assert(loadstring(src, name)) end")
    for name in ADDON_FILES:
        with open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", name), encoding="utf-8") as f:
            load(f.read(), "@" + name)("PolyglotChatTranslator", lua.table())
    g = lua.globals()
    for event in ("ADDON_LOADED", "PLAYER_LOGIN"):
        for frame in list(g.FRAMES.values()):
            if frame.scripts.OnEvent:
                frame.scripts.OnEvent(frame, event, "PolyglotChatTranslator")
    tf = g.PolyglotChatTranslator
    assert tf.GetSetting("uiLanguage") == "de" and tf.GetSetting("offlineMy") == "de"
    assert tf.GetSetting("languagesSet") is True and tf.MyTag() == "DE"
    assert tf.Active() and tf.GetSetting("autoIn") is True and tf.GetSetting("perPlayer") is True
    tf.SetLanguage("tr")                             # Turkish can still be chosen, and it stays
    assert tf.GetSetting("uiLanguage") == "tr"


def test_fork_language_guess():
    lua, g = _fork_boot()
    guess = g.PolyglotChatTranslatorDetect.Language
    for text, want in (("Hallo, hat jemand Lust auf Kloster?", "de"), ("suche heiler für dm", "de"),
                       ("anyone need a healer?", "en"), ("hej er der nogen der vil med", "da"),
                       ("кто нибудь идет в мк", "ru"), ("Є хто з України?", "uk"), ("tack så mycket", "sv"),
                       ("szukam tanka do dm", "pl"), ("necesito un sanador para hoy", "es")):
        assert guess(text)[0] == want, (text, guess(text)[0])
    for text in ("ty", "lol gz", "inv pls", "wts |cffa335ee|Hitem:1|h[Arcanite Bar]|h|r 20g"):
        assert guess(text)[0] is None, text
    assert guess("кто идет")[1] is True and guess("moin")[1] is False


def test_fork_foreign_lines_are_translated_on_their_own():
    lua, g = _fork_boot(", autoIn = true")
    tf = g.PolyglotChatTranslator
    g.Filter("CHAT_MSG_PARTY", "кто пойдет в подземелье сегодня", "Ivan", 5, "Player-1-OTHER")
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_PREFETCH and frame.text == "5|[Party] Ivan\nкто пойдет в подземелье сегодня", \
        "the line goes out at once, with its number, and takes no keyboard"
    advance(g, 10)
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_REQUEST and frame.text.split("\n")[2] == "[ping]", \
        "before the desktop program answered once, it is asked first"
    g.ReceiverPaste("[[TF:1L:de>en]]ok")
    drain(g)                                         # the ping's frame makes way
    lua.execute("NOW = NOW + 2")
    g.RunTimers()                                    # an older program does not deliver: the answer is fetched
    frame = bridge.decode(screen(g))
    assert frame and frame.text == "2L\nmy:auto\n[Party] Ivan\nкто пойдет в подземелье сегодня", frame
    g.ReceiverPaste("[[TF:2L:de>en@ru]]hallo zusammen")
    drain(g)
    g.NOTES, g.PRINTS, g.CHATLINES = g.lua_table(), g.lua_table(), g.lua_table()

    g.Filter("CHAT_MSG_PARTY", "кто нибудь идет в мк", "Ivan-Realm", 10, "Player-1-OTHER")
    frame = _fetch_after_prefetch(lua, g)
    assert frame.kind == bridge.KIND_REQUEST and frame.text == "3L\nmy:auto\n[Party] Ivan-Realm\nкто нибудь идет в мк"
    g.ReceiverPaste("[[TF:3L:de>en@ru]]geht jemand nach mc")
    assert any("geht jemand nach mc" in line and "(aus Russisch übersetzt)" in line for line in _shown(g)), _shown(g)
    assert tf.PlayerLanguage("Ivan") == "ru" and tf.PlayerLanguage("Ivan-Realm") == "ru"
    assert lines(tf.ReplyLanguages()) == ["de", "en", "ru"], "a reply button for the recognised language"
    drain(g)

    g.Filter("CHAT_MSG_PARTY", "Hallo, hat jemand Lust auf Kloster?", "Hans", 11, "Player-1-OTHER")
    assert bridge.decode(screen(g)) is None, "German lines are left alone"
    g.Filter("CHAT_MSG_PARTY", "gz", "Hans", 12, "Player-1-OTHER")
    assert bridge.decode(screen(g)) is None, "game shorthand is left alone"
    g.Filter("CHAT_MSG_CHANNEL", "привет всем как дела", "Olga", 13, "Player-1-OTHER")
    assert bridge.decode(screen(g)) is None, "public channels only when asked for"
    assert tf.PlayerLanguage("Olga") == "ru", "... but the language is noted"

    # the same line again comes from the memory, with the note
    count = len(_shown(g))
    g.Filter("CHAT_MSG_PARTY", "кто нибудь идет в мк", "Ivan", 14, "Player-1-OTHER")
    assert bridge.decode(screen(g)) is None and len(_shown(g)) == count + 1
    assert "aus Russisch übersetzt" in _shown(g)[-1]

    # the program says the line is German after all: nothing is shown, and it is not asked again
    g.Filter("CHAT_MSG_SAY", "na dann mal los ihr zwei", "Hans", 15, "Player-1-OTHER")
    frame = bridge.decode(screen(g))
    count = len(_shown(g))
    if frame is not None:
        g.ReceiverPaste("[[TF:%sL:de>en@de]]na dann mal los ihr zwei" % frame.text.split("L")[0])
    assert len(_shown(g)) == count
    drain(g)

    # English lines: translated too, unless switched off
    g.Filter("CHAT_MSG_SAY", "can you help me with this quest please", "Bob", 16, "Player-1-OTHER")
    frame = bridge.decode(screen(g))
    # the fork's program translates ahead while the game keeps the keyboard ...
    assert frame is not None and frame.kind == bridge.KIND_PREFETCH
    assert frame.text.endswith("can you help me with this quest please")
    assert g.FOCUS is None or g.FOCUS == g.ChatFrame1EditBox, "no keyboard taken for translating ahead"
    drain(g)
    g.RunTimers()
    assert bridge.decode(screen(g)) is None, "the answer is fetched only after a moment"
    lua.execute("NOW = NOW + 2")
    g.RunTimers()
    frame = bridge.decode(screen(g))
    assert frame is not None and frame.text.split("\n")[1] == "my:auto", frame and frame.text
    request = frame.text.split("L")[0]
    # ... still busy: the program says "wait", the line is fetched again a little later
    g.ReceiverPaste("[[TF:%sL:de>en@wait]]…" % request)
    assert not any("…" in line for line in _shown(g)), _shown(g)
    drain(g)
    lua.execute("NOW = NOW + 3")
    g.RunTimers()
    frame = bridge.decode(screen(g))
    assert frame is not None and frame.text.split("\n")[1] == "my:auto", frame and frame.text
    g.ReceiverPaste("[[TF:%sL:de>en@en]]kannst du mir bitte bei dieser quest helfen" % frame.text.split("L")[0])
    assert "aus Englisch übersetzt" in _shown(g)[-1]
    drain(g)
    tf.SetSetting("autoInEnglish", False)
    g.Filter("CHAT_MSG_SAY", "where are you going now my friend", "Bob", 17, "Player-1-OTHER")
    assert bridge.decode(screen(g)) is None

    # main switch off: nothing on its own, a click still works
    tf.SetActive(False)
    g.Filter("CHAT_MSG_PARTY", "я уже иду к вам", "Ivan", 18, "Player-1-OTHER")
    assert bridge.decode(screen(g)) is None
    assert lines(tf.ReplyLanguages()) and not g.PolyglotChatTranslatorChatBar.languages[1].shown, "language buttons hide"
    g.Click(18)
    assert bridge.decode(screen(g)).text.endswith("я уже иду к вам")


def _push_click(g):
    """The desktop program presses the addon's key: the hidden button is clicked."""
    button = g.PolyglotChatTranslatorPush
    button.scripts.OnClick(button)


def test_fork_program_delivers_translations_on_its_own_also_while_moving():
    lua, g = _fork_boot(", autoIn = true")
    tf = g.PolyglotChatTranslator
    g.FireEvent("PLAYER_LOGIN")
    assert g.BINDINGS["ALT-CTRL-SHIFT-F12"] == "PolyglotChatTranslatorPush", "the program's key reaches the addon"
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@push]]ok")           # this program delivers on its own
    drain(g)
    g.NOTES, g.PRINTS, g.CHATLINES = g.lua_table(), g.lua_table(), g.lua_table()
    assert not g.ReceiverFocused()

    lua.execute("function IsPlayerMoving() return true end function GetUnitSpeed() return 7 end")
    g.Filter("CHAT_MSG_PARTY", "кто нибудь идет в мк", "Ivan", 10, "Player-1-OTHER")
    g.Filter("CHAT_MSG_PARTY", "can you wait for me at the entrance", "Bob", 11, "Player-1-OTHER")
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_PREFETCH and frame.text == "10|[Party] Ivan\nкто нибудь идет в мк", frame
    assert not g.ReceiverFocused(), "sending a line takes no keyboard"
    drain(g)
    for _ in range(3):                                   # nothing is fetched: no request, no keyboard
        lua.execute("NOW = NOW + 3")
        g.RunTimers()
        assert bridge.decode(screen(g)) is None and not g.ReceiverFocused()

    # the player is typing: the key does nothing, the program tries again later
    lua.execute("FOCUS = {}")
    _push_click(g)
    assert bridge.decode(screen(g)) is None and not g.ReceiverFocused()
    lua.execute("FOCUS = nil")

    # the key: the box takes the keyboard and says so; both translations come in one paste, without Enter
    _push_click(g)
    frame = bridge.decode(screen(g))
    assert frame is not None and frame.kind == bridge.KIND_READY and g.ReceiverFocused()
    g.ReceiverType("[[TFP:10:ru]]geht jemand nach mc[[TFP:11:en]]kannst du am eingang auf mich warten")
    assert not g.ReceiverFocused(), "the keyboard is given back at once"
    shown = _shown(g)
    assert any("geht jemand nach mc" in line and "(aus Russisch übersetzt)" in line for line in shown), shown
    assert any("kannst du am eingang auf mich warten" in line and "aus Englisch" in line for line in shown), shown
    assert tf.PlayerLanguage("Ivan") == "ru"
    assert g.PolyglotChatTranslatorDB.pushProgram, "remembered: the next session needs no first answer"
    drain(g)

    # nothing pasted after the key: the keyboard comes back by itself
    _push_click(g)
    assert g.ReceiverFocused()
    g.RunTimers()
    assert not g.ReceiverFocused()
    drain(g)

    # an answer to a request needs no Enter either; an older program's Enter afterwards is swallowed
    g.Click(10)
    frame = bridge.decode(screen(g))
    if frame is not None and frame.kind == bridge.KIND_REQUEST:
        g.ReceiverType("[[TF:%sL:de>en@ru]]geht jemand nach mc" % frame.text.split("L")[0])
        g.RunTimers()
        assert not g.ReceiverFocused()

def _texts(g):
    return " | ".join(str(f.text) for f in list(g.FONTSTRINGS.values()) + list(g.FRAMES.values()) if f.text)


def test_fork_everything_is_in_one_window_and_opens_on_everyday_settings():
    lua, g = _fork_boot()
    tf = g.PolyglotChatTranslator
    slash(g, "settings")
    window = g.PolyglotChatTranslatorFrame
    assert window.shown and window.selected == "start" and window.title.text == "Start"
    shown = _texts(g)
    for word in ("Meine Sprache", "Wer übersetzt?", "Schnellnachrichten", "Hilfe", "Aussehen"):
        assert word in shown, (word, shown[:600])
    for page in window.pages:                            # every page of the list can be opened
        window.tabs[page].scripts.OnClick(window.tabs[page], "LeftButton")
        assert [p for p in window.pages if window.pages[p].shown] == [page]
    tf.OpenOptions("chat")                               # a tab name of the former settings page
    assert window.selected == "look"
    tf.OpenOptions("no such page")
    assert window.selected == "start"


def _click(widget):
    widget.scripts.OnClick(widget, "LeftButton")


def test_fork_start_page_leads_to_the_channels():
    lua, g = _fork_boot(", autoIn = true")
    slash(g, "settings")
    window = g.PolyglotChatTranslatorFrame
    assert window.myLanguage.language.text == "Deutsch" and window.gameLanguage.language.text == "Englisch"
    assert window.channelCount.text == "In 5 von 11 Kanälen an.", window.channelCount.text
    _click(window.chooseChannels)
    assert window.selected == "others" and window.title.text == "Fremde Nachrichten"
    _click(next(c for c in window.chips.values() if c.key == "party"))
    assert window.channelCount.text == "In 4 von 11 Kanälen an."


def _new_player(lua_before=""):
    """First start of somebody who never had the addon, up to the moment when the setup may open."""
    lua, g = boot(language="de", translate_all=False, saved="forkDefaults = false")
    lua.execute("function GetLocale() return 'deDE' end PolyglotChatTranslatorDB = nil " + lua_before)
    g.FireEvent("ADDON_LOADED", "PolyglotChatTranslator")
    g.FireEvent("PLAYER_ENTERING_WORLD")
    g.RunTimers()
    return lua, g


def test_fork_setup_asks_somebody_new_three_questions_once():
    lua, g = _new_player()
    window, db = g.PolyglotChatTranslatorFrame, g.PolyglotChatTranslatorDB
    setup = window.setup
    assert window.shown and setup.shown and setup.step == 1 and window.title.text == "Welche Sprache sprichst du?"
    assert not any(page.shown for page in window.pages.values()) and not any(tab.shown for tab in window.tabs.values())
    cells = lambda: {c.code: c for c in setup.cells.values() if c.shown}
    assert len(cells()) == 35 and cells()["de"].chosen, "the language of the game is already chosen"
    _click(cells()["en"])                                # the language to write in must be another one
    assert (db.offlineMy, db.offlineGame) == ("en", "de") and cells()["en"].chosen and not cells()["de"].chosen
    _click(cells()["de"])
    assert (db.offlineMy, db.offlineGame) == ("de", "en")
    _click(setup.next)
    assert setup.step == 2 and "de" not in cells() and len(cells()) == 34 and cells()["en"].chosen
    _click(cells()["ja"])                                # not in the dictionary: may be chosen, the last step says so
    _click(setup.next)
    assert setup.step == 3 and setup.next.text == "Fertig" and setup.addonOnly.chosen and "Japanisch" in setup.missing.text
    assert not setup.get.shown
    _click(setup.withProgram)
    assert setup.withProgram.chosen and not setup.addonOnly.chosen and setup.get.shown and setup.missing.text == ""
    assert "releases/latest" in setup.url.text and "Strg+C" in setup.how.text
    _click(setup.back)
    _click({c.code: c for c in setup.cells.values() if c.shown}["fr"])
    _click(setup.next)
    _click(setup.addonOnly)
    assert db.solo and setup.addonOnly.chosen and setup.missing.text == ""
    _click(setup.next)
    assert not setup.shown and window.selected == "start" and window.pages.start.shown and window.tabs.start.shown
    assert db.setupPending is None and (db.offlineMy, db.offlineGame) == ("de", "fr")
    window.Hide(window)
    lua.eval("PolyglotChatTranslator.F").OfferSetup()
    assert not window.shown, "only once"
    slash(g, "setup")                                    # and again whenever the player wants it
    assert window.shown and setup.shown and setup.step == 1
    slash(g, "settings")
    assert not setup.shown and window.pages.start.shown
    window.SelectTab("help")
    _click(window.startSetup)
    assert setup.shown and not window.pages.help.shown


def test_fork_setup_can_be_skipped():
    lua, g = _new_player()
    window, db = g.PolyglotChatTranslatorFrame, g.PolyglotChatTranslatorDB
    _click(window.setup.skip)
    assert db.setupPending is None and window.selected == "start" and not window.setup.shown
    assert (db.offlineMy, db.offlineGame) == ("de", "en") and not db.solo


def test_fork_setup_stays_away_from_fights_and_from_players_who_had_the_addon():
    lua, g = _fork_boot(", autoIn = true")
    g.FireEvent("PLAYER_ENTERING_WORLD")
    g.RunTimers()
    assert not g.PolyglotChatTranslatorDB.setupPending and not (g.PolyglotChatTranslatorFrame and g.PolyglotChatTranslatorFrame.shown)

    lua, g = _new_player("function InCombatLockdown() return true end")
    db = g.PolyglotChatTranslatorDB
    assert db.setupPending and not (g.PolyglotChatTranslatorFrame and g.PolyglotChatTranslatorFrame.shown), "not in a fight"
    lua.execute("function InCombatLockdown() return false end")
    g.FireEvent("PLAYER_REGEN_ENABLED")
    window = g.PolyglotChatTranslatorFrame
    assert window.shown and window.setup.shown
    _click(window.setup.next)
    lua.execute("function InCombatLockdown() return true end")
    g.FireEvent("PLAYER_REGEN_DISABLED")                 # a fight begins: out of the way, back at the same step
    window.hooks.OnHide(window)
    assert not window.shown and db.setupPending
    lua.execute("function InCombatLockdown() return false end")
    g.FireEvent("PLAYER_REGEN_ENABLED")
    assert window.shown and window.setup.shown and window.setup.step == 2
    window.Hide(window)                                  # closed by the player: does not come back by itself
    window.hooks.OnHide(window)
    g.FireEvent("PLAYER_REGEN_ENABLED")
    assert not window.shown and db.setupPending is None


def test_fork_each_channel_can_be_chosen():
    lua, g = _fork_boot(", autoIn = true")
    f, db = lua.eval("PolyglotChatTranslator.F"), g.PolyglotChatTranslatorDB
    # the game's channel number is the same in every language, otherwise the name decides
    assert f.ChannelKey("CHANNEL", 2, "2. Handel - Stadt") == "trade" and f.ChannelKey("CHANNEL", 1, "x") == "general"
    assert f.ChannelKey("CHANNEL", 0, "4. LookingForGroup") == "lfg" and f.ChannelKey("CHANNEL", 0, "5. MyFriends") == "other"
    assert f.ChannelKey("CHANNEL", None, "1. Allgemein - Elwynn") == "general"
    assert f.ChannelKey("RAID_LEADER") == "raid" and f.ChannelKey("OFFICER") == "guild"
    # never touched: people close by are on, public channels follow the setting of earlier versions
    assert db.channels is None and f.ChannelOn("party") and f.ChannelOn("say") and not f.ChannelOn("trade")
    db.autoInPublic = True
    assert f.ChannelOn("trade") and f.ChannelOn("yell")
    db.autoInPublic = False
    assert not f.ChannelOn(None)

    slash(g, "settings")
    chips = {c.key: c for c in g.PolyglotChatTranslatorFrame.chips.values()}
    assert set(chips) == set(f.CHANNELS.values()) and chips["party"].value and not chips["trade"].value
    for key in ("party", "trade"):
        chips[key].scripts.OnClick(chips[key], "LeftButton")
    assert not chips["party"].value and chips["trade"].value and dict(db.channels.items()) == {"party": False, "trade": True}

    _alive(g)
    g.Filter("CHAT_MSG_PARTY", "can you wait for me at the entrance", "Bob", 20, "Player-1-OTHER")
    drain(g)
    g.RunTimers()
    assert not _frames_of(g, bridge.KIND_PREFETCH), "party is switched off"
    g.Filter("CHAT_MSG_CHANNEL", "where do we meet after the dungeon", "Bob", 21, "Player-1-OTHER")
    frame = _fetch_after_prefetch(lua, g)
    assert "where do we meet" in frame.text, "trade is switched on"
    f.ProgramFound()                                     # changes the default only, not what was chosen
    assert f.ChannelOn("trade") and not f.ChannelOn("party")


def test_fork_window_colors_can_be_changed_at_once():
    lua, g = _fork_boot()
    slash(g, "settings")
    style, window = g.PolyglotChatTranslator.style, g.PolyglotChatTranslatorFrame
    seen = lua.eval("""function()
        local parts, r = PolyglotChatTranslatorFrame.skin.fill.parts, nil
        for _, part in ipairs(parts) do part.SetVertexColor = function(self, red) self.red = red end end
        return parts[1]
    end""")()
    assert style.Theme() == "night" and window.themes.night.chosen and not window.themes.graphite.chosen
    window.themes.graphite.scripts.OnClick(window.themes.graphite, "LeftButton")
    assert style.Theme() == "graphite" and window.themes.graphite.chosen and not window.themes.night.chosen
    assert abs(seen.red - 0x26 / 255) < 1e-9, "repainted without a reload"
    window.themes.night.scripts.OnClick(window.themes.night, "LeftButton")
    assert abs(seen.red - 0x18 / 255) < 1e-9
    g.PolyglotChatTranslatorDB.theme = "unknown"
    assert style.Theme() == "night"
    roles = lua.eval("function(t) local n = {} for k in pairs(t) do n[#n + 1] = k end table.sort(n) return table.concat(n, ' ') end")
    assert roles(style.THEMES.night) == roles(style.THEMES.graphite)


def test_fork_start_page_chooses_between_program_and_addon():
    lua, g = _fork_boot()
    _alive(g)
    slash(g, "settings")
    window, db = g.PolyglotChatTranslatorFrame, g.PolyglotChatTranslatorDB
    assert window.withProgram.chosen and window.programState.text == "Verbunden", window.programState.text
    window.addonOnly.scripts.OnClick(window.addonOnly, "LeftButton")
    assert db.solo and window.addonOnly.chosen and not window.withProgram.chosen
    window.withProgram.scripts.OnClick(window.withProgram, "LeftButton")
    assert not db.solo and window.withProgram.chosen
    db.offlineAlways = True                              # chosen in an earlier version
    window.withProgram.scripts.OnClick(window.withProgram, "LeftButton")
    assert not db.offlineAlways and window.withProgram.chosen


def test_fork_what_needs_the_program_is_off_while_only_the_addon_translates():
    lua, g = _fork_boot(", autoIn = true, rpMode = true, spellcheck = true, bridgeFork = true, auto = true, replyLanguages = { \"en\", \"da\" }")
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    f = lua.eval("PolyglotChatTranslator.F")
    _alive(g)
    slash(g, "settings")
    window, bar = g.PolyglotChatTranslatorFrame, g.PolyglotChatTranslatorChatBar
    names = ("Rollenspiel", "Rechtschreibung prüfen", "Das Windows-Programm senden lassen")
    assert all(_toggle(window, name).value for name in names)
    window.addonOnly.scripts.OnClick(window.addonOnly, "LeftButton")
    for name in names:
        toggle = _toggle(window, name)
        assert toggle.value is False, name
        before = len(lines(g.NOTES))
        toggle.scripts.OnClick(toggle)
        assert len(lines(g.NOTES)) == before + 1 and "geht nur mit dem Windows-Programm" in lines(g.NOTES)[-1]
    assert _toggle(window, "Erst lesen, dann senden").locked is False, "works with the dictionary too"
    assert db.rpMode and db.spellcheck and db.autosend, "what was chosen is kept"
    for command in ("rp", "keys", "app", "service", "to da"):
        before = len(lines(g.NOTES))
        slash(g, command)
        assert len(lines(g.NOTES)) == before + 1 and "geht nur mit" in lines(g.NOTES)[-1], command
    bar.rp.scripts.OnClick(bar.rp, "LeftButton")
    tf.ui.ChooseWrite("da")
    assert db.rpMode and db.autosend and db.offlineGame == "en"
    tf.ui.ChooseWrite("ru")
    assert db.offlineGame == "ru", "a language of the dictionary"
    tf.ui.ChooseWrite("en")
    drain(g)

    # nothing goes to the program, the dictionary translates, "read first" holds its translation back
    box = g.NewEditBox("SAY")
    box.text = "hallo zusammen"
    g.PreSend(box)
    assert box.text and box.text != "hallo zusammen" and bridge.decode(screen(g)) is None, box.text
    db.review = True
    box.text = "hallo zusammen"
    g.PreSend(box)
    assert box.text == ""
    g.RunTimers()
    db.review = False

    window.withProgram.scripts.OnClick(window.withProgram, "LeftButton")
    assert all(_toggle(window, name).value for name in names), "counts again with the program"
    assert not f.ForProgram("x") and f.LanguageReady("da")


def test_fork_start_page_shows_the_addon_alone_until_a_program_answers():
    lua, g = _fork_boot(ALONE)
    slash(g, "settings")
    window = g.PolyglotChatTranslatorFrame
    assert window.addonOnly.chosen and window.programState.text == "Noch nicht gefunden"
    window.withProgram.scripts.OnClick(window.withProgram, "LeftButton")
    assert window.addonOnly.chosen and "Lade das kostenlose Windows-Programm" in lines(g.NOTES)[-1]
    lua.eval("PolyglotChatTranslator.F").HandlePush("[[TFP:0:hello]]")
    assert window.withProgram.chosen and not window.addonOnly.chosen


def test_fork_reload_after_an_update_with_new_files_keeps_translating():
    """/reload does not load files that are new since the game was started: the chat goes on, a line asks for a restart."""
    global ADDON_FILES
    before = ADDON_FILES
    ADDON_FILES = tuple(n for n in before if n not in ("Style.lua", "Menu.lua"))
    try:
        lua, g = _fork_boot(", autoIn = true")
    finally:
        ADDON_FILES = before
    g.RunTimers()
    assert any("neu starten" in line for line in lines(g.PRINTS)), lines(g.PRINTS)
    slash(g, "")
    slash(g, "settings")
    _alive(g)
    g.Filter("CHAT_MSG_PARTY", "where do we meet after the dungeon", "Bob", 21, "Player-1-OTHER")
    frame = _fetch_after_prefetch(lua, g)
    g.ReceiverPaste("[[TF:%sL:de>en@en]]wo treffen wir uns nach dem dungeon" % frame.text.split("L")[0])
    assert any("wo treffen wir uns" in line for line in _shown(g))
    assert g.PolyglotChatTranslator.Window.Add("x") and g.PolyglotChatTranslator.Window.frame.shown


def test_fork_extra_window_is_the_default_and_hides_by_itself():
    lua, g = boot(language="de", translate_all=False, saved='forkDefaults = 1, offlineMy = "de", offlineGame = "en", languagesSet = true')
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    assert db.showWindow is True and db.windowDefault, "switched on once, also for players of earlier versions"
    w = tf.Window
    w.Add("eins")
    frame = w.frame
    alpha = lua.eval("function(f) f.SetAlpha = function(self, a) self.alpha = a end end")
    alpha(frame)
    tick = lambda seconds: frame.scripts.OnUpdate(frame, seconds)
    assert frame.shown and w.HideAfter() == 20
    tick(19)
    frame.mouseOver = True
    tick(10)                                             # while the mouse is over it the time starts again
    frame.mouseOver = False
    tick(19)
    assert frame.shown and frame.alpha == 1
    tick(1.75)
    assert frame.shown and 0 < frame.alpha < 1, "fades"
    w.Add("zwei")
    assert frame.alpha == 1, "a new line in the middle of it brings it back"
    tick(22)
    assert not frame.shown and lines(w.history) == ["eins", "zwei"], "hidden, so it catches no clicks; the lines are kept"
    w.Add("drei")
    assert frame.shown and frame.alpha == 1
    slash(g, "settings")
    button = g.PolyglotChatTranslatorFrame.hideAfter
    chosen = []
    for _ in range(5):
        button.scripts.OnClick(button, "LeftButton")
        chosen.append(db.windowHide)
    assert chosen == [40, 60, 0, 10, 20]
    db.windowHide = 0
    tick(1000)
    assert frame.shown, "0: it stays"


def test_fork_extra_window_can_wait_for_the_mouse():
    lua, g = boot(language="de", translate_all=False, saved=FORK + ", showWindow = true, windowHover = true")
    db, w = g.PolyglotChatTranslatorDB, g.PolyglotChatTranslator.Window
    assert w.Add("eins")
    frame, zone = w.frame, w.zone
    look = lambda seconds: zone.scripts.OnUpdate(zone, seconds)
    tick = lambda seconds: frame.scripts.OnUpdate(frame, seconds)
    look(1)
    assert not frame.shown and lines(w.history) == ["eins"], "collected, not opened"
    zone.mouseOver = True
    look(0.1)
    assert not frame.shown, "the pointer only passes by"
    lua.execute("function IsMouselooking() return true end")
    look(5)
    assert not frame.shown, "the camera is being turned"
    lua.execute("function IsMouselooking() return false end")
    look(0.25)
    assert frame.shown
    frame.mouseOver = True
    tick(60)
    w.Add("zwei")
    assert frame.shown and len(lines(w.history)) == 2
    frame.mouseOver = zone.mouseOver = False
    w.idle = 0
    tick(0.9)
    w.Add("drei")                                        # does not keep it open
    tick(1.7)
    assert not frame.shown
    look(0.1)
    zone.mouseOver = True
    look(0.25)
    assert frame.shown
    look(0.1)
    frame.Hide(frame)                                    # the cross: the pointer is still there
    look(5)
    assert not frame.shown
    zone.mouseOver = False
    look(0.1)
    zone.mouseOver = True
    look(0.25)
    assert frame.shown
    frame.Hide(frame)
    zone.mouseOver = False
    slash(g, "window")                                   # opened by command: stays long enough to get there
    tick(5)
    assert frame.shown
    tick(3)
    assert not frame.shown

    slash(g, "settings")
    menu = g.PolyglotChatTranslatorFrame
    assert menu.hover.value and not menu.hideAfter.on
    _click(menu.hover)
    assert not db.windowHover and menu.hideAfter.on
    w.Add("vier")
    assert frame.shown, "switched off: opens with a new translation as before"
    frame.Hide(frame)
    look(0.1)
    zone.mouseOver = True
    look(5)
    assert not frame.shown
    db.showWindow = False
    _click(menu.hover)
    assert not db.windowHover, "without the window there is nothing to switch"


def test_fork_extra_window_stays_off_when_switched_off():
    lua, g = boot(language="de", translate_all=False, saved=FORK + ", showWindow = false")
    assert g.PolyglotChatTranslatorDB.showWindow is False


def test_fork_bug_report_address_is_one_command_away():
    lua, g = _fork_boot()
    tf = g.PolyglotChatTranslator
    before = len(lines(g.POPUPS))
    slash(g, "bug")
    popup = lines(g.POPUPS)[-1]
    assert len(lines(g.POPUPS)) == before + 1 and popup.name == "POLYGLOTCHAT_REPORT"
    assert "Fehler gefunden" in popup.text and str(tf.VERSION) in popup.text, popup.text
    assert tf.REPORT_URL.startswith("https://github.com/Eifellayer/PolyglotChatTranslator/issues/")
    assert g.StaticPopupDialogs["POLYGLOTCHAT_REPORT"].hasEditBox
    updates = _bridge_main().updates
    assert updates.report_url("bug", "1.0.0").endswith("version=1.0.0") and "template=fehler.yml" in updates.report_url("bug")
    assert updates.report_url("idea").endswith("template=vorschlag.yml")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("fehler.yml", "vorschlag.yml"):
        assert os.path.exists(os.path.join(root, ".github", "ISSUE_TEMPLATE", name)), name


def test_fork_secret_movement_speed_does_not_stop_automatic_translation():
    lua, g = boot(language="de", translate_all=False, saved=FORK + ", autoIn = true", secrets=True)
    g.lua_table = lua.table
    # Forever hides the speed in instances: a "number" that cannot be compared
    lua.execute("""
        local realType = type
        function type(v) if v == SECRET then return "number" end return realType(v) end
        function GetUnitSpeed() return SECRET end
    """)
    _alive(g)
    g.Filter("CHAT_MSG_PARTY", "can you wait for me at the entrance", "Bob", 20, "Player-1-OTHER")
    frame = _fetch_after_prefetch(lua, g)
    assert frame is not None and frame.text.split("\n")[1] == "my:auto", frame and frame.text
    g.ReceiverPaste("[[TF:%sL:de>en@en]]kannst du am eingang auf mich warten" % frame.text.split("L")[0])
    assert any("kannst du am eingang auf mich warten" in line for line in _shown(g)), _shown(g)


def test_fork_debug_log_notes_what_happens_to_a_line():
    lua, g = _fork_boot(", autoIn = true")
    tf = g.PolyglotChatTranslator
    g.Filter("CHAT_MSG_PARTY", "can you wait for me at the entrance", "Bob", 20, "Player-1-OTHER")
    assert tf.GetSetting("debugLog") is None, "off by default, nothing kept"
    slash(g, "debug")
    assert tf.GetSetting("debug") is True
    g.Filter("CHAT_MSG_SAY", "Hallo, hat jemand Lust auf Kloster?", "Hans", 21, "Player-1-OTHER")
    g.Filter("CHAT_MSG_PARTY", "where do we meet after the dungeon", "Bob", 22, "Player-1-OTHER")
    log = lines(tf.GetSetting("debugLog"))
    assert any("my language" in line and "Hans" in line for line in log), log
    assert any("queued" in line and "Bob" in line for line in log), log
    slash(g, "debug clear")
    assert lines(tf.GetSetting("debugLog")) == []
    slash(g, "debug")
    assert tf.GetSetting("debug") is False


def test_fork_translations_can_go_to_a_window_of_their_own():
    lua, g = _fork_boot(", autoIn = true, showWindow = true")
    tf = g.PolyglotChatTranslator
    _alive(g)
    g.Filter("CHAT_MSG_PARTY", "can you wait for me at the entrance", "Bob", 20, "Player-1-OTHER")
    frame = _fetch_after_prefetch(lua, g)
    g.ReceiverPaste("[[TF:%sL:de>en@en]]kannst du am eingang auf mich warten" % frame.text.split("L")[0])
    assert not any("kannst du am eingang" in line for line in _shown(g)), "not in the chat"
    window = tf.Window
    assert window.frame.shown and "kannst du am eingang auf mich warten" in window.history[1]
    assert "Bob" in window.history[1] and "aus Englisch übersetzt" in window.history[1]
    window.frame.Hide(window.frame)
    slash(g, "window")
    assert window.frame.shown
    tf.SetSetting("showWindow", False)
    drain(g)
    g.Filter("CHAT_MSG_PARTY", "where do we meet after the dungeon", "Bob", 21, "Player-1-OTHER")
    frame = _fetch_after_prefetch(lua, g)
    g.ReceiverPaste("[[TF:%sL:de>en@en]]wo treffen wir uns nach dem dungeon" % frame.text.split("L")[0])
    assert any("wo treffen wir uns" in line for line in _shown(g)), "option off: back in the chat"


def test_fork_lines_wait_while_typing_and_go_to_the_window_in_combat():
    lua, g = _fork_boot(", autoIn = true, autoInCombat = true")
    _alive(g)
    lua.execute("FOCUS = {}")                        # a text box is open
    g.Filter("CHAT_MSG_PARTY", "кто нибудь идет в мк", "Ivan", 10, "Player-1-OTHER")
    assert bridge.decode(screen(g)).kind == bridge.KIND_PREFETCH, "translating ahead needs no keyboard"
    drain(g)
    lua.execute("NOW = NOW + 2")
    g.RunTimers()
    assert bridge.decode(screen(g)) is None, "the answer is not fetched while typing"
    lua.execute("FOCUS = nil")
    g.RunTimers()                                    # tried again a moment later
    assert bridge.decode(screen(g)).kind == bridge.KIND_REQUEST
    g.ReceiverPaste("[[TF:2L:de>en@ru]]geht jemand nach mc")
    drain(g)

    lua.execute("COMBAT = true")
    g.Filter("CHAT_MSG_PARTY", "я уже иду к вам", "Ivan", 11, "Player-1-OTHER")
    assert bridge.decode(screen(g)).kind == bridge.KIND_PREFETCH
    advance(g, 10)
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_INCOMING and frame.text == "Party\nIvan\nя уже иду к вам"


def test_fork_reply_language_buttons_and_whispers_in_the_players_language():
    lua, g = _fork_boot()
    tf, bar = g.PolyglotChatTranslator, g.PolyglotChatTranslatorChatBar
    assert tf.WriteLanguage() == "de" and lines(tf.ReplyLanguages()) == ["de", "en"]
    assert [b.label.text for b in lines(bar.languages) if b.shown] == ["DE", "EN", "+"]

    tf.NoteLanguage("Søren", "da", 2)
    assert [b.label.text for b in lines(bar.languages) if b.shown] == ["DE", "EN", "DA", "+"]
    # "+" opens the list of all languages; picking one there writes in it
    more = bar.languages[4]
    assert more.more is True and more.label.text == "+"
    more.scripts.OnClick(more, "LeftButton")
    menu = lua.eval("function() for _, f in pairs(FRAMES) do if type(f) == 'table' and rawget(f, 'footer') and type(rawget(f, 'items')) == 'table' then return f end end end")()
    entries = lines(menu["items"])                   # lupa: .items is a Python method
    assert menu.shown and len([i for i in entries if i.shown]) == len(lines(tf.LANGUAGES))
    japanese = [i for i in entries if i.code == "ja"][0]
    japanese.scripts.OnClick(japanese, "LeftButton")
    assert tf.WriteLanguage() == "ja" and not menu.shown
    assert [b.label.text for b in lines(bar.languages) if b.shown] == ["DE", "EN", "JA", "DA", "+"]
    danish = bar.languages[4]
    danish.scripts.OnClick(danish, "LeftButton")
    assert tf.WriteLanguage() == "da" and tf.GetSetting("auto") is True and tf.GetSetting("offlineGame") == "da", (tf.WriteLanguage(), danish.code, danish.more, [b.label.text for b in lines(bar.languages)])
    assert any(f.kind == bridge.KIND_LANGS and f.text == "de\nda\n25\n4\n60\n1" for f in _frames_until_idle(g))
    box = g.NewEditBox("PARTY")
    box.text = "ich bin gleich da"
    g.PreSend(box)
    assert box.text == ""
    assert bridge.decode(screen(g)) == bridge.Frame(bridge.KIND_OUTGOING_AUTO, bridge.decode(screen(g)).seq,
                                                    "Party\n/p\nich bin gleich da")
    box.text = "jeg er der straks"                   # the program typed the translation
    g.PreSend(box)
    drain(g)

    german = bar.languages[1]
    german.scripts.OnClick(german, "LeftButton")
    assert tf.WriteLanguage() == "de" and tf.GetSetting("auto") is False
    box.text = "ich bin gleich da"
    g.PreSend(box)
    assert box.text == "ich bin gleich da", "your own language goes out as typed"

    # whisper: the recipient's language wins over the button
    tf.NoteLanguage("Ivan-Realm", "ru", 2)
    whisper = g.NewEditBox("WHISPER", "Ivan")
    whisper.text = "hallo wie gehts"
    g.PreSend(whisper)                               # an original desktop program: the button decides (as typed)
    assert whisper.text == "hallo wie gehts" and any("Fork" in n for n in lines(g.NOTES))
    slash(g, "test")
    drain(g)
    g.ReceiverPaste("[[TF:1L:de>da@fork]]ok")        # this fork's program answered
    assert tf.GetSetting("bridgeFork") is True
    drain(g)
    g.PreSend(whisper)
    frame = bridge.decode(screen(g))
    assert whisper.text == "" and frame.kind == bridge.KIND_OUTGOING_TO, frame
    assert frame.text == "ru\nWhisper > Ivan (RU)\n/w Ivan\nhallo wie gehts", frame.text
    whisper.text = "/w Ivan привет как дела"
    whisper.text = "привет как дела"
    g.PreSend(whisper)
    assert whisper.text == "привет как дела"
    drain(g)

    tf.NoteLanguage("Hans", "de", 2)                 # a German player: as typed, even while "EN" is chosen
    english = bar.languages[2]
    english.scripts.OnClick(english, "LeftButton")
    drain(g)
    whisper = g.NewEditBox("WHISPER", "Hans")
    whisper.text = "hallo wie gehts"
    g.PreSend(whisper)                               # not translated, only its spelling checked
    frame = bridge.decode(screen(g))
    assert whisper.text == "" and frame.kind == bridge.KIND_OUTGOING_TO and frame.text.startswith("fix:de\n")
    whisper.text = "Hallo, wie geht's?"
    g.PreSend(whisper)
    assert whisper.text == "Hallo, wie geht's?"
    drain(g)

    slash(g, "to ru")
    assert tf.WriteLanguage() == "ru"
    slash(g, "off")
    assert not tf.Active() and tf.WriteLanguage() == "de"
    slash(g, "on")
    assert tf.Active() and tf.WriteLanguage() == "ru"


def test_fork_offline_does_not_call_a_danish_line_your_language():
    lua, g = _fork_boot(", offlineAlways = true")
    g.Filter("CHAT_MSG_PARTY", "hej er der nogen der vil med i deadmines", "Søren", 10, "Player-1-OTHER")
    g.Click(10)
    notes = lines(g.NOTES)
    assert any("Dänisch" in n and "Windows-Programm" in n for n in notes), notes
    assert not any("schon in deiner Sprache" in n for n in notes)


def test_fork_program_reports_the_language_and_takes_an_explicit_target():
    import types
    main = _bridge_main()
    tr = main.translator
    assert [tr.language_code(c) for c in ("ru", "iw", "zh-CN", "zh-cn", "pt-PT", "nb", "xx", "")] == [
        "ru", "he", "zh-CN", "zh-CN", "pt", "no", "", ""]

    asked = []
    original = tr.google_detect
    tr.google_detect = lambda text, target, timeout=8: (asked.append((text, target)) or ("übersetzt", "ru"))
    try:
        t = tr.Translator({"provider": "google"})
        assert t.translate_detect("привет", "de") == ("übersetzt", "ru")
        tr.google_detect = lambda text, target, timeout=8: (text, "de")
        llm = tr.Translator({"provider": "openai", "openai": {"base_url": "http://localhost:1/v1", "model": "m"}})
        llm.translate = lambda text, target: 1 / 0     # must not be asked: the line is German already
        assert llm.translate_detect("hallo zusammen", "de") == ("hallo zusammen", "de")
    finally:
        tr.google_detect = original

    calls = []
    fake = types.SimpleNamespace(config={"my_language": "de", "game_language": "en"}, _parts={}, _recent_requests={},
                                 _last_auto=None, _translate=lambda *args, **kw: calls.append((args, kw)))
    fake._on_frame = main.App._on_frame.__get__(fake)
    fake._on_frame(bridge.Frame(bridge.KIND_OUTGOING_TO, 1, "ru\nWhisper > Ivan (RU)\n/w Ivan\nhallo"))
    fake._on_frame(bridge.Frame(bridge.KIND_OUTGOING_TO, 2, "ru\n" + main.RETRY_MARK + "Whisper > Ivan (RU)\n/w Ivan\nhallo"))
    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 3, "7L\nto:da\n[x]\nhallo"))
    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 4, "8L\nmy:lang\n[x]\nhej"))
    assert len(calls) == 3, "the repeated frame is skipped"
    assert calls[0][0][:2] == ("hallo", "ru") and calls[0][0][3] == "auto" and calls[0][1] == {"prefix": "/w Ivan", "outgoing": True}
    assert calls[1][0] == ("hallo", "da", "[x]", "return", "7L:de>en") and calls[1][1] == {"outgoing": True}
    assert calls[2][0] == ("hej", "de", "[x]", "detect", "8L:de>en")
    assert main.with_source("8L:de>en", "da") == "8L:de>en@da"
    assert main.with_source("8", "da") == "8"
    assert main.with_source("8:de", "da") == "8:de@da" and main.with_source("8L:de>en", "") == "8L:de>en"
    answers = []
    fake._submit = lambda work: work()
    fake._return_to_game = lambda request_id, answer, started: answers.append((request_id, answer))
    fake._on_frame(bridge.Frame(bridge.KIND_REQUEST, 5, "9L\nmy:lang\n[ping]\nping"))
    assert answers == [("9L:de>en@push", "ok cancel")], answers


def test_fork_german_interface_covers_every_english_text():
    lua, g = _fork_boot()
    missing = lua.eval("""(function()
        local list = {}
        for key in pairs(PolyglotChatTranslatorLocale.en) do
            if PolyglotChatTranslatorLocale.de[key] == nil then list[#list + 1] = key end
        end
        return #list
    end)()""")
    assert missing == 0



def test_fork_desktop_program_speaks_german():
    main = _bridge_main()
    i18n = main.i18n
    try:
        assert i18n.set_language("de") == "de"
        assert i18n.tr("Ayarlar") == "Einstellungen" and main.channel_label("/g") == "Gilde ▾"
        assert i18n.tr("kein Eintrag") == "kein Eintrag"
        assert not set(i18n.EN) - set(i18n.DE), "jeder englische Eintrag hat einen deutschen"
        assert all(key.count("{}") == text.count("{}") for key, text in i18n.DE.items())
        assert i18n.language_name("da", "Danca", "Danish") == "Dänisch"
        i18n.set_language("en")
        assert i18n.language_name("da", "Danca", "Danish") == "Danish"
    finally:
        i18n.set_language("tr")
    config = {"ui_language": "en"}
    assert main.apply_fork_defaults(config, "de") and config["ui_language"] == "de"
    config["ui_language"] = "en"                         # später selbst gewählt: bleibt
    assert not main.apply_fork_defaults(config, "de") and config["ui_language"] == "en"
    config = {"ui_language": "tr"}
    assert main.apply_fork_defaults(config, "de") and config["ui_language"] == "tr"
    config = {"ui_language": "en"}
    assert main.apply_fork_defaults(config, "en") and config["ui_language"] == "en"



def test_fork_local_only_never_asks_google():
    main = _bridge_main()
    tm = main.translator
    assert tm.parse_language("ru") == "ru" and tm.parse_language(" `DA`.") == "da"
    assert tm.parse_language("xx") == "" and tm.parse_language("") == ""
    local = {"base_url": "http://localhost:11434/v1", "model": "m", "api_key": "", "extra": {}}
    t = tm.Translator({"provider": "openai", "openai": local, "offline": True})
    assert t.offline()
    assert not tm.Translator({"provider": "google", "offline": True}).offline()
    asked, replies = [], []
    real_llm, real_google, real_detect = tm.openai_compatible, tm.google, tm.google_detect

    def no_google(*_a, **_k):
        raise AssertionError("Google darf im Modus Nur lokal nicht gefragt werden")

    def llm(text, target, settings, style=None, prompt="", timeout=None):
        asked.append(prompt)
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply
    tm.openai_compatible, tm.google, tm.google_detect = llm, no_google, no_google
    try:
        replies[:] = ["ru", "Hallo zusammen"]
        assert t.translate_detect("привет всем", "de") == ("Hallo zusammen", "ru")
        assert asked[-2] == tm.DETECT_PROMPT and asked[-1] == ""
        replies[:] = ["de"]
        assert t.translate_detect("Hallo zusammen", "de") == ("Hallo zusammen", "de"), "eigene Sprache: keine Übersetzung"
        replies[:] = ["xx", "Hallo"]
        assert t.translate_detect("hallo?", "de") == ("Hallo", "")
        replies[:] = [tm.TranslationError("aus")]
        try:
            t.translate("hello there", "de")
            raise AssertionError("Fehler des lokalen Modells muss sichtbar werden")
        except tm.TranslationError as exc:
            assert str(exc) == "aus"
        replies[:] = [tm.TranslationError("aus")]
        try:
            t.translate_either("guten tag", "de", "en")
            raise AssertionError("kein Google bei Übersetzen überall")
        except tm.TranslationError:
            pass
    finally:
        tm.openai_compatible, tm.google, tm.google_detect = real_llm, real_google, real_detect


def test_fork_local_ai_setup_downloads_and_unpacks():
    import io
    import tempfile
    import zipfile as zf
    main = _bridge_main()
    la = main.localai
    buf = io.BytesIO()
    with zf.ZipFile(buf, "w") as z:
        z.writestr("build/bin/llama-server.exe", b"exe")
        z.writestr("build/bin/ggml.dll", b"dll")
    la.select("large")
    files = {la.llama_url(): buf.getvalue(), la.MODEL_URL: b"m" * 300}
    seen = []

    class Response(io.BytesIO):
        def __init__(self, data, status):
            super().__init__(data)
            self.status = status
            self.headers = {"Content-Length": str(len(data))}

    def opener(request, timeout=None):
        data = files[request.full_url]
        rng = request.headers.get("Range")
        seen.append((request.full_url, rng))
        if rng:
            start = int(rng.split("=")[1].rstrip("-"))
            return Response(data[start:], 206)
        return Response(data, 200)
    real_min = la.MODEL_MIN_BYTES
    la.MODEL_MIN_BYTES = 100
    try:
        with tempfile.TemporaryDirectory() as root:
            assert not la.installed(root)
            with open(la.model_path(root) + ".part", "wb") as f:
                f.write(b"m" * 120)                      # interrupted earlier: resumed, not restarted
            steps = []
            la.install(lambda step, done, total: steps.append((step, done, total)), root=root, opener=opener)
            assert la.installed(root)
            assert open(la.server_path(root), "rb").read() == b"exe"
            assert os.path.exists(os.path.join(root, "llama", "ggml.dll")), "DLLs liegen neben der exe"
            assert os.path.getsize(la.model_path(root)) == 300
            assert (la.MODEL_URL, "bytes=120-") in seen
            assert steps[-1] == ("model", 300, 300)
            assert not os.path.exists(os.path.join(root, la.llama_zip())), "Archiv wird aufgeräumt"
            cmd = la.command(root)
            assert cmd[0].endswith("tf-llama-server.exe") and "-ngl" in cmd and cmd[cmd.index("-ngl") + 1] == "0"
            seen.clear()
            la.install(root=root, opener=opener)
            assert not seen, "schon eingerichtet: nichts wird erneut geladen"
            # a second model next to it, found by its name pattern in the repository's file list
            la.select("g4-e4b", gpu_gb=2)
            la.MODEL_MIN_BYTES = 100
            repo = la.MODELS["g4-e4b"]["repo"]
            listing = {"siblings": [{"rfilename": "mmproj-google_gemma-4-E4B-it-f16.gguf"},
                                    {"rfilename": "google_gemma-4-E4B-it-Q4_K_M.gguf"},
                                    {"rfilename": "google_gemma-4-E4B-it-Q8_0.gguf"}]}
            files["https://huggingface.co/api/models/" + repo] = json.dumps(listing).encode()
            # a tiny GGUF file: header, one string pair, then the layer count
            import struct
            def pair(key, kind, raw):
                return struct.pack("<Q", len(key)) + key + struct.pack("<I", kind) + raw
            gguf = (b"GGUF" + struct.pack("<IQQ", 3, 0, 2)
                    + pair(b"general.architecture", 8, struct.pack("<Q", 6) + b"gemma4")
                    + pair(b"gemma4.block_count", 4, struct.pack("<I", 40)))
            gguf += b"w" * (4 * (1 << 30) // 1000 - len(gguf))      # stands for a 4 GB file, scaled below
            files[f"https://huggingface.co/{repo}/resolve/main/google_gemma-4-E4B-it-Q4_K_M.gguf"] = gguf
            files[la.llama_url()] = buf.getvalue()
            assert la.llama_url().endswith("vulkan-x64.zip") and not la.installed(root)
            la.install(root=root, opener=opener)
            assert la.installed(root) and os.path.exists(os.path.join(root, "llama-vulkan", "ggml.dll"))
            assert la.model_layers(la.model_path(root)) == 40
            real_size = os.path.getsize
            os.path.getsize = lambda path: real_size(path) * 1000 if str(path).endswith(".gguf") else real_size(path)
            try:
                cmd = la.command(root)
                assert cmd[cmd.index("-ngl") + 1] == "16", cmd   # 1.6 of 2 GB usable, 4 GB file, 41 layers
                # only what is free counts: 8 GB chosen, 2 GB + reserve free -> as with 2 GB
                la.select("g4-e4b", gpu_gb=8)
                assert la.gpu_layers(root, free_mb=2048 + la.GPU_RESERVE_MB) == "16"
                assert la.gpu_layers(root, free_mb=300) == "0", "nothing free: all on the processor"
                assert la.gpu_layers(root, free_mb=99999) == "all"
                listing = _types_ns(stdout="Available devices:\n  Vulkan0: Some GPU (8192 MiB, 2900 MiB free)\n"
                                    "  Vulkan1: iGPU (2048 MiB, 1200 MiB free)\n", stderr="")
                assert la.free_gpu_mb(root, runner=lambda *a, **k: listing) == 2900
                assert la.free_gpu_mb(root, runner=lambda *a, **k: _types_ns(stdout="Available devices:\n  (none)\n", stderr="")) == 0
                assert la.free_gpu_mb(root, runner=lambda *a, **k: _types_ns(stdout="", stderr="crash")) is None
                def broken(*a, **k):
                    raise OSError("no exe")
                assert la.free_gpu_mb(root, runner=broken) is None
                la.select("g4-e4b", gpu_gb=la.GPU_AUTO)              # automatic: all that is free
                assert la.gpu_layers(root, free_mb=99999) == "all"
                assert la.gpu_layers(root, free_mb=2048 + la.GPU_RESERVE_MB) == "16"
                real_free = la.free_gpu_mb
                la.free_gpu_mb = lambda root=None, runner=None: None
                try:
                    assert la.gpu_layers(root) == "0", "automatic and nothing measured: processor only"
                finally:
                    la.free_gpu_mb = real_free
                la.select("g4-e4b", gpu_gb=2)
                la.select("g4-e4b", gpu_gb=8)
                assert la.command(root)[la.command(root).index("-ngl") + 1] == "all"
                assert la.MODEL_NAME.endswith("-gpu8"), "a change of graphics memory restarts the server"
            finally:
                os.path.getsize = real_size
            la.remove(root)
            assert not os.path.exists(la.model_path(root)) and os.path.isdir(root), "the other model stays"
            la.select("large")
            la.MODEL_MIN_BYTES = 100
            assert la.installed(root)
            la.remove(root)
            assert not os.path.exists(root)
    finally:
        la.select("large")
        la.MODEL_MIN_BYTES = real_min
    assert main.translator.SERVICE_BY_ID["builtin"]["base_url"] == la.BASE_URL
    assert main.translator.llm_ready(la.settings()), "lokal: kein Schlüssel nötig"
    assert main.settings.current_service({"provider": "openai", "service": "builtin"}) == "builtin"
    i18n = main.i18n
    missing = [k for k in ("Download incomplete", "The local AI is not set up") if k not in i18n.DE]
    assert not missing, missing


def test_fork_program_translates_ahead_and_answers_wait():
    import queue
    import threading as th
    from concurrent.futures import ThreadPoolExecutor
    main = _bridge_main()
    release, calls, returned = th.Event(), [], []

    class SlowTranslator:
        last_fallback = ""

        def translate_detect(self, text, target):
            calls.append(text)
            release.wait(5)
            return "geht jemand nach mc", "ru"

    app = main.App.__new__(main.App)
    app._inflight, app.prefetch_pool = {}, ThreadPoolExecutor(max_workers=1)
    app.translator, app.events, app.config = SlowTranslator(), queue.Queue(), {"game_language": "en"}
    app._submit = lambda work: work()
    app._return_to_game = lambda request_id, answer, started, *a: returned.append((request_id, answer)) or "returned"
    real_wait = main.PREFETCH_WAIT_SECONDS
    main.PREFETCH_WAIT_SECONDS = 0.1
    try:
        app._prefetch("кто нибудь идет в мк", "de")
        app._prefetch("кто нибудь идет в мк", "de")       # the same line twice: translated once
        app._translate("кто нибудь идет в мк", "de", "[Party] Ivan", "detect-auto", "5L:de>en")
        assert returned[-1] == ("5L:de>en@wait", "…"), returned
        release.set()
        app.prefetch_pool.shutdown(wait=True)
        app._translate("кто нибудь идет в мк", "de", "[Party] Ivan", "detect-auto", "6L:de>en")
        assert returned[-1] == ("6L:de>en@ru", "geht jemand nach mc"), returned
    finally:
        main.PREFETCH_WAIT_SECONDS = real_wait
        release.set()
    assert calls.count("кто нибудь идет в мк") == 2, "prefetch once, then the (here uncached) request"


def test_fork_program_pushes_a_finished_translation_without_enter():
    import threading as th
    from concurrent.futures import ThreadPoolExecutor
    main = _bridge_main()

    class Translator:
        last_fallback = ""

        def translate_detect(self, text, target):
            return ("hallo zusammen", "de") if text == "hallo zusammen" else ("geht jemand nach mc", "ru")

    pushed = []
    app = main.App.__new__(main.App)
    app._inflight, app.prefetch_pool = {}, ThreadPoolExecutor(max_workers=1)
    app.translator, app._push = Translator(), pushed.append
    app._prefetch("кто нибудь идет в мк", "de", "10")
    app._prefetch("hallo zusammen", "de", "11")          # my language already: nothing to deliver
    app.prefetch_pool.shutdown(wait=True)
    assert pushed == ["[[TFP:10:ru]]geht jemand nach mc"], pushed

    # delivery: the key, the addon's "ready" frame, then Ctrl+V alone; the clipboard gets its text back
    keys, clipboard = [], ["mine"]
    app = main.App.__new__(main.App)
    app.reader, app.delivery_lock, app._push_ready = type("R", (), {"hwnd": 7})(), th.Lock(), th.Event()
    saved = main.bridge.press_push_key, main.bridge.paste_only, main.get_clipboard, main.set_clipboard, \
        main.PUSH_READY_SECONDS
    main.get_clipboard = lambda: clipboard[-1]
    main.set_clipboard = lambda text: clipboard.append(text) or True
    main.bridge.paste_only = lambda hwnd: keys.append(("paste", clipboard[-1])) or True
    main.PUSH_READY_SECONDS = 0.05
    try:
        main.bridge.press_push_key = lambda hwnd: keys.append("key") or True
        assert app._push_once("[[TFP:10:ru]]text") is False, "no ready frame (the player types): nothing is pasted"
        assert keys == ["key"] and clipboard == ["mine"]
        main.bridge.press_push_key = lambda hwnd: (keys.append("key"), app._push_ready.set()) and True
        assert app._push_once("[[TFP:10:ru]]text") is True
        assert keys[-1] == ("paste", "[[TFP:10:ru]]text") and clipboard[-1] == "mine"
    finally:
        main.bridge.press_push_key, main.bridge.paste_only, main.get_clipboard, main.set_clipboard, \
            main.PUSH_READY_SECONDS = saved
    # the game's pixel frame "ready" is what releases the paste, and it switches the Enter off for answers
    import types
    fake = types.SimpleNamespace(config={"my_language": "de", "game_language": "en"}, _parts={}, _recent_requests={},
                                 _last_auto=None, _no_enter=False, _push_ready=th.Event())
    main.App._on_frame(fake, bridge.Frame(bridge.KIND_READY, 1, ""))
    assert fake._push_ready.is_set() and fake._no_enter
    source = open(os.path.join(ROOT, "app", "bridge.py"), encoding="utf-8").read()
    body = source[source.index("def paste_only"):source.index("def paste_only") + 600]
    assert "VK_RETURN" not in body and "VK_RETURN" not in source[source.index("def paste_replace"):source.index("def paste_only")]

def test_fork_local_ai_second_model_for_own_messages():
    main = _bridge_main()
    la, tr = main.localai, main.translator
    try:
        la.select("g4-e4b", 2, "g4-12b")
        assert la.OUT_KEY == "g4-12b" and la.ram_gb() == 6 + 9
        incoming, outgoing = la.settings(), la.settings(True)
        assert incoming["base_url"].endswith(":8573/v1") and outgoing["base_url"].endswith(":8574/v1")
        assert incoming["model"] != outgoing["model"]
        first, second = la.command("/x"), la.command("/x", True)
        assert first[first.index("--port") + 1] == "8573" and second[second.index("--port") + 1] == "8574"
        assert second[second.index("-m") + 1].endswith("gemma-4-12B-it-Q4_K_M.gguf")
        assert second[second.index("-ngl") + 1] == "0", "the graphics memory belongs to the model that reads the chat"
        la.select("g4-e4b", 0, "g4-e4b")
        assert la.OUT_KEY == "" and la.settings(True) == la.settings(), "the same model twice is one model"
        la.select("large")
        assert la.OUT_KEY == ""
    finally:
        la.select(la.DEFAULT_MODEL)

    asked = []
    original = tr.openai_compatible
    tr.openai_compatible = lambda text, target, settings, *a, **kw: asked.append(settings["model"]) or "x " + text
    try:
        config = {"provider": "openai", "openai": {"base_url": "http://127.0.0.1:8573/v1", "model": "fast"},
                  "openai_out": {"base_url": "http://127.0.0.1:8574/v1", "model": "careful"}}
        t = tr.Translator(config)
        t.translate("hej med jer", "de")
        t.translate("hallo zusammen", "en", outgoing=True)
        t.correct("hat jemant lust", "de")
        t.roleplay("bin gleich da", "de")
        assert asked == ["fast", "careful", "careful", "careful"], asked
        config["openai_out"] = None
        t.clear_cache()
        del asked[:]
        t.translate("hallo zusammen", "en", outgoing=True)
        assert asked == ["fast"], "without a second model everything goes to the one"
        # loaded on demand: while the second model is not loaded yet, the first one answers
        config["openai_out"] = {"base_url": "http://127.0.0.1:8574/v1", "model": "careful"}
        state = {"ready": False}
        t.out_ready = lambda: state["ready"]
        t.clear_cache()
        del asked[:]
        t.translate("guten morgen", "en", outgoing=True)
        state["ready"] = True
        t.translate("guten abend", "en", outgoing=True)
        assert asked == ["fast", "careful"], asked

    finally:
        tr.openai_compatible = original

    # the second model is unloaded after a pause, and only then
    import time as _time
    ended = []
    real_end, real_idle = la._end, la.OUT_IDLE
    la._end = ended.append
    try:
        la.select("g4-e4b", 0, "g4-12b")
        la.OUT_ON_DEMAND = True
        la._processes[la.OUT_PORT] = "process"
        la._out_used = _time.monotonic()
        assert la.unload_idle() is False and not ended, "just used: stays loaded"
        assert la.unload_idle(_time.monotonic() + la.OUT_IDLE + 1) is True and ended == ["process"]
        assert la.OUT_PORT not in la._processes
        la._processes[la.OUT_PORT] = "process"
        la.OUT_ON_DEMAND = False
        assert la.unload_idle(_time.monotonic() + 10_000) is False, "kept loaded when asked to"
        first = la.command("/x")
        assert "--port" in first
    finally:
        la._end, la.OUT_IDLE, la.OUT_ON_DEMAND = real_end, real_idle, True
        la._processes.pop(la.OUT_PORT, None)
        la.select(la.DEFAULT_MODEL)

def test_fork_a_lost_answer_is_fetched_again_and_the_program_stays_up():
    lua, g = _fork_boot(", autoIn = true")
    tf = g.PolyglotChatTranslator
    _alive(g)
    g.Filter("CHAT_MSG_PARTY", "my cat ate the quest item yesterday", "Bob", 20, "Player-1-OTHER")
    frame = _fetch_after_prefetch(lua, g)
    assert frame.kind == bridge.KIND_REQUEST and frame.text.split("\n")[1] == "my:auto"
    g.RunTimers()                                    # no answer came back (the game was not in front)
    assert tf.BridgeAlive(), "a lost automatic answer does not mark the program as gone"
    drain(g)
    lua.execute("NOW = NOW + 3")
    g.RunTimers()
    frame = bridge.decode(screen(g))
    assert frame is not None and frame.text.split("\n")[1] == "my:auto", "asked again"
    g.ReceiverPaste("[[TF:%sL:de>en@en]]meine Katze hat gestern das Questitem gefressen" % frame.text.split("L")[0])
    assert "meine Katze hat gestern das Questitem gefressen" in _shown(g)[-1]


def test_fork_spelling_check_of_own_messages():
    lua, g = _fork_boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    assert db.spellcheck is True
    box = g.NewEditBox("PARTY")
    box.text = "ich bin glech wieder da"
    g.PreSend(box)
    assert box.text == "ich bin glech wieder da", "without the fork's program the message goes as typed"
    g.ReceiverPaste("[[TF:0L:de>en@fork]]ok")             # the fork's program answered
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@fork]]ok")
    drain(g)
    assert db.bridgeFork and tf.BridgeAlive()
    box.text = "ich bin glech wieder da"
    g.PreSend(box)
    assert box.text == ""
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_OUTGOING_TO and frame.text.startswith("fix:de\n"), frame
    assert frame.text.endswith("/p\nich bin glech wieder da")
    box.text = "Ich bin gleich wieder da"                # the program typed the corrected line
    g.PreSend(box)
    assert box.text == "Ich bin gleich wieder da"
    drain(g)
    box.text = "!ich bin glech da"                       # "!" sends as typed
    g.PreSend(box)
    assert box.text == "ich bin glech da"
    db.spellcheck = False
    box.text = "ich bin glech wieder da"
    g.PreSend(box)
    assert box.text == "ich bin glech wieder da"


def test_fork_translator_corrects_spelling_only_plausibly():
    main = _bridge_main()
    tm = main.translator
    assert tm.Translator({"provider": "google"}).correct("ich bin glech da", "de") == "ich bin glech da"
    t = tm.Translator({"provider": "openai", "openai": {"base_url": "http://localhost:1/v1", "model": "m"}})
    real = tm.openai_compatible
    replies = []
    tm.openai_compatible = lambda *a, **k: replies.pop(0)
    try:
        replies[:] = ["Ich bin gleich da"]
        assert t.correct("ich bin glech da", "de") == "Ich bin gleich da"
        replies[:] = ["Natürlich! Hier ist die korrigierte Nachricht mit allen Satzzeichen: Ich bin gleich da."]
        assert t.correct("bin glech da", "de") == "bin glech da", "an answer instead of a correction is dropped"
    finally:
        tm.openai_compatible = real


def test_fork_rp_mode_rewrites_own_messages():
    lua, g = _fork_boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    g.ReceiverPaste("[[TF:0L:de>en@fork]]ok")
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@fork]]ok")
    drain(g)
    slash(g, "rp")
    assert db.rpMode is True
    box = g.NewEditBox("SAY")
    box.text = "bin gleich zurück, muss kurz afk"
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert box.text == "" and frame.kind == bridge.KIND_OUTGOING_TO and frame.text.startswith("rp:de::"), frame
    box.text = "Habt Geduld, ich kehre in Kürze zurück."  # the program typed the rewritten line
    g.PreSend(box)
    assert box.text == "Habt Geduld, ich kehre in Kürze zurück."
    drain(g)
    box.text = "((kurz afk, essen))"                     # out of character: only the spelling check
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert frame.text.startswith("fix:de\n"), frame.text
    box.text = "((kurz afk, essen))"
    g.PreSend(box)
    drain(g)
    guild = g.NewEditBox("GUILD")
    guild.text = "wer kommt heute mit"                   # not an RP channel: spelling check
    g.PreSend(guild)
    assert bridge.decode(screen(g)).text.startswith("fix:de\n")
    guild.text = "Wer kommt heute mit?"
    g.PreSend(guild)
    drain(g)
    db.spellcheck = False
    guild.text = "wer kommt heute mit"
    g.PreSend(guild)
    assert guild.text == "wer kommt heute mit"
    slash(g, "rp")
    assert db.rpMode is False


def test_fork_translator_roleplay_only_plausibly():
    main = _bridge_main()
    tm = main.translator
    assert tm.Translator({"provider": "google"}).roleplay("bin gleich zurück", "de") == "bin gleich zurück"
    t = tm.Translator({"provider": "openai", "openai": {"base_url": "http://localhost:1/v1", "model": "m"}})
    real = tm.openai_compatible
    replies, prompts = [], []
    def fake(*a, **k):
        prompts.append(k.get("prompt", ""))
        return replies.pop(0)
    tm.openai_compatible = fake
    try:
        replies[:] = ["Habt Geduld, ich kehre in Kürze zurück."]
        assert t.roleplay("bin gleich zurück", "de") == "Habt Geduld, ich kehre in Kürze zurück."
        assert "German" in prompts[0] and "roleplay" in prompts[0]
        replies[:] = ["Wer begleitet mich in die Höhle? [Ich bin bereit.] ((Bitte gebt Bescheid.))"]
        assert t.roleplay("wer kommt mit in die höhle", "de") == "Wer begleitet mich in die Höhle?", "added asides go"
        replies[:] = ["x" * 400]
        assert t.roleplay("ok bis gleich", "de") == "ok bis gleich", "an essay is dropped"
    finally:
        tm.openai_compatible = real

def test_fork_local_ai_setup_runs_once_in_the_background_and_reports():
    """The download belongs to the program: one at a time, progress and the end are reported."""
    import tempfile
    main = _bridge_main()
    la = main.localai
    la.select("large")
    calls, seen, ends = [], [], []
    real = la.install

    def fake(progress, root, opener):
        calls.append(root)
        assert la.setup_running()
        assert la.setup_start() is False, "a second setup is refused while one runs"
        progress("llama", 5, 10)
        progress("model", 1, 100)
        progress("model", 1, 100)                       # same percent: reported once
        progress("model", 50, 100)
        if root == "bad":
            raise la.LocalAIError("Download incomplete")
    la.install = fake
    try:
        assert not la.setup_running()
        assert la.setup_start(lambda step, pct: seen.append((step, pct)), ends.append, root="good", background=False)
        assert calls == ["good"] and ends == [""] and not la.setup_running()
        assert seen == [("llama", 50), ("model", 1), ("model", 50)]
        assert la.setup_start(None, ends.append, root="bad", background=False)
        assert ends[-1] == "Download incomplete" and la.SETUP["error"] == "Download incomplete"
        assert not la.setup_running(), "after a failure the setup can be started again"
        assert la.setup_start(None, ends.append, root="good", background=False) and la.SETUP["error"] == ""
    finally:
        la.install = real
        la.SETUP.update(running=False, step="", pct=0, error="")
    # every new text has a German entry
    i18n = sys.modules.get("i18n") or __import__("i18n")
    for text in ("You can close this window; the download goes on.",
                 "The local AI is still downloading. It starts by itself when the download is done.",
                 "Downloading the local AI in the background (about {} MB). You can keep playing; it starts by itself.",
                 "✔ Local AI downloaded."):
        assert text in i18n.DE, text


def test_fork_first_start_choices_and_local_ai_switch():
    """First start: Google stays until the chosen local AI is downloaded, then the program switches."""
    from types import SimpleNamespace
    main = _bridge_main()
    la = main.localai
    written, saved, started = [], [], []
    app = SimpleNamespace(config=json.loads(json.dumps(main.DEFAULT_CONFIG)), _write=written.extend,
                          translator=SimpleNamespace(clear_cache=lambda: None, out_ready=None),
                          events=SimpleNamespace(put=lambda item: item[1]()), game_world=1)
    for name in ("choose_local", "choose_online", "_start_local_ai", "_local_choice", "_use_local", "local_setup", "_local_setup_done"):
        setattr(app, name, getattr(main.App, name).__get__(app))
    real = (main.save_config, main.config_mtime, la.installed_all, la.setup_start, la.start, la.stop, la.missing_mb)
    state = {"installed": False}
    main.save_config = lambda config: saved.append(json.loads(json.dumps(config)))
    main.config_mtime = lambda: 0
    la.installed_all = lambda root=None: state["installed"]
    la.missing_mb = lambda root=None: 5100
    la.stop = lambda: None
    la.start = lambda *a, **k: started.append(1)
    done = {}
    la.setup_start = lambda progress=None, on_done=None, **k: done.update(call=on_done) or True
    try:
        app.choose_local("g4-e4b")
        assert app.config["local_pending"] and app.config["service"] == "google", "Google translates meanwhile"
        assert saved[-1]["local_model"] == "g4-e4b" and "call" in done, "the download was started"
        assert any("5100" in text for text, _tag in written)
        state["installed"] = True
        done["call"]("")                                 # the download ended well
        import time as _t
        for _ in range(50):
            if started:
                break
            _t.sleep(0.02)
        assert app.config["service"] == "builtin" and app.config["provider"] == "openai"
        assert app.config["offline"] is True, "what is written stays on this computer, as the setup says"
        assert app.config["local_pending"] is False and saved[-1]["service"] == "builtin"
        assert started, "the local AI is started without another click"
        # a failed download leaves Google in place and says how to go on
        app.config.update(service="google", provider="google", local_pending=True)
        state["installed"] = False
        written.clear()
        app._local_setup_done("Download incomplete")
        assert app.config["service"] == "google" and any(tag == "error" for _text, tag in written)
    finally:
        (main.save_config, main.config_mtime, la.installed_all, la.setup_start, la.start, la.stop, la.missing_mb) = real
    i18n = sys.modules.get("i18n") or __import__("i18n")
    welcome = __import__("welcome")
    for text in welcome.STEPS + welcome.PAGES + tuple(welcome.VERDICTS.values()) + ("Setup", "Setup..."):
        assert text in i18n.DE, text


def test_fork_setup_suggests_a_model_that_fits_the_computer():
    """The setup looks at graphics card, memory and processor. The result is only an estimate, but it must
    never suggest a model that cannot run, and say plainly when an online service is the better choice."""
    _bridge_main()
    hardware = __import__("hardware")

    def pc(gpu, ram, threads=16, disk=500):
        return {"card": "x", "gpu_gb": gpu, "ram_gb": ram, "threads": threads, "disk_gb": disk}
    assert hardware.suggest(pc(7.8, 32)) == "g4-e4b" and hardware.verdict("g4-e4b", pc(7.8, 32)) == "fast"
    assert hardware.suggest(pc(11.8, 32)) == "g4-12b", "enough graphics memory: the model that translates better"
    assert hardware.suggest(pc(0.1, 32)) == "g4-e4b", "no graphics card, but a strong processor"
    assert hardware.suggest(pc(0.1, 16, 4)) == "" and hardware.suggest(pc(0.1, 8)) == "", "Google is better here"
    assert hardware.verdict("g4-26b", pc(7.8, 16)) == "big" and hardware.verdict("g4-12b", pc(7.8, 32)) == "slow"
    unknown = {"card": "", "gpu_gb": None, "ram_gb": None, "threads": 4, "disk_gb": None}
    assert hardware.suggest(unknown) == "" and hardware.room("g4-26b", unknown)
    assert not hardware.room("g4-e4b", pc(8, 32, disk=6)) and hardware.room("g4-e4b", pc(8, 32, disk=8))
    assert hardware.smaller("g4-12b") == "g4-e4b" and hardware.smaller("g4-e2b") == ""
    assert hardware.look()["threads"] >= 1, "the check itself never fails, also where nothing can be read"


def test_fork_setup_opened_again_keeps_the_other_choices():
    """Who already uses the local AI changes only the model; Google switches the local AI off."""
    from types import SimpleNamespace
    main = _bridge_main()
    la = main.localai
    started = []
    config = json.loads(json.dumps(main.DEFAULT_CONFIG))
    config.update(service="builtin", provider="openai", local_model="g4-e4b", local_gpu_gb=3, out_service="claude",
                  out_api_key="k", openai_out={"model": "c"})
    app = SimpleNamespace(config=config, _write=lambda parts: None, translator=SimpleNamespace(clear_cache=lambda: None),
                          _start_local_ai=lambda: started.append(1))
    for name in ("choose_local", "choose_online", "_local_choice"):
        setattr(app, name, getattr(main.App, name).__get__(app))
    real = (main.save_config, main.config_mtime)
    main.save_config, main.config_mtime = (lambda config: None), (lambda: 0)
    try:
        app.choose_local("g4-12b")
        assert config["local_model"] == "g4-12b" and config["local_gpu_gb"] == 3 and not config["local_pending"]
        assert config["out_service"] == "claude" and config["openai_out"] == {"model": "c"}
        assert config["openai"]["model"] == la.MODEL_NAME and "12b" in la.MODEL_NAME, "the new model is asked for"
        app.choose_online()
        assert config["provider"] == "google" and config["out_service"] == "" and config["out_api_key"] == "k"
        assert len(started) == 2
        app.choose_online()
        assert len(started) == 2, "nothing changes where Google translates already"
    finally:
        (main.save_config, main.config_mtime) = real
        la.select(la.DEFAULT_MODEL)


def test_fork_speed_test_always_answers_and_brings_the_model_back():
    """Setup and settings wait for the answer of the speed test: it must come after an error as well."""
    import time as _t
    from types import SimpleNamespace
    main = _bridge_main()
    la = main.localai
    said, back = [], []
    app = SimpleNamespace(events=SimpleNamespace(put=lambda item: item[1]()), _start_local_ai=lambda: back.append(1))
    real = la.benchmark

    def broken(system, root=None, progress=None, keys=None):
        progress(0, "Gemma 4 E4B")
        raise RuntimeError("no card")
    for run, expected in ((lambda system, root=None, progress=None, keys=None: [{"key": keys[0], "seconds": 1.0}], ""),
                          (broken, "no card")):
        la.benchmark, results = run, []
        try:
            main.App.test_models(app, ["g4-e4b"], lambda number, title: said.append((number, title)), results.append)
            for _ in range(100):
                if results:
                    break
                _t.sleep(0.02)
        finally:
            la.benchmark = real
        assert results and results[0][0]["key"] == "g4-e4b" and results[0][0].get("error", "") == expected, results
    assert said == [(0, "Gemma 4 E4B")] and len(back) == 2


def test_fork_addon_welcomes_once_and_says_plainly_when_the_program_is_missing():
    lua, g = boot(language="de", translate_all=False, saved=FORK)
    g.lua_table = lua.table
    lua.execute("for i = #PRINTS, 1, -1 do PRINTS[i] = nil end")
    count = lua.eval("function(word) local n = 0; for _, m in ipairs(PRINTS) do if m:find(word, 1, true) then n = n + 1 end end; return n end")
    f = lua.eval("PolyglotChatTranslator")
    f.Welcome()
    f.Welcome()
    assert count("Willkommen!") == 1, "the welcome is said once, in German, in the chat where it stays readable"
    # The program is asked first. While the player moves nothing is asked and nothing is claimed.
    timers = lua.eval("function() local t = TIMERS; TIMERS = {}; for _, fn in ipairs(t) do fn() end end")
    lua.execute("TIMERS = {}")
    lua.execute("function IsPlayerMoving() return true end function GetUnitSpeed() return 7 end")
    f.ProgramCheck()
    assert count("releases/latest") == 0 and not _frames_of(g, bridge.KIND_REQUEST), "moving: no claim yet"
    lua.execute("function IsPlayerMoving() return false end function GetUnitSpeed() return 0 end")
    timers()                                            # the check comes back and asks
    assert _frames_of(g, bridge.KIND_REQUEST), "the program is asked"
    assert count("releases/latest") == 0, "asked, not answered yet: still no claim"
    lua.execute("NOW = NOW + 10")
    timers()                                            # no answer: now it is said, once
    assert count("releases/latest") == 1 and count("Das Windows-Programm läuft nicht") == 1
    assert count("Wörterbuch") == 1 and count("cffdd6666") == 0, "said calmly"
    lua.execute("for i = #PRINTS, 1, -1 do PRINTS[i] = nil end")
    _alive(g)                                           # empties PRINTS
    f.ProgramCheck()
    assert count("releases/latest") == 0, "nothing is said once the program has answered"


def test_fork_second_model_never_costs_a_message():
    """A second model that is too slow hands over to the first, and one that does not fit into the free
    memory is not loaded at all (loading it made Windows swap and every answer time out)."""
    main = _bridge_main()
    la, tr = main.localai, main.translator
    asked = []

    def fake(text, target, settings, *a, **kw):
        asked.append((settings["model"], kw.get("timeout"), kw.get("exact")))
        if settings["model"] == "careful":
            raise tr.TranslationError("timed out")
        return "x " + text
    original = tr.openai_compatible
    tr.openai_compatible = fake
    try:
        config = {"provider": "openai", "openai": {"base_url": "http://127.0.0.1:8573/v1", "model": "fast"},
                  "openai_out": {"base_url": "http://127.0.0.1:8574/v1", "model": "careful"}}
        t = tr.Translator(config)
        assert t.translate("hallo zusammen", "en", outgoing=True) == "x hallo zusammen"
        assert [a[0] for a in asked] == ["careful", "fast"], asked
        assert asked[0][1:] == (tr.OUT_TIMEOUT, True), "the second model gets a short, exact time limit"
        assert t.out_failed == "timed out" and not t.last_fallback
        del asked[:]
        t.correct("hat jemant lust", "de")
        assert [a[0] for a in asked] == ["careful", "fast"], asked
    finally:
        tr.openai_compatible = original

    la.select("g4-e4b", 0, "g4-26b")
    need = la.MODELS["g4-26b"]["ram_gb"]
    assert la.out_fits((need + la.OUT_MARGIN_GB + 1.0, 64.0)) and not la.out_fits((need - 1.0, 32.0))
    assert la.out_fits(None) or la.memory_gb() is not None, "unknown memory does not block"
    started = []
    real = la.memory_gb, la.start, la._healthy_port
    la.memory_gb, la._healthy_port = (lambda: (5.0, 32.0)), (lambda *a, **k: False)
    la.start = lambda **kw: started.append(kw)
    try:
        la._out_skipped_at = 0.0
        assert la.out_ready() is False and la.out_note() == "memory" and la.out_note() == ""
        assert la.out_ready() is False and la.out_note() == "", "not looked at again right away"
        import time as _time
        _time.sleep(0.2)
        assert not started, "a model that does not fit is not loaded"
    finally:
        la.memory_gb, la.start, la._healthy_port = real
        la._out_skipped_at = 0.0
        la.select("large", 0, None)


def test_fork_menu_labels_match_the_menu_entries():
    """Save redraws the menu from MENU_LABELS by position. An entry added to the menu but not to the list
    made Save fail: the settings window stayed open and the local AI was not started."""
    import re
    source = open(os.path.join(ROOT, "app", "main.pyw"), encoding="utf-8").read()
    block = source[source.index("self.menu = tk.Menu(root, tearoff=0)"):source.index("for widget in (self.log.canvas, header")]
    entries = re.findall(r"self\.menu\.add_(\w+)\((?:label=tr\(MENU_LABELS\[(\d+)\]\))?", block)
    labels = _bridge_main().MENU_LABELS
    assert len(entries) == len(labels), (len(entries), len(labels))
    for position, (kind, index) in enumerate(entries):
        if kind == "separator":
            assert labels[position] is None, position
        else:
            assert index == str(position) and labels[position], (position, kind, index)


def test_fork_own_message_gets_time_for_a_local_model():
    """The addon says how long it waits for an own message; the program types up to shortly before that.
    Without that word (the original addon) it keeps the original 5 seconds."""
    from types import SimpleNamespace
    main = _bridge_main()
    typed = []
    real_type, real_clip, real_sleep = main.bridge.type_into_chat, main.set_clipboard, main.time.sleep
    main.bridge.type_into_chat = lambda hwnd: typed.append(hwnd) or True
    main.set_clipboard = lambda text: True
    main.time.sleep = lambda seconds: None
    try:
        fake = SimpleNamespace(reader=SimpleNamespace(hwnd=1))
        now = main.time.monotonic()
        assert main.App._type_line(fake, "/p hello", now - 12) is False and not typed, "original addon: 5 s"
        fake.own_wait = 25.0
        assert main.App._type_line(fake, "/p hello", now - 12) is True and typed
        assert main.App._type_line(fake, "/p hello", now - 23) is False, "too late: the addon has given up"
        # A long message gets more time, counted the same way on both sides (one second per 4 bytes, at most 60).
        fake.own_per, fake.own_max = 4.0, 60.0
        limit = lambda body: main.App._own_limit(fake, body)
        assert limit("/p\nhi") == 26 and limit("/p\n" + "x" * 117) == 55 and limit("x" * 500) == 60
        fake.own_now = limit("/p\n" + "x" * 117)
        assert main.App._type_line(fake, "/p long", now - 45) is True, "a long message may take longer"
        assert main.App._type_line(fake, "/p long", now - 53) is False
    finally:
        main.bridge.type_into_chat, main.set_clipboard, main.time.sleep = real_type, real_clip, real_sleep

def test_fork_japanese_chat_font_replaces_only_the_latin_member_and_never_on_asian_clients():
    lua, g = boot(language="de", translate_all=False, saved=FORK)
    lua.execute(r"""
        local function Font(file)
            local f = { font = { file, 14, "" } }
            function f:GetFont() return unpack(self.font) end
            function f:SetFont(file, size, flags) self.font = { file, size, flags } end
            return f
        end
        local function Family(name)
            local fam = Font("Fonts\\ARIALN.TTF")
            fam.members = { roman = Font("Fonts\\ARIALN.TTF"), korean = Font("Fonts\\2002.TTF"),
                            simplifiedchinese = Font("Fonts\\ARKai_C.ttf") }
            function fam:GetFontObjectForAlphabet(alphabet) return self.members[alphabet] end
            _G[name] = fam
        end
        Family("ChatFontNormal"); Family("ChattynatorFontdefault14"); Family("SomeOtherFont")
        function GetFonts() return { "ChatFontNormal", "ChattynatorFontdefault14", "SomeOtherFont" } end
        function Roman(name) return (_G[name].members.roman:GetFont()) end
        function Korean(name) return (_G[name].members.korean:GetFont()) end
    """)
    f = lua.eval("PolyglotChatTranslator")
    db = lua.eval("PolyglotChatTranslatorDB")
    ours = "Interface\\AddOns\\PolyglotChatTranslator\\Fonts\\PolyglotSansJP-Regular.ttf"
    assert os.path.exists(os.path.join(ROOT, "addon", "PolyglotChatTranslator", "Fonts", "PolyglotSansJP-Regular.ttf")), "the font ships with the addon"
    assert db.cjkFont is None
    f.ApplyChatFont()
    assert g.Roman("ChatFontNormal") == "Fonts\\ARIALN.TTF", "nothing changes until Japanese shows up"
    lua.execute("for i = #PRINTS, 1, -1 do PRINTS[i] = nil end")
    f.SetWriteLanguage("ja")                            # Japanese chosen: switched on once, and said
    assert db.cjkFont is True
    assert g.Roman("ChatFontNormal") == ours and g.Roman("ChattynatorFontdefault14") == ours
    assert g.Roman("SomeOtherFont") == "Fonts\\ARIALN.TTF", "only chat fonts"
    assert g.Korean("ChatFontNormal") == "Fonts\\2002.TTF", "the game's own Korean and Chinese members stay"
    said = [m for m in lines(g.PRINTS) + lines(g.CHATLINES) if "/pct font" in m]
    assert len(said) == 1, "said once, with the way to switch it off"
    f.SetSetting("cjkFont", False)                      # off: the original comes back
    assert g.Roman("ChatFontNormal") == "Fonts\\ARIALN.TTF" and g.Roman("ChattynatorFontdefault14") == "Fonts\\ARIALN.TTF"
    f.SetWriteLanguage("ja")
    assert db.cjkFont is False and g.Roman("ChatFontNormal") == "Fonts\\ARIALN.TTF", "switched off stays off"
    # A Chinese, Korean or Japanese game client draws these scripts itself: never touched.
    for client in ("zhCN", "zhTW", "koKR", "jaJP"):
        lua.execute('function GetLocale() return "%s" end' % client)
        db.cjkFont = None
        f.SetWriteLanguage("ja")
        assert db.cjkFont is None, client
        db.cjkFont = True
        f.ApplyChatFont()
        assert g.Roman("ChatFontNormal") == "Fonts\\ARIALN.TTF", client


def test_fork_long_own_message_waits_longer_and_the_program_counts_the_same():
    lua, g = boot(language="de", translate_all=False, saved=FORK)
    wait = lua.eval("PolyglotChatTranslator").OwnWait
    main = _bridge_main()
    from types import SimpleNamespace
    fake = SimpleNamespace(own_wait=25.0, own_per=4.0, own_max=60.0)
    for body in ("/p\nhi", "/p\n" + "ä" * 40, "/p\n" + "x" * 117, "x" * 900):
        assert main.App._own_limit(fake, body) == wait(body.encode("utf-8")) == min(60, 25 + len(body.encode("utf-8")) // 4)


def test_fork_own_message_time_is_split_between_the_two_models_and_the_second_is_prepared():
    tr_mod = _bridge_main().translator
    calls = []
    real = tr_mod.openai_compatible

    def fake(text, target, settings, style="everyday", prompt="", timeout=8, exact=False):
        calls.append((settings.get("model"), text, round(timeout), exact, (settings.get("extra") or {}).get("max_tokens")))
        if settings.get("model") == "out" and text != "ok":
            raise tr_mod.TranslationError("timed out")
        return "x"
    tr_mod.openai_compatible = fake
    try:
        t = tr_mod.Translator({"provider": "openai", "openai": {"base_url": "http://127.0.0.1:1/v1", "model": "chat"},
                               "openai_out": {"base_url": "http://127.0.0.1:2/v1", "model": "out"}})
        t.own_budget = 50.0
        assert t.translate("ein langer Satz", "pl", outgoing=True) == "x"
        assert calls[0][:4] == ("out", "ein langer Satz", 30, True), calls
        assert calls[1][0] == "chat" and 40 <= calls[1][2] <= 50 and calls[1][3] is True, "the first model gets the rest"
        del calls[:]
        assert t.warm("pl") is True
        assert calls == [("out", "ok", 90, True, 1)], "the instruction is read ahead with a one-token answer"
        # loaded on demand and not there yet: the first model answers at once, the second is prepared
        state = {"ready": False}
        t.out_ready = lambda: state["ready"]
        t.clear_cache()
        del calls[:]
        assert t.translate("noch ein Satz", "pl", outgoing=True) == "x"
        assert calls[0][0] == "chat"
    finally:
        tr_mod.openai_compatible = real


def test_fork_update_accepts_only_this_projects_checked_files():
    """One click downloads the setup or the addon. Only a file of this project's own release page with a
    SHA-256 is taken, and it only gets its name when size and checksum match."""
    import hashlib, io, tempfile, zipfile
    main = _bridge_main()
    up = main.updates
    data = b"setup bytes"
    digest = hashlib.sha256(data).hexdigest()
    base = up.DOWNLOAD_PREFIX + "v1.2.3/"

    def answer(url=None, sha=digest, name="PolyglotChatTranslator-setup-1.2.3.exe"):
        return up.release_from({"tag_name": "v1.2.3", "assets": [
            {"name": name, "size": len(data), "digest": sha and "sha256:" + sha, "browser_download_url": url or base + name}]})
    asset = up.pick(answer(), "setup")
    assert asset["sha256"] == digest and asset["size"] == len(data)
    for bad in (answer(url="https://example.com/PolyglotChatTranslator-setup-1.2.3.exe"), answer(sha=""),
                answer(name="PolyglotChatTranslator-setup-9.9.9.exe"), answer(name="other.exe")):
        try:
            up.pick(bad, "setup")
            raise AssertionError("accepted: %r" % bad)
        except ValueError:
            pass

    class Response(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *a): return False
    folder = tempfile.mkdtemp()
    seen = []
    path = up.download(asset, folder, progress=seen.append, opener=lambda request, timeout: Response(data))
    assert open(path, "rb").read() == data and seen[-1] == 100
    try:
        up.download(asset, os.path.join(folder, "x"), opener=lambda request, timeout: Response(b"tampered!!!"))
        raise AssertionError("a changed file was accepted")
    except ValueError:
        assert not os.listdir(os.path.join(folder, "x")), "nothing is left behind"

    # The addon goes only into the addon's own folder of a game version that exists.
    ai = main.addoninstall
    game = os.path.join(folder, "World of Warcraft", "_forever_")
    os.makedirs(game)
    assert ai.game_folders([os.path.join(game, "Wow.exe")], drives=[]) == [game] and ai.installed_version(game) == ""
    good = os.path.join(folder, "addon.zip")
    with zipfile.ZipFile(good, "w") as z:
        z.writestr("PolyglotChatTranslator/PolyglotChatTranslator.toc", "## Version: 1.2.3\n")
        z.writestr("PolyglotChatTranslator/Fonts/a.txt", "x")
    assert ai.install(good, game) == 2 and ai.installed_version(game) == "1.2.3"
    for name in ("PolyglotChatTranslator/../evil.txt", "Other/x.lua", "evil.txt"):
        bad = os.path.join(folder, "bad.zip")
        with zipfile.ZipFile(bad, "w") as z:
            z.writestr("PolyglotChatTranslator/PolyglotChatTranslator.toc", "## Version: 9\n")
            z.writestr(name, "x")
        try:
            ai.install(bad, game)
            raise AssertionError("accepted " + name)
        except ValueError:
            assert ai.installed_version(game) == "1.2.3", "the installed addon stays as it was"
    assert not os.path.exists(os.path.join(folder, "World of Warcraft", "evil.txt"))
    assert sorted(os.listdir(os.path.join(game, "Interface", "AddOns"))) == ["PolyglotChatTranslator"], "no leftovers"


def test_fork_program_does_not_start_while_a_setup_runs():
    """A program started during a setup locked the file the setup was replacing ("access denied").
    Now it says so and does not start; the copy the setup starts itself waits for the setup to end."""
    main = _bridge_main()
    told, state = [], {"running": True, "slept": 0}

    def sleep(seconds):
        state["slept"] += 1
        if state["slept"] == 3:
            state["running"] = False
    assert main.wait_for_setup(False, running=lambda: False, tell=told.append) is True and not told
    assert main.wait_for_setup(False, running=lambda: True, tell=told.append) is False and len(told) == 1
    assert main.wait_for_setup(True, running=lambda: state["running"], sleep=sleep, tell=told.append) is True
    assert state["slept"] == 3 and len(told) == 1, "the setup's own copy waits and is not turned away"
    script = open(os.path.join(ROOT, "installer", "PolyglotChatTranslator.iss"), encoding="utf-8-sig").read()
    assert "SetupMutex=" + main.SETUP_MUTEX_NAME in script
    runs = [line for line in script.splitlines() if line.startswith('Filename: "{app}\\{#AppExe}"')]
    assert len(runs) == 3 and all(main.AFTER_SETUP_ARG in line for line in runs), runs


def test_fork_read_first_then_send_holds_the_translation_in_the_chat_box():
    """With "read first, then send" the line the program types is not sent: it is put into the chat box
    with its channel, and the next Enter sends it as it is. A plain spelling check still goes out."""
    lua, g = _fork_boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    g.ReceiverPaste("[[TF:0L:de>en@fork]]ok")
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@fork]]ok")
    drain(g)
    assert db.bridgeFork and tf.BridgeAlive()
    db.spellcheck = False
    slash(g, "review")
    assert db.review is True
    slash(g, "to en")
    g.OPENED = None
    box = g.NewEditBox("PARTY")
    box.text = "ich bin gleich wieder da"
    g.PreSend(box)
    assert box.text == "", "handed to the program"
    box.text = "I'll be right back"                      # the program typed the translation and pressed Enter
    g.PreSend(box)
    assert box.text == "", "held back: nothing is sent"
    g.RunTimers()
    assert g.OPENED is not None and g.OPENED.text == "/p I'll be right back", g.OPENED and g.OPENED.text
    held = g.OPENED
    held.text = "I will be right back"                   # the player changes it and presses Enter
    g.PreSend(held)
    assert held.text == "I will be right back", "sent as it is, not translated again"
    # A spelling check of a message in my own language is not held back.
    slash(g, "to de")
    db.spellcheck = True
    g.OPENED = None
    box.text = "ich bin glech wieder da"
    g.PreSend(box)
    assert box.text == ""
    box.text = "Ich bin gleich wieder da"
    g.PreSend(box)
    g.RunTimers()
    assert box.text == "Ich bin gleich wieder da" and g.OPENED is None
    # Switched off: the translation goes out by itself again.
    slash(g, "review")
    slash(g, "to en")
    box.text = "bis gleich dann"
    g.PreSend(box)
    box.text = "see you in a bit"
    g.PreSend(box)
    g.RunTimers()
    assert box.text == "see you in a bit" and g.OPENED is None


def test_fork_chat_buttons_can_be_hidden_and_the_way_back_is_told():
    lua, g = _fork_boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    assert db.chatBar is True
    before = len(g.POPUPS)
    slash(g, "hide")
    assert db.chatBar is False
    popup = lines(g.POPUPS)[-1]
    assert len(g.POPUPS) == before + 1 and popup.name == "POLYGLOTCHAT_HIDDEN" and "/pct show" in popup.text
    slash(g, "show")
    assert db.chatBar is True and len(g.POPUPS) == before + 1
    tf.ShowBar(False)
    assert db.chatBar is False
    slash(g, "einblenden")
    assert db.chatBar is True


def test_fork_chat_buttons_can_show_only_under_the_mouse():
    lua, g = _fork_boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    alpha = tf.ui.BarAlpha
    assert alpha(False, False, False, False) == 1          # off: always shown
    assert alpha(True, False, False, False) == 0           # on and nothing going on: invisible
    assert alpha(True, True, False, False) == 1            # mouse over the bar
    assert alpha(True, False, True, False) == 1            # chat box open
    assert alpha(True, False, False, True) == 1            # dragged, or desktop tab selected
    assert db.chatBarFade is None, "nothing saved: fading is on by default"
    slash(g, "fade")
    assert db.chatBarFade is False
    slash(g, "fade")
    assert db.chatBarFade is True and any("/pct fade" in str(t) for t in lines(g.NOTES) + lines(g.PRINTS))
    slash(g, "fade")
    assert db.chatBarFade is False
    tf.FadeBar(True)
    assert db.chatBarFade is True


def test_fork_one_local_model_at_a_time():
    """Switch "one at a time": while the model for own messages is loaded it also translates incoming
    text and the chat model is stopped; when it is unloaded the chat model comes back."""
    import time as _time
    main = _bridge_main()
    la, tr = main.localai, main.translator
    config = {"provider": "openai", "openai": {"base_url": "http://127.0.0.1:8573/v1", "model": "fast"},
              "openai_out": {"base_url": "http://127.0.0.1:8574/v1", "model": "careful"}}
    t = tr.Translator(config)
    assert t._chat_llm()["model"] == "fast", "without the switch nothing changes"
    t.chat_moved = lambda: True
    assert t._chat_llm()["model"] == "careful" and t._llm(False)["model"] == "careful"
    t.chat_moved = lambda: False
    assert t._chat_llm()["model"] == "fast"

    # alone, the model for own messages gets nearly all of the waiting time, and its failure is the answer
    asked = []

    def fake(text, target, settings, *a, **kw):
        asked.append((settings["model"], kw.get("timeout")))
        raise tr.TranslationError("timed out")
    original = tr.openai_compatible
    tr.openai_compatible = fake
    try:
        t.chat_moved, t.own_budget = (lambda: True), 40.0
        try:
            t._own("guten abend zusammen", "en")
            raise AssertionError("the error must reach the caller")
        except tr.TranslationError:
            pass
        assert asked == [("careful", 38.0)], asked
    finally:
        tr.openai_compatible = original
        t.chat_moved, t.own_budget = (lambda: False), 0.0

    real = la.memory_gb, la.start, la._healthy_port, la._end, la._model_on
    ended, started, up = [], [], set()

    def fake_start(**kw):
        started.append(kw)
        if kw.get("second"):
            la._processes[la.OUT_PORT] = "second"
            up.add(la.OUT_PORT)
        if kw.get("first", True):
            la._processes[la.PORT] = "first"
    la.start, la._end = fake_start, ended.append
    la._healthy_port = lambda port, *a, **k: port in up
    la._model_on = lambda port, *a, **k: la._alias(True) if port in up else ""

    def settle():
        for _ in range(100):
            if not la._out_loading:
                return
            _time.sleep(0.02)
    try:
        la.select("g4-e4b", 0, "g4-12b")
        need = la.MODELS["g4-12b"]["ram_gb"] + la.OUT_MARGIN_GB
        la.OUT_ON_DEMAND, la.OUT_EXCLUSIVE, la._out_skipped_at, la._parked = True, True, 0.0, False
        assert la.chat_moved(0) is False

        # both fit: the second one loads beside the chat model, then the chat model is stopped
        la._processes[la.PORT] = "first"
        la.memory_gb = lambda: (need + 1.0, 32.0)
        assert la.out_ready() is False
        settle()
        assert started == [{"root": None, "second": True, "first": True}], started
        assert ended == ["first"] and la.PORT not in la._processes and la.chat_moved(0) is True
        assert la.out_ready() is True, "loaded now"

        # switched on while both are loaded (or the chat model came back): it makes room at the next own message
        la._parked = False
        la._processes[la.PORT] = "first"
        del ended[:]
        assert la.out_ready() is True and ended == ["first"] and la.chat_moved(0) is True

        # unloaded after the pause: the chat model is started again and takes the chat back
        del started[:], ended[:]
        up.clear()
        assert la.unload_idle(_time.monotonic() + la.OUT_IDLE + 1) is True
        assert ended == ["second"] and started == [{"second": False}], (ended, started)
        assert la.chat_moved(0) is False and la._processes.get(la.PORT) == "first"

        # both do not fit, but the chat model's memory is enough: it is stopped first
        del started[:], ended[:]
        la.memory_gb = lambda: (need - 1.0, 32.0)
        assert la._first_ram() >= 1.0
        assert la.out_ready() is False and la.out_note() == ""
        settle()
        assert ended == ["first"] and started == [{"root": None, "second": True, "first": False}], (ended, started)
        assert la.chat_moved(0) is True

        # graphics memory chosen: the second model gets it, so the chat model always goes first
        la._stop_locked()
        up.clear()
        del started[:], ended[:]
        la.select("g4-e4b", 3, "g4-12b")
        assert la._out_on_gpu() and la._alias(True).endswith("-out-gpu3")
        la._processes[la.PORT] = "first"
        la.memory_gb = lambda: (need + 10.0, 64.0)
        assert la.out_ready() is False
        settle()
        assert ended == ["first"] and started == [{"root": None, "second": True, "first": False}], (ended, started)
        la.OUT_EXCLUSIVE = False
        assert not la._out_on_gpu() and la.gpu_layers("/nowhere", True) == "0" and la._alias(True).endswith("-out")
        la.OUT_EXCLUSIVE = True
        la.select("g4-e4b", 0, "g4-12b")
        la.memory_gb = lambda: (need - 1.0, 32.0)

        # switch off: too little memory means the second model is left out, as before
        la._stop_locked()
        up.clear()
        del started[:], ended[:]
        la._processes[la.PORT] = "first"
        la.OUT_EXCLUSIVE = False
        assert la.out_ready() is False and la.out_note() == "memory" and la.chat_moved(0) is False
        settle()
        assert not started and not ended
    finally:
        la.memory_gb, la.start, la._healthy_port, la._end, la._model_on = real
        la._processes.clear()
        la.OUT_EXCLUSIVE, la._parked, la._switching, la._out_skipped_at = False, False, False, 0.0
        la.select("large", 0, None)


def test_fork_one_shared_word_does_not_make_a_line_german():
    """"im running" has the German word "im": it was tagged [DE] and never translated."""
    lua, g = _fork_boot(", autoIn = true")
    guess = g.PolyglotChatTranslatorDetect.Language
    assert guess("im running")[0] == "en"
    assert guess("i didnt press so idk how that happened")[0] == "en"
    assert tuple(guess("wir treffen uns im Gasthaus und gehen dann los"))[:2] == ("de", True)
    # a weak guess of my own language is treated as unknown: the line goes to the program
    g.Filter("CHAT_MSG_PARTY", "im totally fertig", "Other", 7, "Player-1-OTHER")
    frame = bridge.decode(screen(g))
    assert frame.kind == bridge.KIND_PREFETCH and frame.text.startswith("7|"), frame


def test_fork_processor_load_of_the_local_ai_can_be_chosen():
    main = _bridge_main()
    la = main.localai
    real = la.os.cpu_count
    try:
        la.os.cpu_count = lambda: 16
        assert (la.threads("low"), la.threads("medium"), la.threads("high")) == (4, 8, 12)
        la.os.cpu_count = lambda: 32
        assert (la.threads("low"), la.threads("medium"), la.threads("high")) == (4, 8, 16)
        la.os.cpu_count = lambda: 4
        assert (la.threads("low"), la.threads("medium"), la.threads("high")) == (2, 2, 3)
        la.os.cpu_count = lambda: 16
        assert la.CPU_LEVEL == "medium" and la.threads() == 8, "the default is what it was before"
        la.select("g4-e4b", 0, "g4-12b")
        plain, plain_out = la.MODEL_NAME, la._alias(True)
        la.CPU_LEVEL = "high"
        la.select("g4-e4b", 0, "g4-12b")
        assert la.threads() == 12 and "12" in la.command("/x")
        assert la.MODEL_NAME == plain + "-cpuhigh" and la._alias(True) == plain_out + "-cpuhigh", \
            "another name: a running server is restarted with the new setting"
    finally:
        la.os.cpu_count = real
        la.CPU_LEVEL = "medium"
        la.select("large", 0, None)


def test_fork_own_messages_go_before_incoming_lines():
    """A slow local model was kept busy by incoming chat; the player's own "yes" timed out behind it."""
    import threading
    import time as _time
    main = _bridge_main()
    tr = main.translator
    config = {"provider": "openai", "openai": {"base_url": "http://127.0.0.1:8573/v1", "model": "fast"}}
    t = tr.Translator(config)
    release, entered, order = threading.Event(), threading.Event(), []

    def fake(text, target, settings, *a, **kw):
        order.append(text)
        if text == "ja":
            entered.set()
            release.wait(5)
        return "x " + text
    original = tr.openai_compatible
    tr.openai_compatible = fake
    try:
        assert t._chat_llm()["model"] == "fast", "nothing waits while no own message runs"
        own = threading.Thread(target=lambda: t._own("ja", "en"))
        own.start()
        assert entered.wait(5)
        incoming = threading.Thread(target=lambda: order.append(t._chat_llm()["model"]))
        incoming.start()
        _time.sleep(0.3)
        assert order == ["ja"], "the incoming line is held back"
        assert t._chat_llm(wait=False)["model"] == "fast", "the own message itself never waits"
        release.set()
        own.join(5)
        incoming.join(5)
        assert order == ["ja", "fast"] and t._own_idle.is_set()
    finally:
        release.set()
        tr.openai_compatible = original


def _send_click(g):
    """The desktop program asks before it types an own message: the second hidden button is clicked."""
    button = g.PolyglotChatTranslatorSend
    button.scripts.OnClick(button)


def test_fork_program_never_types_while_the_player_is_typing():
    """Before the program types a finished translation it asks the addon. While the player writes, the
    addon does not answer and nothing is typed; the wait for the translation grows; a message the player
    sends meanwhile is translated like any other and not mistaken for the awaited line."""
    lua, g = _fork_boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    g.ReceiverPaste("[[TF:0L:de>en@fork]]ok")
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@fork]]ok")
    drain(g)
    assert db.bridgeFork and tf.BridgeAlive()
    db.spellcheck = False
    slash(g, "to en")
    g.RunTimers()                                        # timers left over from the start
    drain(g)
    box = g.NewEditBox("PARTY")
    box.text = "ich bin gleich wieder da"
    g.PreSend(box)
    assert box.text == "", "handed to the program"
    drain(g)

    # the player writes the next message: the key gets no answer, the chat box is left alone
    typing = g.NewEditBox("PARTY")
    typing.text = "geht schon mal vor"
    g.ACTIVE, g.FOCUS, g.OPENED = typing, typing, None
    _send_click(g)
    assert bridge.decode(screen(g)) is None and g.OPENED is None and typing.text == "geht schon mal vor"
    # shortly before the wait ends it grows, and the program is told to keep the translation
    g.RunTimers()
    got = [(f.kind, f.text) for f in _collect_frames(g)]
    assert (bridge.KIND_HOLD, "10") in got, got
    assert g.OPENED is None and typing.text == "geht schon mal vor", "nothing is written over what the player types"
    assert not any("antwortet nicht" in line for line in _shown(g)), _shown(g)

    # the player sends that message: it goes to the program too, it is not taken for the translation
    g.PreSend(typing)
    assert typing.text == "", "the second message is translated as well"
    drain(g)
    g.ACTIVE, g.FOCUS = None, None

    # now nothing is in the way: the addon opens the chat box and says so, the program types and sends
    _send_click(g)
    frame = bridge.decode(screen(g))
    assert frame is not None and (frame.kind, frame.text) == (bridge.KIND_READY, "chat"), frame
    assert g.OPENED is not None and g.OPENED.text == ""
    held = g.OPENED
    held.text = "I'll be right back"
    g.PreSend(held)
    assert held.text == "I'll be right back", "goes out as the program typed it"
    drain(g)
    _send_click(g)
    second = g.OPENED
    second.text = "wait a moment"
    g.PreSend(second)
    assert second.text == "wait a moment", "the second translation goes out as typed too"
    # an open chat box without text is no reason to wait
    drain(g)
    empty = g.NewEditBox("SAY")
    g.ACTIVE, g.FOCUS = empty, empty
    _send_click(g)
    frame = bridge.decode(screen(g))
    assert frame is not None and frame.text == "chat"
    # the languages frame tells the program that this addon has the key
    assert tf.OwnWait and g.PolyglotChatTranslatorSend is not None


def test_fork_program_asks_before_it_types_an_own_message():
    """With an addon that has the key, the program presses it and types only after the answer; without
    an answer (the player is typing) it asks again until the addon's limit, longer after a "hold" frame."""
    from types import SimpleNamespace
    import threading
    main = _bridge_main()
    calls = []
    saved = main.bridge.press_send_key, main.bridge.paste_and_enter, main.bridge.type_into_chat, \
        main.set_clipboard, main.time.sleep
    clock = [main.time.monotonic()]
    real_monotonic = main.time.monotonic
    try:
        main.set_clipboard = lambda text: True
        main.time.sleep = lambda seconds: clock.__setitem__(0, clock[0] + seconds)
        main.time.monotonic = lambda: clock[0]
        main.bridge.type_into_chat = lambda hwnd: calls.append("blind") or True
        main.bridge.paste_and_enter = lambda hwnd: calls.append("paste") or True
        fake = SimpleNamespace(reader=SimpleNamespace(hwnd=1), own_wait=25.0, asks_first=True, _own_hold=0.0,
                               _chat_ready=threading.Event(), config={"my_language": "de", "game_language": "en"})
        fake._chat_ready.wait = lambda seconds: fake._chat_ready.is_set()
        fake._open_chat = lambda: main.App._open_chat(fake)
        answers = iter([False, False, True])

        def press(hwnd):
            calls.append("key")
            if next(answers):
                fake._chat_ready.set()
            return True
        main.bridge.press_send_key = press
        assert main.App._type_line(fake, "/p hello", clock[0]) is True
        assert calls == ["key", "key", "key", "paste"], calls   # no Enter went into the game before the answer

        # the player keeps typing: nothing is typed, and the program gives up at the addon's limit
        del calls[:]
        main.bridge.press_send_key = lambda hwnd: calls.append("key") or True
        start = clock[0]
        assert main.App._type_line(fake, "/p hello", start) is False
        assert "paste" not in calls and "blind" not in calls and 21 < clock[0] - start < 24, clock[0] - start

        # a "hold" frame from the addon keeps the translation longer
        start = clock[0]
        main.App._on_frame(fake, bridge.Frame(bridge.KIND_HOLD, 1, "10"))
        assert abs(fake._own_hold - clock[0] - 12.0) < 0.01, "10 s more, counted like the addon does"
        fake._own_hold = clock[0] + 40.0
        assert main.App._type_line(fake, "/p hello", start) is False and 39 < clock[0] - start < 42

        # the original addon has no such key: typed as before
        del calls[:]
        fake.asks_first = False
        assert main.App._type_line(fake, "/p hello", clock[0]) is True and calls == ["blind"]
        # the languages frame says whether the addon has the key
        other = SimpleNamespace(config={"my_language": "de", "game_language": "en"}, languages_from_game=True,
                                _local_choice=lambda: None)
        try:
            main.App._apply_game_languages(other, "de\nen\n25\n4\n60\n1")
        except Exception:
            pass
        assert other.asks_first is True
    finally:
        main.bridge.press_send_key, main.bridge.paste_and_enter, main.bridge.type_into_chat, \
            main.set_clipboard, main.time.sleep = saved
        main.time.monotonic = real_monotonic

def test_fork_rp_character_comes_from_the_game_and_the_settings():
    """RP mode: race, class and sex come from the game with the frame; manner and role from the settings."""
    lua, g = _fork_boot()
    lua.execute('function UnitRace() return "Ork", "Orc" end; function UnitClass() return "Krieger", "WARRIOR" end;'
                'function UnitSex() return 3 end')
    g.ReceiverPaste("[[TF:0L:de>en@fork]]ok")
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@fork]]ok")
    drain(g)
    slash(g, "rp")
    box = g.NewEditBox("SAY")
    box.text = "bin gleich zurück, muss kurz afk"
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert frame.text.startswith("rp:de:Orc:WARRIOR:f\n"), frame.text

    main = _bridge_main()
    tr = main.translator
    prompt = tr.roleplay_prompt("de", "grim", "eine alte Schmiedin, die ihre Axt liebt", "Orc:WARRIOR:f")
    assert "a female orc warrior" in prompt and "gruff" in prompt and "Schmiedin" in prompt, prompt
    assert "grammatical gender" in prompt
    assert "character is" not in tr.roleplay_prompt("de"), "neutral and nothing known: as before"
    assert "accent" in prompt and "accent" not in tr.roleplay_prompt("de", "grim")
    assert "an undead Forsaken" in tr.roleplay_prompt("de", game="Scourge::")
    # the program reads the language and the character from the frame (an older program reads only the language)
    from types import SimpleNamespace
    seen = []
    fake = SimpleNamespace(config={"my_language": "de", "game_language": "en"}, _last_auto=None,
                           _translate=lambda *a, **k: seen.append((a, k)))
    main.App._on_frame(fake, bridge.Frame(bridge.KIND_OUTGOING_TO, 1, "rp:de:Orc:WARRIOR:f\n[Sagen]\n/s\nhallo"))
    assert fake.rp_game == "Orc:WARRIOR:f" and seen and seen[0][0][1] == "de" and seen[0][0][3] == "rp-auto", seen
    # the cache keeps characters apart
    calls = []
    t = tr.Translator.__new__(tr.Translator)
    t.config, t._cache = {"rp_character": "dwarf", "rp_custom": ""}, {}
    t.uses_llm = lambda: True
    t._own = lambda text, language, prompt="": calls.append(prompt) or "Bin gleich zurück, beim Barte meiner Ahnen."
    t.roleplay("bin gleich zurück", "de", "Dwarf:WARRIOR:m")
    t.config["rp_character"] = "elf"
    t.roleplay("bin gleich zurück", "de", "Dwarf:WARRIOR:m")
    assert len(calls) == 2 and "dwarf" in calls[0] and "elf" in calls[1]


def test_fork_own_messages_can_go_to_an_online_service():
    """Incoming text stays on the built-in local AI; own messages go to an online service with the
    player's own key. Nothing is loaded or warmed up for it, and "one at a time" leaves it alone."""
    main = _bridge_main()
    tr = main.translator
    online = tr.online_out_settings("groq", " my-key ")
    assert online["base_url"].startswith("https://api.groq.com") and online["api_key"] == "my-key"
    assert tr.online_out_settings("google", "x") is None and tr.online_out_settings("builtin", "x") is None
    assert tr.is_online(online) and not tr.is_online({"base_url": "http://127.0.0.1:8573/v1"})
    t = tr.Translator.__new__(tr.Translator)
    import threading
    t._own_idle = threading.Event(); t._own_idle.set()
    chat = {"base_url": "http://127.0.0.1:8573/v1", "model": "g4-e4b", "api_key": "", "extra": {}}
    t.config = {"provider": "openai", "openai": chat, "openai_out": online}
    t.out_ready = lambda: False                          # no second local model is loaded
    t.chat_moved = lambda: True
    assert t._llm(True) is online, "an online service needs no loading"
    assert t._llm(False) is chat and t._chat_llm(wait=False) is chat, "incoming text stays local"
    assert t.warm("de") is False, "no warm-up request to a paid service"
    online["api_key"] = ""
    assert t._llm(True) is chat, "without a key the local model translates"
    # the setting is saved and loaded with the others
    assert "out_service" in main.SETTINGS_KEYS and "out_api_key" in main.SETTINGS_KEYS
    assert "rp_character" in main.SETTINGS_KEYS and "rp_custom" in main.SETTINGS_KEYS



def test_fork_own_messages_can_go_to_claude():
    """Claude goes through Anthropic's SDK: low effort, server-side fallback on Opus, a refusal or an
    error becomes TranslationError (then the local model translates). ChatGPT is offered too."""
    import types as _types
    main = _bridge_main()
    tr = main.translator
    calls = []

    class Err(Exception):
        def __init__(self, status=0):
            super().__init__("x"); self.status_code = status

    class Response:
        def __init__(self, reason, text):
            self.stop_reason = reason
            self.content = [_types.SimpleNamespace(type="thinking", text="hmm"),
                            _types.SimpleNamespace(type="text", text=text)]

    answer = {"value": Response("end_turn", " Hello there ")}

    def create(**kw):
        calls.append(kw)
        if isinstance(answer["value"], Exception):
            raise answer["value"]
        return answer["value"]

    class Client:
        def __init__(self, **kw):
            calls.append(("client", kw))
            self.messages = _types.SimpleNamespace(create=create)
            self.beta = _types.SimpleNamespace(messages=_types.SimpleNamespace(create=create))

    fake = _types.ModuleType("anthropic")
    fake.Anthropic = Client
    fake.APIStatusError = type("APIStatusError", (Err,), {})
    fake.AuthenticationError = type("AuthenticationError", (fake.APIStatusError,), {})
    fake.RateLimitError = type("RateLimitError", (fake.APIStatusError,), {})
    fake.APIConnectionError = type("APIConnectionError", (Exception,), {})
    old = sys.modules.get("anthropic")
    sys.modules["anthropic"] = fake
    try:
        opus = tr.online_out_settings("claude", "sk-test")
        assert tr.is_anthropic(opus) and not tr.is_anthropic({"base_url": "https://api.groq.com/openai/v1"})
        assert tr.openai_compatible("Hallo", "en", opus, prompt="Translate.") == "Hello there"
        client, request = calls[0][1], calls[1]
        assert client["api_key"] == "sk-test" and client["max_retries"] == 0
        assert request["model"] == "claude-opus-5-5" and request["output_config"] == {"effort": "low"}
        assert request["fallbacks"] == "default" and request["betas"] == ["server-side-fallback-2026-07-01"]
        assert request["system"] == "Translate." and "thinking" not in request and "temperature" not in request
        calls.clear()
        newer = tr.online_out_settings("claude-opus-5-6", "sk-test")
        assert tr.openai_compatible("Hallo", "en", newer, prompt="Translate.") == "Hello there"
        assert calls[1]["model"] == "claude-opus-5-6" and calls[1]["fallbacks"] == "default"
        calls.clear()
        answer["value"] = fake.APIStatusError(400)       # refused with the fallback: asked once more without
        try:
            tr.openai_compatible("Hallo", "en", newer, prompt="Translate.")
            raise AssertionError("no error")
        except tr.TranslationError:
            pass
        assert "fallbacks" in calls[1] and "fallbacks" not in calls[2] and len(calls) == 3
        answer["value"] = Response("end_turn", " Hello there ")
        calls.clear()
        haiku = tr.online_out_settings("claude-haiku", "sk-test")
        tr.openai_compatible("Hallo", "en", haiku, prompt="Translate.")
        assert calls[1]["model"] == "claude-haiku-5-5" and "fallbacks" not in calls[1]
        for value in (Response("refusal", ""), Response("end_turn", "  "), fake.AuthenticationError(401),
                      fake.RateLimitError(429), fake.APIStatusError(500), fake.APIConnectionError("down")):
            answer["value"] = value
            try:
                tr.openai_compatible("Hallo", "en", opus, prompt="Translate.")
                raise AssertionError("no error for %r" % value)
            except tr.TranslationError:
                pass
    finally:
        if old is None:
            sys.modules.pop("anthropic", None)
        else:
            sys.modules["anthropic"] = old
    sys.modules["anthropic"] = None                     # the SDK is missing (e.g. an old build)
    try:
        try:
            tr.anthropic_messages("Hallo", "x", opus, 5)
            raise AssertionError("missing SDK not reported")
        except tr.TranslationError:
            pass
    finally:
        sys.modules.pop("anthropic", None)
    assert {"claude", "claude-haiku", "openai"} <= set(tr.OUT_ONLINE) <= set(tr.SERVICE_BY_ID)
    chatgpt = tr.online_out_settings("openai", "k")
    assert chatgpt["base_url"] == "https://api.openai.com/v1" and not tr.is_anthropic(chatgpt)


def test_fork_rp_and_spelling_go_out_right_after_a_reload():
    """After a /reload (or a program update) the program has not answered yet in this session. RP mode
    and the spelling check must still hand the message to it, instead of sending it as typed."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true, rpMode = true")
    db = g.PolyglotChatTranslatorDB
    assert db.rpMode is True and not g.PolyglotChatTranslator.BridgeAlive()
    box = g.NewEditBox("SAY")
    box.text = "bin gleich zurück, muss kurz afk"
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert box.text == "" and frame and frame.text.startswith("rp:de"), (box.text, frame)


def test_fork_long_translations_go_out_in_several_lines():
    """The game takes at most 255 bytes per chat line. A longer translation of an own message is sent
    as several lines, each with the channel command, cut at sentence ends; links stay whole."""
    main = _bridge_main()
    text = "Wir gehen gleich in die Instanz, bitte alle reparieren. " * 8 + "Danach treffen wir uns am Eingang."
    parts = main.split_chat(text, 240)
    assert len(parts) > 1 and all(len(p.encode("utf-8")) <= 240 for p in parts)
    assert all(p.endswith(".") for p in parts), parts
    assert " ".join(parts) == " ".join(text.split())
    assert [len(p) for p in main.split_chat("ä" * 300, 200)] == [100, 100, 100], "bytes, not letters"
    link = "|cff1eff00|Hitem:1234::::|h[Schwert der Macht]|h|r"
    for part in main.split_chat("wort " * 46 + link + " ende", 250):
        assert part.count("|H") == part.count("|h") // 2, part
    app = main.App.__new__(main.App)
    app._parts = {}                                      # the program's own table of split requests
    app.asks_first = True
    lines = app._chat_lines("/p ", text)
    assert len(lines) > 1 and all(l.startswith("/p ") and len(l.encode("utf-8")) <= 255 for l in lines)
    app.asks_first = False                               # the original addon: one line or the clipboard
    assert app._chat_lines("/p ", text) == ["/p " + text]
    assert app._chat_lines("/p ", "kurz") == ["/p kurz"]
    # the whole delivery, as the program runs it
    import threading
    app.asks_first = True
    app.delivery_lock, app.config = threading.Lock(), {}
    typed = []
    app._type_line = lambda line, started: typed.append(line) or True
    saved = main.set_clipboard
    main.set_clipboard = lambda text: True
    try:
        assert app._deliver(text, "auto", 0.0, "/p") == "sent"
    finally:
        main.set_clipboard = saved
    assert len(typed) > 1 and all(l.startswith("/p ") for l in typed), typed


def test_fork_addon_lets_every_part_of_a_long_translation_through():
    """A long translation comes as two lines, each after the program asked. Both go out as typed."""
    lua, g = _fork_boot()
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    g.ReceiverPaste("[[TF:0L:de>en@fork]]ok")
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@fork]]ok")
    drain(g)
    db.spellcheck = False
    slash(g, "to en")
    g.RunTimers()
    drain(g)
    box = g.NewEditBox("PARTY")
    box.text = "ein sehr langer text"
    g.PreSend(box)
    assert box.text == ""
    drain(g)
    for part in ("First part of it.", "Second part of it."):
        _send_click(g)
        opened = g.OPENED
        assert opened is not None
        opened.text = part
        g.PreSend(opened)
        assert opened.text == part, "goes out as the program typed it, not translated again"
        drain(g)
        g.OPENED = None


def test_fork_models_can_be_compared_on_this_computer():
    """The comparison tries every downloaded model with the current settings and suggests the largest
    one that is fast enough for chat lines and for own messages."""
    import tempfile
    main = _bridge_main()
    la = main.localai
    saved = la.subprocess.Popen, la._healthy_port, la._bench_request, la._end, la.gpu_layers
    speeds = {"g4-e2b": 1.2, "g4-e4b": 2.5, "g4-12b": 8.0, "g4-26b": 30.0}
    started = []

    class Process:
        def __init__(self, cmd, **kw):
            self.cmd = cmd
            started.append(cmd[cmd.index("-m") + 1])
            assert cmd[cmd.index("--port") + 1] == str(la.BENCH_PORT)
        def poll(self):
            return None
    try:
        with tempfile.TemporaryDirectory() as root:
            for key in speeds:
                with open(os.path.join(root, la.MODELS[key]["file"]), "wb") as f:
                    f.truncate(la.MODELS[key]["min_bytes"])
            assert la.bench_keys(root) == ["g4-e2b", "g4-e4b", "g4-12b", "g4-26b"]
            la.subprocess.Popen = Process
            la._healthy_port = lambda port, timeout=1.0: True
            la._end = lambda process: None
            la.gpu_layers = lambda root=None, out=False, free_mb=None, path=None: "all"
            current = {}
            def request(system, line, timeout):
                key = [k for k in speeds if started[-1].endswith(la.MODELS[k]["file"])][0]
                if key == "g4-26b":
                    raise OSError("timed out")
                return speeds[key], {"predicted_per_second": 20.0 / speeds[key]}
            la._bench_request = request
            seen = []
            results = la.benchmark("Translate.", root=root, progress=lambda n, title: seen.append(title))
            assert len(seen) == 4 and len(started) == 4
            assert [r["seconds"] for r in results] == [1.2, 2.5, 8.0, None] and results[3]["error"]
            assert la.bench_choice(results) == ("g4-e4b", "g4-12b")
            assert la.bench_choice([r for r in results if r["key"] == "g4-26b"]) == ("", "")
    finally:
        la.subprocess.Popen, la._healthy_port, la._bench_request, la._end, la.gpu_layers = saved
    i18n = main.i18n
    for text in ("Compare models", "Suggestion for incoming messages: {}", "Trying {} ({} of {})…"):
        assert text in i18n.DE, text

def test_fork_translate_window_uses_the_local_ai_by_default():
    """The program's own translate window: local AI by default (started if the chat uses another
    service), the chat's service on request, a clear error when no local AI is downloaded."""
    main = _bridge_main()
    qt = main.quicktranslate
    la, tl = qt.localai, qt.translator
    saved = la.installed, tl.openai_compatible
    calls = []
    class Tr:
        def offline(self):
            return False
        def translate_detect(self, text, target):
            calls.append(("service", text, target))
            return "Hallo", "en"
    import types
    app = types.SimpleNamespace(translator=Tr(), config={"service": "google"})
    try:
        la.installed = lambda root=None, out=False: False
        try:
            qt.run(app, "hello", "de")
            raise AssertionError("no local AI must raise")
        except tl.TranslationError:
            pass
        la.installed = lambda root=None, out=False: True
        tl.openai_compatible = lambda text, target, settings, **kw: (calls.append(("local", settings["base_url"])), "rechts")[1]
        assert qt.run(app, "go right", "de") == ("rechts", "")
        assert calls[0][0] == "local" and str(la.PORT) in calls[0][1]    # openai_compatible loads it (localai.need)
        assert qt.run(app, "hello", "de", "service") == ("Hallo", "en")
        assert calls[-1] == ("service", "hello", "de")
        assert [key for key, _ in qt.MODES] == ["local", "service"]
    finally:
        la.installed, tl.openai_compatible = saved
    source = open(os.path.join(ROOT, "app", "main.pyw"), encoding="utf-8").read()
    assert "Translate text..." in source and "open_translate" in source
    i18n = open(os.path.join(ROOT, "app", "i18n.py"), encoding="utf-8").read()
    for text in ("Translate text...", "Into my language", "Local AI (on this computer)", "Copy translation"):
        assert repr(text) + ":" in i18n, text


def test_fork_one_click_updates_program_and_addon():
    """The update link first puts the addon of the same release into the game, then starts the setup;
    an addon that cannot be written never stops the program update."""
    import threading as th
    main = _bridge_main()
    up, ai = main.updates, main.addoninstall
    saved = up.latest_release, up.download, up.pick, up.run_setup, ai.game_folders, ai.install, main.threading.Thread
    steps = []
    class Now:
        def __init__(self, target=None, **kw):
            self.target = target
        def start(self):
            self.target()
    try:
        up.latest_release = lambda: {"version": "9.9.9"}
        up.pick = lambda release, kind: kind
        up.download = lambda what, folder, progress=None: (steps.append("get " + what), what + ".file")[1]
        up.run_setup = lambda path: steps.append("setup " + path)
        ai.game_folders = lambda hints: ["C:/WoW/_forever_"]
        ai.install = lambda path, folder: steps.append("addon " + path + " " + folder)
        main.threading.Thread = Now
        app = main.App.__new__(main.App)
        app._busy, app.config, app.events, app._addon_told = set(), {}, main.queue.Queue(), "x"
        app._write = lambda lines: None
        app._percent = lambda text: None
        app._game_paths = lambda: []
        app.update_now()
        assert steps == ["get addon", "addon addon.file C:/WoW/_forever_", "get setup", "setup setup.file"], steps
        steps.clear()
        def broken(path, folder):
            raise OSError("denied")
        ai.install = broken
        app.update_now()
        assert steps[-1] == "setup setup.file", steps
    finally:
        up.latest_release, up.download, up.pick, up.run_setup, ai.game_folders, ai.install, main.threading.Thread = saved
    assert th.Thread is main.threading.Thread


def test_fork_input_box_can_be_set_to_translate_only():
    """Channel choice "translate only": Enter in the program's input box translates and copies,
    nothing is typed into the game; a typed /p still goes to the game."""
    import queue as q
    main = _bridge_main()
    assert main.saved_channel({"window_channel": main.ONLY_TRANSLATE}) == main.ONLY_TRANSLATE
    assert main.channel_label(main.ONLY_TRANSLATE).startswith(main.tr("Translate only"))
    app = main.App.__new__(main.App)
    app.config = {"window_channel": main.ONLY_TRANSLATE, "window_auto_send": True,
                  "my_language": "de", "game_language": "en"}
    app._asking_name = False
    seen = []
    class Box:
        def __init__(self, text):
            self.text = text
        def get(self):
            return self.text
        def delete(self, *a):
            self.text = ""
    app.entry = Box("hallo zusammen")
    app._entry_translate_only = lambda event: seen.append("translate") or "break"
    app._translate = lambda *a, **kw: seen.append(("send", kw.get("prefix")))
    app._leave_typing = lambda: None
    app._save_channel = lambda: None
    assert app._entry_submit(None) == "break" and seen == ["translate"]
    app.entry = Box("/p hallo")
    app._entry_submit(None)
    assert seen[-1] == ("send", "/p"), seen


def test_fork_translation_database_answers_repeated_lines():
    """A line translated once comes from translations.db the next time, also after a restart, and
    the AI is not asked again. It can be switched off; long lines and game links are not kept."""
    import tempfile
    main = _bridge_main()
    tl, tm = main.translator, main.tmemory
    saved = tl.google_detect, tl.google
    asked = []
    try:
        tl.google_detect = lambda text, target, timeout=None: (asked.append(text), ("Hallo zusammen", "en"))[1]
        tl.google = lambda text, target, timeout=None: (asked.append(text), "Danke")[1]
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "translations.db")
            t = tl.Translator({"provider": "google"})
            t.db = tm.TranslationDB(path)
            assert t.translate_detect("hello all", "de") == ("Hallo zusammen", "en")
            t2 = tl.Translator({"provider": "google"})            # program started again
            t2.db = tm.TranslationDB(path)
            assert t2.translate_detect("Hello  ALL!", "de") == ("Hallo zusammen", "en")
            assert asked == ["hello all"] and t2.db.hits == 1
            assert t2.translate("thx", "de") == "Danke" and t2.translate("thx", "de") == "Danke"
            t3 = tl.Translator({"provider": "google", "translation_db": False})
            t3.db = tm.TranslationDB(path)
            t3.translate("thx", "de")
            assert asked.count("thx") == 2, asked
            assert "go right" not in asked
            assert tm.TranslationDB.key("detect", "de", "x" * 300) is None
            assert tm.TranslationDB.key("detect", "de", "|Hitem:1|h[Axe]|h") is None
            assert t3.db.fix("de", "go right", "geh nach rechts")      # the player's correction
            t3.db.put("detect", "de", "go right", "geh Rechte", "en")   # the AI must not replace it
            t4 = tl.Translator({"provider": "google"})
            t4.db = t3.db
            assert t4.translate_detect("Go right!", "de")[0] == "geh nach rechts"
            assert t4.translate("go right", "de") == "geh nach rechts" and t3.db.fixed_count() == 1
            assert t3.db.clear() == 2 and t3.db.count() == 3              # corrections stay
            assert t3.db.fixed_count() == 1
            t.db._db.close(); t2.db._db.close(); t3.db._db.close()
    finally:
        tl.google_detect, tl.google = saved


def test_fork_local_ai_prefers_a_dedicated_card_and_can_use_cuda():
    """With two graphics units the dedicated card is used alone (not split with the integrated one);
    the NVIDIA choice fetches the CUDA build and its runtime libraries."""
    import types
    main = _bridge_main()
    la = main.localai
    out = ("Available devices:\n  Vulkan0: Intel(R) UHD Graphics 770 (16000 MiB, 15000 MiB free)\n"
           "  Vulkan1: NVIDIA GeForce RTX 3070 (8192 MiB, 7458 MiB free)\n")
    found = la.devices(out)
    assert found[1] == ("Vulkan1", "NVIDIA GeForce RTX 3070", 7458)
    assert la.best_device(found)[0] == "Vulkan1"
    saved = la.GPU_GB, la.GPU_KIND, la.DEVICE
    try:
        la.DEVICE = ""
        free = la.free_gpu_mb(runner=lambda *a, **k: types.SimpleNamespace(stdout=out, stderr=""))
        assert free == 7458 and la.DEVICE == "Vulkan1"
        cmd = la._command(None, "m.gguf", 1, "x", "all", "64")
        assert cmd[cmd.index("--device") + 1] == "Vulkan1"
        assert "--device" not in la._command(None, "m.gguf", 1, "x", "0", "64")
        la.GPU_GB, la.GPU_KIND = la.GPU_AUTO, "nvidia"
        assert la.build() == "cuda" and "cuda-12.4" in la.llama_zip() and la.llama_dir().endswith("llama-cuda")
        assert la._cpu_mark().endswith("-cuda")
        la.GPU_KIND = "auto"
        assert la.build() == "gpu" and la.llama_dir().endswith("llama-vulkan")
        la.GPU_GB = 0
        assert la.build() == "cpu"
    finally:
        la.GPU_GB, la.GPU_KIND, la.DEVICE = saved


def test_fork_local_ai_runs_on_the_chosen_card():
    """Two dedicated cards: the AI goes to the one chosen by name, whatever number it has, so the game keeps
    the other. When it is not there (no driver), the automatic choice is used and the program says so."""
    import types
    main = _bridge_main()
    la = main.localai
    text = ("Available devices:\n  Vulkan0: NVIDIA GeForce RTX 3060 Ti (8192 MiB, 7900 MiB free)\n"
            "  Vulkan1: NVIDIA GeForce GTX 1080 (8192 MiB, 7400 MiB free)\n")

    def look(output):
        return la.free_gpu_mb(runner=lambda *a, **k: types.SimpleNamespace(stdout=output, stderr=""))
    saved = la.GPU_GB, la.GPU_KIND, la.DEVICE, la.CARD, la.free_gpu_mb, la._seen, la.ON_CARD, la.CARD_MISSING
    try:
        la.CARD = ""
        assert look(text) == 7900 and la.DEVICE == "Vulkan0", "automatic: the most free memory"
        la.GPU_KIND = "auto"
        la.select("g4-e4b", la.GPU_AUTO)
        plain = la.MODEL_NAME
        la.CARD = "NVIDIA GeForce GTX 1080"
        la.select("g4-e4b", la.GPU_AUTO)
        assert la.MODEL_NAME != plain and la.MODEL_NAME.endswith("nvidia-geforce-gtx-1080"), "a new card restarts the server"
        assert look(text) == 7400 and la.DEVICE == "Vulkan1" and not la.CARD_MISSING
        assert look(text.replace("Vulkan0", "CUDA1").replace("Vulkan1", "CUDA0")) == 7400 and la.DEVICE == "CUDA0"
        # what the server is started with, and what the window says about it
        real_look, real_layers = la.free_gpu_mb, la.model_layers
        la.free_gpu_mb, la.model_layers = (lambda root=None: look_real(text)), (lambda path: 40)
        look_real = lambda output: real_look(runner=lambda *a, **k: types.SimpleNamespace(stdout=output, stderr=""))
        real_path, la.model_path = la.model_path, lambda root=None, out=False: __file__
        try:
            cmd = la.command()
            assert cmd[cmd.index("--device") + 1] == "Vulkan1" and cmd[cmd.index("-ngl") + 1] == "all"
            assert la.ON_CARD == "NVIDIA GeForce GTX 1080"
            la.free_gpu_mb = lambda root=None: None      # nothing could be measured: not onto the game's card
            la.select("g4-e4b", 4)
            cmd = la.command()
            assert cmd[cmd.index("-ngl") + 1] == "0" and cmd[cmd.index("--device") + 1] == "none"
            assert la.ON_CARD == ""
        finally:
            la.free_gpu_mb, la.model_layers, la.model_path = real_look, real_layers, real_path
        only = text.splitlines()[0] + "\n" + text.splitlines()[1] + "\n"
        assert look(only) == 7900 and la.CARD_MISSING and la.DEVICE == "", "the number from before is forgotten"
        assert look("Available devices:\n  (none)\n") == 0 and la.CARD_MISSING
        # the same card twice, and other spellings of a name
        twins = text.replace("RTX 3060 Ti", "GTX 1080")
        la.CARD = "NVIDIA GeForce GTX 1080 #2"
        assert look(twins) == 7400 and la.DEVICE == "Vulkan1" and not la.CARD_MISSING
        assert la.numbered(["A", "B", "A"]) == ["A", "B", "A #2"]
        assert la._plain("AMD Radeon(TM) RX 6800") == la._plain("AMD Radeon RX 6800")
    finally:
        la.GPU_GB, la.GPU_KIND, la.DEVICE, la.CARD, la.free_gpu_mb, la._seen, la.ON_CARD, la.CARD_MISSING = saved
        la.select(la.DEFAULT_MODEL)
    assert main.DEFAULT_CONFIG["local_gpu_card"] == "" and "local_gpu_card" in main.SETTINGS_KEYS


def test_fork_rp_character_comes_from_total_rp_3():
    """With Total RP 3 installed, the addon sends the character from its profile (name, race, class,
    notes, personality) before an RP message; the program uses it when no own description is typed in.
    RP lines may be dressed up a little (longer, an exclamation), but stay within one chat line."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true, rpMode = true")
    core = g.PolyglotChatTranslator
    lua.execute("""TRP3_API = { profile = { getPlayerCurrentProfile = function() return { player = {
        characteristics = { FN = "Mia", LN = "Mitzinski", RA = "Hochelfe", CL = "Magierin", AG = "300",
            MI = { { NA = "Motto", VA = "|cffff0000Nur das Beste|r" } } },
        character = { CU = "rümpft die Nase" },
        about = { T3 = { PS = { TX = "{h1}Eitel{/h1} und hochnäsig." } } } } } end } }""")
    box = g.NewEditBox("SAY")
    box.text = "hallo zusammen"
    g.PreSend(box)
    seen = []
    for _ in range(40):
        frame = bridge.decode(screen(g))
        if frame and (not seen or seen[-1].seq != frame.seq):
            seen.append(frame)
        advance(g, 0.5)
    kinds = [f.kind for f in seen]
    assert bridge.KIND_RP_PROFILE in kinds and kinds.index(bridge.KIND_RP_PROFILE) == 0, kinds
    main = _bridge_main()
    parts, profile = {}, None
    for f in seen:
        if f.kind == bridge.KIND_RP_PROFILE:
            assert f.text.split("\n", 1)[0].endswith("/" + str(kinds.count(bridge.KIND_RP_PROFILE))), f.text
            profile = main.rp_profile_part(parts, f.text) or profile
    assert profile and profile.startswith("Eitel und hochnäsig."), profile
    for part in ("Mia Mitzinski", "race Hochelfe", "class Magierin", "Motto: Nur das Beste",
                 "currently: rümpft die Nase", "Eitel und hochnäsig."):
        assert part in profile, profile
    assert "|c" not in profile and "{" not in profile
    assert any(f.text.startswith("rp:de") for f in seen[1:]), kinds
    # a long description goes out in several frames and arrives whole, the description first
    parts = {}
    texts = [main.rp_profile_part(parts, piece) for piece in
             ("1/3\nab", "2/3\ncd", "3/3\nef ")]
    assert texts == [None, None, "abcdef"] and main.rp_profile_part({}, " ganz ") == "ganz"
    assert main.rp_profile_part({}, "2/3\nnur ein Teil") is None
    lua.execute("TRP3_API = nil")
    assert lua.eval("PolyglotChatTranslator and true") and g.TRP3_API is None

    tr = main.translator
    assert bridge.KIND_RP_PROFILE in bridge.KINDS
    from types import SimpleNamespace
    saves = []
    main.save_config = lambda config: saves.append(dict(config))
    main.config_mtime = lambda: 1.0
    fake = SimpleNamespace(translator=SimpleNamespace(rp_profile=""), config={"my_language": "de", "game_language": "en"})
    main.App._on_frame(fake, bridge.Frame(bridge.KIND_RP_PROFILE, 1, " Mia Mitzinski; race Hochelfe "))
    assert fake.translator.rp_profile == "Mia Mitzinski; race Hochelfe"
    assert saves[-1]["rp_last_profile"] == "Mia Mitzinski; race Hochelfe", "kept for RP while the game is closed"
    main.App._on_frame(fake, bridge.Frame(bridge.KIND_RP_PROFILE, 2, " Mia Mitzinski; race Hochelfe "))
    assert len(saves) == 1, "saved only when it changed"
    prompts = []
    t = tr.Translator.__new__(tr.Translator)
    t.config, t._cache, t.rp_profile = {"rp_character": "haughty", "rp_custom": ""}, {}, profile
    t.uses_llm = lambda: True
    t._own = lambda text, language, prompt="": prompts.append(prompt) or "Seid gegrüßt, ihr Gewöhnlichen."
    t.roleplay("hallo zusammen", "de", "Human:MAGE:f")
    assert "Hochelfe" in prompts[0] and "a female" in prompts[0] and "human" not in prompts[0].lower(), prompts
    t.config["rp_custom"] = "ein mürrischer Zwerg"            # switch on (default): Total RP 3 still wins
    t.roleplay("hallo zusammen", "de", "Human:MAGE:f")
    assert len(prompts) == 1, "same character as before: answered from the cache"
    t.config["rp_from_trp3"] = False                          # switched off: the own text counts
    t.roleplay("hallo zusammen", "de", "Human:MAGE:f")
    assert "Zwerg" in prompts[1] and "Hochelfe" not in prompts[1]
    t.rp_profile, t.config["rp_from_trp3"] = "", True          # no Total RP 3: the own text counts
    t.roleplay("hallo zusammen", "de", "Dwarf:WARRIOR:m")
    assert "Zwerg" in prompts[2]
    assert "rp_from_trp3" in main.SETTINGS_KEYS and main.DEFAULT_CONFIG["rp_from_trp3"] is True
    assert "add a little colour" in tr.ROLEPLAY_PROMPT and "230 characters" in tr.ROLEPLAY_PROMPT


def test_fork_rp_mode_speaks_the_translation_language():
    """RP mode and translation on together (language button EN): the character's line is written in
    English, not rewritten in the player's own language and not translated without the role."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true, rpMode = true, auto = true, shiftEnterTranslates = true")
    box = g.NewEditBox("SAY")
    box.text = "warum ist es hier nur so sandig und warm"
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert box.text == "" and frame and frame.text.startswith("rp:en"), (box.text, frame and frame.text)
    main = _bridge_main()
    assert "always in English" in main.translator.roleplay_prompt("en")


def test_fork_own_message_loop_stops():
    """A program started after the last /reload typed the RP line blind; the addon took it for a new
    message and sent it again, about 25 times. Now the languages frame (with "opens the chat box itself")
    goes along with own messages, the program remembers it, and a fourth message within 6 s goes as typed."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true, rpMode = true")
    g.PolyglotChatTranslator.F.sendSeen = True              # this addon opens the chat box itself
    sent = []
    for i in range(5):
        lua.execute("NOW = NOW + 1")
        box = g.NewEditBox("SAY")
        box.text = "eine Nachricht, die immer wieder zurückkommt " + "abcde"[i]
        g.PreSend(box)
        sent.append(box.text)
    assert sent[:4] == ["", "", "", ""] and sent[4] != "", sent
    frames = []
    for _ in range(60):
        frame = bridge.decode(screen(g))
        if frame and (not frames or frames[-1].seq != frame.seq):
            frames.append(frame)
        advance(g, 0.5)
    assert bridge.KIND_LANGS in [f.kind for f in frames[:3]], [f.kind for f in frames]
    main = _bridge_main()
    from types import SimpleNamespace
    saved = main.save_config
    stored = []
    main.save_config = lambda config: stored.append(dict(config))
    try:
        fake = SimpleNamespace(config={"my_language": "de", "game_language": "en"})
        try:
            main.App._apply_game_languages(fake, "de\nen\n25\n4\n60\n1")
        except Exception:
            pass                                          # the rest needs the whole program
        assert fake.asks_first is True and stored and stored[0]["addon_asks_first"] is True
    finally:
        main.save_config = saved


def test_fork_rp_button_on_the_chat_bar():
    """A small "RP" switch after the "Check" button turns RP mode on and off (like /pct rp)."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true")
    db = g.PolyglotChatTranslatorDB
    g.PolyglotChatTranslator.SetSetting("rpMode", False)
    button = g.PolyglotChatTranslatorChatBar.rp
    assert button and button.label.text == "RP"
    button.scripts.OnClick(button, "LeftButton")
    assert db.rpMode is True
    button.scripts.OnClick(button, "LeftButton")
    assert db.rpMode is False
    slash(g, "rp")
    assert db.rpMode is True, "the button and /pct rp switch the same setting"


def test_fork_menu_button_on_the_chat_bar():
    """The button "Menu" next to the chat opens and closes the window with all settings, also while the
    translator is off (then the language buttons are gone)."""
    lua, g = _fork_boot(', uiLanguage = "de"')
    tf, bar = g.PolyglotChatTranslator, g.PolyglotChatTranslatorChatBar
    assert bar.menu.label.text == "Menü" and bar.menu.shown
    tf.SetActive(False)
    assert bar.menu.shown
    bar.menu.scripts.OnClick(bar.menu, "LeftButton")
    window = g.PolyglotChatTranslatorFrame
    assert window.shown
    bar.menu.scripts.OnClick(bar.menu, "LeftButton")
    assert not window.shown


def test_fork_slow_graphics_card_is_given_up_by_itself():
    """Next to the game a model on the graphics card read a line at 3 tokens a second (Windows had moved
    it into normal memory). Two slow answers out of three: half the graphics memory, then none, each with
    a restart in the background. A new choice in the settings tries it in full again."""
    main = _bridge_main()
    la = main.localai
    saved = (la.GPU_GB, la.GPU_SCALE)
    restarts = []
    try:
        la.GPU_GB, la.GPU_SCALE, la._speeds[:] = la.GPU_AUTO, 1.0, []
        assert not la.note_speed(81, 400, restart=lambda: restarts.append(1)), "fast: nothing happens"
        assert not la.note_speed(10, 30000, restart=lambda: restarts.append(1)), "too short to judge"
        assert not la.note_speed(81, 30066, restart=lambda: restarts.append(1))
        assert la.note_speed(84, 9000, restart=lambda: restarts.append(1)) and la.GPU_SCALE == 0.5
        assert not la.note_speed(84, 9000, out=True, restart=lambda: restarts.append(1)), "second model: no"
        la.note_speed(84, 9000, restart=lambda: restarts.append(1))
        assert la.note_speed(84, 9000, restart=lambda: restarts.append(1)) and la.GPU_SCALE == 0.0
        assert la.gpu_layers(free_mb=7000, path=__file__) == "0", "the processor only now"
        assert not la.note_speed(84, 9000, restart=lambda: restarts.append(1)), "nothing left to give up"
        import time as _time
        _time.sleep(0.2)
        assert len(restarts) == 2, restarts
        la.GPU_GB = 0
        assert not la.note_speed(84, 9000, restart=lambda: restarts.append(1)), "processor only: no check"
    finally:
        la.GPU_GB, la.GPU_SCALE = saved
        la._speeds[:] = []


def test_fork_rp_mode_takes_short_greetings_too():
    """A plain "Hi" in RP mode went out as typed (the spelling check skips lines under four letters)."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true, rpMode = true")
    box = g.NewEditBox("SAY")
    box.text = "Hi"
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert box.text == "" and frame and frame.text.startswith("rp:de") and frame.text.endswith("\nHi"), frame
    lua2, g2 = _fork_boot(", bridgeFork = true, autosend = true, spellcheck = true")
    box = g2.NewEditBox("SAY")
    box.text = "ok"
    g2.PreSend(box)
    assert box.text == "ok", "the spelling check still leaves short lines alone"


def test_fork_own_message_that_comes_back_unchanged():
    """An own German message went out in German with English chosen. A sentence that comes back word for
    word is asked of Google instead and never kept in the translation database. A model that writes very
    slowly, or does not answer in time, counts as a slow graphics card too."""
    main = _bridge_main()
    tr = main.translator
    assert tr.unchanged("ich bin gleich wieder da", "Ich bin gleich wieder da!")
    assert not tr.unchanged("ich bin gleich wieder da", "I'll be right back")
    assert tr.unchanged("eigentlich ich", "Eigentlich ich."), "the message from the game"
    assert not tr.unchanged("Hallo", "Hallo"), "names and greetings may stay"
    t = tr.Translator.__new__(tr.Translator)
    import threading
    t._own_idle = threading.Event(); t._own_idle.set()
    t.config, t._cache, t.db, t.last_fallback = {"provider": "openai", "openai": {"base_url": "http://x/v1"}}, {}, None, ""
    t._llm = lambda outgoing: t.config["openai"]
    t.uses_llm = lambda: True
    t._own = lambda text, target, style="": text            # the service answers with the message itself
    t._google = lambda text, target, timeout=0: "I'll be right back"
    puts = []
    t._db_put = lambda *a: puts.append(a)
    t._db_get = lambda *a: None
    assert t.translate("ich bin gleich wieder da", "en", outgoing=True) == "I'll be right back"
    def offline(text, target, timeout=0):
        raise tr.TranslationError("local only")
    t._cache, t._google = {}, offline
    assert t.translate("ich bin gleich wieder da", "en", outgoing=True) == "ich bin gleich wieder da"
    assert puts == [("plain", "en", "ich bin gleich wieder da", "I'll be right back")], puts
    la = main.localai
    saved = (la.GPU_GB, la.GPU_SCALE)
    try:
        la.GPU_GB, la.GPU_SCALE, la._speeds[:] = la.GPU_AUTO, 1.0, []
        assert not la.note_speed(104, 339, predicted_n=5, predicted_ms=647, restart=lambda: None)  # 7.7/s
        assert la.note_speed(0, 0, timed_out=True, restart=lambda: None) and la.GPU_SCALE == 0.5
    finally:
        la.GPU_GB, la.GPU_SCALE = saved
        la._speeds[:] = []


def test_fork_translation_prompt_keeps_every_word():
    prompt = _bridge_main().translator.system_prompt("en")
    assert "never leave" in prompt and "yes, no" in prompt
    assert "'Yes, for the Horde!'" in prompt


def test_fork_translate_only_with_language_and_rp():
    """"Translate only" can write into a chosen language and in character (RP), e.g. German into German RP."""
    main = _bridge_main()
    assert main.channel_label(main.ONLY_TRANSLATE) == "Nur übersetzen ▾" or "▾" in main.channel_label(main.ONLY_TRANSLATE)
    label = main.channel_label(main.ONLY_TRANSLATE, {"translate_only_target": "de", "translate_only_rp": True})
    assert "DE" in label and "RP" in label and "…" not in label
    calls = []

    class Tr:
        last_fallback = ""
        def roleplay(self, text, language, game=""):
            calls.append(("rp", language)); return "Bei Kurwa, ja!"
        def translate(self, text, target, outgoing=False):
            calls.append(("tr", target)); return "Hallo"
        def translate_either(self, text, mine, other):
            calls.append(("either", mine, other)); return "Hello"

    main.set_clipboard = lambda text: True
    app = main.App.__new__(main.App)
    app.translator = Tr()
    app._asking_name = False
    written = []
    app._write = written.append
    app.events = type("Q", (), {"put": lambda self, item: item[1]()})()
    app._submit = lambda work: work()
    class Entry:
        def __init__(self): self.value = "ja klar"
        def get(self): return self.value
        def delete(self, *_a): self.value = ""
    for config, expected in (({}, ("either", "de", "en")),
                             ({"translate_only_target": "fr"}, ("tr", "fr")),
                             ({"translate_only_rp": True}, ("rp", "de")),
                             ({"translate_only_rp": True, "translate_only_target": "en"}, ("rp", "en"))):
        app.config = dict(main.DEFAULT_CONFIG, my_language="de", game_language="en", **config)
        app.entry = Entry()
        calls.clear()
        app._entry_translate_only(None)
        assert calls == [expected], (config, calls)


def test_fork_rp_rewrite_that_comes_back_unchanged_is_asked_again():
    """An RP message went out as typed. A rewrite that repeats the message is asked once more, a failure
    is not kept, and the log says why."""
    main = _bridge_main()
    tr = main.translator
    t = tr.Translator.__new__(tr.Translator)
    t.config, t._cache, t.rp_profile = {"rp_character": "grim"}, {}, ""
    t.uses_llm = lambda: True
    answers, prompts = ["Immer diese Obdachlosen vor der Stadt.", "Kurwa, schon wieder dieses Gesindel vor dem Tor!"], []
    t._own = lambda text, language, prompt="": (prompts.append(prompt), answers.pop(0))[1]
    assert t.roleplay("immer diese obdachlosen vor der Stadt", "de") == "Kurwa, schon wieder dieses Gesindel vor dem Tor!"
    assert len(prompts) == 2 and prompts[1].endswith(tr.RP_AGAIN)
    def fails(text, language, prompt=""):
        raise tr.TranslationError("Claude declined the message")
    t._own = fails
    assert t.roleplay("noch was anderes", "de") == "noch was anderes"
    assert not any(key[1] == "noch was anderes" for key in t._cache), "a failure is asked again next time"


def test_fork_rp_prompt_has_no_hiccups():
    prompt = _bridge_main().translator.roleplay_prompt("de", "grim", "Mia is always drunk", "")
    assert "hiccups" in prompt and "subtle" in prompt and "not a caricature" in prompt
    assert "Never add insults" in prompt and "never mean" in prompt


def test_fork_own_translation_that_rambles_goes_to_google():
    """Seen in the game: 'ok hier sind keine' went out as a translation plus the model correcting itself."""
    tr = _bridge_main().translator
    bad = "ok, hier eine kontrolle, that's wrong. Translating properly ok, there are none here"
    assert tr.rambling("ok hier sind keine", bad)
    assert not tr.rambling("ok hier sind keine", "ok, there are none here")
    assert not tr.rambling("gz", "congrats!")
    assert "never comment on or correct your own" in tr.system_prompt("en")


def test_fork_whispers_from_wim_are_translated_too():
    """WIM sends whispers from its own windows, past the chat box: they went out untranslated and without RP."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true, rpMode = true")
    lua.execute("SENT = {}; WIM = { SendSplitMessage = function(p, h, msg, channel, extra, to) "
                "table.insert(SENT, channel .. '|' .. tostring(to) .. '|' .. msg) end }")
    tf = g.PolyglotChatTranslator
    tf.F.HookWIM()
    g.WIM.SendSplitMessage("ALERT", "WIM", "na wie gehts dir", "WHISPER", None, "Thrall")
    frame = bridge.decode(screen(g))
    assert len(list(g.SENT.values())) == 0, "taken over: the program types it"
    assert frame and frame.text.startswith("rp:de") and frame.text.endswith("\nna wie gehts dir"), frame
    assert "/w Thrall" in frame.text
    g.WIM.SendSplitMessage("ALERT", "WIM", "hi", "PARTY", None, None)
    assert list(g.SENT.values()) == ["PARTY|nil|hi"], "other kinds are left to WIM"
    tf.F.HookWIM()
    lua2, g2 = _fork_boot(", bridgeFork = true, autosend = true")
    lua2.execute("SENT = {}; WIM = { SendSplitMessage = function(p, h, msg, channel, extra, to) "
                 "table.insert(SENT, channel .. '|' .. tostring(to) .. '|' .. msg) end }")
    g2.PolyglotChatTranslator.F.HookWIM()
    g2.WIM.SendSplitMessage("ALERT", "WIM", "!so wie getippt", "WHISPER", None, "Thrall")
    assert list(g2.SENT.values()) == ["WHISPER|Thrall|so wie getippt"], list(g2.SENT.values())


def _wim_box(lua, g):
    """A WIM window whose text box keeps the keyboard after Enter (WIM does that in resting areas)."""
    lua.execute("SENT = {}; WIM = { SendSplitMessage = function(p, h, msg, channel, extra, to) "
                "table.insert(SENT, channel .. '|' .. tostring(to) .. '|' .. msg) end }")
    g.PolyglotChatTranslator.F.HookWIM()
    return lua.eval('CreateFrame("EditBox")')


def _wim_send(lua, g, box, text, to="Thrall Doomhammer"):
    g.FOCUS = box
    g.WIM.SendSplitMessage("ALERT", "WIM", text, "WHISPER", None, to)
    box.text = ""


def _wim_ready(extra=""):
    lua, g = _fork_boot(", bridgeFork = true, pushProgram = true, autosend = true, spellcheck = false, debug = true" + extra)
    slash(g, "to en")
    g.ReceiverPaste("[[TF:0L:de>en@fork]]ok")
    slash(g, "test")
    g.ReceiverPaste("[[TF:1L:de>en@fork]]ok")
    drain(g)
    g.RunTimers()
    drain(g)
    return lua, g


def test_fork_whisper_from_wim_arrives_while_wim_keeps_the_keyboard():
    """No key binding runs while WIM's text box has the keyboard, so the program's key never arrived and the
    whisper came back untranslated. The box hands the two keys on and gets the keyboard back afterwards."""
    lua, g = _wim_ready()
    box = _wim_box(lua, g)
    _wim_send(lua, g, box, "ich bin gleich wieder da")
    assert not list(g.SENT.values())
    drain(g)
    key = box.hooks.OnKeyDown
    key(box, "F11")
    assert g.OPENED is None, "only together with Ctrl, Alt and Shift"
    lua.execute("function IsControlKeyDown() return true end; IsAltKeyDown = IsControlKeyDown; IsShiftKeyDown = IsControlKeyDown")
    box.text = "und dann"                                # the next message is being typed: nothing is opened
    key(box, "F11")
    assert g.OPENED is None and bridge.decode(screen(g)) is None
    box.text = ""
    key(box, "F11")
    frame = bridge.decode(screen(g))
    assert frame and (frame.kind, frame.text) == (bridge.KIND_READY, "chat"), frame
    g.FOCUS = None                                       # the program typed the line, the chat box closed
    g.OPENED.text = "/cw Thrall Doomhammer I'll be right back"
    g.PreSend(g.OPENED)
    assert not g.PolyglotChatTranslator.ChatPending()
    g.RunTimers()
    assert box.HasFocus(box), "WIM's box has the keyboard again"
    assert not g.PolyglotChatTranslator.BridgeKnownDown()

    # an incoming translation is taken the same way
    drain(g)
    key(box, "F12")
    frame = bridge.decode(screen(g))
    assert frame and frame.kind == bridge.KIND_READY and g.PolyglotChatTranslator.F.pushOpen is True, frame
    g.PolyglotChatTranslator.F.HandlePush("[[TFP:999:en]]hallo")
    assert box.HasFocus(box)


def test_fork_empty_wim_box_lets_go_when_it_does_not_hear_the_key():
    lua, g = _wim_ready()
    box = _wim_box(lua, g)
    _wim_send(lua, g, box, "ich bin gleich wieder da")
    list(g.TIMERS.values())[-1]()                        # 1.5 s later: the translation is still awaited
    assert g.FOCUS is None, "the keyboard goes back to the game, its key binding works"


def test_fork_message_that_did_not_arrive_is_tried_again_and_stays_a_whisper():
    """The program ran, only this one message was not typed: it is not taken for "not running" (the next try
    then went out by the dictionary, untranslated), and the whisper comes back as a whisper."""
    lua, g = _wim_ready()
    tf = g.PolyglotChatTranslator
    box = _wim_box(lua, g)
    _wim_send(lua, g, box, "Fluffige Eichhörnchen jonglieren Weltraumkäse")
    g.FOCUS = None
    g.RunTimers()
    assert g.OPENED.text == "/cw Thrall Doomhammer Fluffige Eichhörnchen jonglieren Weltraumkäse", g.OPENED.text
    assert not tf.BridgeKnownDown()
    assert "Enter versucht es noch einmal" in lines(g.NOTES)[-1], lines(g.NOTES)
    drain(g)
    # tried again; without an answer this time too the program counts as not running
    again = g.NewEditBox("PARTY")
    again.text = "Fluffige Eichhörnchen jonglieren Weltraumkäse"
    g.PreSend(again)
    assert again.text == "", "goes to the program again"
    g.RunTimers()
    assert tf.BridgeKnownDown()


def test_fork_rp_mode_goes_on_in_combat():
    """RP was skipped in a fight without a word, while a translation was sent. The spelling check still is."""
    lua, g = _fork_boot(", bridgeFork = true, autosend = true, rpMode = true, debug = true")
    lua.execute("COMBAT = true")
    box = g.NewEditBox("SAY")
    box.text = "Bleibt bitte zusammen, ich kann nicht jeden einzeln heilen."
    g.PreSend(box)
    frame = bridge.decode(screen(g))
    assert box.text == "" and frame and frame.text.startswith("rp:de"), frame
    lua2, g2 = _fork_boot(", bridgeFork = true, autosend = true, spellcheck = true")
    lua2.execute("COMBAT = true")
    box = g2.NewEditBox("SAY")
    box.text = "ich kome gleich"
    g2.PreSend(box)
    assert box.text == "ich kome gleich"


def test_fork_incoming_lines_pause_in_combat_and_own_messages_do_not():
    for push in (True, False):
        lua, g = _fork_boot(", autoIn = true, bridgeFork = true, autosend = true, auto = true, "
                            "shiftEnterTranslates = true" + (", pushProgram = true" if push else ""))
        _alive(g)
        drain(g)
        event = lua.eval("function(name) for _, f in pairs(FRAMES) do if type(f) == 'table' and f.scripts "
                         "and f.scripts.OnEvent then f.scripts.OnEvent(f, name) end end end")
        lua.execute("COMBAT = true")
        g.Filter("CHAT_MSG_PARTY", "я уже иду к вам", "Ivan", 11, "Player-1-OTHER")
        g.Filter("CHAT_MSG_PARTY", "кто нибудь идет в мк", "Ivan", 12, "Player-1-OTHER")
        assert bridge.decode(screen(g)) is None, "nothing is sent during the fight"
        box = g.NewEditBox("PARTY")
        box.text = "ich komme gleich zu euch"
        g.PreSend(box)
        frame = bridge.decode(screen(g))
        assert box.text == "" and frame.kind == bridge.KIND_OUTGOING_AUTO, "own messages go on"
        lua.execute("COMBAT = false")
        event("PLAYER_REGEN_ENABLED")
        seen = []
        for step in range(80):
            if step % 10 == 0:
                lua.execute("NOW = NOW + 1; COMBAT = %s" % ("true" if step == 20 else "false"))   # a second short fight
                g.RunTimers()
                if step == 30:
                    event("PLAYER_REGEN_ENABLED")
            frame = bridge.decode(screen(g))
            if frame and frame.kind == bridge.KIND_PREFETCH and frame.text not in seen:
                seen.append(frame.text)
            advance(g, 0.5)
        assert [t.split("|")[0] for t in seen] == ["11", "12"], (push, seen)


def test_fork_messages_of_other_addons_are_not_translated():
    lua, g = _fork_boot(", autoIn = true, autoInEnglish = true")
    _alive(g)
    drain(g)
    tf = g.PolyglotChatTranslator
    for i, text in enumerate(("[Healer Alerts] Fast kein Mana mehr! / I am almost out of mana!",
                              "[Healer Alerts] I cannot heal you, you are out of my line of sight",
                              "[Healer Protection] I am almost out of mana, please wait for me",
                              "{star} [Brimful] I have aggro, please help me with this one",
                              "<DBM> I am busy fighting against the boss right now",
                              "[BigWigs] I am busy fighting against the boss right now",
                              "{rt1} Questie : I have accepted the quest for the wolves",
                              "{rt3} Gargul : You can now roll for the next item",
                              "Details!: Damage done for the last fight of the group",
                              "Skada: Damage for the last fight of the group:",
                              "Recount - Damage done for the last fight of the group",
                              "[WorldBuffs] The buff will drop in one minute")):
        g.Filter("CHAT_MSG_PARTY", text, "Lena", 40 + i, "Player-1-OTHER")
        assert bridge.decode(screen(g)) is None, text
    assert tf.PlayerLanguage("Lena") is None, "says nothing about what the player writes"
    for i, text in enumerate(("I am almost out of mana, please wait for me",
                              "[LFM] we need one more healer for the dungeon",
                              "[Thunderfury] is what you should have taken from him",
                              "the details of this quest are in the book")):
        g.Filter("CHAT_MSG_PARTY", text, "Lena", 80 + i, "Player-1-OTHER")
        frame = bridge.decode(screen(g))
        assert frame.kind == bridge.KIND_PREFETCH and text in frame.text, "typed lines are translated as before"
        drain(g)


def test_fork_chat_lines_are_collected_for_the_dictionary():
    lua, g = _fork_boot(", autoIn = true")
    db = g.PolyglotChatTranslatorDB
    slash = g.SlashCmdList.POLYGLOTCHAT
    other = "Player-1-OTHER"
    number = [500]

    def line(kind, text, guid=other):
        number[0] += 1
        g.Filter("CHAT_MSG_" + kind, text, "Lena", number[0], guid)

    lines = lambda: list(db.collectLog.values()) if db.collectLog else []
    line("SAY", "nobody asked for this one")
    assert not lines(), "off unless switched on"
    slash("collect")
    line("SAY", "suche noch einen heiler")
    line("PARTY", "wait for me please")
    line("PARTY", "wait for me please")
    line("WHISPER", "this is private")
    line("GUILD", "this is for the guild")
    line("SAY", "Wer da?", "Creature-0-1-2-3-4-5")
    line("SAY", "[Healer Alerts] I am almost out of mana!")
    got = lines()
    assert [l.split(" ")[0] for l in got] == ["say", "party"], got
    assert dict(db.collectAgain.items()) == {"wait for me please": 2}
    assert got[0].endswith(" | suche noch einen heiler") and "Lena" not in "".join(got)
    tf = g.PolyglotChatTranslator
    keep = lua.eval("function(F, key, text) F.Collect({ channel = key, text = text }) end")
    keep(tf.F, "other", "a channel of our own")
    keep(tf.F, "trade", "verkaufe kupfer")
    assert len(lines()) == 3 and lines()[2] == "trade - | verkaufe kupfer"
    tf.F.COLLECT_KEEP, tf.F.COLLECT_SPARE = 10, 5
    for i in range(40):
        keep(tf.F, "trade", "line %d" % i)
    assert 10 <= len(lines()) <= 15 and lines()[-1].endswith("line 39")
    assert lines()[0] != lines()[1]
    slash("collect clear")
    assert not lines()
    keep(tf.F, "trade", "line 39")
    assert len(lines()) == 1, "cleared: collected again"


def test_fork_developer_tools_are_off_at_first_and_stay_on():
    lua, g = _fork_boot(', uiLanguage = "de", programSeen = true')
    db, tf = g.PolyglotChatTranslatorDB, g.PolyglotChatTranslator
    assert not db.collect and not db.solo and not db.debug
    tf.OpenOptions("develop")
    window = g.PolyglotChatTranslatorFrame
    assert window.selected == "develop" and window.title.text == "Entwicklerwerkzeuge"
    tools = {t.name: t for t in window.toggles.values()}
    collect, solo = tools["Chatzeilen sammeln"], tools["So tun, als gäbe es kein Windows-Programm"]
    collect.scripts.OnClick(collect)
    assert db.collect is True and not db.solo
    solo.scripts.OnClick(solo)
    assert db.solo is True
    solo.scripts.OnClick(solo)
    assert not db.solo and db.collect is True, "the collection is not touched"
    lua, g = _fork_boot(', collect = true, version = "1.0.66"')
    assert g.PolyglotChatTranslatorDB.collect is True, "still on after the next login"


def test_fork_local_ai_is_loaded_only_while_it_is_needed():
    from types import SimpleNamespace
    import time as _t
    main = _bridge_main()
    la, tl = main.localai, main.translator
    calls, notes = [], []
    healthy = {"on": False}
    names = ("installed", "installed_all", "_healthy_port", "start", "stop", "rest", "KEEP", "ON_LOAD", "_used", "_out_loading",
             "unload_idle")
    real = {n: getattr(la, n) for n in names}
    real_post, real_window = tl._post, main.bridge.user32
    window = {"open": True}
    processes = dict(la._processes)

    def start(*a, **k):
        calls.append(("start", k.get("second"), k.get("first", True)))
        healthy["on"] = True
        la._processes[la.PORT] = "process"

    def stop():
        calls.append("stop")
        healthy["on"] = False
        la._processes.clear()
    la.installed = la.installed_all = lambda root=None, out=False: True
    la._healthy_port = lambda port, timeout=1.0: healthy["on"]
    la.start, la.stop, la.rest = start, stop, stop
    la.unload_idle = lambda now=None: False
    la.KEEP, la._used, la._out_loading = False, float("-inf"), False
    la.ON_LOAD = lambda: notes.append("loading")
    la._processes.clear()
    tl._post = lambda *a, **k: {"choices": [{"message": {"content": "hallo"}}]}
    main.bridge.user32 = SimpleNamespace(IsWindow=lambda hwnd: window["open"])

    def settle():
        for _ in range(100):
            if not any(t.name == "local-ai" for t in main.threading.enumerate()):
                return
            _t.sleep(0.01)
    config = {**json.loads(json.dumps(main.DEFAULT_CONFIG)), "service": "builtin", "provider": "openai", "openai": la.settings()}
    app = SimpleNamespace(config=config, _write=lambda parts: notes.extend(t for t, _tag in parts), reader=SimpleNamespace(hwnd=77),
                          translator=SimpleNamespace(), events=SimpleNamespace(put=lambda item: item[1]()))
    for name in ("_start_local_ai", "_local_choice"):
        setattr(app, name, getattr(main.App, name).__get__(app))
    try:
        app._start_local_ai()                            # the program starts, or only the game's window is there
        settle()
        assert not [c for c in calls if c != "stop"], "nothing is loaded yet"
        # a text without the game loads the model, which leaves after five minutes without use
        assert tl.openai_compatible("hi", "de", la.settings()) == "hallo"
        assert calls[-1] == ("start", False, True) and notes[-1] == "loading"
        count = len(calls)
        tl.openai_compatible("hi", "de", la.settings())
        assert len(calls) == count, "loaded once"
        assert la.IDLE == 300 and la.tidy(_t.monotonic() + 290) == "" and la.tidy(_t.monotonic() + 301) == "all"
        assert calls[-1] == "stop"
        # the first frame of the addon: the character is in the game world
        main.enter_world(app)
        settle()
        assert la.KEEP and calls[-1][0] == "start"
        count = len(calls)
        main.enter_world(app)
        settle()
        assert len(calls) == count, "only once"
        assert la.tidy(_t.monotonic() + 9999) == "", "stays loaded while the game runs"
        missing = main.leave_world(app, 0)
        assert missing == 0 and la.KEEP, "minimized: the window still exists"
        window["open"] = False
        missing = main.leave_world(app, 0)
        assert missing == 1 and la.KEEP
        assert main.leave_world(app, missing) == 0 and not la.KEEP and app.game_world is None
        la._used = float("-inf")
        assert la.tidy() == "all" and calls[-1] == "stop", "game closed: the memory is free at once"
        # another address is none of its business
        count = len(calls)
        tl.openai_compatible("hi", "de", {"base_url": "http://127.0.0.1:11434/v1", "model": "x"})
        assert len(calls) == count
    finally:
        for n, value in real.items():
            setattr(la, n, value)
        tl._post, main.bridge.user32 = real_post, real_window
        la._processes.clear()
        la._processes.update(processes)
    i18n = sys.modules.get("i18n") or __import__("i18n")
    assert "The local AI is loaded once your character is in the game world, or when you translate something here." in i18n.DE


def test_fork_short_message_may_become_a_longer_rp_line():
    """Fork: a short message went out as typed, because its good rewrite was over 3 x its length + 60."""
    import translator as tl
    assert tl.plausible_roleplay("x" * 20, "x" * 139)
    assert not tl.plausible_roleplay("x" * 20, "x" * 201), "still no essay"
    assert tl.plausible_roleplay("x" * 80, "x" * 255) and not tl.plausible_roleplay("x" * 80, "x" * 256)
    assert not tl.plausible_roleplay("hallo", "")


def _cancelled(g):
    """The numbers in the cancel frame that comes up next, [] without one."""
    numbers = []
    for _ in range(8):
        frame = bridge.decode(screen(g))
        if frame is None:
            break
        if frame.kind == bridge.KIND_CANCEL:
            numbers += frame.text.split()
        lua_bridge = g.PolyglotChatTranslatorBridge
        lua_bridge.scripts.OnUpdate(lua_bridge, 10)
    return numbers


def _ask_by_link(extra=""):
    lua, g = _fork_boot(extra)
    g.Filter("CHAT_MSG_SAY", "the weather is weird today", "Bob", 1, "Player-1-OTHER")
    g.Click(1)
    assert g.ReceiverFocused()
    return lua, g


def test_fork_combat_gives_the_keyboard_back():
    lua, g = _ask_by_link()
    lua.execute('COMBAT = true; FireEvent("PLAYER_REGEN_DISABLED")')
    assert not g.ReceiverFocused(), "the keys belong to the fight"
    assert _cancelled(g), "the program is told not to paste"
    note = [line for line in _shown(g) + lines(g.NOTES) if "Kampf" in line]
    assert len(note) == 1, note
    before = len(_shown(g) + lines(g.NOTES))
    g.RunTimers()                                    # repeat and time limit do nothing any more
    assert len(_shown(g) + lines(g.NOTES)) == before
    lua.execute('FireEvent("PLAYER_REGEN_DISABLED")')
    assert _cancelled(g) == [], "nothing waits, nothing to cancel"


def test_fork_escape_cancels_the_request():
    lua, g = _ask_by_link()
    r = g.PolyglotChatTranslatorReceiver
    r.scripts.OnEscapePressed(r)
    assert not g.ReceiverFocused() and _cancelled(g)
    assert [x for x in _shown(g) + lines(g.NOTES) if "Übersetzung abgebrochen." in x]


def test_fork_old_program_is_not_left_typing_into_the_game():
    """A program that does not know the cancel would paste anyway: with it the box goes on waiting."""
    lua, g = _ask_by_link(", programCancels = false")
    lua.execute('COMBAT = true; FireEvent("PLAYER_REGEN_DISABLED")')
    assert g.ReceiverFocused() and _cancelled(g) == []
    r = g.PolyglotChatTranslatorReceiver
    r.scripts.OnEscapePressed(r)
    assert not g.ReceiverFocused(), "Esc always lets go"


def test_fork_program_presses_no_keys_for_a_cancelled_request():
    import threading
    import types
    main, keys = _bridge_main(), []
    saved = {name: getattr(main, name) for name in ("get_clipboard", "set_clipboard")}
    paste, wait = main.bridge.paste_and_enter, main.time.sleep
    main.get_clipboard = lambda: "old"
    main.set_clipboard = lambda text: keys.append(text) or True
    main.bridge.paste_and_enter = lambda hwnd, wanted=lambda: True: wanted() and (keys.append("PASTE") or True)
    main.time.sleep = lambda seconds: None
    try:
        app = types.SimpleNamespace(config={"my_language": "de", "game_language": "en"}, _cancelled={}, _parts={"14": {}}, _no_enter=False, delivery_lock=threading.Lock(),
                                    reader=types.SimpleNamespace(hwnd=1))
        for name in ("_cancel_requests", "_is_cancelled", "_return_to_game"):
            setattr(app, name, types.MethodType(getattr(main.App, name), app))
        started = main.time.monotonic()
        assert app._return_to_game("12L:de>en", "hallo", started) == "returned" and "PASTE" in keys
        keys.clear()
        main.App._on_frame(app, bridge.Frame(bridge.KIND_CANCEL, 2, "12\n14"))
        assert app._return_to_game("12L:de>en@en", "hallo", started) == "cancelled"
        assert keys == [] and app._parts == {}, "the clipboard is not touched either"
        assert app._return_to_game("1L:de>en", "hallo", started) == "returned", "others are not affected"
        app._cancelled["12"] -= 5                    # after a /reload the numbers begin again
        assert app._return_to_game("12L:de>en", "hallo", main.time.monotonic()) == "returned"
        keys.clear()
        main.time.sleep = lambda seconds: app._cancel_requests(["12"])      # cancelled right before the keys
        assert app._return_to_game("12L:de>en", "hallo", main.time.monotonic()) == "cancelled"
        assert "PASTE" not in keys and keys[-1] == "old", "the clipboard is put back"
    finally:
        main.bridge.paste_and_enter, main.time.sleep = paste, wait
        for name, value in saved.items():
            setattr(main, name, value)



def test_fork_special_characters_are_replaced_for_the_game():
    main = _bridge_main()
    chars = main.translator.GAME_CHARS
    lua, g = _ask_by_link()
    ours = {k: v for k, v in g.PolyglotChatTranslator.F.GAME_CHARS.items()}
    assert ours == {chr(c): v for c, v in chars.items()}, "the same table on both sides"
    assert main.translator.game_text("half\u2011done\u202f5\u00a0g \u2013 ok\ufeff ") == "half-done 5\u00a0g \u2013 ok"
    assert g.PolyglotChatTranslator.F.GameText("gr\u00fc\u00dfe half\u2011done \u2026 \u0434\u0430") == "gr\u00fc\u00dfe half-done \u2026 \u0434\u0430"
    g.ReceiverPaste("[[TF:2L:de>en]]halb\u2011fertig")
    assert any("halb-fertig" in line for line in _shown(g)), _shown(g)


def test_fork_program_copies_the_screen_once_per_poll():
    import types
    polls, grabs = [], []

    class FakeCapture:
        def __init__(self, width=bridge.WIDTH, height=bridge.HEIGHT):
            self.size = (width, height)

        def grab(self, x, y):
            grabs.append(self.size)
            return bytearray(self.size[0] * self.size[1] * 4)

    reader = bridge.BridgeReader(lambda frame: None, lambda found: None)

    def wait(seconds):
        polls.append(seconds)
        if len(polls) == 20:
            reader._halt.set()

    reader._halt.wait = wait
    saved = {name: getattr(bridge, name) for name in ("Capture", "find_game_window", "client_origin", "user32")}
    try:
        bridge.Capture, bridge.find_game_window = FakeCapture, lambda title: 1
        bridge.client_origin = lambda hwnd: (0, 0)
        bridge.user32 = types.SimpleNamespace(IsWindow=lambda hwnd: True, IsIconic=lambda hwnd: False)
        reader.run()
    finally:
        for name, value in saved.items():
            setattr(bridge, name, value)
    assert len(polls) == 20 and grabs == [(bridge.WIDTH, bridge.HEIGHT)] * 20, (len(polls), len(grabs))


def test_fork_long_messages_do_not_search_the_dictionary():
    lua, g = _fork_boot()
    offline = g.PolyglotChatTranslator.Offline
    assert not offline.TooLong("one two three four five six seven eight")
    assert offline.TooLong("one two three four five six seven eight nine")



def test_fork_memory_goes_into_the_dictionary_over_several_frames():
    lua, g = _fork_boot()
    lua.execute("""
        local entries, order = {}, {}
        for i = 1, 11 do
            local key = "in:de>:hello my friend number " .. ("abcdefghijk"):sub(i, i)
            order[i], entries[key] = key, "hallo mein freund " .. i
        end
        PolyglotChatTranslatorDB.memory = { entries = entries, order = order }
    """)
    done = []
    add = g.PolyglotChatTranslator.AddMemoryToDictionary
    assert add(lambda added: done.append(added)) is False and done == [], "not everything in one frame"
    assert add(lambda added: done.append(-1)) is False, "a second click does not start it twice"
    for _ in range(12):
        g.RunTimers()
    assert done == [11], done
    assert add(lambda added: done.append(added)) is False
    for _ in range(12):
        g.RunTimers()
    assert done == [11, 0], done



def test_fork_answer_in_english_is_asked_again():
    tr = _bridge_main().translator
    for answer, target, wrong in (
            ("sorry, i got kicked from the game", "de", True), ("we still need a healer", "ru", True),
            ("Do you have a recipe for me?", "es", True), ("sorry, bin aus dem Spiel geflogen", "de", False),
            ("need oder greed auf den Stab?", "de", False), ("нужен хил", "ru", False),
            ("we zijn er, go", "nl", False), ("we still need a healer", "en", False)):
        assert tr.wrong_language("текст тут", answer, target) is wrong, (answer, target)
    asked, answers = [], []
    original = tr.openai_compatible

    def fake(text, target, settings, *a, objection=(), **kw):
        asked.append(objection)
        return answers.pop(0)
    tr.openai_compatible = fake
    try:
        t = tr.Translator({"provider": "openai", "openai": {"base_url": "http://127.0.0.1:8573/v1", "model": "m"}})
        answers[:] = ["i got kicked from the game", "bin rausgeflogen"]
        assert t.translate("меня выкинуло из игры", "de") == "bin rausgeflogen"
        assert len(asked) == 2 and not asked[0]
        assert asked[1][0] == "i got kicked from the game" and "German" in asked[1][1]
        answers[:] = ["watch out for the adds", "watch out for the adds"]
        assert t.translate("pas på adds", "de") == "watch out for the adds", "asked once more, not forever"
        assert not answers
        # an English answer stored by an older version is not used any more
        stored = {("plain", "de"): ("i got kicked from the game", "ru"), ("correct", "de"): ("where is the boss", "")}
        t._db_on = lambda: __import__("types").SimpleNamespace(get=lambda kind, target, text: stored.get((kind, target)))
        assert t._db_get("plain", "de", "меня выкинуло") is None
        assert t._db_get("correct", "de", "were is the boss")[0] == "where is the boss", "a correction may be English"
        t._db_on = lambda: None
        # an own message whose time is nearly used up goes out with the first answer
        t.own_budget = 0.001
        t._own = lambda *a, **kw: __import__("time").sleep(0.01) or "we still need a healer"
        assert t.translate("wir brauchen noch einen heiler", "ru", outgoing=True) == "we still need a healer"
    finally:
        tr.openai_compatible = original


ALONE = ', programSeen = false, debug = true'


def test_fork_addon_alone_translates_with_the_dictionary():
    """Only the addon is installed: chat, public channels too, is translated at once, without a request,
    without the keyboard and without a complaint about a missing program."""
    lua, g = _fork_boot(ALONE)
    f = lua.eval("PolyglotChatTranslator.F")
    run = lua.eval("""function(line, text, kind)
        local before = #PRINTS
        local tf = PolyglotChatTranslator
        tf.F.HearLine(line, { label = "Trade", author = "Anna", text = text, kind = kind })
        local out = {}
        for i = before + 1, #PRINTS do out[#out + 1] = PRINTS[i] end
        return table.concat(out, " ")
    end""")
    assert f.Standalone() and g.PolyglotChatTranslatorDB.autoInPublic is True
    assert "todesminen" in run(1, "need tank and healer for deadmines", "CHANNEL").lower()
    assert "kein mana mehr" in run(2, "sorry guys im oom", "PARTY").lower()
    assert run(3, "wir suchen noch einen heiler für die todesminen", "CHANNEL") == "", "my language"
    assert run(4, "the quick brown fox jumped above those lazy badgers", "SAY") == "", "too little known: only the link"
    assert not _frames_of(g, bridge.KIND_REQUEST) and not _frames_of(g, bridge.KIND_PREFETCH)
    assert not any("cffdd6666" in line for line in lines(g.PRINTS) + lines(g.NOTES))
    log = lines(g.PolyglotChatTranslatorDB.dictLog)
    assert any(line.startswith("whole en") for line in log) and not any("Anna" in line for line in log)
    # A program installed later answers the picture shown at login: it takes over, public channels go back.
    f.HandlePush("[[TFP:0:hello]]")
    assert not f.Standalone() and g.PolyglotChatTranslatorDB.autoInPublic is False


def test_fork_own_german_is_translated_while_reading_in_english():
    """Reading and writing are both English: what is typed in German still goes out in English."""
    lua, g = _fork_boot(ALONE + ', offlineMy = "en", offlineGame = "en"')
    tf = g.PolyglotChatTranslator
    db = g.PolyglotChatTranslatorDB
    db.offlineMy, db.offlineGame = "en", "en"
    first = lambda text: lua.eval("function(f, t) return (f(t)) end")(tf.OfflineToGame, text)
    assert first("können ja, wollen nein") == "can do, but don't want to"
    assert first("suche tank für kloster") == "need tank for scarlet monastery"
    assert first("wait for me") == "wait for me", "already English"
    assert tf.F.OwnSource("thanks guys", "en") == "en"
    db.offlineMy = "de"
    assert tf.F.OwnSource("ok", "en") == "de", "a language that was chosen stays"


def test_fork_dictionary_does_not_bend_common_words():
    lua, g = _fork_boot(ALONE)
    offline = g.PolyglotChatTranslator.Offline
    run = lua.eval("function(f, t) local r, _, _, _, l = f(t, 'de', 'en') return { r, l } end")
    assert "cook" not in run(offline.Translate, "vor zwei wochen")[1].lower()
    assert "linen" not in run(offline.Translate, "ich habe keinen")[1].lower()
    assert offline.Whole(run(offline.Translate, "der Bettler ist ein Verbrecher")[2]) is False, "nouns are not names"
    assert offline.Whole(run(offline.Translate, "hallo Anna")[2]) is True
    english = lua.eval("function(f, t) return (f(t, 'en', 'de')) end")
    hand = english(offline.Translate, "LF enchanter Off-Hand Wisdom").lower()
    assert "schildhand" in hand and "weisheit" in hand and "tank" not in hand
    assert "offtank" in english(offline.Translate, "need off-tank").lower()


def test_fork_solo_switch_plays_without_the_program():
    lua, g = _fork_boot("")
    f = lua.eval("PolyglotChatTranslator.F")
    _alive(g)
    assert not f.Standalone()
    slash(g, "solo")
    assert f.Standalone() and g.PolyglotChatTranslatorDB.autoInPublic is True
    f.HearLine(1, lua.table(label="Say", author="Anna", text="can you summon me please", kind="SAY"))
    assert not _frames_of(g, bridge.KIND_REQUEST) and not _frames_of(g, bridge.KIND_PREFETCH)
    slash(g, "solo")
    assert not f.Standalone() and g.PolyglotChatTranslatorDB.autoInPublic is False


def test_fork_dictionary_files_are_well_formed():
    """Every added entry has all eight languages, and a template uses the same places in each of them."""
    import re
    lua, g = _fork_boot(ALONE)
    data = g.PolyglotChatTranslatorOfflineData
    langs = ("en", "tr", "de", "fr", "es", "it", "pt", "ru")
    for entry in list(data.phrases.values()) + list(data.templates.values()):
        assert entry["all"] or entry["drop"] or all(entry[lang] for lang in langs), entry["en"]
    for entry in data.templates.values():
        slots = set(re.findall(r"%[s\d]", entry["en"].split("|")[0]))
        for lang in langs:
            for variant in entry[lang].split("|"):
                assert set(re.findall(r"%[s\d]", variant)) == slots, variant


def test_fork_program_and_addon_share_their_colors():
    """app/theme.py and Style.lua name the same themes with the same values."""
    import re
    import theme
    lua = open(os.path.join(ROOT, "addon", "PolyglotChatTranslator", "Style.lua"), encoding="utf-8").read()
    names = {"raise": "raised"}                          # a word Python keeps for itself
    for name, colors in theme.THEMES.items():
        block = lua[lua.index("    " + name + " = {"):]
        block = block[:block.index("},")]
        found = {names.get(role, role): "#" + value for role, value in re.findall(r'(\w+) = Hex\("(\w+)"\)', block)}
        assert found == colors, name
    assert theme.known("graphite") == "graphite" and theme.known("old") == theme.known(None) == theme.DEFAULT


def test_fork_theme_is_a_setting_that_old_files_do_not_have():
    """An older config.json keeps everything it has and gets the default color; Save and reload carry the color."""
    import tempfile
    main = _bridge_main()
    folder = tempfile.mkdtemp()
    main.CONFIG_PATH = os.path.join(folder, "config.json")
    old = {"my_language": "de", "service": "builtin", "local_model": "g4-e4b", "window": {"x": 5, "y": 6, "w": 480, "h": 260},
           "openai": {"api_key": "k"}, "unknown": 1}
    with open(main.CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(old, f)
    config = main.read_config()
    assert config["theme"] == "night" and config["window"] == old["window"] and config["openai"]["api_key"] == "k"
    assert all(config[key] == value for key, value in old.items() if key != "openai")
    assert "theme" in main.SETTINGS_KEYS


def test_fork_shapes_are_pictures_with_round_corners():
    import shapes
    width, height, pixels = shapes.read_png(shapes.rounded(40, 20, 8, "#102030", "#405060", ring="#ffffff", ring_width=2))
    assert (width, height, len(pixels)) == (44, 24, 44 * 24 * 4)
    pixel = lambda x, y: tuple(pixels[(y * width + x) * 4:(y * width + x) * 4 + 4])
    assert pixel(0, 0)[3] == 0 and pixel(22, 2) == (16, 32, 48, 255) and pixel(22, 21) == (64, 80, 96, 255)
    assert pixel(22, 0) == (255, 255, 255, 255), "the gap around it has the background's color"
    assert shapes.read_png(shapes.shrink(shapes.png(8, 8, [b"\x10\x20\x30\xff" * 8] * 8), 4))[2] == b"\x10\x20\x30\xff" * 16


def test_fork_chat_bubbles_know_the_channel_and_the_own_language():
    import chatlog
    assert chatlog.SIDES["incoming"] == ("foreign", "mine") and chatlog.SIDES["outgoing"] == ("mine", "foreign")
    assert chatlog.channel_color("Flüstern") == chatlog.channel_color("Whisper") == "#ff80ff"
    assert chatlog.channel_color("Gruppe") == "#aaaaff" and chatlog.channel_color("Schlachtzug") == "#ff9040"
    assert chatlog.channel_color("4. SucheNachGruppe") and chatlog.channel_color("2. Handel") == "#ffc0c0"
    assert chatlog.channel_color("Gruppensuche") == "#ffc0c0" and chatlog.channel_color("Sagen") == ""


def test_fork_test_build_says_what_an_update_does():
    main = _bridge_main()
    said = []
    app = main.App.__new__(main.App)
    app.version, app._update_told, app._write = "1.0.57", "", said.extend
    keep = main.updates.test_build, main.updates.installed_by_setup
    try:
        main.updates.test_build = main.updates.installed_by_setup = lambda: True
        app._on_update("1.0.57")
        assert not said, "the published version of the same number does not replace the test version"
        app._on_update("1.0.58")
        assert said[0][0] == main.i18n.tr("This is a test version. An update replaces it and the test addon with the published version.")
        assert said[-1][1] == "do_update", "nothing happens without a click"
    finally:
        main.updates.test_build, main.updates.installed_by_setup = keep


def _following_app(main, with_game):
    """The window logic of App without Tk: what the window does ends up in seen."""
    app, seen = main.App.__new__(main.App), []
    app.with_game = app._show_with_game = app.hidden = with_game
    app._game_seen, app._game_gone, app.hwnd, app.taskbar = False, None, 1, None

    def put(hidden):
        app.hidden = hidden
        seen.append("hide" if hidden else "show")
    app.hide, app.show = lambda: put(True), lambda: put(False)

    def close_game():
        before = len(seen)
        app._follow_game(False)
        app._put_away()
        assert len(seen) == before, "not at once: the window may be back in a second"
        app._game_gone -= main.GAME_GONE_SECONDS + 1
        app._put_away()
    return app, seen, close_game


def test_the_window_is_only_open_while_the_game_runs():
    main = _bridge_main()
    keep, front = main._user32, [2]
    main._user32 = _types_ns(GetForegroundWindow=lambda: front[0])
    try:
        # started by hand before the game: open until the game closes, and back with the next game
        app, seen, close_game = _following_app(main, with_game=False)
        app._follow_game(False)
        app._put_away()
        assert not seen, "a window opened by hand stays open without the game"
        app._follow_game(True)
        assert not seen
        close_game()
        assert seen == ["hide"]
        app._follow_game(True)
        assert seen == ["hide", "show"]
        # the game's window is missing for a moment only
        app._follow_game(False)
        app._follow_game(True)
        app._put_away()
        assert seen == ["hide", "show"]
        # put away by hand during the game: stays away, in the next game as well
        app.hide()
        close_game()
        app._follow_game(True)
        assert seen == ["hide", "show", "hide"]
        close_game()
        # opened by hand after the game: stays
        app.show()
        app._follow_game(False)
        app._put_away()
        assert not app.hidden
        # somebody is typing in it when the game closes: stays
        app._follow_game(True)
        front[0] = app.hwnd
        close_game()
        assert not app.hidden
        front[0] = 2

        # started with Windows: hidden until the game starts, every time
        app, seen, close_game = _following_app(main, with_game=True)
        app._follow_game(False)
        assert not seen
        app._follow_game(True)
        app.hide()
        close_game()
        app._follow_game(True)
        close_game()
        assert seen == ["show", "hide", "show", "hide"]

        # shrunk into the taskbar: the game brings nothing back, only a click does
        app.taskbar = object()
        app._follow_game(True)
        assert app.hidden and len(seen) == 4
    finally:
        main._user32 = keep


def test_the_small_button_is_a_choice_and_only_for_the_game():
    main = _bridge_main()
    assert main.DEFAULT_CONFIG["mini_button"] is False and "mini_button" in main.SETTINGS_KEYS
    keep = main._user32
    main._user32 = _types_ns(ShowWindow=lambda *a: 0, SetWindowPos=lambda *a: 0)
    try:
        app = main.App.__new__(main.App)
        app.hwnd, app.taskbar, app.hidden, app.collapsed = 1, None, False, False
        app.config, app.game_found, calls = {"mini_button": True}, True, []

        def toggle():
            app.collapsed = not app.collapsed
            calls.append(app.collapsed)
        app.toggle_collapse = toggle
        app.shrink()
        assert calls == [True], "switched on, during the game: the small button"
        app.hide()
        app.show()
        assert calls == [True]
        app.hide()
        app.game_found = False
        app.show()
        assert calls == [True, False], "opened without the game: the whole window"
    finally:
        main._user32 = keep


def _types_ns(**kw):
    import types as _t
    return _t.SimpleNamespace(**kw)


def test_fork_the_chat_bar_has_two_looks_and_two_directions():
    lua, g = _fork_boot(', chatBarPos = { "LEFT", "LEFT", 12, 34 }')
    tf, db = g.PolyglotChatTranslator, g.PolyglotChatTranslatorDB
    new = g.PolyglotChatTranslatorChatBar
    assert new.classic is False and new.quick.shown, "new look and every button for everybody"
    wide, low = new.w, new.h
    slash(g, "settings")
    window = g.PolyglotChatTranslatorFrame
    tf.OpenOptions("bar")
    direction, look = window.pairs["chatBarVertical"], window.pairs["chatBarClassic"]
    assert direction[1].chosen and look[1].chosen

    _click(direction[2])
    assert db.chatBarVertical is True and direction[2].chosen
    assert new.w < 90 < new.h and new.w < wide / 3 and new.h > low, (new.w, new.h)
    _click(direction[1])
    assert (new.w, new.h) == (wide, low)

    before = new.h, new.w
    _click(_toggle(window, "Knopf für Schnellnachrichten"))
    assert db.chatBarQuick is False and not new.quick.shown and new.w < wide
    _click(_toggle(window, "Knopf für Schnellnachrichten"))
    assert new.quick.shown and (new.h, new.w) == before

    # the old look takes the same place, does the same and can be left again
    _click(look[2])
    old = g.PolyglotChatTranslatorChatBar
    assert old.classic is True and old.shown and not new.shown and look[2].chosen
    assert (old.cx, old.cy) == (new.cx, new.cy) and db.chatBarPos[3] == 12
    assert old.autoToggle.label.text == "Übersetzer: an", old.autoToggle.label.text
    _click(old.autoToggle)
    assert tf.Active() is False
    _click(old.autoToggle)
    english = [b for b in lines(old.languages) if b.shown and b.code == "en"][0]
    _click(english)
    assert tf.WriteLanguage() == "en" and english.selected
    flat = old.w
    _click(direction[2])
    assert old.w < flat / 3
    _click(look[1])
    assert g.PolyglotChatTranslatorChatBar.classic is False and new.shown and not old.shown and new.w < 90
    assert [b.selected for b in lines(new.languages) if b.shown and b.code == "en"] == [True]
    tf.SetSetting("chatBar", False)
    assert not new.shown and not old.shown
    _click(window.barHome)
    assert not db.chatBarPos


def _interface_texts(language):
    """Every text the addon shows on its pages, in the setup and in tooltips, in this interface language."""
    lua, g = boot(language=language, translate_all=False,
                  saved='offlineMy = "en", languagesSet = true, forkDefaults = 1, windowDefault = 1')
    tf = g.PolyglotChatTranslator
    slash(g, "settings")
    window = g.PolyglotChatTranslatorFrame
    for page in list(window.pages):
        tf.OpenOptions(page)
    tf.OpenSetup()
    for step in (1, 2, 3):
        window.setup.Go(window.setup, step)
    found = {str(f.text) for f in list(g.FONTSTRINGS.values()) + list(g.FRAMES.values()) if f.text}
    for frame in list(g.FRAMES.values()):
        hook = lua.eval("function(f) return rawget(f.hooks, 'OnEnter') or rawget(f.scripts, 'OnEnter') end")(frame)
        if hook:
            hook(frame)
            found |= {str(f.text) for f in list(g.FONTSTRINGS.values()) if f.text}
    return found


def test_fork_every_text_is_translated_into_every_interface_language():
    """German, English and Turkish are offered, so a new text needs all of them.

    A text whose source is English needs a German and a Turkish entry, a text whose source is Turkish needs a German
    and an English one. Add what is listed here to Locale.lua (addon) or app/i18n.py (Windows program).
    """
    import ast
    import glob
    import re
    holes = re.compile(r"%[sd]|\{\w*\}")

    def check(where, german, english, turkish, used):
        assert not [k for k in used if k not in german], (where, "no German", [k for k in used if k not in german])
        gaps = [k for k in german if k not in english and k not in turkish]
        assert not gaps, (where, "no Turkish", gaps)
        for table in (german, english, turkish):
            wrong = [k for k, text in table.items() if sorted(holes.findall(k)) != sorted(holes.findall(text))]
            assert not wrong, (where, "placeholders", wrong)

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    lua, _ = boot()
    tables = lua.globals().PolyglotChatTranslatorLocale
    used = set()
    for path in glob.glob(os.path.join(root, "addon", "PolyglotChatTranslator", "*.lua")):
        with open(path, encoding="utf-8") as file:
            for text in re.findall(r'\bT\("((?:[^"\\]|\\.)*)"\)', file.read()):
                used.add(re.sub(r"\\(.)", lambda m: "\n" if m.group(1) == "n" else m.group(1), text))
    assert len(used) > 200
    check("addon", dict(tables.de.items()), dict(tables.en.items()), dict(tables.tr.items()), used)

    i18n = _bridge_main().i18n
    used = set()
    for path in glob.glob(os.path.join(root, "app", "*.py*")):
        if path.endswith((".py", ".pyw")):
            with open(path, encoding="utf-8") as file:
                tree = ast.parse(file.read())
            for node in ast.walk(tree):
                if (isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", "")) == "tr"
                        and node.args and isinstance(node.args[0], ast.Constant)):
                    used.add(node.args[0].value)
    assert len(used) > 100
    check("program", i18n.DE, i18n.EN, i18n.TR, used)
    try:
        i18n.set_language("tr")
        assert i18n.tr("Who should translate?") == "Kim çevirsin?" and i18n.tr("Ayarlar") == "Ayarlar"
    finally:
        i18n.set_language("tr")


def test_fork_no_page_shows_a_text_of_another_language():
    turkish, german = _interface_texts("tr"), _interface_texts("de")
    assert "Sohbet çubuğu" in turkish and "Leiste am Chat" in german
    same = {t for t in turkish & german if sum(c.isalpha() for c in t) > 3}
    names = {"Chat Translator", "Polyglot", "PolyglotChatTranslator", "Deutsch", "English", "Türkçe", "Menü"}
    messages = {"Hello!", "Ready!", "One sec, brb", "Wait for mana please", "Summon please", "Thanks!", "Thanks, GG!",
                "My bad, sorry"}                         # quick messages go out in English
    same = {t for t in same - names - messages if not t.startswith("github.com/")}
    assert not same, ("the same in Turkish and German", sorted(same))


if __name__ == "__main__":
    failed = 0
    wanted = sys.argv[1:]                                # parts of names: only these tests
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn) and (not wanted or any(part in name for part in wanted)):
            try:
                fn()
                print("ok  ", name)
            except Exception as exc:  # noqa: BLE001
                failed += 1
                print("FAIL", name, "->", repr(exc))
    sys.exit(1 if failed else 0)
