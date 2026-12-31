-- PolyglotChatTranslator: sohbet çeviri köprüsü.
--
-- Eklentiler internete çıkamaz. Bu yüzden:
--   Oyun -> uygulama : çevrilecek metin, oyun penceresinin sol üst köşesinde kısa süre gösterilen
--                      renkli bir piksel karesine kodlanır; masaüstü uygulaması onu ekrandan okur.
--   Uygulama -> oyun : uygulama çeviriyi panoya koyup oyuna Ctrl+V ve Enter yollar; metin ya
--                      sohbet kutusuna (giden mesaj) ya da gizli alıcı kutusuna (gösterilecek
--                      çeviri) düşer. "Tuş gönderimi" kapalıysa çeviri panoda / masaüstü
--                      penceresinde kalır.

local ADDON_NAME = ...
local TF = {}
_G.PolyglotChatTranslator = TF

local DB                                         -- kayıtlı ayarlar (ADDON_LOADED ile gelir)
local F = {}                                     -- fork: state and helpers of the added features (one local:
                                                 -- a Lua file may have at most 200)
TF.F = F                                         -- reachable for the tests

-- Arayüz yazıları kaynakta Türkçedir; dil İngilizce seçiliyse Locale.lua'daki karşılığı gösterilir.
-- Almanca (de) tabloda olmayan yazı İngilizce gösterilir. Bu çatalda eklenen yazıların kaynağı İngilizcedir.
local EN = (PolyglotChatTranslatorLocale and PolyglotChatTranslatorLocale.en) or {}
local DE = (PolyglotChatTranslatorLocale and PolyglotChatTranslatorLocale.de) or {}
local TR = (PolyglotChatTranslatorLocale and PolyglotChatTranslatorLocale.tr) or {}   -- fork
F.UI_LANGUAGES = { tr = true, en = true, de = true }
local function T(text)
    local ui = DB and DB.uiLanguage
    if ui == "en" then return EN[text] or text end
    if ui == "de" then return DE[text] or EN[text] or text end
    if ui == "tr" then return TR[text] or text end
    return text
end
TF.T = T

-- Sürüm numarası .toc dosyasındaki "## Version" satırından gelir (pencere başlığında ve ayar sayfasında görünür).
local GetMetadata = (C_AddOns and C_AddOns.GetAddOnMetadata) or GetAddOnMetadata
local okVersion, version = pcall(function() return GetMetadata and GetMetadata(ADDON_NAME, "Version") end)
TF.VERSION = okVersion and type(version) == "string" and version or ""

--------------------------------------------------------------------------------------------
-- Piksel protokolü (app/bridge.py ile birebir aynı olmalı)
--------------------------------------------------------------------------------------------
local COLS, MAX_ROWS, CELL = 64, 16, 4          -- hücre ızgarası; CELL = fiziksel piksel
local LOCATOR = { 7, 0, 4, 2, 1, 0, 7, 0 }      -- beyaz, siyah, kırmızı, yeşil, mavi, siyah, beyaz, siyah
local HEADER_BYTES, CRC_BYTES = 4, 2
local MAX_PAYLOAD = math.floor((COLS * MAX_ROWS - #LOCATOR) * 3 / 8) - HEADER_BYTES - CRC_BYTES
local HOLD = 0.30                               -- bir karenin ekranda kalma süresi (sn)
-- Kare her zaman oyun penceresinin sol üst köşesinde, oyundaki bütün çerçevelerin üstünde gösterilir.
-- (Önceki sürümlerdeki üst kenar şeridi bazen okunamıyordu; köprü onu eski eklentiler için hâlâ okur.)

local KIND_INCOMING = 1          -- "etiket\nyazan\nmetin": çevir, masaüstü penceresinde göster
local KIND_OUTGOING = 2          -- "etiket\nmetin": çevir, panoya koy
local KIND_PING = 3
local KIND_OUTGOING_AUTO = 4     -- "etiket\nönek\nmetin": çevir, sohbet kutusuna "önek çeviri" yazıp gönder
local KIND_REQUEST = 5           -- "no\nhedef\netiket\nmetin": çevir, "[[TF:no]]çeviri" olarak geri yapıştır
local KIND_APP_TOGGLE = 6        -- masaüstü penceresini göster/gizle
local KIND_TYPE = 7              -- "satır": köprü sohbet kutusunu açıp satırı yazar ve gönderir (çeviri yok)
local KIND_PART = 8              -- "no\nsıra\ntoplam\nparça": tek kareye sığmayan isteğin bir parçası;
                                 -- köprü parçaları birleştirip KIND_REQUEST gibi işler (görev çevirisi)
local KIND_LANGS = 9             -- "benim dilim\noyun dili": dilleri eklenti seçer, köprü kendi ayarını buna
                                 -- göre düzeltir (eski köprü bu türü tanımaz, kareyi okumadan atlar)
F.OWN_WAIT = 25                    -- own message: seconds this fork's program may take to type it
F.OWN_PER, F.OWN_MAX = 4, 60       -- plus one second per 4 bytes of the message, at most 60 in all
-- A long message takes a local model longer. Addon and program compute the same limit from the message
-- itself, so nothing has to be asked or typed in the game for it.
function F.OwnWait(body) return math.min(F.OWN_MAX, F.OWN_WAIT + math.floor(#(body or "") / F.OWN_PER)) end
TF.OwnWait = F.OwnWait
F.KIND_PREFETCH = 11               -- "label\ntext": fork, translate an incoming line ahead (an original program skips it)
F.KIND_READY = 12                  -- "": the receiver box has the keyboard, the program may paste now (push)
                                   -- "chat": the chat box is open and empty, the program may type an own message
F.KIND_HOLD = 13                   -- "seconds": the player is typing, the program keeps an own message that long
F.KIND_RP_PROFILE = 14             -- "text": who the RP character is, from Total RP 3 (older programs skip it)
F.KIND_CANCEL = 15                 -- "no" (one per line): these requests are given up, nothing may be pasted for them
F.KIND_OUTGOING_TO = 10            -- "dil\netiket\nönek\nmetin": KIND_OUTGOING_AUTO gibi, ama hedef dil karede yazar
                                 -- (fısıltıda oyuncunun dili; oyun dilinden farklıysa kullanılır)
local LANGS_FLAG = "L"           -- istek numarasının sonunda ("12L"): yanıtta iki dil de yazılsın, "[[TF:12L:tr>ru]]"

local RETURN_MARK = "[[TF:"            -- "[[TF:no]]çeviri": alıcı kutusuna dönen yanıt
local RAW_MARK = "[[TF>]]"              -- "[[TF>]]metin": köprünün yazdığı hazır çeviri; işaret silinip olduğu gibi gönderilir
local RETURN_WAIT = 6.5          -- geri dönüş en fazla bu kadar beklenir (sn); RETRY_AT'te yinelenen kareye
                                 -- köprünün yanıt süresi (3,3 sn) ve karenin görünme süresi kadar yer kalır
local LONG_WAIT = 15             -- uzun metin (görev) çevirisi, parçalar gösterildikten sonra en fazla bu kadar beklenir
local LONG_LIMIT = 2400          -- uzun istekte gönderilen en fazla bayt
local TYPE_WAIT = 7              -- köprünün sohbete yazması en fazla bu kadar beklenir (sn)
local RETRY_AT = 2.5             -- köprü bu sürede yanıt vermediyse giden mesajın ya da isteğin karesi bir kez daha gösterilir
local OUT_HOLD = 0.6             -- giden mesajın karesi daha uzun görünür: köprünün kaçırma olasılığı azalır
local RETRY_MARK = "\226\134\187 "    -- "↻ ": yinelenen karenin etiketinin başında
local PASTE_WAIT = 45            -- pano modunda çeviriyi elle yapıştırmak için tanınan süre (sn)
local APP_RETRY = 60             -- yanıt vermeyen uygulama bu süre boyunca yeniden denenmez (sn)

local band, bxor, lshift, rshift = bit.band, bit.bxor, bit.lshift, bit.rshift

-- CRC-16/CCITT-FALSE (Python: binascii.crc_hqx(data, 0xFFFF))
local function Crc16(s)
    local crc = 0xFFFF
    for i = 1, #s do
        crc = bxor(crc, lshift(s:byte(i), 8))
        for _ = 1, 8 do
            if band(crc, 0x8000) ~= 0 then
                crc = band(bxor(lshift(crc, 1), 0x1021), 0xFFFF)
            else
                crc = band(lshift(crc, 1), 0xFFFF)
            end
        end
    end
    return crc
end

-- Hücre değerleri dizisi döndürür: her hücre 0..7 (R=4, G=2, B=1).
local function Encode(kind, seq, payload)
    local body = string.char(kind, seq, rshift(#payload, 8), band(#payload, 255)) .. payload
    local crc = Crc16(body)
    body = body .. string.char(rshift(crc, 8), band(crc, 255))

    local cells = {}
    for i = 1, #LOCATOR do cells[i] = LOCATOR[i] end
    local acc, nbits = 0, 0
    for i = 1, #body do
        acc = acc * 256 + body:byte(i)
        nbits = nbits + 8
        while nbits >= 3 do
            nbits = nbits - 3
            local unit = 2 ^ nbits
            local sym = math.floor(acc / unit)
            cells[#cells + 1] = sym
            acc = acc - sym * unit
        end
    end
    if nbits > 0 then cells[#cells + 1] = acc * 2 ^ (3 - nbits) end
    return cells
end

-- Bir UTF-8 karakterini ortadan bölmeden en fazla n bayta kısaltır.
local function Utf8Cut(s, n)
    if #s <= n then return s end
    while n > 0 do
        local b = s:byte(n + 1)
        if b < 128 or b >= 192 then break end
        n = n - 1
    end
    return s:sub(1, n)
end

-- Renk kodlarını, bağlantıları ve simgeleri atıp düz metni bırakır.
local function Clean(s)
    s = s:gsub("|c%x%x%x%x%x%x%x%x", "")
    s = s:gsub("|cn[^:|]*:", "")
    s = s:gsub("|r", "")
    s = s:gsub("|H.-|h(.-)|h", "%1")
    s = s:gsub("|T.-|t", "")
    s = s:gsub("|A.-|a", "")
    s = s:gsub("|K.-|k", "")
    s = s:gsub("||", "|")
    s = s:gsub("%c", " ")
    return s
end

-- Eşya, görev, büyü... bağlantıları çevrilmez. Çeviriye yalnızca görünen adları ([Ad]) gider; çeviri
-- bu adları olduğu gibi bırakır, dönen metinde ad yeniden bağlantının kendisiyle değiştirilir.
-- Bağlantı, önündeki renk koduyla (|cffxxxxxx ya da |cnIQ3:) ve sonundaki |r ile birlikte alınır.
local function FindLinks(text)
    local links, pos = {}, 1
    while true do
        local s, e = text:find("|H.-|h.-|h", pos)
        if not s then break end
        local full, before = text:sub(s, e), text:sub(1, s - 1)
        local color = before:match("|c%x%x%x%x%x%x%x%x$") or before:match("|cn[^:|]*:$")
        if color and text:sub(e + 1, e + 2) == "|r" then full = color .. full .. "|r" end
        links[#links + 1] = { link = full, shown = full:match("|H.-|h(.-)|h") }
        pos = e + 1
    end
    return links
end

-- Mesaj bağlantılardan başka bir şey içermiyor mu (yalnızca boşluk ve noktalama)?
local function OnlyLinks(text)
    if not text:find("|H", 1, true) then return false end
    local rest = Clean((text:gsub("|H.-|h.-|h", "")))
    return not rest:find("[%w\128-\255]")
end

-- Çeviride görünen adları ([Speedsteel Rapier]) asıl mesajdaki bağlantılarla değiştirir.
local function RestoreLinks(result, source)
    local saved = {}
    for i, item in ipairs(FindLinks(source)) do
        local s, e
        if item.shown and item.shown ~= "" then s, e = result:find(item.shown, 1, true) end
        if s then
            saved[i] = item.link
            result = result:sub(1, s - 1) .. "\1" .. i .. "\1" .. result:sub(e + 1)
        end
    end
    return (result:gsub("\1(%d+)\1", function(n) return saved[tonumber(n)] end))
end
TF.RestoreLinks = RestoreLinks

-- Dışarıdan gelen metni sohbette/pencerede güvenle göstermek için kaçış karakterini etkisizleştirir.
local function Escape(s)
    return (s:gsub("|", "||"))
end

TF.Encode, TF.Clean, TF.Utf8Cut, TF.Escape, TF.MAX_PAYLOAD = Encode, Clean, Utf8Cut, Escape, MAX_PAYLOAD
TF.LONG_LIMIT = LONG_LIMIT

--------------------------------------------------------------------------------------------
-- Piksel karesi
--------------------------------------------------------------------------------------------
local bridge = CreateFrame("Frame", "PolyglotChatTranslatorBridge", UIParent)
bridge:SetFrameStrata("TOOLTIP")
bridge:SetFrameLevel(9000)                          -- başka eklentilerin ipucu ve pencereleri kareyi örtmesin
bridge:Hide()

local textures = {}
local queue = {}
local remaining = 0
local seq = 0

-- Kareyi, UI ölçeği ne olursa olsun 1 birim = 1 fiziksel piksel olacak şekilde yerleştirir.
local function Layout()
    local _, height = GetPhysicalScreenSize()
    if not height or height <= 0 then return end
    local scale = (768 / height) / UIParent:GetEffectiveScale()
    bridge:SetScale(scale)
    bridge:ClearAllPoints()
    bridge:SetPoint("TOPLEFT", UIParent, "TOPLEFT", 0, 0)
end

local function Texture(owner, list, i, cols, size, relayout)
    local tex = list[i]
    if not tex then
        tex = owner:CreateTexture(nil, "ARTWORK")
        if tex.SetSnapToPixelGrid then tex:SetSnapToPixelGrid(false) end
        if tex.SetTexelSnappingBias then tex:SetTexelSnappingBias(0) end
        tex:SetSize(size, size)
        list[i] = tex
        relayout = true
    end
    if relayout then
        tex:ClearAllPoints()
        tex:SetPoint("TOPLEFT", owner, "TOPLEFT", ((i - 1) % cols) * size, -math.floor((i - 1) / cols) * size)
    end
    return tex
end

local function Paint(owner, list, cells, cols, size)
    local rows = math.ceil(#cells / cols)
    local total = rows * cols
    local relayout = list.cols ~= cols          -- pencere genişliği değişti: hücreler yeniden dizilir
    list.cols = cols
    owner:SetSize(cols * size, rows * size)
    for i = 1, total do
        local v = cells[i] or 0
        local tex = Texture(owner, list, i, cols, size, relayout)
        tex:SetColorTexture(v >= 4 and 1 or 0, v % 4 >= 2 and 1 or 0, v % 2, 1)
        tex:Show()
    end
    for i = total + 1, #list do list[i]:Hide() end
end

local function ShowNext()
    local item = table.remove(queue, 1)
    F.showing = item and item.owner
    if not item then
        bridge:Hide()
        return
    end
    Paint(bridge, textures, item.cells, COLS, CELL)
    remaining = item.hold
    bridge:Show()
    bridge:Raise()
end

bridge:SetScript("OnUpdate", function(_, elapsed)
    remaining = remaining - elapsed
    if remaining <= 0 then ShowNext() end
end)

-- hold verilirse (tanılama karesi) kare o kadar, yoksa HOLD kadar ekranda kalır.
-- owner: the number of the request the frame belongs to (its waiting frames are dropped when it is cancelled).
local function SendToApp(kind, payload, hold, urgent, owner)
    if DB and DB.solo then return end                  -- fork: trying the addon without the program
    F.Log("send kind=%d %s", kind, Utf8Cut(payload or "", 80))
    seq = seq % 255 + 1
    local item = { cells = Encode(kind, seq, Utf8Cut(payload, MAX_PAYLOAD)), hold = hold or HOLD, owner = owner }
    if urgent then                                  -- fork: shown at once, ahead of waiting frames
        table.insert(queue, 1, item)
        Layout()
        ShowNext()
        return
    end
    queue[#queue + 1] = item
    if not bridge:IsShown() then
        Layout()
        ShowNext()
    end
end

-- Bir karenin en çok ne kadar ekranda kalacağı (istek bekleme süreleri için).
local function FrameTime()
    return HOLD
end

-- Tek kareye sığmayan isteği UTF-8 karakterlerini bölmeden parçalara ayırıp sırayla gösterir.
-- Her parça "no\nsıra\ntoplam\nparça" biçimindedir; parça sayısını döndürür.
local function SendLong(id, payload)
    local size = MAX_PAYLOAD - 16                    -- "no\nsıra\ntoplam\n" başlığına yer kalsın
    local parts, i = {}, 1
    while i <= #payload do
        local piece = Utf8Cut(payload:sub(i), size)
        if piece == "" then break end
        parts[#parts + 1] = piece
        i = i + #piece
    end
    for n, piece in ipairs(parts) do
        SendToApp(KIND_PART, id .. "\n" .. n .. "\n" .. #parts .. "\n" .. piece, nil, nil, id)
    end
    return #parts
end

--------------------------------------------------------------------------------------------
-- Yardımcılar
--------------------------------------------------------------------------------------------
local playerGUID

-- Arayüz (UI.lua) bu olayları dinler: "original", "translation", "bridge", "settings", "replies", "notify".
local listeners = {}
function TF.On(event, fn)
    listeners[event] = listeners[event] or {}
    table.insert(listeners[event], fn)
end
local function Fire(event, ...)
    for _, fn in ipairs(listeners[event] or {}) do fn(...) end
end

local function PrintChat(msg)
    DEFAULT_CHAT_FRAME:AddMessage("|cff5fb4d6Polyglot:|r " .. msg)
end

-- Bilgi ve uyarılar sohbeti kaydırmasın diye ekranın üstünde kısa süre görünen bildirimle verilir.
local function Print(msg)
    if listeners.notify then Fire("notify", msg) else PrintChat(msg) end
end
TF.Print = Print

-- Fork: debug log. Off by default; "/tf debug" switches it. Entries go to PolyglotChatTranslatorDB.debugLog
-- (newest last, at most DEBUG_KEEP), which the game writes to WTF\...\SavedVariables\PolyglotChatTranslator.lua
-- on logout or /reload, so a problem can be traced after the session.
F.DEBUG_KEEP = 400
function F.Log(fmt, ...)
    if not (DB and DB.debug) then return end
    local ok, line = pcall(string.format, fmt, ...)
    if not ok then line = tostring(fmt) end
    line = line:gsub("\n", " / "):gsub("|", "||")
    local stamp = date and date("%H:%M:%S") or ""
    local log = DB.debugLog
    if type(log) ~= "table" then log = {}; DB.debugLog = log end
    log[#log + 1] = string.format("%s %.1f %s", stamp, GetTime and GetTime() or 0, line)
    while #log > F.DEBUG_KEEP do table.remove(log, 1) end
end
TF.Log = F.Log

-- Eklentinin kendi hataları oyunda görünmez; yakalanıp kaydedilir (PolyglotChatTranslatorDB.errors) ve
-- bildirimle gösterilir. fallback: hata olursa döndürülecek değer.
local function Safe(fn, fallback)
    return function(...)
        local results = { pcall(fn, ...) }
        if results[1] then return unpack(results, 2) end
        local message = tostring(results[2])
        if TF.rethrow then error(message, 0) end          -- testlerde hata gizlenmez
        F.Log("error: %s", message)
        if DB then
            DB.errors = DB.errors or {}
            table.insert(DB.errors, 1, (date and date("%H:%M:%S ") or "") .. message)
            DB.errors[21] = nil
        end
        Print(T("|cffdd6666Hata:|r ") .. message:gsub("|", "||"))
        return fallback
    end
end
TF.Safe = Safe

local function IsSecret(v)
    return type(issecretvalue) == "function" and issecretvalue(v)
end

local function CharCount(s)
    return strlenutf8 and strlenutf8(s) or #s
end

local LABELS = {
    SAY = "Say", YELL = "Yell", EMOTE = "Emote", WHISPER = "Whisper", BN_WHISPER = "BNet",
    PARTY = "Party", PARTY_LEADER = "Party", RAID = "Raid", RAID_LEADER = "Raid",
    RAID_WARNING = "Raid Warning", INSTANCE_CHAT = "Instance", INSTANCE_CHAT_LEADER = "Instance",
    GUILD = "Guild", OFFICER = "Officer", CHANNEL = "Channel",
}

--------------------------------------------------------------------------------------------
-- Geri dönüş kanalı: uygulama çeviriyi gizli alıcı kutusuna yapıştırır
--------------------------------------------------------------------------------------------
local receiver = CreateFrame("EditBox", "PolyglotChatTranslatorReceiver", UIParent)
receiver:SetSize(10, 10)
receiver:SetPoint("TOPLEFT", UIParent, "TOPLEFT", 0, 0)
receiver:SetAlpha(0)
receiver:SetAutoFocus(false)
receiver:EnableMouse(false)
receiver:SetFontObject(ChatFontNormal)
receiver:SetMaxLetters(0)
receiver:Hide()

local pending, pendingCount, lastRequest = {}, 0, 0
local appDownAt             -- uygulamanın yanıt vermediği an; APP_RETRY boyunca yeniden denenmez

-- Masaüstü köprüsü (PolyglotChatTranslator.exe) çalışmıyorsa eklenti çeviri yapamaz ve sohbete yazamaz.
-- Bunu kullanıcıya açıkça söyleriz: ilk seferde (ve NOTICE_GAP'te bir) indirme adresiyle birlikte.
local DOWNLOAD_URL = "github.com/Eifellayer/PolyglotChatTranslator"
TF.DOWNLOAD_URL = DOWNLOAD_URL
local NOTICE_GAP = 300
local noticeAt

local function BridgeKnownDown()
    return appDownAt ~= nil and GetTime() - appDownAt < APP_RETRY
end
TF.BridgeKnownDown = function() return BridgeKnownDown() end

local aliveAt                     -- köprünün en son yanıt verdiği an; yanıt vermediği görülünce silinir

local function BridgeDown()
    F.Log("program: no answer, marked as down")
    F.ownMissed = nil
    appDownAt = GetTime()
    aliveAt = nil                 -- yeniden yanıt verene kadar kendiliğinden istek gönderilmez (TF.BridgeAlive)
    Fire("bridge", false)
end

local function BridgeUp()
    if not aliveAt then F.Log("program: answers") end
    if DB and not DB.programSeen then F.ProgramFound() end
    appDownAt = nil
    aliveAt = GetTime()
    Fire("bridge", true)
end

-- short: uzun uyarı yakın zamanda gösterildiyse onun yerine verilecek kısa bildirim.
local function BridgeNotice(short)
    local now = GetTime()
    if not noticeAt or now - noticeAt > NOTICE_GAP then
        noticeAt = now
        Print(T("|cffdd6666Masaüstü programı yanıt vermiyor.|r Çeviri ve hazır mesajlar için bilgisayarda PolyglotChatTranslator.exe çalışıyor olmalı ve penceresi oyunun sol üst köşesini örtmemeli. İndirme: ")
            .. DOWNLOAD_URL)
    elseif short then
        Print(short)
    end
end

-- Fork: the addon on its own. Many players only install the addon, without the Windows program. As long as
-- a program has never answered on this account (DB.programSeen), the built-in dictionary does the work: the
-- keyboard is never borrowed to ask for a program, nothing is said to be missing, and public channels are
-- translated too (the dictionary answers at once). A program installed later answers the picture shown at
-- login (KIND_PING, no keyboard needed) and takes over by itself. DB.solo: the same for trying it out
-- while the program runs ("/pct solo").
function F.Standalone()
    return DB ~= nil and (DB.solo or not DB.programSeen) and true or false
end

function F.ProgramFound()
    DB.programSeen = true
    if DB.publicAlone then DB.autoInPublic, DB.publicAlone = false, nil end    -- switched on for the dictionary only
    Fire("settings")
end

-- Public channels are switched on once for the dictionary; whoever switches them off again keeps it so.
function F.AlonePublic()
    if not DB or DB.publicAlone ~= nil or not F.Standalone() or DB.autoInPublic then return end
    DB.autoInPublic, DB.publicAlone = true, true
end

function F.SetSolo(on)
    DB.solo = on or nil
    if on then
        F.AlonePublic()
    elseif DB.programSeen and DB.publicAlone then
        DB.autoInPublic, DB.publicAlone = false, nil
    end
    Fire("settings")
    Fire("bridge", TF.BridgeAlive())
end

-- What the dictionary made of a foreign line, for improving it: "/pct debug" on, the newest DICT_KEEP lines,
-- without the author. Only in the player's own SavedVariables file.
F.DICT_KEEP = 800
function F.LogDictionary(outcome, from, text, result)
    if not (DB and DB.debug) then return end
    if type(DB.dictLog) ~= "table" then DB.dictLog = {} end
    local log = DB.dictLog
    log[#log + 1] = (outcome .. " " .. tostring(from) .. " | " .. text .. " | " .. tostring(result or "")):gsub("|", "||")
    while #log > F.DICT_KEEP do table.remove(log, 1) end
end

-- Fork: a collection of chat lines for improving the dictionary ("/pct collect", off unless switched on). It runs
-- beside everything else, with or without the program, and takes lines in every language: channel, guessed language
-- and text, never who wrote it. Whispers, guild chat and channels of one's own are private and stay out, and so do
-- the announcements of other addons. The same line is kept once, with
-- a count: what comes back often was hardly typed (the game does not tell). Only in the player's own SavedVariables file.
F.COLLECT_KEEP, F.COLLECT_SPARE = 5000, 200              -- the oldest go in one step, not one by one
F.COLLECT_FROM = { say = true, yell = true, emote = true, party = true, raid = true,
    general = true, trade = true, lfg = true }
function F.Collect(m, guid)
    if not (DB and DB.collect and m and m.channel and F.COLLECT_FROM[m.channel]) or m.foreign then return end
    if type(guid) == "string" and not guid:find("^Player%-") then return end     -- written by players only
    if F.AddonLine(m.text) then return end
    local log = DB.collectLog
    if type(log) ~= "table" then log = {}; DB.collectLog = log end
    if F.collected ~= log then                           -- after login: what is in the file already
        F.collected, F.collectedText = log, {}
        for _, line in ipairs(log) do F.collectedText[line:match(" | (.*)$") or line] = true end
    end
    local text = m.text:gsub("|", "||")
    if F.collectedText[text] then                        -- an addon writes the same again and again: counted
        if type(DB.collectAgain) ~= "table" then DB.collectAgain = {} end
        DB.collectAgain[text] = (DB.collectAgain[text] or 1) + 1
        return
    end
    F.collectedText[text] = true
    log[#log + 1] = m.channel .. " " .. (m.guess and (m.guess .. (m.sure and "" or "?")) or "-") .. " | " .. text
    if #log <= F.COLLECT_KEEP + F.COLLECT_SPARE then return end
    local extra, count = #log - F.COLLECT_KEEP, #log
    for i = 1, extra do
        local old = log[i]:match(" | (.*)$") or log[i]
        F.collectedText[old] = nil
        if type(DB.collectAgain) == "table" then DB.collectAgain[old] = nil end
    end
    for i = 1, count do log[i] = log[i + extra] end
end

-- Fork: said once per character, at the first login with the addon.
function F.Welcome()
    if not DB or DB.welcomed then return end
    DB.welcomed = true
    PrintChat(T("Welcome! Chat in other languages is translated by itself. Settings and help: /pct"))
    if F.Standalone() then
        PrintChat(T("The addon works on its own, with a built-in dictionary for game chat. For whole free sentences, more languages, roleplay and spelling there is a free Windows program: ")
            .. DOWNLOAD_URL .. "/releases/latest")
    end
end

TF.Welcome = F.Welcome

-- Fork: the setup (Menu.lua) opens by itself for somebody new, never during a fight. It comes back until it was
-- finished, skipped or closed. Whoever had the addon before is not asked.
function F.OfferSetup()
    if not (DB and DB.setupPending and TF.OpenSetup) then return end
    if InCombatLockdown and InCombatLockdown() then return end      -- PLAYER_REGEN_ENABLED asks again
    F.Log("setup: opens by itself")
    TF.OpenSetup()
end

-- Fork: a while after login, when the Windows program has not answered. In plain words, with the link.
-- Fork: the program is only called missing after it was asked and did not answer. Silence alone says
-- nothing: after a /reload nothing is asked until a foreign line waits, and nothing is asked while the
-- player moves, types or fights (then the check comes back later, up to two minutes).
function F.ProgramCheck(tries)
    if not F.Active() or aliveAt or F.Standalone() or (DB and DB.offlineAlways) then return end
    tries = tries or 0
    local asked = not (TF.ChatPending() or F.Moving() or (InCombatLockdown and InCombatLockdown()))
        and TF.Request("my", "[ping]", "ping", function(result, why)
            if result then F.PumpAuto() elseif why == "nobridge" and not aliveAt then F.ProgramMissing() end
        end)
    if not asked and tries < 12 then
        C_Timer.After(10, function() F.ProgramCheck(tries + 1) end)
    end
end

function F.ProgramMissing()
    noticeAt = GetTime()
    PrintChat(T("The Windows program is not running. The built-in dictionary translates until you start \"Polyglot Chat Translator\" on your PC. Download: ")
        .. DOWNLOAD_URL .. "/releases/latest")
end
TF.ProgramCheck = F.ProgramCheck

-- Çevrimdışı çeviri (Offline.lua, eklentinin içindeki sözlük): "her zaman çevrimdışı" seçiliyse ya da
-- köprü yanıt vermiyorsa kullanılır. Diller DB.offlineMy (benim dilim) ve DB.offlineGame (oyun dili).
-- Fork: also while there is no program at all (F.Standalone).
local function OfflineAlways() return DB and (DB.offlineAlways or F.Standalone()) and true or false end
local function UseOffline() return OfflineAlways() or BridgeKnownDown() end
TF.UseOffline = UseOffline

-- Fork: roleplay, spelling, typing for the player, the program's window and languages outside the dictionary are
-- the program's work. While only the addon translates they are shown grey and do nothing; what the player had
-- chosen is kept and counts again as soon as the program is used.
F.NoProgram = OfflineAlways
function F.LanguageReady(code)
    return not OfflineAlways() or code == DB.offlineMy or (TF.Offline and TF.Offline.IS_LANG[code]) and true or false
end
-- Says so when something was clicked that needs the program. True: the click is dealt with.
function F.ForProgram(name)
    if not OfflineAlways() then return false end
    if DB.programSeen then
        Print(T("%s works only with the Windows program. Choose \"With the Windows program\" in the settings: /pct settings"):format(name))
    else
        Print(T("%s works only with the free Windows program: "):format(name) .. DOWNLOAD_URL .. "/releases/latest")
    end
    return true
end

-- Köprü bu oturumda yanıt verdi ve şu an kapalı bilinmiyor. Kullanıcının tıklamadığı (kendiliğinden) istekler
-- yalnızca o zaman gönderilir: programı kullanmayan oyuncu boşuna bekletilmez, uyarı da görmez.
function TF.BridgeAlive()
    return aliveAt ~= nil and not UseOffline()
end

-- Benim dilimden oyun diline: çeviri ve kapsama (0-1); sözlükte hiçbir şey yoksa nil.
-- Gelen çeviri cümle olarak kullanılabilir mi, Offline.Whole söyler; kullanılamazsa yalnızca tanınan
-- sözcüklerin anlamları gösterilir. Giden mesajda ayrıca sözcüklerin en az OUTGOING_FULL'u tanınmalıdır:
-- kendi mesajınızdaki bilinmeyen sözcük çoğunlukla bir ad değil, sözlükte olmayan bir sözcüktür
-- ("kılıç satan var mı" -> "anyone selling kılıç" gönderilmez, mesaj yazıldığı gibi gider).
local OUTGOING_FULL = 0.8
-- Fork: the language an own message is written in. It is "my language", unless that is also the language to
-- write in (someone who reads German chat in English types German all the same): then the text itself decides.
function F.OwnSource(text, target)
    if DB.offlineMy ~= target then return DB.offlineMy end
    return TF.Offline.Detect(text, target) or target
end

local function OfflineToGame(text)
    if not (TF.Offline and DB) then return nil, 0 end
    return TF.Offline.Translate(text, F.OwnSource(text, DB.offlineGame), DB.offlineGame)
end
TF.OfflineToGame = OfflineToGame

-- Köprü açıkken de servise sorulmayan iki yol (anında gelir, çeviri servisi ve token harcanmaz):
--   1. Sözlük cümlesi: sözlüğün baştan sona tanıdığı kısa mesaj ("selam", "need tank for sm", "ty"),
--      Offline.Translate'in son dönüşü. Dil sözlükte yoksa bu yol kullanılmaz.
--   2. Çeviri belleği: köprünün yaptığı kısa çeviriler hesap genelinde saklanır (DB.memory); aynı mesaj
--      yeniden yazılınca ya da başka satırda tıklanınca buradan gelir. Bağlantı içeren ya da uzun mesaj
--      saklanmaz.
-- Gelen mesajın hedefi köprünün bildirdiği "kendi dilim"dir (DB.bridgeMy). Giden mesajda ikisi yalnızca
-- ProgramFollows() iken kullanılır: diller eklentide seçildi ve köprü onlara uyuyor, yani oyun dili
-- bilinir. Önceden oyun dilini yalnızca köprü biliyordu; programda Rusça seçiliyken sözlük "selam"ı
-- eklentinin dilinde, İngilizce gönderiyordu.
local function ProgramFollows()
    return DB ~= nil and DB.languagesSet == true and DB.bridgeFollows == true
end

local function MyLanguage()
    if not (TF.Offline and DB) then return nil end
    local my = (not OfflineAlways() and DB.bridgeMy) or DB.offlineMy
    return TF.Offline.IS_LANG[my] and my or nil
end

local function PhraseToMine(text)
    local my = MyLanguage()
    if not my or TF.Offline.TooLong(text) then return nil end   -- fork: a long line cannot be a phrase, the search only stutters
    local result, _, _, _, _, _, phrase = TF.Offline.Incoming(text, my)
    if result and phrase then return result end
    return nil
end

local MEMORY_MAX, MEMORY_TEXT = 600, 120     -- en fazla bu kadar çeviri; en fazla bu kadar baytlık mesaj

-- Yalnızca A-Z küçültülür: string.lower sistemin diline göre UTF-8 baytlarını bozabilir ("ı" -> geçersiz)
local function LowerAscii(text)
    return (text:gsub("[A-Z]", string.lower))
end

local function MemoryKey(direction, text)
    if not DB or type(text) ~= "string" or #text > MEMORY_TEXT or text:find("|", 1, true) then return nil end
    local plain = LowerAscii(text:gsub("^%s+", ""):gsub("%s+$", ""):gsub("%s+", " "))
    if plain == "" then return nil end
    -- Giden çevirinin dili, köprü eklentinin dillerine uyuyorsa bilinir: anahtarda iki dil de durur
    -- ("out:tr>ru:selam"). Yoksa yalnızca kendi dilim (dili bilinmeyen eski kayıtlar gibi).
    local langs = DB.bridgeMy or ""
    if direction == "out" and ProgramFollows() then langs = DB.offlineMy .. ">" .. DB.offlineGame end
    return direction .. ":" .. langs .. ":" .. plain
end

local function MemoryGet(direction, text)
    if DB and DB.solo then return nil end              -- fork: the program's work, not the dictionary's
    local key = MemoryKey(direction, text)
    local memory = DB and DB.memory
    if not key or type(memory) ~= "table" or type(memory.entries) ~= "table" then return nil end
    local known = memory.entries[key]
    return type(known) == "string" and F.GameText(known) or known
end

-- direction: "in" (gelen mesaj, kendi dilime) ya da "out" (giden mesaj, oyun diline)
local function MemoryPut(direction, text, result)
    local key = MemoryKey(direction, text)
    if not key or type(result) ~= "string" or not result:find("%S") or #result > 255 then return end
    local memory = DB.memory
    if type(memory) ~= "table" or type(memory.entries) ~= "table" or type(memory.order) ~= "table" then
        memory = { entries = {}, order = {} }
        DB.memory = memory
    end
    if memory.entries[key] == nil then
        memory.order[#memory.order + 1] = key
        while #memory.order > MEMORY_MAX do                -- en eskisi çıkar
            memory.entries[table.remove(memory.order, 1)] = nil
        end
        memory.entries[key] = result
        Fire("memory")
        return
    end
    memory.entries[key] = result
end

-- Giden mesajın servise sorulmadan çevirisi (bellekten ya da sözlük cümlesi); yoksa nil.
local function OutgoingShortcut(text)
    if not (TF.Offline and ProgramFollows()) then return nil end
    local known = MemoryGet("out", text)
    if known then return known end
    if DB.offlineMy == DB.offlineGame or TF.Offline.TooLong(text) then return nil end
    local result, _, _, _, _, phrase = TF.Offline.Translate(text, DB.offlineMy, DB.offlineGame)   -- sözlükte yoksa nil
    if result and phrase then return result end
    return nil
end

function TF.MemoryCount()
    local memory = DB and DB.memory
    return (type(memory) == "table" and type(memory.order) == "table") and #memory.order or 0
end

function TF.ClearMemory()
    local removed = TF.MemoryCount()
    if DB then DB.memory = nil end
    Fire("settings")
    return removed
end

-- Bellekteki çeviriler kendi sözlüğüne eklenir (DB.userPhrases): masaüstü programı kapalıyken de
-- çevrilir, Sözlük penceresinde görünür, bellek temizlense de kalır. Dil: giden mesajda kaynak benim
-- dilim, çevirinin dili tahmin edilir (bulunamazsa sözlüğün oyun dili); gelen mesajda tersi.
-- Döner: yeni eklenen sayısı.
-- Fork: spread over several frames (recognising a language takes a while, 600 at once froze the game; after
-- TranslateForever 1.8.0). done(added) is called at the end. False: it goes on in the background.
function TF.AddMemoryToDictionary(done)
    if F.adding then return false end
    local Offline = TF.Offline
    local memory = DB and DB.memory
    if not Offline or type(memory) ~= "table" or type(memory.entries) ~= "table" then
        if done then done(0) end
        return true
    end
    if type(DB.userPhrases) ~= "table" then DB.userPhrases = {} end
    local list, have = DB.userPhrases, {}
    for _, item in ipairs(list) do
        for lang, text in pairs(item) do
            if type(text) == "string" then have[lang .. ":" .. LowerAscii(text)] = true end
        end
    end
    local game, added, detected = DB.offlineGame, 0, 0
    local function Detect(text)
        detected = detected + 1
        return Offline.Detect(text, game)
    end
    local function Add(key)
        local direction, langs, source = key:match("^(%a+):([^:]*):(.*)$")
        local mine, theirs = (langs or ""):match("^([^>]*)>?(.*)$")   -- "tr" ya da "tr>ru" (oyun dili biliniyordu)
        local result = memory.entries[key]
        if mine == "" then mine = DB.offlineMy end     -- köprünün dili bilinmiyordu: eklentinin "benim dilim"i
        local from, to
        if not Offline.IS_LANG[mine] then             -- köprünün dili sözlükte yok: eklenmez
            direction = nil
        elseif direction == "out" then
            from, to = mine, (theirs ~= "" and theirs) or Detect(result) or game
            if to == from then to = game end
        elseif direction == "in" then
            from, to = Detect(source) or game, mine
            if from == to then from = game end
        end
        local usable = from and to and from ~= to and Offline.IS_LANG[from] and Offline.IS_LANG[to]
            and type(result) == "string" and not (source .. result):find("[%%|]")
        if usable and not have[from .. ":" .. source] then
            have[from .. ":" .. source] = true
            list[#list + 1] = { [from] = source, [to] = result }
            added = added + 1
        end
    end
    local keys, at = {}, 0                               -- a copy: the memory may change meanwhile
    for i, key in ipairs(memory.order or {}) do keys[i] = key end
    local Step
    Step = Safe(function()
        F.adding = false                                 -- after an error the button works again
        detected = 0
        while at < #keys and detected < 2 do
            at = at + 1
            if memory.entries[keys[at]] then Add(keys[at]) end
        end
        if at < #keys then
            F.adding = true
            C_Timer.After(0, Step)
            return
        end
        if added > 0 then
            Offline.SetUserPhrases(list)
            Fire("settings")
        end
        if done then done(added) end
    end)
    Step()
    return not F.adding
end

function TF.UserPhraseCount()
    return (DB and type(DB.userPhrases) == "table") and #DB.userPhrases or 0
end

-- Çeviri dilleri: masaüstü programındakilerin aynısı, aynı sırada (app/translator.py LANGUAGES; test
-- karşılaştırır). { kod, Türkçe adı, İngilizce adı }. Çevrimdışı sözlük bunların sekizini bilir
-- (Offline.LANGS); ötekiler yalnızca masaüstü programıyla çevrilir.
local LANGUAGES = {
    { "tr", "Türkçe", "Turkish", "Türkisch" }, { "en", "İngilizce", "English", "Englisch" }, { "de", "Almanca", "German", "Deutsch" },
    { "fr", "Fransızca", "French", "Französisch" }, { "es", "İspanyolca", "Spanish", "Spanisch" }, { "pt", "Portekizce", "Portuguese", "Portugiesisch" },
    { "it", "İtalyanca", "Italian", "Italienisch" }, { "ru", "Rusça", "Russian", "Russisch" }, { "pl", "Lehçe", "Polish", "Polnisch" },
    { "nl", "Felemenkçe", "Dutch", "Niederländisch" }, { "sv", "İsveççe", "Swedish", "Schwedisch" }, { "da", "Danca", "Danish", "Dänisch" },
    { "no", "Norveççe", "Norwegian", "Norwegisch" }, { "fi", "Fince", "Finnish", "Finnisch" }, { "cs", "Çekçe", "Czech", "Tschechisch" },
    { "hu", "Macarca", "Hungarian", "Ungarisch" }, { "ro", "Rumence", "Romanian", "Rumänisch" }, { "bg", "Bulgarca", "Bulgarian", "Bulgarisch" },
    { "el", "Yunanca", "Greek", "Griechisch" }, { "uk", "Ukraynaca", "Ukrainian", "Ukrainisch" }, { "sr", "Sırpça", "Serbian", "Serbisch" },
    { "hr", "Hırvatça", "Croatian", "Kroatisch" }, { "az", "Azerice", "Azerbaijani", "Aserbaidschanisch" }, { "kk", "Kazakça", "Kazakh", "Kasachisch" },
    { "ar", "Arapça", "Arabic", "Arabisch" }, { "fa", "Farsça", "Persian", "Persisch" }, { "he", "İbranice", "Hebrew", "Hebräisch" },
    { "hi", "Hintçe", "Hindi", "Hindi" }, { "id", "Endonezce", "Indonesian", "Indonesisch" }, { "vi", "Vietnamca", "Vietnamese", "Vietnamesisch" },
    { "th", "Tayca", "Thai", "Thailändisch" }, { "zh-CN", "Çince (Basitleştirilmiş)", "Simplified Chinese", "Chinesisch (vereinfacht)" },
    { "zh-TW", "Çince (Geleneksel)", "Traditional Chinese", "Chinesisch (traditionell)" }, { "ja", "Japonca", "Japanese", "Japanisch" },
    { "ko", "Korece", "Korean", "Koreanisch" },
}
TF.LANGUAGES = {}                                -- kodlar, sırayla (dil listesi düğmeleri)
local LANGUAGE_BY_CODE = {}
for _, language in ipairs(LANGUAGES) do
    TF.LANGUAGES[#TF.LANGUAGES + 1] = language[1]
    LANGUAGE_BY_CODE[language[1]] = language
end

function TF.IsLanguage(code) return LANGUAGE_BY_CODE[code] ~= nil end

function TF.LanguageName(code)
    local language = LANGUAGE_BY_CODE[code]
    if not language then return tostring(code) end
    local ui = DB and DB.uiLanguage
    return (ui == "de" and language[4]) or (ui == "en" and language[3]) or language[2]
end

-- Yazılan dil kodunu tanır, büyük/küçük harf fark etmez ("zh-cn" -> "zh-CN"). Bilinmiyorsa nil.
function TF.LanguageCode(text)
    if type(text) ~= "string" then return nil end
    local wanted = LowerAscii(text)
    for _, code in ipairs(TF.LANGUAGES) do
        if LowerAscii(code) == wanted then return code end
    end
    return nil
end

--------------------------------------------------------------------------------------------
-- Diller eklentide seçilir; masaüstü programı onlara uyar
--------------------------------------------------------------------------------------------
-- DB.offlineMy (benim dilim) ve DB.offlineGame (oyun dili), programın 35 dilinden biridir. (Adları
-- eskidir: önceden yalnızca çevrimdışı sözlüğün diliydiler, programın dilleri kendi Ayarlar'ındaydı.)
-- DB.languagesSet: diller eklentide seçildi ya da ilk kez programdan alındı. O zamandan sonra eklenti
--   onları programa gönderir (KIND_LANGS: girişte, değişince, program yanlış bildirince) ve program
--   kendi ayarını buna göre düzeltir.
-- DB.bridgeFollows: son yanıtı dilleri yazan yeni program verdi. Eski program gönderilen dilleri
--   bilmez, kendi Ayarlar'ındakini kullanır.
local languagesAgainAt, languagesResentAt, oldProgramNoted

-- Fork: a third line says how long this addon waits for an own message (the original program ignores it).
local function LanguagesPayload()
    return DB.offlineMy .. "\n" .. DB.offlineGame .. "\n" .. F.OWN_WAIT .. "\n" .. F.OWN_PER .. "\n" .. F.OWN_MAX
        .. "\n" .. (F.pushBound and "1" or "0")         -- 1: this addon opens the chat box itself (F.SendReady)
end

-- again: kare kaçırılmasın diye RETRY_AT sonra bir kez daha (o anki dillerle) gösterilir.
local function SendLanguages(again)
    if not (DB and DB.languagesSet) then return end
    F.languagesAt = GetTime()
    SendToApp(KIND_LANGS, LanguagesPayload(), OUT_HOLD)
    if not again then return end
    local at = GetTime()
    languagesAgainAt = at
    C_Timer.After(RETRY_AT, function()
        if languagesAgainAt == at then SendToApp(KIND_LANGS, LanguagesPayload(), OUT_HOLD) end
    end)
end

-- Benim dilim ve oyun dilini seçer (nil olan değişmez). Döner: true ya da (dil tanınmadıysa) false.
function TF.SetLanguages(my, game)
    if not DB then return false end
    my, game = my or DB.offlineMy, game or DB.offlineGame
    if not (TF.IsLanguage(my) and TF.IsLanguage(game)) then return false end
    DB.offlineMy, DB.offlineGame, DB.languagesSet = my, game, true
    -- Program yeni dile geçer: sohbet etiketi ([BG]), görev dili ve bellek de hemen. Program eskiyse
    -- (dilleri bilmiyorsa) ilk yanıtı kendi dilini bildirir ve bu yeniden düzelir.
    DB.bridgeMy = my
    SendLanguages(true)
    Fire("settings")
    return true
end

-- Yanıttaki diller: "[[TF:12L:tr>ru]]" (game boşsa yanıtı eski program verdi ya da dil yazılmadı).
local function ProgramLanguages(my, game)
    if game == "" then
        if my == "" then return end                     -- dil yazılmayan yanıt: bilgi yok
        DB.bridgeFollows = false
        if DB.languagesSet and not oldProgramNoted then
            oldProgramNoted = true
            Print(T("Masaüstü programı eski sürüm: oyunda seçtiğiniz dilleri bilmiyor, kendi Ayarlar'ındakini kullanıyor. Güncelleyin: ")
                .. DOWNLOAD_URL)
        end
        return
    end
    DB.bridgeFollows = true
    if not DB.languagesSet then
        -- Önceki sürümlerde diller masaüstü programında seçiliyordu: ilk yanıtta oradakiler alınır.
        if TF.IsLanguage(my) and TF.IsLanguage(game) then
            DB.offlineMy, DB.offlineGame, DB.languagesSet = my, game, true
            Print(T("Diller masaüstü programından alındı: ") .. TF.LanguageName(my) .. " > " .. TF.LanguageName(game)
                .. T(". Artık oyunda seçilir: Polyglot Chat Translator penceresi > Ayarlar."))
            Fire("settings")
        end
        return
    end
    if my ~= DB.offlineMy or game ~= DB.offlineGame then
        -- Program gönderilen kareyi kaçırdı ya da dil kendi penceresinden değiştirildi: oyundaki seçim geçerlidir.
        local now = GetTime()
        if not languagesResentAt or now - languagesResentAt > 10 then
            languagesResentAt = now
            SendLanguages()
        end
    end
end

--------------------------------------------------------------------------------------------
-- Fork: recognised languages (per player and in the recent chat), reply language, on/off switch
--------------------------------------------------------------------------------------------
-- DB.active: the translator's main switch (chat button). Off: nothing is translated on its own,
--   neither incoming lines nor what you type; clicking a [DE] link still translates that line.
-- DB.players: name -> { language, level, time }. level 2 = reported by the desktop program with a
--   translation, 1 = clear guess of the built-in detector (Detect.lua). Whispers to a player whose
--   language is known are translated into it.
-- recent: languages seen in the chat during this session; they get a reply button next to the chat.
F.Detect = PolyglotChatTranslatorDetect
F.PLAYERS_MAX, F.RECENT_KEEP, F.RECENT_BUTTONS = 400, 1800, 4
local recent = {}

function F.Active() return DB ~= nil and DB.active ~= false end
TF.Active = F.Active

function F.PlayerKey(name)
    if type(name) ~= "string" or (type(issecretvalue) == "function" and issecretvalue(name)) then return nil end
    name = name:gsub("%-[^%-]+$", "")                 -- "Name-Realm" -> "Name"
    if name == "" then return nil end
    return name
end

-- The language a player last wrote in, or nil.
function TF.PlayerLanguage(name)
    local key = F.PlayerKey(name)
    local entry = key and DB and type(DB.players) == "table" and DB.players[key]
    if type(entry) ~= "table" or not TF.IsLanguage(entry[1]) then return nil end
    return entry[1]
end

-- Remembers that author wrote in language code. level: 2 = desktop program, 1 = clear built-in guess.
function F.NoteLanguage(author, code, level)
    if not (DB and TF.IsLanguage(code)) then return end
    if code == "ja" then F.WantJapanese() end
    local now = type(time) == "function" and time() or 0
    local key = F.PlayerKey(author)
    if key then
        if type(DB.players) ~= "table" then DB.players = {} end
        local old = DB.players[key]
        -- A guess does not replace what the desktop program reported a moment ago.
        if type(old) ~= "table" or level >= (old[2] or 0) or now - (old[3] or 0) > 600 then
            if old == nil then
                local count, oldestKey, oldestAt = 0, nil, nil
                for k, v in pairs(DB.players) do
                    count = count + 1
                    local at = type(v) == "table" and v[3] or 0
                    if not oldestAt or at < oldestAt then oldestKey, oldestAt = k, at end
                end
                if count >= F.PLAYERS_MAX and oldestKey then DB.players[oldestKey] = nil end
            end
            DB.players[key] = { code, level, now }
        end
    end
    if code ~= DB.offlineMy then
        local known = recent[code] ~= nil
        recent[code] = GetTime()
        if not known then Fire("settings") end       -- a new reply button appears
    end
end
TF.NoteLanguage = F.NoteLanguage

-- The language your messages go out in: the game language while "translate" is on, otherwise your own.
function TF.WriteLanguage()
    if not DB then return nil end
    return (F.Active() and DB.auto) and DB.offlineGame or DB.offlineMy
end

-- Reply buttons: your own language, English, then the languages seen in the chat (newest first).
function TF.ReplyLanguages()
    local list, seen = {}, {}
    local function add(code)
        if code and not seen[code] and TF.IsLanguage(code) then seen[code] = true; list[#list + 1] = code end
    end
    if not DB then return list end
    add(DB.offlineMy)
    add("en")
    local now, others = GetTime(), {}
    for code, at in pairs(recent) do
        if now - at <= F.RECENT_KEEP then others[#others + 1] = code else recent[code] = nil end
    end
    table.sort(others, function(a, b)
        if recent[a] ~= recent[b] then return recent[a] > recent[b] end
        return a < b
    end)
    local write = TF.WriteLanguage()
    if not seen[write] then add(write) end            -- the chosen language always keeps its button
    for i = 1, #others do
        if #list >= 2 + F.RECENT_BUTTONS then break end
        add(others[i])
    end
    return list
end

-- Chooses the language your messages go out in (reply button). Your own language = send as typed.
function TF.SetWriteLanguage(code)
    if not (DB and TF.IsLanguage(code)) then return false end
    if code == "ja" then F.WantJapanese() end
    DB.active = true
    if code == DB.offlineMy then
        TF.SetSetting("auto", false)
        return true
    end
    DB.auto = true
    if code ~= DB.offlineGame then return TF.SetLanguages(nil, code) end
    TF.SetSetting("auto", true)
    return true
end

function TF.SetActive(on)
    if not DB then return end
    TF.SetSetting("active", on and true or false)
end

local LOCALES = { trTR = "tr", deDE = "de", frFR = "fr", esES = "es", esMX = "es", itIT = "it", ptBR = "pt",
                  ptPT = "pt", ruRU = "ru", koKR = "ko", zhCN = "zh-CN", zhTW = "zh-TW" }
local function LocaleLanguage()
    local locale = type(GetLocale) == "function" and GetLocale() or ""
    return LOCALES[locale] or "en"
end

local function ReleaseReceiver()
    if pendingCount > 0 or F.grace then return end
    receiver:SetText("")
    receiver:ClearFocus()
    receiver:Hide()
end

-- why: yanıt gelmediyse nedeni; "nobridge" = köprü hiç yanıt vermedi (kullanıcıya zaten söylendi).
-- source: çevrilen mesajın dili (yeni köprü yanıtta yazar: "@ru"); bilinmiyorsa nil.
local function Resolve(id, result, why, source)
    local callback = pending[id]
    F.Log("answer id=%s %s source=%s why=%s%s", tostring(id), result and "text" or "none", tostring(source),
        tostring(why), callback and "" or " (nobody waits)")
    if not callback then return false end
    pending[id] = nil
    pendingCount = pendingCount - 1
    ReleaseReceiver()
    if why or source then callback(result, why, source) else callback(result) end
    return true
end

-- "[[TF:12]]çeviri", "[[TF:12:ru]]çeviri" ya da "[[TF:12L:tr>ru]]çeviri" biçimindeki yanıtı bekleyen isteğe
-- teslim eder ("L": eklenti iki dili de istedi; yeni köprü "kendi dilim>oyun dili" yazar, eskisi yalnızca
-- kendi dilimi). Kendi dilim gelen mesajlardaki etikette görünür ([RU] gibi).
-- Artık beklenmeyen bir isteğin yanıtı (yinelenen kareyi eski bir köprü ikinci kez çevirdiyse) yok
-- sayılır: yanıt olduğu için true döner, bekleyen başka istekler iptal edilmez.
-- Characters WoW's font shows as boxes (U+2011 and others), as in GAME_CHARS of app/translator.py.
-- The program replaces them itself; this is for an older program and for what is already in the memory.
F.GAME_CHARS = {
    ["\226\128\144"] = "-", ["\226\128\145"] = "-", ["\226\128\146"] = "-",   -- U+2010, U+2011, U+2012
    ["\226\136\146"] = "-",                                                    -- U+2212 minus sign
    ["\226\128\175"] = " ",                                                    -- U+202F narrow space
    ["\194\173"] = "", ["\226\128\139"] = "", ["\226\129\160"] = "", ["\239\187\191"] = "",   -- U+00AD, U+200B, U+2060, U+FEFF
}
for b = 130, 138 do F.GAME_CHARS["\226\128" .. string.char(b)] = " " end        -- U+2002 to U+200A

function F.GameText(s)
    return (s:gsub("[\194\226\239][\128-\191]+", F.GAME_CHARS))
end

local function HandleReturn(text)
    -- "@ru": mesajın köprünün algıladığı dili ("[[TF:12L:de>en@ru]]çeviri"); eski köprü yazmaz.
    local id, lang, game, source, flag, result =
        text:match("%[%[TF:(%d+)L?:?([%a%-]*)>?([%a%-]*)@?([%a%-]*)(:?s?)%]%](.*)$")
    if not id then return false end
    if lang ~= "" and DB then DB.bridgeMy = lang end
    if DB then ProgramLanguages(lang, game) end
    -- Fork: only this fork's desktop program writes "@..." (its answer to "[ping]" says "@fork"). An
    -- original program ignores the new frame with an explicit target language, so that frame is only
    -- used once the program is known to be the fork's (DB.bridgeFork).
    if DB then
        if source ~= "" then DB.bridgeFork = true elseif result == "ok" then DB.bridgeFork = false end
    end
    if source == "push" then                             -- fork: this program delivers translations itself
        F.pushSeen = true
        if DB then
            DB.pushProgram = true
            DB.programCancels = result == "ok cancel"    -- does it know F.KIND_CANCEL? (before: "ok")
        end
    end
    BridgeUp()
    Resolve(tonumber(id), F.GameText(result), nil, source == "wait" and "wait" or TF.LanguageCode(source))   -- fork: "@wait"
    return true
end

-- Gives up all waiting requests: the keyboard goes back to the game at once and the program is told not to
-- paste. Without that it would still press Ctrl+A and Ctrl+V, in the game or in what the player is typing.
-- (After TranslateForever 1.8.0.)
local function CancelAll(why)
    local ids, dropped = {}, {}
    for id in pairs(pending) do ids[#ids + 1] = id; dropped[id] = true end
    if #ids == 0 then return end
    for i = #queue, 1, -1 do
        if dropped[queue[i].owner or 0] then table.remove(queue, i) end
    end
    -- a frame of something else that is on the screen just now is not cut short
    local free = not bridge:IsShown() or dropped[F.showing or 0]
    SendToApp(F.KIND_CANCEL, table.concat(ids, "\n"), OUT_HOLD, free)
    F.Log("cancelled: %s (%s)", table.concat(ids, " "), tostring(why))
    for _, id in ipairs(ids) do Resolve(id, nil, why) end
end

-- Not asked for by the player: a fight starts or a text box is clicked. A program that is known not to
-- understand it would still paste, so with that one the box goes on waiting.
function F.CancelUnasked(why)
    if DB and DB.programCancels ~= false then CancelAll(why) end
end

-- What to tell the player about a request that was given up; nil if there was another reason.
function F.CancelNote(why)
    if why == "escape" then return T("Translation cancelled.") end
    local reason = (why == "combat" and T("savaştasınız")) or (why == "focus" and T("bir yazı kutusu açık"))
    return reason and T("Çeviri masaüstü penceresinde (") .. reason .. ")." or nil
end

-- Fork: push. The desktop program delivers a finished translation on its own: it presses a key combination
-- that is bound to a hidden button here (F.PUSH_KEY); the button gives the receiver box the keyboard and
-- shows a "ready" frame; the program sees the frame and pastes "[[TFP:<line>:<language>]]text" (several
-- in a row are possible); the box lets go of the keyboard at once. No Enter is sent, the keyboard is held
-- for a fraction of a second, and it works while the player moves. If a text box is open (the player is
-- typing) no "ready" frame is shown and the program tries again a little later.
F.PUSH_KEY, F.PUSH_MARK, F.PUSH_OPEN = "ALT-CTRL-SHIFT-F12", "[[TFP:", 0.8
F.pushOpen, F.pushSeen = false, false

function F.PushClose()
    if not F.pushOpen then return end
    F.pushOpen = false
    ReleaseReceiver()
    F.WimFocusBack()
end

function F.PushReady()
    if not DB or F.pushOpen then return end
    local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
    if IsSecret(focus) or (focus ~= nil and focus ~= receiver and not F.WimIdle(focus)) or pendingCount > 0 then
        F.Log("push: not now (a text box is open or an answer is awaited)")
        return
    end
    F.pushOpen = true
    F.wimBack = focus ~= nil and focus ~= receiver and focus or nil
    receiver:SetText("")
    receiver:Show()
    receiver:SetFocus()
    SendToApp(F.KIND_READY, "", nil, true)
    C_Timer.After(F.PUSH_OPEN, F.PushClose)             -- nothing pasted: give the keyboard back
end

-- One pushed text holds one or more "[[TFP:<line>:<what>]]text" parts. Returns true if it was one.
function F.HandlePush(text)
    local start = text:find(F.PUSH_MARK, 1, true)
    if not start then return false end
    F.PushClose()
    F.pushSeen = true
    if DB then DB.bridgeFork, DB.pushProgram = true, true end
    BridgeUp()
    text = text:sub(start)
    local position = 1
    while true do
        local from, to, line, what = text:find("%[%[TFP:(%d+):([%a%-]*)%]%]", position)
        if not from then break end
        local nextFrom = text:find(F.PUSH_MARK, to + 1, true)
        local body = F.GameText(text:sub(to + 1, (nextFrom or 0) - 1))
        position = nextFrom or (#text + 1)
        F.Log("push: line %s (%s)", line, what)
        if what ~= "hello" and F.PushArrived then F.PushArrived(tonumber(line), what, body) end
        if not nextFrom then break end
    end
    return true
end

receiver:SetScript("OnEnterPressed", Safe(function(self)
    local text = self:GetText()
    self:SetText("")
    if text == "" and (F.pushOpen or F.grace) then       -- the Enter after a text that was already taken
        F.grace = false
        if F.pushOpen then F.PushClose() else ReleaseReceiver() end
        return
    end
    if F.HandlePush(text) then return end
    if not HandleReturn(text) then CancelAll("escape") end      -- kullanıcı Enter'a bastı: beklemeyi bırak
end))
receiver:SetScript("OnEscapePressed", function()
    F.PushClose()
    CancelAll("escape")
end)
-- The player clicked a text box: the answer cannot reach the receiver box any more, and pasting it would
-- replace what is being typed. Looked at one frame later: the focus may have come back.
receiver:SetScript("OnEditFocusLost", function()
    C_Timer.After(0, function()
        if pendingCount > 0 and not receiver:HasFocus() then F.CancelUnasked("focus") end
    end)
end)
receiver:SetScript("OnTextChanged", Safe(function(self, userInput)
    if not userInput then return end                    -- klavyeden yazılan tek harfler yutulur
    local text = self:GetText()
    if text ~= "" and CharCount(text) <= 1 then self:SetText("") return end
    -- fork: a pushed translation needs no Enter; it is taken as soon as it is pasted
    if text:find(F.PUSH_MARK, 1, true) then
        self:SetText("")
        F.HandlePush(text)
    elseif text:find("%[%[TF:%d+[^%]]*%]%]") then
        -- An answer to a request is taken as it is pasted too, so the program need not press Enter (an
        -- Enter that came after the box let go of the keyboard opened the chat). An older program still
        -- sends one: the box keeps the keyboard for a moment to swallow it.
        self:SetText("")
        F.grace = true
        HandleReturn(text)
        C_Timer.After(0.25, function()
            if F.grace then
                F.grace = false
                ReleaseReceiver()
            end
        end)
    end
end))

-- Fork: own messages. The program used to press Enter to open the chat box before it typed a finished
-- translation, whatever the player was doing: a message the player was typing just then was cut off or
-- sent half written. Now it presses a second key (F.SEND_KEY) first. Only when no text box is in use
-- does the addon open the chat box and show a "ready" frame with "chat"; the program types after that
-- frame and tries again later otherwise.
F.SEND_KEY, F.SEND_FRESH = "ALT-CTRL-SHIFT-F11", 2.0
F.HOLD, F.HOLD_BEFORE, F.HOLD_MOST = 10, 5, 12      -- the wait grows by 10 s while the player types, 12 times

-- WIM can keep the keyboard in its text box after a whisper was sent (its setting for resting areas does).
-- The game runs no key bindings while a text box has the keyboard, so the program's keys never arrived: the
-- finished translation was not typed and the message came back untranslated. That box now passes the two keys
-- on itself. F.wimBox: the box the last whisper was typed in; F.wimBack: it gets the keyboard back.
function F.WimIdle(focus)
    if focus == nil or focus ~= F.wimBox then return false end
    local ok, typed = pcall(focus.GetText, focus)
    return ok and not IsSecret(typed) and not (type(typed) == "string" and typed:find("%S"))
end

function F.WimFocusBack()
    local box = F.wimBack
    F.wimBack = nil
    if not box or not (GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus() == nil) then return end
    if box.IsVisible and not box:IsVisible() then return end
    pcall(box.SetFocus, box)
end

F.wimHooks = {}
function F.WimKeys(box)
    if IsSecret(box) or type(box) ~= "table" or box == receiver or not box.HookScript then return end
    F.wimBox = box
    if F.wimHooks[box] then return end
    F.wimHooks[box] = true
    box:HookScript("OnKeyDown", Safe(function(_, key)
        if key ~= "F11" and key ~= "F12" then return end
        if not (IsControlKeyDown() and IsAltKeyDown() and IsShiftKeyDown()) then return end
        F.wimKeySeen = true
        if key == "F11" then F.SendReady() else F.PushReady() end
    end))
end

-- Should the box not hear the keys: an empty one lets go of the keyboard, like the chat box does after Enter.
F.WIM_LET_GO = 1.5
function F.WimLetGo(box)
    C_Timer.After(F.WIM_LET_GO, function()
        if F.wimKeySeen or not F.OwnPending() then return end
        if GetCurrentKeyBoardFocus() ~= box then return end
        if F.WimIdle(box) then
            F.Log("send: the empty WIM box lets go of the keyboard")
            box:ClearFocus()
        else
            F.WimLetGo(box)                             -- the next message is being typed: look again
        end
    end)
end

-- Is the player using a text box? An open chat box without text does not count.
function F.BoxBusy()
    local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
    if IsSecret(focus) then return true end
    if focus == nil or focus == receiver or F.WimIdle(focus) then return false end
    local active = (ChatFrameUtil and ChatFrameUtil.GetActiveWindow and ChatFrameUtil.GetActiveWindow())
        or (ChatEdit_GetActiveWindow and ChatEdit_GetActiveWindow())
    if focus ~= active or type(focus) ~= "table" then return true end
    local ok, typed = pcall(focus.GetText, focus)
    return not ok or IsSecret(typed) or (type(typed) == "string" and typed:find("%S") ~= nil)
end

function F.SendReady()
    if not DB then return end
    F.sendSeen = true                                   -- this program asks before it types
    DB.sendAsks = true                                  -- known after a /reload, too (F.Asks)
    if F.pushOpen or pendingCount > 0 or F.BoxBusy() then
        F.Log("send: not now (a text box is in use or an answer is awaited)")
        return
    end
    local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
    F.wimBack = focus ~= nil and focus == F.wimBox and focus or nil
    TF.PutInChat("", true)
    F.sendOpenAt = GetTime()
    SendToApp(F.KIND_READY, "chat", nil, true)
end

F.pushButton = CreateFrame("Button", "PolyglotChatTranslatorPush", UIParent)
F.pushButton:SetScript("OnClick", Safe(function() F.PushReady() end))
F.sendButton = CreateFrame("Button", "PolyglotChatTranslatorSend", UIParent)
F.sendButton:SetScript("OnClick", Safe(function() F.SendReady() end))
function F.BindPush()
    if F.pushBound or not SetOverrideBindingClick then return end
    if InCombatLockdown and InCombatLockdown() then return end       -- bound when the fight is over
    SetOverrideBindingClick(F.pushButton, true, F.PUSH_KEY, "PolyglotChatTranslatorPush")
    SetOverrideBindingClick(F.sendButton, true, F.SEND_KEY, "PolyglotChatTranslatorSend")
    F.pushBound = true
end

-- Çeviriyi oyuna geri almak şu an mümkün mü? (Klavye odağını kısa süre alıcı kutusu tutar.)
-- Olmuyorsa ikinci değer nedenini söyler; köprü az önce yanıt vermediyse üçüncü değer "down" olur.
local function CanReturn()
    if not (DB and DB.autosend) then return false, T("tuş gönderimi kapalı") end
    if InCombatLockdown and InCombatLockdown() then return false, T("savaştasınız") end   -- savaşta tuşları kilitleme
    if BridgeKnownDown() or DB.solo then return false, T("köprü az önce yanıt vermedi"), "down" end
    local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
    if IsSecret(focus) or (focus ~= nil and focus ~= receiver) then return false, T("bir yazı kutusu açık") end
    return true
end

-- Metni uygulamaya çevirtir; callback(çeviri) ya da zaman aşımında callback(nil) çağrılır.
-- target: "my" (kendi dilim), "game" (oyun dili) ya da "quest" (görev metni: kendi dilime; satır
-- sonları "<br>" olarak korunur, metin birkaç kareye bölünerek gönderilir). Kanal kullanılamıyorsa
-- false, neden ve (köprü az önce yanıt vermediyse) "down" döner.
function TF.Request(target, meta, text, callback)
    local ok, reason, code = CanReturn()
    if not ok then return false, reason, code end
    lastRequest = lastRequest % 9999 + 1
    local id = lastRequest
    pending[id] = callback
    pendingCount = pendingCount + 1
    local wait = RETURN_WAIT
    local wid = id .. LANGS_FLAG                     -- yeni köprü yanıtta iki dili de yazar
    if target == "quest" then
        local parts = SendLong(id, wid .. "\nquest\n" .. Utf8Cut(meta, 90) .. "\n" .. Utf8Cut(text, LONG_LIMIT))
        wait = LONG_WAIT + parts * FrameTime()
    else
        -- "my:lang": eski köprü bunu "my" gibi okur; yenisi yanıtta dilin kodunu da yazar.
        -- "to:da": açıkça yazılan hedef dil (oyun dilinden farklı bir dile çeviri; yeni köprü tanır).
        -- Fork: "my:auto" = automatic translation; the fork's program may answer "not ready yet" ("@wait")
        -- instead of making the player wait with the keyboard held. Older programs read it as "my".
        local wire = (target == "my" and "my:lang") or (target == "auto" and "my:auto") or target
        local rest = "\n" .. Utf8Cut(text, 255)
        meta = Utf8Cut(meta, 90)
        SendToApp(KIND_REQUEST, wid .. "\n" .. wire .. "\n" .. meta .. rest, OUT_HOLD, nil, id)
        -- Köprü kareyi kaçırdıysa (o an ekranın sol üstünü bir şey örttüyse) bir kez daha gösterilir:
        -- tek kaçan kare köprüyü bir dakikalığına "kapalı" saydırmasın. Köprü çeviriyi yapıştırmaya
        -- başladıysa (alıcıda yazı var) ya da alıcı odağı kaybettiyse yinelenmez. İşaretli kareyi
        -- köprü, ilkini zaten aldıysa atlar.
        C_Timer.After(RETRY_AT, function()
            if pending[id] ~= callback or not receiver:HasFocus() or receiver:GetText() ~= "" then return end
            SendToApp(KIND_REQUEST, wid .. "\n" .. wire .. "\n" .. RETRY_MARK .. meta .. rest, OUT_HOLD, nil, id)
        end)
    end
    receiver:Show()
    receiver:SetText("")
    receiver:SetFocus()
    C_Timer.After(wait, function()
        if pending[id] then
            -- Yanıt neden gelmedi? Alıcı kutusu odağı kaybettiyse ya da içinde yarım metin kaldıysa belli olur.
            local text = receiver:GetText()
            local focused = receiver:HasFocus()
            TF.returnDiag = T("alıcı odakta: ") .. (focused and T("evet") or T("hayır"))
                .. T(", alıcıdaki metin: ") .. (type(text) == "string" and #text or "?") .. T(" bayt")
            if target == "auto" then                    -- fork: an automatic fetch is simply tried again
                Resolve(id, nil, "late")                 -- later (the game may not have been in front);
                return                                   -- it does not mark the program as gone
            end
            BridgeDown()
            -- Alıcı kutusu odaktaydı ve boş kaldıysa köprü hiç yapıştırmadı: büyük olasılıkla çalışmıyor.
            local nobridge = focused and text == ""
            if nobridge then BridgeNotice() end
            Resolve(id, nil, nobridge and "nobridge" or nil)
        end
    end)
    return true
end

--------------------------------------------------------------------------------------------
-- Gelen mesajlar: kendi dilimin kodunu gösteren bağlantı ([TR], [RU]...)
--------------------------------------------------------------------------------------------
local LINK_TYPE = "tforever"
-- Bağlantı "tforever:<oturum>:<satır>" biçimindedir. Satır numaraları her oturumda baştan başlar; sohbet
-- geçmişini saklayan istemci ya da eklentiler eski satırları yeniden gösterince eski bağlantı yeni bir
-- mesajla karışmasın diye oturum numarası da yazılır. Başka oturumun satırı bellekte değildir: metni
-- sohbet penceresindeki satırın kendisinden okunur.
local SESSION = tostring(math.floor((type(time) == "function" and time() or 0) % 1000000))
local MARKER = " |cff5fb4d6|H" .. LINK_TYPE .. ":" .. SESSION .. ":%d|h[%s]|h|r"
TF.LinkSession = SESSION

-- Etikette görünen dil: çevirinin yapılacağı "kendi dilim" ([TR], [RU], [DE]...). Köprü kullanılıyorsa
-- köprünün dili (oyunda seçilen ya da köprünün son yanıtta bildirdiği); çevrimdışı çeviride "benim dilim".
-- Sohbette önceden yazılmış satırların etiketi değişmez: etiket satır gelirken metne eklenir.
local function MyTag()
    local code = DB and ((not OfflineAlways() and DB.bridgeMy) or DB.offlineMy) or "tr"
    return (code:match("^%a+") or "tr"):upper()
end
TF.MyTag = MyTag

-- Fork: the link after a line shows the language the line seems to be in: "[DE]" for a line in my
-- language, "[EN>DE]" for an English line (click translates), "[>DE]" when the language is not clear.
-- Before, it always showed my language, which read as "this line is German".
function F.LineTag(m)
    local mine = MyTag()
    local guess = m and m.guess
    if not guess then return ">" .. mine end
    local tag = (guess:match("^%a+") or ""):upper()
    if tag == "" then return ">" .. mine end
    if tag == mine then return mine end
    return tag .. ">" .. mine
end
local STORE_LIMIT = 300

local store, order = {}, {}

-- "(translated from Russian)": the grey note after a translation. code nil: language not known.
function F.FromNote(code, extra)
    local note = TF.IsLanguage(code) and T("translated from %s"):format(TF.LanguageName(code)) or T("translated")
    return extra and (note .. ", " .. extra) or note
end

function F.SameText(a, b)
    local function plain(text) return (text:gsub("[%s%p]+", " "):gsub("^ ", ""):gsub(" $", ""):gsub("[A-Z]", string.lower)) end
    return plain(a) == plain(b)
end

local function Remember(lineID, event, msg, author, channelName, foreign, zone)
    local kind = event:sub(10)                       -- "CHAT_MSG_" sonrası
    local label = LABELS[kind] or kind
    if kind == "CHANNEL" and type(channelName) == "string" and channelName ~= "" then
        label = channelName
    end
    store[lineID] = {
        label = Utf8Cut(Clean(label), 40),
        author = Utf8Cut(Clean(type(author) == "string" and author or ""), 40),
        text = Utf8Cut(Clean(msg), 255),
        foreign = foreign,
        kind = kind,
        channel = F.ChannelKey(kind, zone, channelName),
    }
    order[#order + 1] = lineID
    if #order > STORE_LIMIT then store[table.remove(order, 1)] = nil end
    return store[lineID]
end

-- Mesaj karakterin bilmediği bir oyun dilinde mi (karşı fraksiyonun Common ya da Orcish dili gibi)?
-- Öyleyse asıl sözcükler oyuna hiç gelmez, oyun yerine o dilin uydurma sözcüklerini gösterir
-- ("Aesire tiras majis..."); hiçbir servis bunu çeviremez. Döner: dilin adı ya da nil. Karakterin
-- bildiği diller, oyunun sohbet menüsündeki dil listesidir; liste henüz yoksa karar verilmez.
-- 0 numaralı dil (Universal) herkesçe anlaşılır.
local function UnknownLanguage(name, id)
    if type(name) ~= "string" or IsSecret(name) or name == "" then return nil end
    if IsSecret(id) or id == 0 or not (GetNumLanguages and GetLanguageByIndex) then return nil end
    local count = GetNumLanguages()
    if type(count) ~= "number" or count < 1 then return nil end
    for i = 1, count do
        local known, knownID = GetLanguageByIndex(i)
        if known == name or (type(id) == "number" and id > 0 and knownID == id) then return nil end
    end
    return name
end

-- Blizzard bu filtreyi yalnızca mesaj içeriği eklentilere açıkken çağırır.
local function MessageFilter(chatFrame, event, msg, author, ...)
    if not (DB and DB.marker) then return false end
    if type(msg) ~= "string" or msg == "" then return false end
    local language, channelName, languageID = select(1, ...), select(2, ...), select(8, ...)
    local lineID, guid = select(9, ...), select(10, ...)
    if type(lineID) ~= "number" or lineID <= 0 then return false end
    if guid ~= nil and guid == playerGUID then return false end
    if OnlyLinks(msg) then return false end           -- yalnızca bağlantı: çevrilecek metin yok
    if not store[lineID] then
        local m = Remember(lineID, event, msg, author, channelName, UnknownLanguage(language, languageID), (select(5, ...)))
        TF.AutoIncoming(lineID, m, chatFrame)
        F.Collect(m, guid)
    end
    return false, msg .. MARKER:format(lineID, F.LineTag(store[lineID])), author, ...
end

-- Gelen mesajın çevrimdışı çevirisini sohbete yazar.
local function ShowOffline(m, chatFrame)
    if not TF.Offline then return end
    local my = DB.offlineMy
    if not TF.Offline.IS_LANG[my] then
        Print(TF.LanguageName(my) .. T(" çevrimdışı sözlükte yok; gelen mesajlar yalnızca masaüstü programıyla çevrilir."))
        return
    end
    local guess, sure = nil, false
    if F.Detect then guess, sure = F.Detect.Language(m.text) end
    if guess and sure and guess ~= my and not TF.Offline.IS_LANG[guess] then
        -- The dictionary would call a Danish line "already your language": say what is really missing.
        Print(T("This message looks like %s. The offline dictionary does not know that language; it is translated only while the desktop program runs."):format(TF.LanguageName(guess)))
        return
    end
    local result, from, _, why, glosses, loose = TF.Offline.Incoming(m.text, my)
    if why == "same" and guess and sure and guess ~= my then why = "unknown" end
    local note = T("çevrimdışı")
    if result and not TF.Offline.Whole(loose) then
        -- Yarım çeviri yanlış anlaşılır: cümle yerine tanınan sözcüklerin anlamları gösterilir.
        local list = {}
        for _, pair in ipairs(glosses or {}) do list[#list + 1] = pair[1] .. " = " .. pair[2] end
        result = #list > 0 and table.concat(list, ", ") or nil
        note = T("çevrimdışı, sözcükler")
    end
    if not result then
        Print(why == "same" and T("Bu mesaj zaten sizin dilinizde görünüyor.")
            or T("Çevrimdışı sözlükte bu mesajın karşılığı yok."))
        return
    end
    result = Escape(result)
    Fire("translation", m, result)
    local target = (type(chatFrame) == "table" and chatFrame.AddMessage) and chatFrame or DEFAULT_CHAT_FRAME
    target:AddMessage("|cff5fb4d6[" .. my:upper() .. "]|r |cffffd100" .. Escape(m.author) .. ":|r " .. result
        .. " |cff999999(" .. note .. " " .. from:upper() .. ">" .. my:upper() .. ")|r")
end

-- Gelen mesajın (köprünün, bellekteki ya da sözlükteki) çevirisini sohbete yazar. note: "bellek",
-- "sözlük" gibi kısa not (gri, parantez içinde).
local function ShowResult(m, result, chatFrame, note)
    result = Escape(result)
    Fire("translation", m, result)
    -- Fork: with "own window" on, translations go to a window of their own (Window.lua), with time
    -- and channel, so fast chats are not flooded with late translations.
    if DB and DB.showWindow and TF.Window then
        local stamp = date and date("%H:%M") or ""
        local label = m.label and m.label ~= "" and ("[" .. Escape(m.label) .. "] ") or ""
        if TF.Window.Add("|cff999999" .. stamp .. "|r " .. label .. "|cffffd100" .. Escape(m.author) .. ":|r " .. result
                .. (note and (" |cff999999(" .. note .. ")|r") or "")) then
            return
        end
    end
    local target = (type(chatFrame) == "table" and chatFrame.AddMessage) and chatFrame or DEFAULT_CHAT_FRAME
    target:AddMessage("|cff5fb4d6[" .. MyTag() .. "]|r |cffffd100" .. Escape(m.author) .. ":|r " .. result
        .. (note and (" |cff999999(" .. note .. ")|r") or ""))
end

--------------------------------------------------------------------------------------------
-- Fork: foreign-language lines are translated on their own
--------------------------------------------------------------------------------------------
-- A line is translated without a click when the built-in guess (Detect.lua) says it is not in your
-- language, the main switch and "translate incoming" are on and the desktop program answered in this
-- session. One request runs at a time. Each answer comes back through the hidden receiver box, which
-- holds the keyboard for a moment; so nothing is asked while you type, move or wait for your own
-- translation (the line waits up to F.AUTO_KEEP seconds, after that its [DE] link is still there).
-- In combat incoming lines pause: they are kept (F.fightLines) and translated once the fight is over; with
-- "in combat: show in the desktop window" they are shown there instead. Own messages go on as always.
F.AUTO_KEEP, F.AUTO_MAX, F.AUTO_TICK = 90, 10, 1
F.PUSH_KEEP = 60                                         -- a pushed answer is awaited this long, then the fetch flow is over
F.PRE_WAIT, F.WAIT_AGAIN, F.AUTO_TRIES = 1.5, 2, 6          -- fork: seconds between translating ahead and fetching
F.AUTO_KINDS = {
    SAY = true, PARTY = true, PARTY_LEADER = true, RAID = true, RAID_LEADER = true, RAID_WARNING = true,
    INSTANCE_CHAT = true, INSTANCE_CHAT_LEADER = true, GUILD = true, OFFICER = true, WHISPER = true,
    BN_WHISPER = true,
}
F.PUBLIC_KINDS = { YELL = true, CHANNEL = true, EMOTE = true }     -- not translated on their own unless chosen

-- The channels to choose from in the window, in its order. DB.channels holds what the player has chosen; a
-- channel that was never touched follows the default: public ones (true here) like DB.autoInPublic, others on.
F.CHANNELS = { "whisper", "party", "raid", "guild", "say", "yell", "trade", "general", "lfg", "emote", "other" }
F.PUBLIC_CHANNELS = { yell = true, trade = true, general = true, lfg = true, emote = true, other = true }
F.CHANNEL_OF_KIND = {
    SAY = "say", YELL = "yell", EMOTE = "emote", WHISPER = "whisper", BN_WHISPER = "whisper",
    PARTY = "party", PARTY_LEADER = "party", INSTANCE_CHAT = "party", INSTANCE_CHAT_LEADER = "party",
    RAID = "raid", RAID_LEADER = "raid", RAID_WARNING = "raid", GUILD = "guild", OFFICER = "guild",
}
-- Numbered channels: the game's own number is the same in every client language; the name is for clients
-- that do not give one.
F.CHANNEL_OF_ZONE = { [1] = "general", [2] = "trade", [24] = "lfg", [26] = "lfg" }
F.CHANNEL_OF_NAME = {
    { "general", "general" }, { "allgemein", "general" }, { "trade", "trade" }, { "handel", "trade" },
    { "lookingforgroup", "lfg" }, { "suchenachgruppe", "lfg" }, { "lfg", "lfg" },
}
function F.ChannelKey(kind, zone, name)
    if kind ~= "CHANNEL" then return F.CHANNEL_OF_KIND[kind] end
    if type(zone) == "number" and not IsSecret(zone) and F.CHANNEL_OF_ZONE[zone] then return F.CHANNEL_OF_ZONE[zone] end
    if type(name) == "string" and not IsSecret(name) then
        local plain = name:gsub("^%d+%.%s*", ""):gsub("[A-Z]", string.lower)
        for _, entry in ipairs(F.CHANNEL_OF_NAME) do
            if plain:sub(1, #entry[1]) == entry[1] then return entry[2] end
        end
    end
    return "other"
end
function F.ChannelOn(key)
    if not (DB and key) then return false end
    local chosen
    if type(DB.channels) == "table" then chosen = DB.channels[key] end
    if type(chosen) == "boolean" then return chosen end
    return not F.PUBLIC_CHANNELS[key] or DB.autoInPublic == true
end
function F.SetChannel(key, on)
    if type(DB.channels) ~= "table" then DB.channels = {} end
    DB.channels[key] = on and true or false
    Fire("settings")
end
F.autoQueue, F.autoBusy, F.autoTimer, F.autoSame = {}, false, false, {}
F.autoSameCount = 0

F.FIGHT_MAX, F.FIGHT_TICK = 30, 1                        -- lines kept in a fight; seconds between them afterwards
F.fightLines, F.fightTimer = {}, false

function F.InFight()
    return InCombatLockdown and InCombatLockdown() and true or false
end

function F.HoldLine(lineID)
    if #F.fightLines >= F.FIGHT_MAX then table.remove(F.fightLines, 1) end   -- the oldest keeps its link
    F.fightLines[#F.fightLines + 1] = lineID
end

-- After the fight: one line after the other, so the program is not flooded. A new fight pauses the rest.
function F.ReleaseLines()
    if F.fightTimer or #F.fightLines == 0 then return end
    F.fightTimer = true
    C_Timer.After(F.FIGHT_TICK, Safe(function()
        F.fightTimer = false
        if F.InFight() then return end
        local lineID = table.remove(F.fightLines, 1)
        if lineID and store[lineID] and F.Active() and DB.autoIn then F.AutoSend(lineID, store[lineID]) end
        F.ReleaseLines()
    end))
end

function F.AutoLater()
    if F.autoTimer then return end
    F.autoTimer = true
    C_Timer.After(F.AUTO_TICK, function()
        F.autoTimer = false
        F.PumpAuto()
    end)
end

-- Fork: in some places (instances, combat) the client hands out the speed as a "secret" value that may
-- not be compared; comparing it raised an error that stopped every later automatic translation. Then
-- IsPlayerMoving is asked instead, and if that is secret too the player counts as standing.
function F.Moving()
    if type(GetUnitSpeed) == "function" then
        local ok, speed = pcall(GetUnitSpeed, "player")
        if ok and type(speed) == "number" and not IsSecret(speed) then
            local fine, moving = pcall(function() return speed > 0 end)
            if fine then return moving end
        end
    end
    if type(IsPlayerMoving) == "function" then
        local ok, moving = pcall(IsPlayerMoving)
        if ok and not IsSecret(moving) and type(moving) == "boolean" then return moving end
    end
    return false
end

-- Fork: lines are only fetched once the desktop program answered in this session. The single ask after
-- login was skipped when the player was moving, and then nothing was translated at all. Now the program
-- is asked whenever a line waits and it has not answered yet (at most every PING_EVERY seconds; not while
-- moving, typing or fighting; not while it is known to be closed).
F.PING_EVERY = 10
F.LOOK_EVERY = 300                                       -- on its own: seconds between two looks for a program
function F.EnsurePing()
    if TF.BridgeAlive() or BridgeKnownDown() or OfflineAlways() then return end
    if F.lastPing and GetTime() - F.lastPing < F.PING_EVERY then return end
    if TF.ChatPending() or F.Moving() or (InCombatLockdown and InCombatLockdown()) then return end
    F.lastPing = GetTime()
    F.Log("ping: asking whether the program runs")
    TF.Request("my", "[ping]", "ping", function(result)
        if result then F.PumpAuto() end
    end)
end

-- Fork: a line translated on its own by the built-in dictionary. The whole line if all of it is known; else
-- the meaning of the known words, if they are at least two and half of the line. Otherwise the line keeps
-- its link and nothing is written.
F.WORDS_SHARE = 0.5
function F.ShowDictionary(m)
    local Offline, my = TF.Offline, DB.offlineMy
    if not (Offline and Offline.IS_LANG[my]) then return end
    if m.guess and m.sure and not Offline.IS_LANG[m.guess] then return F.LogDictionary("unknown language", m.guess, m.text) end
    local result, from, coverage, why, glosses, loose = Offline.Incoming(m.text, my, m.sure and m.guess or nil)
    if why == "same" or from == my or (result and F.SameText(result, m.text)) then return end
    if result and Offline.Whole(loose) then
        F.LogDictionary("whole", from, m.text, result)
        ShowResult(m, result, m.frame, F.FromNote(from, T("sözlük")))
        return
    end
    local list = {}
    for _, pair in ipairs(result and glosses or {}) do list[#list + 1] = pair[1] .. " = " .. pair[2] end
    local words = #list >= 2 and (coverage or 0) >= F.WORDS_SHARE
    F.LogDictionary(words and "words" or "nothing", from, m.text, table.concat(list, ", "))
    if words then ShowResult(m, table.concat(list, ", "), m.frame, F.FromNote(from, T("only known words"))) end
end

function F.PumpAuto()
    while not F.autoBusy and #F.autoQueue > 0 do
        local entry = F.autoQueue[1]
        local m = store[entry.line]
        if not m or GetTime() - entry.at > F.AUTO_KEEP or not (F.Active() and DB.autoIn) then
            table.remove(F.autoQueue, 1)
        else
            local known = MemoryGet("in", m.text)
            local note = known and T("bellek")
            if not known then
                known = PhraseToMine(m.text)
                note = known and T("sözlük")
                if known then F.LogDictionary("whole", m.guess, m.text, known) end
            end
            if known then
                table.remove(F.autoQueue, 1)
                ShowResult(m, known, m.frame, F.FromNote(m.guess, note))
            elseif entry.sent and F.pushSeen then
                -- fork: the program pushes the answer; nothing is fetched and no keyboard is taken
                if GetTime() - entry.at > F.PUSH_KEEP then
                    table.remove(F.autoQueue, 1)
                else
                    F.AutoLater()
                    return
                end
            elseif not TF.BridgeAlive() then
                if BridgeKnownDown() or OfflineAlways() then
                    table.remove(F.autoQueue, 1)           -- no desktop program: the dictionary, as far as it goes
                    F.ShowDictionary(m)
                else
                    F.EnsurePing()                         -- not heard from it yet: ask, the line waits
                    F.AutoLater()
                    return
                end
            elseif F.InFight() then
                table.remove(F.autoQueue, 1)
                if DB.autoInCombat then
                    SendToApp(KIND_INCOMING, m.label .. "\n" .. m.author .. "\n" .. m.text)
                else
                    F.HoldLine(entry.line)
                end
            elseif TF.ChatPending() or F.Moving() or (entry.ready and GetTime() < entry.ready) then
                local why = TF.ChatPending() and "typing" or F.Moving() and "moving" or "not ready yet"
                if entry.why ~= why then
                    entry.why = why
                    F.Log("auto: waits (%s): %s", why, Utf8Cut(m.text, 40))
                end
                F.AutoLater()
                return
            else
                local sent = TF.Request("auto", "[" .. m.label .. "] " .. m.author, m.text, function(result, _, source)
                    F.autoBusy = false
                    -- fork: still translating, or the answer did not come through (the game was not in
                    -- front): fetch again shortly; the program answers from its cache then
                    entry.tries = (entry.tries or 0) + 1
                    F.Log("auto: try %d -> %s, source %s", entry.tries, result and "text" or "nothing", tostring(source))
                    if (source == "wait" or not result) and entry.tries < F.AUTO_TRIES then
                        entry.ready = GetTime() + F.WAIT_AGAIN
                        table.insert(F.autoQueue, 1, entry)
                        F.AutoLater()
                        return
                    end
                    if source == "wait" then result = nil end
                    if result then
                        if source then
                            F.NoteLanguage(m.author, source, 2)
                        elseif m.guess and m.sure then
                            F.NoteLanguage(m.author, m.guess, 1)
                        end
                        if source == DB.offlineMy or F.SameText(result, m.text) then
                            if F.autoSameCount > 300 then F.autoSame, F.autoSameCount = {}, 0 end
                            if not F.autoSame[m.text] then F.autoSame[m.text] = true; F.autoSameCount = F.autoSameCount + 1 end
                        else
                            MemoryPut("in", m.text, result)
                            ShowResult(m, result, m.frame, F.FromNote(source or m.guess))
                        end
                    end
                    F.PumpAuto()
                end)
                if not sent then                         -- a text box is open: try again in a moment
                    F.AutoLater()
                    return
                end
                table.remove(F.autoQueue, 1)
                F.autoBusy = true
            end
        end
    end
end

-- Fork: a pushed translation for the remembered line. what: the detected language, or "same" (the line
-- is in my language after all).
function F.PushArrived(lineID, what, result)
    for i, entry in ipairs(F.autoQueue) do
        if entry.line == lineID then table.remove(F.autoQueue, i) break end
    end
    local m = store[lineID]
    if not m or not result or result == "" then return end
    local source = TF.LanguageCode(what)
    if source then F.NoteLanguage(m.author, source, 2) end
    if what == "same" or source == DB.offlineMy or F.SameText(result, m.text) then
        if F.autoSameCount > 300 then F.autoSame, F.autoSameCount = {}, 0 end
        if not F.autoSame[m.text] then F.autoSame[m.text] = true; F.autoSameCount = F.autoSameCount + 1 end
        return
    end
    if not (F.Active() and DB.autoIn) then return end
    MemoryPut("in", m.text, result)
    ShowResult(m, result, m.frame, F.FromNote(source or m.guess))
end

-- Announcements other addons write into the chat, often in two languages at once. They start with the
-- addon's name: not translated on their own and no hint at the sender's language. The link stays.
-- To add one, put the start of its messages here in lower case, as its own code writes it. Not every
-- "[...]" counts: "[LFM]" or an item name at the start is a normal message.
F.ADDON_TAGS = {
    "[healer alerts]", "[healer protection]", "[brimful]",                     -- healers
    "<dbm>", "[bigwigs]", "[littlewigs]",                                      -- boss fights
    "details!", "skada:", "recount -",                                         -- damage meters
    "questie:", "questie :", "gargul :",                                       -- quests, loot
    "[worldbuffs]", "[novaworldbuffs]", "[nit]",
}

function F.AddonLine(text)
    local start = text:gsub("^%s+", "")
    local count = 1
    while count > 0 do start, count = start:gsub("^{[^}]*}%s*", "") end        -- raid markers: "{rt1} Questie: "
    start = start:lower()
    for _, tag in ipairs(F.ADDON_TAGS) do
        if start:sub(1, #tag) == tag then return true end
    end
    return false
end

-- Called once for each new chat line (MessageFilter). m: the remembered line.
function TF.AutoIncoming(lineID, m, chatFrame)
    if not (DB and m and F.Detect) or m.foreign then return end
    if F.AddonLine(m.text) then
        F.Log("line from %s: message of an addon, left alone (%s)", tostring(m.author), Utf8Cut(m.text, 40))
        return
    end
    local lang, sure, words = F.Detect.Language(m.text)
    -- A single word shared with my language is no proof ("im running" has the German "im"): the line
    -- counts as unknown, is not tagged as my language, and the program decides.
    if lang == DB.offlineMy and not sure then lang = nil end
    m.guess, m.sure = lang, sure
    m.frame = (type(chatFrame) == "table" and chatFrame.AddMessage) and chatFrame or nil
    if lang and sure then F.NoteLanguage(m.author, lang, 1) end
    local function skip(why)
        F.Log("line %s from %s, guess %s%s: %s (%s)", tostring(m.kind), tostring(m.author), tostring(lang),
            sure and " sure" or "", why, Utf8Cut(m.text, 40))
    end
    if not (F.Active() and DB.autoIn) then return skip("automatic translation off") end
    if not ((F.AUTO_KINDS[m.kind] or F.PUBLIC_KINDS[m.kind]) and F.ChannelOn(m.channel or F.ChannelKey(m.kind, nil, m.label))) then return skip("channel not chosen") end
    if lang == DB.offlineMy then return skip("my language") end
    if lang == "en" and not DB.autoInEnglish then return skip("English is off") end
    -- Short lines: the language the author wrote before counts too ("ty all" from someone who writes
    -- English). Game jargon alone ("gz", "inv") has no words left and is never sent.
    local known = TF.PlayerLanguage(m.author)
    local foreignAuthor = known and known ~= DB.offlineMy and (known ~= "en" or DB.autoInEnglish)
    if known == DB.offlineMy and not (lang and sure) then return skip("author writes my language") end
    if words < 1 then return skip("no words") end
    if not lang and words < 2 and not foreignAuthor then return skip("too short, unknown") end
    if F.autoSame[m.text] then return skip("program said: my language") end
    if F.InFight() and (OfflineAlways() or not DB.autoInCombat) then
        F.HoldLine(lineID)
        return skip("in combat, translated afterwards")
    end
    -- Fork: a program started only now is noticed by a picture in the corner, without the keyboard.
    if F.Standalone() and GetTime() - (F.lookedAt or 0) > F.LOOK_EVERY then
        F.lookedAt = GetTime()
        SendToApp(KIND_PING, "ping")
    end
    skip("queued" .. (TF.BridgeAlive() and "" or ", program not heard from yet"))
    F.AutoSend(lineID, m)
end

function F.AutoSend(lineID, m)
    if #F.autoQueue >= F.AUTO_MAX then table.remove(F.autoQueue, 1) end
    local entry = { line = lineID, at = GetTime() }
    F.autoQueue[#F.autoQueue + 1] = entry
    -- Fork: the program translates ahead (its own frame kind; an original program skips it) while the game
    -- keeps the keyboard. The answer is fetched later, when the player stands still, from the program's cache.
    -- The frame starts with the line's number, so the program can deliver the translation on its own
    -- (push, see F.HandlePush) as soon as it is ready, also while the player moves or fights.
    if not MemoryGet("in", m.text) and not PhraseToMine(m.text) and not OfflineAlways() then
        SendToApp(F.KIND_PREFETCH, lineID .. "|" .. Utf8Cut("[" .. m.label .. "] " .. m.author, 90) .. "\n" .. Utf8Cut(m.text, 255))
        entry.ready = GetTime() + F.PRE_WAIT
        entry.sent = true
        if F.pushSeen then                               -- the program delivers: nothing to fetch, nothing waits
            table.remove(F.autoQueue)
            F.Log("auto: sent, the program delivers (%s)", Utf8Cut(m.text, 40))
        end
    end
    F.PumpAuto()
end

-- Sohbet satırından mesaj: yazanın adı oyuncu bağlantısından, metin ondan sonraki ": " işaretinden
-- sonrası (sondaki dil bağlantısı çıkarılır). Kanal türü oyuncu bağlantısında yazar.
local function ParseChatLine(line)
    line = line:gsub("%s*|c%x%x%x%x%x%x%x%x|H" .. LINK_TYPE .. ":[%d:]+|h.-|h|r", "")
    local _, stop, data, shown = line:find("|H%a*player:([^|]*)|h(.-)|h")
    local body = line:sub((stop or 0) + 1):match("^.-:%s(.*)$")
    if not body or not body:find("%S") then return nil end
    local kind = data and data:match("^[^:]*:[^:]*:([%u_]+)")
    local author = shown and Clean(shown):gsub("^%[(.*)%]$", "%1") or ""
    return {
        label = Utf8Cut(LABELS[kind] or T("Sohbet"), 40),
        author = Utf8Cut(author, 40),
        text = Utf8Cut(Clean(body), 255),
    }
end

local function FromChatLine(chatFrame, needle)
    local frames = {}
    if type(chatFrame) == "table" then frames[1] = chatFrame end
    for i = 1, NUM_CHAT_WINDOWS or 10 do
        local f = _G["ChatFrame" .. i]
        if type(f) == "table" and f ~= chatFrame then frames[#frames + 1] = f end
    end
    for _, f in ipairs(frames) do
        if type(f.GetNumMessages) == "function" and type(f.GetMessageInfo) == "function" then
            local ok, count = pcall(f.GetNumMessages, f)
            for i = (ok and tonumber(count) or 0), 1, -1 do
                local found, line = pcall(f.GetMessageInfo, f, i)
                if found and type(line) == "string" and not IsSecret(line) and line:find(needle, 1, true) then
                    return ParseChatLine(line)
                end
            end
        end
    end
end

local function OnLinkClicked(link, chatFrame)
    link = tostring(link)
    local session, lineID = link:match("^" .. LINK_TYPE .. ":(%d+):(%d+)")
    if not session then lineID = link:match("^" .. LINK_TYPE .. ":(%d+)") end   -- önceki sürümün bağlantısı
    lineID = tonumber(lineID)
    if not lineID then return false end
    local m = (session == nil or session == SESSION) and store[lineID] or nil
    if not m then m = FromChatLine(chatFrame, "|H" .. link .. "|h") end
    if not m then
        Print(T("Bu mesaj artık bellekte değil."))
        return true
    end
    if m.foreign then                                -- bilinmeyen oyun dili: çevrilecek asıl yazı yok
        Print(T("Bu mesaj ") .. Escape(m.foreign)
            .. T(" dilinde. Karakteriniz bu dili bilmediği için oyun asıl yazıyı göstermiyor; çevrilemez."))
        return true
    end
    Fire("original", m)
    if OfflineAlways() then
        ShowOffline(m, chatFrame)
        return true
    end
    -- Daha önce çevrilmiş mesaj ya da sözlük cümlesi: servise sorulmaz
    local known = MemoryGet("in", m.text)
    if known then
        ShowResult(m, known, chatFrame, T("bellek"))
        return true
    end
    known = PhraseToMine(m.text)
    if known then
        ShowResult(m, known, chatFrame, T("sözlük"))
        return true
    end

    local sent, reason, code = TF.Request("my", "[" .. m.label .. "] " .. m.author, m.text, function(result, why, source)
        if not result then
            if why == "nobridge" then        -- köprü hiç yok (bu söylendi): sözlükle çevrilir
                ShowOffline(m, chatFrame)
            else
                Print(F.CancelNote(why)
                    or T("Çeviri oyuna ulaşmadı. Masaüstü köprüsü açık mı? (Çeviri orada görünüyor olabilir.)"))
            end
            return
        end
        MemoryPut("in", m.text, result)
        if source then F.NoteLanguage(m.author, source, 2) end
        ShowResult(m, result, chatFrame, source and F.FromNote(source) or nil)
    end)
    if not sent then
        -- Geri dönüş kanalı şu an kullanılamıyor: çeviri masaüstü penceresinde gösterilir.
        SendToApp(KIND_INCOMING, m.label .. "\n" .. m.author .. "\n" .. m.text)
        if code == "down" then                   -- köprü az önce yanıt vermedi: sözlükle çevrilir
            ShowOffline(m, chatFrame)
            BridgeNotice()
        else
            Print(T("Çeviri masaüstü penceresinde (") .. reason .. ").")
        end
    end
    return true
end

-- Fork: a line as if it had just arrived (tests, and "/pct hear" when trying the dictionary).
function F.HearLine(lineID, m)
    store[lineID] = m
    TF.AutoIncoming(lineID, m, DEFAULT_CHAT_FRAME)
end

local FILTER_EVENTS = {
    "SAY", "YELL", "EMOTE", "WHISPER", "BN_WHISPER", "PARTY", "PARTY_LEADER", "RAID", "RAID_LEADER",
    "RAID_WARNING", "INSTANCE_CHAT", "INSTANCE_CHAT_LEADER", "GUILD", "OFFICER", "CHANNEL",
}

-- Battleground maçında, boss savaşında ve Mythic+ zindanında oyun sohbet mesajlarını eklentilerden
-- gizler (C_ChatInfo.InChatMessagingLockdown: mesajın yazısı "gizli değer" olur). Blizzard o sürede
-- eklentinin sohbet filtresini hiç çağırmaz; gelen mesajlarda dil bağlantısı olmaz, mesaj okunamaz ve
-- çevrilemez. Oyuncu eklentinin bozulduğunu sanmasın diye böyle ilk mesaj geldiğinde oturumda bir kez
-- açıklanır. Olay yalnızca mesajın geldiğini bildirmek için dinlenir; gizli yazıya dokunulmaz.
local function WatchHiddenChat()
    local told = false
    local watch = CreateFrame("Frame")
    for _, name in ipairs(FILTER_EVENTS) do watch:RegisterEvent("CHAT_MSG_" .. name) end
    watch:SetScript("OnEvent", Safe(function(self, _, msg)
        if told or not IsSecret(msg) or not (DB and DB.marker) then return end
        told = true
        self:UnregisterAllEvents()
        Print(T("Oyun şu an sohbet yazılarını eklentilerden gizliyor (battleground maçı ya da boss savaşı gibi). Bu sürede gelen mesajlarda ")
            .. "[" .. MyTag() .. "]" .. T(" bağlantısı olmaz ve mesajlar çevrilemez; maç ya da savaş bitince yeniden çalışır."))
    end))
end

local function SetupIncoming()
    local addFilter = (ChatFrameUtil and ChatFrameUtil.AddMessageEventFilter) or ChatFrame_AddMessageEventFilter
    if addFilter then
        local filter = Safe(MessageFilter, false)
        for _, name in ipairs(FILTER_EVENTS) do addFilter("CHAT_MSG_" .. name, filter) end
    end
    if type(issecretvalue) == "function" then WatchHiddenChat() end     -- Classic Era'da bu kısıtlama yok

    if LinkUtil and LinkUtil.RegisterLinkHandler then
        if not LinkUtil.IsLinkHandlerRegistered(LINK_TYPE) then
            LinkUtil.RegisterLinkHandler(LINK_TYPE, Safe(function(link, _, _, context)
                OnLinkClicked(link, type(context) == "table" and context.frame or nil)
            end))
        end
    elseif hooksecurefunc then
        hooksecurefunc("SetItemRef", function(link, _, _, chatFrame) OnLinkClicked(link, chatFrame) end)
    end
end

--------------------------------------------------------------------------------------------
-- Giden mesajlar: gönderilmeden yakala
--------------------------------------------------------------------------------------------
-- Eklentiler sohbete kendileri mesaj gönderemez (C_ChatInfo.AreOutgoingAddonChatMessagesRestricted).
-- Bu yüzden çeviriyi köprü yazar: Enter ile sohbet kutusunu açar, "/1 Hello" gibi kanal önekiyle
-- yapıştırır ve Enter'a basar. Kanalı oyunun kendi komut ayrıştırıcısı seçer.
local TRANSLATABLE = {
    SAY = true, YELL = true, EMOTE = true, WHISPER = true, BN_WHISPER = true, PARTY = true, RAID = true,
    RAID_WARNING = true, INSTANCE_CHAT = true, GUILD = true, OFFICER = true, CHANNEL = true,
}
local SLASH = {
    SAY = "/s", YELL = "/y", EMOTE = "/e", PARTY = "/p", RAID = "/raid", RAID_WARNING = "/rw",
    INSTANCE_CHAT = "/i", GUILD = "/g", OFFICER = "/o",
}

local passUntil         -- bu ana kadar gönderilen ilk mesaj beklenen çeviridir: dokunulmaz
function F.OwnPending() return passUntil ~= nil end
-- Does the program ask before it types? After a /reload its key has not been heard yet: while the player types
-- in a text box it cannot arrive, and the program was taken for not running.
function F.Asks() return F.sendSeen or (F.pushBound and DB.sendAsks) or false end
local passSource        -- köprüye çevirmesi için gönderilen mesaj (gelen çeviriyle belleğe yazılır)
local passText, passTextUntil   -- köprünün yazacağı hazır mesaj: birebir eşleşirse dokunulmaz
local pasteBox          -- "Sohbete yaz" ile doldurulan kutu: içindeki mesaj dokunulmadan gider
local hintShown

-- Köprünün sohbete yazacağı bir çeviri ya da hazır mesaj bekleniyor. O sırada kendiliğinden istek gönderilmez:
-- alıcı kutusu klavye odağını alırsa köprünün Enter'ı sohbet yerine ona gider.
function TF.ChatPending()
    return passUntil ~= nil or passText ~= nil
end
-- Köprü çeviriyi yazarken (Enter, yapıştır, Enter) kullanıcı da Enter'a basarsa kutu erken kapanır ve
-- çeviri gitmez. Bekleme sırasında kutu açılıp kapandıysa (gönderimden sonraki ilk kapanış sayılmaz)
-- köprü çalışıyordur: "yanıt vermiyor" denmez, mesaj kutuya geri konur.
local passSentAt, passTouched
F.ALIVE_LATELY = 120            -- fork: heard from this long before a message was sent: the program runs
local TOUCH_AFTER = 0.2         -- gönderimin kendi kapanışından sonraki kapanışlar sayılır (sn)

-- Kutunun kanalını seçen komut: "/p", "/1", "/w İsim". Bilinmiyorsa nil.
local function ChannelPrefix(box, chatType)
    if SLASH[chatType] then return SLASH[chatType] end
    if chatType == "WHISPER" then
        local name = box:GetAttribute("tellTarget")
        if IsSecret(name) or type(name) ~= "string" or name == "" then return nil end
        return (name:find(" ", 1, true) and "/cw " or "/w ") .. name     -- Forever'da iki kelimelik adlar /cw ister
    elseif chatType == "CHANNEL" then
        local id = GetChannelName(box:GetAttribute("channelTarget") or 0)
        if type(id) == "number" and id > 0 then return "/" .. id end
    end
    return nil
end

-- Blizzard bu bildirimi, komutlar işlendikten sonra ve metin okunmadan hemen önce yollar;
-- kutuyu boşaltmak gönderimi iptal eder.
-- Çevrimdışı gönderim beklemesizdir: çeviri cümle olarak kullanılabiliyorsa (Offline.Whole) mesaj
-- çevirisiyle, değilse yazıldığı gibi gider (yarım yamalak bir karışım gönderilmez).
local function OfflineSendable(text)
    local result, coverage, _, _, loose = OfflineToGame(text)
    if result and coverage >= OUTGOING_FULL and TF.Offline.Whole(loose) then return result end
    return nil
end

-- Çevrilemeyen mesaj yazıldığı gibi gider ve bildirilir ki kendi dilinizde gittiği fark edilsin.
-- Tanınmayan sözcüğü olmayan (yalnızca ad, sayı, bağlantı) ya da zaten oyun dilinde yazılmış
-- mesaj bildirilmez.
local alwaysHintShown              -- "her zaman çevrimdışı" hatırlatması oturumda bir kez
-- Fork: target: the whisper recipient's language; prefix: the channel, for "read first, then send".
local function OfflineSend(box, text, target, prefix)
    local IS_LANG = TF.Offline.IS_LANG
    target = target or DB.offlineGame
    local missing = (not IS_LANG[DB.offlineMy] and DB.offlineMy) or (not IS_LANG[target] and target)
    if missing then                                   -- sözlük o dili bilmiyor: yazıldığı gibi gider
        Print(TF.LanguageName(missing) .. T(" çevrimdışı sözlükte yok; mesajınız yazıldığı gibi gönderildi."))
        return
    end
    local from = F.OwnSource(text, target)
    if from == target then return end                 -- Fork: already in that language, goes out as typed
    local result, coverage, _, unknown, loose = TF.Offline.Translate(text, from, target)
    if result and coverage >= OUTGOING_FULL and TF.Offline.Whole(loose) then
        F.LogDictionary("own", target, text, result)
        if F.ReviewWanted() and prefix then F.Review(box, prefix, result) return end
        box:SetText(result)                           -- oyun kutudakini gönderir
    elseif (unknown or 0) > 0 and TF.Offline.Detect(text, DB.offlineMy) ~= target then
        F.LogDictionary("own, not known", target, text, result)
        Print(T("Çevrimdışı sözlükte karşılığı yok; mesajınız yazıldığı gibi gönderildi."))
        if F.Standalone() and not alwaysHintShown then
            alwaysHintShown = true
            Print(T("Short, simple sentences work best. The free Windows program translates any sentence: ") .. DOWNLOAD_URL)
        elseif OfflineAlways() and not alwaysHintShown then  -- masaüstü programı açıkken neden kullanılmadığı
            alwaysHintShown = true
            Print(T("\"Her zaman çevrimdışı çevir\" açık, masaüstü programı kullanılmıyor. Kapatmak için: /tf offline"))
        end
    end
end

-- Açık ve boş sohbet kutusunu kapatır: köprü yazmaya Enter ile kutuyu açarak başlar, kutu açıksa o
-- Enter onu kapatırdı. Kutuda yazı varsa false döner (kullanıcı yeni bir mesaj yazıyordur).
local function CloseEmptyChatBox()
    local active = (ChatFrameUtil and ChatFrameUtil.GetActiveWindow and ChatFrameUtil.GetActiveWindow())
        or (ChatEdit_GetActiveWindow and ChatEdit_GetActiveWindow())
    if type(active) ~= "table" then return true end
    local ok, typed = pcall(active.GetText, active)
    if not ok or IsSecret(typed) or (type(typed) == "string" and typed:find("%S")) then return false end
    local deactivate = (ChatFrameUtil and ChatFrameUtil.DeactivateChat) or ChatEdit_DeactivateChat
    if deactivate then pcall(deactivate, active) end
    return true
end

-- Giden mesajı köprüye yollar ve köprünün çeviriyi sohbete yazmasını bekler. again: köprü yazarken
-- araya Enter girip mesaj gitmezse bir kez kendiliğinden yeniden yollanır.
-- target: language other than the game language (the whisper recipient's): it is written in the frame.
-- Fork: "read first, then send". The program types the translation and presses Enter as always; the
-- addon holds that line back and puts it into the chat box instead, so the player reads it, changes
-- it if needed and sends it with Enter. A plain spelling check ("fix:") is not held back.
function F.ReviewWanted(target)
    return DB.review == true and not (target and target:find("^fix:")) or false
end

function F.Review(box, prefix, text)
    box:SetText("")                                     -- an empty box sends nothing
    C_Timer.After(0, function()
        TF.PutInChat(prefix and (prefix .. " " .. text) or text)   -- its next Enter sends it as it is
        if not F.reviewHint then
            F.reviewHint = true
            Print(T("The translation is in the chat box: read it, change it if you like, then press Enter to send."))
        end
    end)
end

local function SendAuto(text, label, body, again, target)
    local kind, head = KIND_OUTGOING_AUTO, ""
    F.passMixed = passUntil ~= nil                    -- an earlier message is still on its way
    F.passReview = F.ReviewWanted(target) and (body:match("^([^\n]*)\n") or "") or nil
    if target then kind, head = F.KIND_OUTGOING_TO, target .. "\n" end
    SendToApp(kind, head .. Utf8Cut(label, 60) .. "\n" .. body, OUT_HOLD)
    -- Fork: a program started after the last /reload does not know yet that this addon opens the chat box
    -- itself; it would type the line blind and the addon would take it for a new message (a loop). Shown
    -- right after the message, so it is there before the translation is.
    if GetTime() - (F.languagesAt or -1000) > 60 then SendLanguages() end
    -- Fork: this fork's program may translate with a local model, which takes longer than an online
    -- service; it types the message up to F.OWN_WAIT seconds later. The original program gives up after 5.
    local wait = DB.pushProgram and DB.languagesSet and F.OwnWait(body) or TYPE_WAIT
    local deadline = GetTime() + wait
    passUntil, passSource = deadline, text
    F.passTarget = target
    passSentAt, passTouched = GetTime(), false
    -- Köprü kareyi kaçırdıysa (o an ekranın sol üstünü bir şey örttüyse) bir kez daha gösterilir.
    -- İşaretli kareyi köprü, ilkini zaten aldıysa atlar.
    C_Timer.After(RETRY_AT, function()
        if passUntil ~= deadline then return end
        SendToApp(kind, head .. RETRY_MARK .. Utf8Cut(label, 60) .. "\n" .. body, OUT_HOLD)
    end)
    local holds, expire, sentAt = 0, nil, GetTime()
    -- Fork: back into the chat box together with its channel ("/w Name"); without it a whisper typed in WIM
    -- would have gone to the channel the chat box was last used for.
    local function back(message)
        local prefix = body:match("^(/[^\n]*)\n")
        return prefix and prefix .. " " .. message or message
    end
    -- Fork: while the player types, the program cannot deliver (F.SendReady). Shortly before the wait ends
    -- it is made longer and the program is told to keep the translation (F.KIND_HOLD).
    local function near()
        if passUntil ~= deadline then return end
        if F.Asks() and holds < F.HOLD_MOST and F.BoxBusy() then
            holds = holds + 1
            deadline = GetTime() + F.HOLD_BEFORE + F.HOLD
            passUntil = deadline
            SendToApp(F.KIND_HOLD, tostring(F.HOLD), nil, true)
            local due = deadline
            C_Timer.After(F.HOLD, near)
            C_Timer.After(F.HOLD + F.HOLD_BEFORE, function() expire(due) end)
        end
    end
    expire = function(due)
        if due ~= deadline or passUntil ~= deadline then return end   -- çeviri geldi, yeni bir mesaj yazıldı ya da süre uzadı
        passUntil = nil
        if F.Asks() and F.BoxBusy() then                -- fork: never write over what the player types
            Print(T("This message of yours was not sent, because you were typing when its translation was ready: ") .. Escape(text))
            return
        end
        if passTouched then                           -- köprü yazarken Enter'a basıldı: köprü çalışıyor
            passTouched = nil
            local free = CloseEmptyChatBox()
            if again and free then                    -- köprü bir kez daha yazar
                SendAuto(text, label, body, false, target)
                return
            end
            if free then
                TF.PutInChat(back(text), true)        -- özgün mesaj; gönderilirken yine çevrilir
                Print(T("Çeviri sohbete yazılırken Enter'a basıldı ve mesaj gitmedi; mesajınız sohbet kutusuna geri kondu, yeniden gönderin. Çeviri yazılırken tuşlara basmayın."))
            else                                      -- kutuda yeni bir yazı var: üstüne yazılmaz
                Print(T("Çeviri sohbete yazılırken Enter'a basıldı ve şu mesaj gitmedi: ") .. Escape(text))
            end
            return
        end
        -- Fork: the program was there a moment ago, only this one message did not arrive. It is not marked as
        -- down (the next try went out by the dictionary, untranslated); Enter sends the message to it again.
        if aliveAt and aliveAt > sentAt - F.ALIVE_LATELY and not F.ownMissed then
            F.ownMissed = true
            F.Log("send: no translation arrived, the message is back in the chat box")
            TF.PutInChat(back(text), true)
            Print(T("The translation did not reach the chat. Your message is back in the chat box: Enter tries again."))
            return
        end
        BridgeDown()
        -- kaybolmasın: çevrimdışı çevrilip kutuya konur (fork: a spelling check is never translated)
        local result = not (target and (target:find("^fix:") or target:find("^rp:"))) and OfflineSendable(text) or nil
        TF.PutInChat(back(result or text))
        BridgeNotice(result
            and T("Masaüstü programı yanıt vermiyor; mesaj çevrimdışı çevrilip sohbet kutusuna kondu, kontrol edip Enter ile gönderin.")
            or T("Masaüstü programı yanıt vermiyor; mesajınız çevrilmeden sohbet kutusuna geri kondu."))
    end
    C_Timer.After(math.max(0, wait - F.HOLD_BEFORE), near)
    local due = deadline
    C_Timer.After(wait, function() expire(due) end)
end

-- Fork: a message that goes out as typed (my own language) is first corrected by the desktop program
-- (spelling, grammar, punctuation; the wording stays). Only with the fork's program, which types the
-- corrected line into the chat itself. Returns true when the message was handed over.
-- Fork: RP mode. A message in my language in these channels is rewritten by the desktop program into
-- in-character roleplay speech ("rp:de"). "((...))" (out of character) and "!" go out as typed.
F.RP_KINDS = { SAY = true, YELL = true, EMOTE = true, WHISPER = true, PARTY = true, RAID = true }

-- Fork: race, class and sex of the player's character for RP mode: ":Orc:WARRIOR:m" (the game's own
-- file names, the same in every client language). The program puts them into the RP instruction.
function F.RpCharacter()
    local race = UnitRace and select(2, UnitRace("player")) or ""
    local class = UnitClass and select(2, UnitClass("player")) or ""
    local sex = UnitSex and UnitSex("player")
    if IsSecret(race) or IsSecret(class) or IsSecret(sex) then return "" end
    return ":" .. tostring(race or "") .. ":" .. tostring(class or "") .. ":" .. (sex == 2 and "m" or sex == 3 and "f" or "")
end

-- Fork: the character as Total RP 3 describes it (name, title, age, race, class, notes, personality),
-- The description (how they talk, what they are like) comes first, then name, race, class and notes.
-- Sent in up to F.RP_PROFILE_PARTS frames. "" when Total RP 3 is not there or the profile is empty.
F.RP_PROFILE_PART = 340
F.RP_PROFILE_PARTS = 4
F.RP_PROFILE_BYTES = F.RP_PROFILE_PART * F.RP_PROFILE_PARTS
function F.RpProfile()
    local api = rawget(_G, "TRP3_API")
    if type(api) ~= "table" or type(api.profile) ~= "table" or type(api.profile.getPlayerCurrentProfile) ~= "function" then
        return ""
    end
    local ok, profile = pcall(api.profile.getPlayerCurrentProfile)
    local player = ok and type(profile) == "table" and type(profile.player) == "table" and profile.player
    if not player then return "" end
    local function text(v)
        if type(v) ~= "string" then return "" end
        v = v:gsub("{[^}]*}", " "):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):gsub("%s+", " ")
        return (v:gsub("^ ", ""):gsub(" $", ""))
    end
    local c = type(player.characteristics) == "table" and player.characteristics or {}
    local parts = {}
    local about = type(player.about) == "table" and player.about or {}
    local long = ""
    if type(about.T3) == "table" and type(about.T3.PS) == "table" then long = text(about.T3.PS.TX) end
    if long == "" and type(about.T1) == "table" then long = text(about.T1.TX) end
    if long ~= "" then parts[#parts + 1] = Utf8Cut(long, 900) end
    local name = text((text(c.TI) .. " " .. text(c.FN) .. " " .. text(c.LN)))
    if name ~= "" then parts[#parts + 1] = name .. (text(c.FT) ~= "" and (", " .. text(c.FT)) or "") end
    for _, field in ipairs({ { "AG", "age" }, { "RA", "race" }, { "CL", "class" } }) do
        if text(c[field[1]]) ~= "" then parts[#parts + 1] = field[2] .. " " .. text(c[field[1]]) end
    end
    local character = type(player.character) == "table" and player.character or {}
    if text(character.CU) ~= "" then parts[#parts + 1] = "currently: " .. text(character.CU) end
    if type(c.MI) == "table" then
        for _, info in ipairs(c.MI) do
            if type(info) == "table" and text(info.VA) ~= "" then
                parts[#parts + 1] = (text(info.NA) ~= "" and (text(info.NA) .. ": ") or "") .. text(info.VA)
            end
        end
    end
    return Utf8Cut(table.concat(parts, "; "), F.RP_PROFILE_BYTES)
end

-- Sent before an RP message when it changed or was last sent a while ago (the program may have restarted).
function F.SendRpProfile()
    local profile = F.RpProfile()
    local now = GetTime()
    if profile == "" or (profile == F.rpProfileSent and now - (F.rpProfileAt or 0) < 120) then return end
    F.rpProfileSent, F.rpProfileAt = profile, now
    -- "part/total\ntext" per frame; the program joins them (1.0.36 read one frame as the whole profile)
    local pieces, rest = {}, profile
    while rest ~= "" and #pieces < F.RP_PROFILE_PARTS do
        local piece = Utf8Cut(rest, F.RP_PROFILE_PART)
        if piece == "" then break end
        pieces[#pieces + 1] = piece
        rest = rest:sub(#piece + 1)
    end
    for i, piece in ipairs(pieces) do
        SendToApp(F.KIND_RP_PROFILE, i .. "/" .. #pieces .. "\n" .. piece)
    end
end

-- language: set when the message is also translated (RP mode only); the RP text is then written in it.
-- Fork: more than three own messages within 6 seconds, each while the one before is still waiting for
-- the program, in a game where the program opens the chat box itself: that is a line coming back again
-- and again, not a person typing. The rest goes out as typed, with one notice.
F.LOOP_COUNT, F.LOOP_SECONDS = 3, 6
function F.LoopGuard()
    if not (F.sendSeen and F.OwnPending()) then F.ownSentAt = {} return false end
    local now, recent = GetTime(), {}
    for _, at in ipairs(F.ownSentAt or {}) do
        if now - at < F.LOOP_SECONDS then recent[#recent + 1] = at end
    end
    F.ownSentAt = recent
    if #recent >= F.LOOP_COUNT then
        if not F.loopNoted or now - F.loopNoted > 30 then
            F.loopNoted = now
            Print(T("The same message came back several times: it was sent as typed. Please do a /reload."))
        end
        return true
    end
    recent[#recent + 1] = now
    return false
end

function F.Spellcheck(box, text, chatType, language)
    local rp = DB.rpMode and F.RP_KINDS[chatType]
    if language and not rp then return false end
    if not ((DB.spellcheck or rp) and TRANSLATABLE[chatType]) then return false end
    if text:sub(1, 1) == "!" then                     -- "!": sent as typed, without the check
        box:SetText(text:sub(2))
        return true
    end
    if rp and text:match("^%s*%(%(") then rp = false end   -- out of character: spelling check only
    if not (rp or DB.spellcheck) or (language and not rp) then return false end
    -- Fork: the fork's program answered before (DB.bridgeFork) and is not known to be down. After a
    -- /reload or a program update it has not been heard from yet; RP and the check go to it anyway (if it
    -- is really gone, the message comes back into the chat box with a notice, like a translation).
    -- In a fight RP goes on (a translation is sent then, too); only the spelling check stays out of the way.
    -- Every reason is logged: an RP message that went out as typed could not be explained afterwards.
    local prefix = ChannelPrefix(box, chatType)
    local why = (not DB.bridgeFork and "program not known") or (not DB.autosend and "autosend off")
        or (UseOffline() and "program not running") or (OnlyLinks(text) and "only links")
        or (IsShiftKeyDown and IsShiftKeyDown() and "Shift held") or (CharCount(text) < (rp and 2 or 4) and "too short")
        or (not rp and InCombatLockdown and InCombatLockdown() and "in combat")
        or (not prefix and "unknown channel") or (F.LoopGuard() and "loop guard")
    if why then
        F.Log("%s: sent as typed (%s)", rp and "RP" or "spelling", why)
        return false
    end
    local label = (LABELS[chatType] or chatType) .. " (" .. (rp and "RP" or T("spelling")) .. ")"
    box:SetText("")
    passSource = text
    if rp then F.SendRpProfile() end
    SendAuto(text, label, Utf8Cut(prefix, 60) .. "\n" .. Clean(text), true,
        (rp and "rp:" or "fix:") .. (language or DB.offlineMy or "de") .. (rp and F.RpCharacter() or ""))
    return true
end

local function OnPreSendText(_, box)
    if not (DB and box) then return end
    local text = box:GetText()
    if IsSecret(text) or type(text) ~= "string" or not text:find("%S") then return end
    local chatType = box:GetChatType()
    if IsSecret(chatType) then return end

    -- Alıcı kutusu için gelen yanıt yanlışlıkla sohbet kutusuna düştüyse asla sohbete gitmesin.
    local mark = text:find(RETURN_MARK, 1, true)
    if mark then
        local draft = text:sub(1, mark - 1)
        box:SetText("")
        HandleReturn(text:sub(mark))
        if draft:find("%S") then
            C_Timer.After(0, function() TF.PutInChat(draft, true) end)     -- yarım kalan taslak geri konur
        end
        return
    end

    if F.wimBack then C_Timer.After(0.1, F.WimFocusBack) end   -- fork: the chat box is done, WIM's goes on

    if text:sub(1, #RAW_MARK) == RAW_MARK then        -- masaüstü penceresinden yazılıp çevrilmiş mesaj
        box:SetText(text:sub(#RAW_MARK + 1))
        passUntil, pasteBox = nil, nil
        BridgeUp()
        return
    end
    if passText and text == passText then             -- köprünün yazdığı hazır mesaj
        local onTime = GetTime() < passTextUntil
        passText = nil
        if onTime then
            BridgeUp()
            return
        end
    end

    -- Zaten çevrilmiş mesajlar (Shift hâlâ basılı olsa bile yeniden çevrilmez):
    if pasteBox == box then                           -- "Sohbete yaz" ile konan hazır çeviri
        pasteBox = nil
        return
    end
    -- Fork: a program that asks before it types (F.SendReady) is known by that: its line arrives right
    -- after the chat box was opened for it. Anything else is a new message the player typed while an
    -- earlier one is still being translated, and is handled like any message.
    local fresh = F.sendOpenAt ~= nil and GetTime() - F.sendOpenAt < F.SEND_FRESH
    F.sendOpenAt = nil
    if fresh and not passUntil then                   -- a late translation, or the second of two
        BridgeUp()
        return
    end
    if passUntil and (fresh or not F.sendSeen) then   -- köprünün yazdığı ya da elle yapıştırılan çeviri
        local onTime = fresh or GetTime() < passUntil
        local source = passSource
        local mixed = F.passMixed
        passUntil, passSource, F.passMixed = nil, nil, false
        if mixed then source = nil end                -- which of the two messages this is, is not known
        if onTime then
            F.ownMissed = nil
            BridgeUp()
            if source and source:find("|H", 1, true) then   -- çeviride düz ad olarak dönen bağlantılar
                local restored = RestoreLinks(text, source)
                if restored ~= text then box:SetText(restored) end
            end
            if source and text ~= source and not F.passTarget then MemoryPut("out", source, text) end
            F.passTarget = nil
            local prefix = F.passReview
            F.passReview = nil
            if prefix and DB.review == true then           -- fork: held back for the player to read
                F.Review(box, prefix ~= "" and prefix or nil, box:GetText())
            end
            return
        end
    end

    -- Çevrilsin mi? "Çevir" kapalıyken (varsayılan) Enter olduğu gibi gönderir, Shift+Enter çevirir.
    -- "Çevir" açıkken tersi: Enter çevirir, Shift+Enter olduğu gibi gönderir.
    if not TRANSLATABLE[chatType] then return end
    if not F.Active() then return end                   -- main switch off: everything goes as typed
    local shift = (IsShiftKeyDown and IsShiftKeyDown()) and true or false
    -- Whisper to a player whose language is known: translated into it (or sent as typed when it is
    -- your own language), whatever the reply button says. Shift+Enter turns it around as usual.
    local target, translate = nil, DB.auto and true or false
    if chatType == "WHISPER" and DB.perPlayer then
        local theirs = TF.PlayerLanguage(box:GetAttribute("tellTarget"))
        if theirs and theirs ~= DB.offlineMy and theirs ~= DB.offlineGame and not DB.bridgeFork and not UseOffline() then
            -- An original desktop program cannot translate into a language other than the game language.
            if not F.forkHint then
                F.forkHint = true
                Print(T("Whispers in the recipient's language need the desktop program of this fork (Polyglot Chat Translator). Until then the language button decides."))
            end
        elseif theirs then
            translate = theirs ~= DB.offlineMy
            if translate and theirs ~= DB.offlineGame then target = theirs end
        end
    end
    if translate == shift then
        if F.Active() then F.Spellcheck(box, text, chatType) end
        return
    end
    if text:sub(1, 1) == "!" then                     -- "!" ile başlayan mesaj hiçbir zaman çevrilmez
        box:SetText(text:sub(2))
        return
    end
    if OnlyLinks(text) then return end                -- yalnızca eşya/görev bağlantısı: çevrilecek metin yok
    -- Fork: RP mode and translation together: the character speaks in the language it is translated into.
    if DB.rpMode and F.RP_KINDS[chatType] and F.Spellcheck(box, text, chatType, target or DB.offlineGame or "en") then
        return
    end

    local prefix = ChannelPrefix(box, chatType)
    local label = LABELS[chatType] or chatType
    if chatType == "WHISPER" and prefix then label = label .. " > " .. Clean(prefix:match("^%S+%s+(.*)$") or "") end

    if UseOffline() then                              -- köprü yok ya da çevrimdışı seçili: sözlükle
        if not OfflineAlways() then BridgeNotice() end
        OfflineSend(box, text, target, prefix)
        return
    end
    local known = not target and OutgoingShortcut(text)
    if known then                                     -- daha önce çevrildi ya da sözlük cümlesi: hemen gider
        if F.ReviewWanted() and prefix then F.Review(box, prefix, known) return end
        box:SetText(known)
        return
    end
    if target and not (DB.autosend and prefix) then return end   -- clipboard mode has no per-player language
    if DB.autosend and prefix and F.LoopGuard() then return end
    box:SetText("")
    passSource = text
    if DB.autosend and prefix then
        if target then label = label .. " (" .. target:upper() .. ")" end
        SendAuto(text, label, Utf8Cut(prefix, 60) .. "\n" .. Clean(text), true, target)
    else
        SendToApp(KIND_OUTGOING, Utf8Cut(label, 80) .. "\n" .. Clean(text))
        passUntil = GetTime() + PASTE_WAIT
        F.passReview = nil
        if not hintShown then
            hintShown = true
            Print(T("Çeviri panoya geliyor: |cffffffffEnter|r, |cffffffffCtrl+V|r, |cffffffffEnter|r."))
        end
    end
end

local function OnFocusLost(_, box)
    if pasteBox == box then pasteBox = nil end
    if passUntil and passSentAt and not F.sendSeen and GetTime() - passSentAt > TOUCH_AFTER then passTouched = true end
end

local function SetupOutgoing()
    if not (EventRegistry and EventRegistry.RegisterCallback) then
        Print(T("Bu istemci giden mesaj yakalamayı desteklemiyor; penceredeki yazı kutusunu kullanın."))
        return
    end
    EventRegistry:RegisterCallback("ChatFrame.OnEditBoxPreSendText", Safe(OnPreSendText), TF)
    EventRegistry:RegisterCallback("ChatFrame.OnEditBoxFocusLost", Safe(OnFocusLost), TF)
    F.HookWIM()
end

-- Fork: WIM sends whispers from its own windows, past the chat box and so past OnPreSendText. Its send
-- function is wrapped: the whisper goes through the same path as one typed in the chat box (translation,
-- RP, spelling); emptied there, it is not sent, and the program types it into the chat box as "/w name".
function F.WimBox(text, to)
    local box = { text = text }
    function box:GetText() return self.text end
    function box:SetText(value) self.text = value or "" end
    function box:GetChatType() return "WHISPER" end
    function box:GetAttribute(key) if key == "tellTarget" then return to end end
    return box
end

function F.HookWIM()
    local wim = _G.WIM
    if F.wimHooked or type(wim) ~= "table" or type(wim.SendSplitMessage) ~= "function" then return end
    F.wimHooked = true
    local original = wim.SendSplitMessage
    wim.SendSplitMessage = function(priority, header, msg, channel, extra, to, ...)
        if channel == "WHISPER" and type(msg) == "string" and type(to) == "string" and to ~= "" then
            local box = F.WimBox(msg, to)
            local ok = pcall(OnPreSendText, nil, box)
            if ok then msg = box.text end
            if not msg:find("%S") then                    -- taken over: the translation follows
                local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
                if focus ~= nil and not IsSecret(focus) then
                    F.WimKeys(focus)
                    F.WimLetGo(focus)
                end
                return
            end
        end
        return original(priority, header, msg, channel, extra, to, ...)
    end
end

--------------------------------------------------------------------------------------------
-- Sohbet yazma kutusunun ve konuşma balonlarının yazı tipi
--------------------------------------------------------------------------------------------
-- Oyunun arayüz yazı tipinde (Friz Quadrata) ve süslü yazı tiplerinde ş, ğ gibi harfler yoktur;
-- yerlerine kutucuk çizilir. Konuşma balonları oyunun kendi ayarıyla bu yazı tipini kullanır
-- (ChatBubbleFont); arayüz eklentileri de (ör. FlareUI, varsayılan ayarıyla) sohbet yazma kutusuna
-- onu verir. Kutunun (ve başındaki "Say:" yazısının) ya da balonların yazı tipi bunlardan biriyse
-- sohbetin kendi yazı tipiyle değiştirilir; boyut ve kenarlık aynı kalır. Kullanıcının seçtiği
-- başka yazı tiplerine dokunulmaz.
local NO_TURKISH = {
    ["fonts\\frizqt__.ttf"] = true, ["fonts\\frizqt___cyr.ttf"] = true,
    ["fonts\\morpheus.ttf"] = true, ["fonts\\morpheus_cyr.ttf"] = true,
    ["fonts\\skurri.ttf"] = true, ["fonts\\skurri_cyr.ttf"] = true,
}
local FALLBACK_FONT = "Fonts\\ARIALN.TTF"
local fontHooked, fontSwapped, fontFixing = {}, {}, false    -- nesne -> true / özgün dosya

local function LacksTurkish(file)
    return type(file) == "string" and NO_TURKISH[file:lower():gsub("/", "\\")] == true
end

local function FixFont(target)
    if fontFixing or type(target) ~= "table" or not (DB and DB.fixFont) then return end
    local ok, file, size, flags = pcall(target.GetFont, target)
    if not ok or type(size) ~= "number" or not LacksTurkish(file) then return end
    local good = ChatFontNormal:GetFont()
    if type(good) ~= "string" or LacksTurkish(good) then good = FALLBACK_FONT end
    fontFixing = true
    local set = pcall(target.SetFont, target, good, size, type(flags) == "string" and flags or "")
    fontFixing = false
    if set then fontSwapped[target] = file end
end

local function WatchFont(target)
    if type(target) ~= "table" or not (target.GetFont and target.SetFont) or fontHooked[target] then return end
    fontHooked[target] = true
    -- başka bir eklenti yazı tipini sonradan yeniden verirse düzeltme yinelenir
    hooksecurefunc(target, "SetFont", Safe(FixFont))
    if target.SetFontObject then hooksecurefunc(target, "SetFontObject", Safe(FixFont)) end
end

-- Konuşma balonlarının yazı tipi bir ailedir: Latin harfli (Türkçe dahil) metni "roman" üyesi çizer.
local function BubbleFonts()
    local family = _G.ChatBubbleFont
    if type(family) ~= "table" then return {} end
    local fonts = { family }
    if family.GetFontObjectForAlphabet then
        local ok, member = pcall(family.GetFontObjectForAlphabet, family, "roman")
        if ok and type(member) == "table" and member ~= family then fonts[2] = member end
    end
    return fonts
end

-- Fork: Japanese in the chat. The game's chat font is a family with members for Latin, Russian, Korean
-- and Chinese text; nothing in it draws hiragana and katakana, which fall to the Latin member and show
-- as boxes. With DB.cjkFont the Latin member of the chat fonts is replaced by the bundled "Polyglot Sans
-- JP" (Noto Sans for every Latin letter, Noto Sans JP for kana and kanji). Chinese, Korean and Japanese
-- game clients already draw these scripts: their fonts are never touched.
F.CJK_FONT = "Interface\\AddOns\\PolyglotChatTranslator\\Fonts\\PolyglotSansJP-Regular.ttf"
F.cjkSaved = {}                                   -- font object -> its original file

function F.AsianClient()
    local locale = GetLocale and GetLocale() or ""
    return locale == "koKR" or locale == "zhCN" or locale == "zhTW" or locale == "jaJP"
end
TF.AsianClient = F.AsianClient

-- The chat's font families: the game's own and the ones the chat addon Chattynator builds from them.
function F.ChatFamilies()
    local list = {}
    for _, name in ipairs({ "ChatFontNormal", "ChatFontSmall", "ChatBubbleFont" }) do
        if type(_G[name]) == "table" then list[#list + 1] = _G[name] end
    end
    local ok, names = pcall(function() return GetFonts and GetFonts() end)
    if ok and type(names) == "table" then
        for _, name in ipairs(names) do
            if type(name) == "string" and name:find("^ChattynatorFont") and type(_G[name]) == "table" then
                list[#list + 1] = _G[name]
            end
        end
    end
    return list
end

function F.ApplyChatFont()
    if not DB then return end
    local on = DB.cjkFont == true and not F.AsianClient()
    local ours = F.CJK_FONT:lower()
    for _, family in ipairs(F.ChatFamilies()) do
        local member = family
        if family.GetFontObjectForAlphabet then
            local ok, roman = pcall(family.GetFontObjectForAlphabet, family, "roman")
            if ok and type(roman) == "table" then member = roman end
        end
        local ok, file, size, flags = pcall(member.GetFont, member)
        if ok and type(file) == "string" and type(size) == "number" then
            flags = type(flags) == "string" and flags or ""
            local isOurs = file:lower():gsub("/", "\\") == ours
            if on and not isOurs then
                F.cjkSaved[member] = file
                pcall(member.SetFont, member, F.CJK_FONT, size, flags)
            elseif not on and F.cjkSaved[member] then
                pcall(member.SetFont, member, F.cjkSaved[member], size, flags)
                F.cjkSaved[member] = nil
            end
        end
    end
end
TF.ApplyChatFont = F.ApplyChatFont

-- Japanese was seen or chosen for the first time: the font is switched on, once, and said. A player who
-- switched it off (false) is not asked again.
function F.WantJapanese()
    if not DB or DB.cjkFont ~= nil or F.AsianClient() then return end
    TF.SetSetting("cjkFont", true)
    PrintChat(T("Japanese in the chat: the chat font was switched to one that can show it. Off again: /pct font"))
end

-- Bütün sohbet pencerelerinin yazma kutularını ve konuşma balonlarını düzeltir; ayar kapalıysa
-- özgün yazı tipini geri verir.
local function FixChatFonts()
    if not DB then return end
    if not DB.fixFont then
        for target, file in pairs(fontSwapped) do
            local ok, _, size, flags = pcall(target.GetFont, target)
            if ok and type(size) == "number" then pcall(target.SetFont, target, file, size, flags or "") end
        end
        fontSwapped = {}
        return
    end
    for _, target in ipairs(BubbleFonts()) do
        WatchFont(target)
        FixFont(target)
    end
    local count = (Constants and Constants.ChatFrameConstants and Constants.ChatFrameConstants.MaxChatWindows)
        or NUM_CHAT_WINDOWS or 10
    for i = 1, count do
        local chatFrame = _G["ChatFrame" .. i]
        local box = _G["ChatFrame" .. i .. "EditBox"] or (type(chatFrame) == "table" and chatFrame.editBox) or nil
        if type(box) == "table" then
            for _, target in ipairs({ box, box.header }) do
                WatchFont(target)
                FixFont(target)
            end
        end
    end
end

--------------------------------------------------------------------------------------------
-- Pencerenin kullandığı işlemler
--------------------------------------------------------------------------------------------
-- Metni sohbet kutusuna koyar (Enter size kalır). keepTranslating verilmezse metin hazır çeviri
-- sayılır ve gönderirken yeniden çevrilmez.
function TF.PutInChat(text, keepTranslating)
    local open = (ChatFrameUtil and ChatFrameUtil.OpenChat) or ChatFrame_OpenChat
    if not open then return end
    local box = open(text)
    if not box then
        box = (ChatFrameUtil and ChatFrameUtil.GetActiveWindow and ChatFrameUtil.GetActiveWindow())
            or (ChatEdit_GetActiveWindow and ChatEdit_GetActiveWindow())
    end
    if not keepTranslating then pasteBox = box end
end

-- Metni oyun diline çevirir: köprüyle; köprü yoksa ya da çevrimdışı seçiliyse eklentinin sözlüğüyle.
-- callback(çeviri, nasıl): nasıl = "offline" ise sözlükle ya da bellekten geldi (çeviri nil olabilir).
-- Döner: "offline", true (köprüye gitti) ya da false ve neden.
function TF.TranslateToGame(text, meta, callback)
    if UseOffline() then
        callback((OfflineToGame(text)), "offline")
        return "offline"
    end
    local known = OutgoingShortcut(text)
    if known then
        callback(known, "offline")
        return "offline"
    end
    return TF.Request("game", meta, text, function(result, why)
        if result then MemoryPut("out", text, result) end
        if not result and why == "nobridge" then
            callback((OfflineToGame(text)), "offline")
        elseif why then
            callback(result, why)
        else
            callback(result)
        end
    end)
end

-- Pencereden yazılan metni oyun diline çevirir. Geri dönüş kanalı yoksa çeviri panoya gelir.
function TF.TranslateOutgoing(text, callback)
    local how = TF.TranslateToGame(text, T("[pencere] sen"), callback)
    if how == "offline" then return "offline" end
    if how then return "request" end
    SendToApp(KIND_OUTGOING, "Pencere\n" .. Clean(text))
    return "clipboard"
end

-- Masaüstü penceresi açılmak istendiğinde köprü çalışıyor mu? Yakın zamanda yanıt vermediyse kısa bir
-- "[ping]" sorulur (köprü çevirmeden hemen yanıtlar). Yanıt yoksa programın kapalı olduğu söylenir.
local ALIVE_FRESH, PING_GAP = 120, 30
local pingAt

local function AppNotRunning()
    Print(T("Masaüstü programı çalışmıyor, pencere açılamadı. PolyglotChatTranslator.exe'yi başlatın; programın sağ tık menüsünden \"Windows açılınca başlat\"ı işaretlerseniz oyunla birlikte açılır."))
end

local function CheckAppRunning()
    if BridgeKnownDown() then
        AppNotRunning()
        return
    end
    local now = GetTime()
    if (aliveAt and now - aliveAt < ALIVE_FRESH) or (pingAt and now - pingAt < PING_GAP) then return end
    pingAt = now
    TF.Request("my", "[ping]", "ok", function(result, why)       -- savaşta ya da yazarken sorulmaz
        if not result and why == "nobridge" then AppNotRunning() end
    end)
end

-- Masaüstü penceresini gösterir/gizler. state: "show" · "hide" · "settings" · nil (değiştir)
function TF.ToggleApp(state)
    SendToApp(KIND_APP_TOGGLE, state or "toggle")
    if state ~= "hide" then CheckAppRunning() end
end

-- "/1 merhaba" -> "/1", "merhaba";  "/w Jaina selam" -> "/w Jaina", "selam";  önek yoksa nil, metin
local NAME_WORDS = { ["/w"] = 1, ["/whisper"] = 1, ["/t"] = 1, ["/tell"] = 1, ["/cw"] = 2 }
function TF.SplitCommand(text)
    text = text:match("^%s*(.-)%s*$")
    local command = text:match("^(/%S+)%s")
    if not command then return nil, text end
    local prefix, rest = command, text:sub(#command + 1):match("^%s*(.*)$")
    for _ = 1, NAME_WORDS[command:lower()] or 0 do
        local word, tail = rest:match("^(%S+)%s+(.*)$")
        if not word then return nil, text end
        prefix, rest = prefix .. " " .. word, tail
    end
    if rest == "" then return nil, text end
    return prefix, rest
end

--------------------------------------------------------------------------------------------
-- Hazır mesajlar
--------------------------------------------------------------------------------------------
local MAX_REPLIES = 10
local DEFAULT_REPLIES = {       -- Türkçe etiket · gönderilecek İngilizce
    { T("Selam"), "Hello!" }, { T("Hazırım"), "Ready!" }, { T("Bir saniye"), "One sec, brb" },
    { T("Mana bekleyin"), "Wait for mana please" }, { T("Summon lütfen"), "Summon please" },
    { T("Teşekkürler"), "Thanks!" }, { T("Özür dilerim"), "My bad, sorry" }, { T("İyi oyundu"), "Thanks, GG!" },
}
TF.MAX_REPLIES = MAX_REPLIES

-- Seçilebilir simgeler; ilk onu yeni mesajlara sırayla atanır.
local ICON_NAMES = {
    "Spell_Holy_WordFortitude", "Ability_Warrior_BattleShout", "INV_Misc_PocketWatch_01", "INV_Drink_07",
    "Spell_Shadow_Twilight", "INV_Misc_Gift_01", "Ability_Rogue_FeignDeath", "Spell_Holy_GreaterBlessingofKings",
    "INV_Misc_Note_01", "INV_Misc_QuestionMark",
    "Spell_Holy_Heal", "Spell_Holy_Resurrection", "Spell_Holy_PowerWordShield", "Spell_Nature_HealingTouch",
    "Spell_Nature_Bloodlust", "Ability_Defend", "Ability_Warrior_Charge", "Ability_Stealth",
    "INV_Sword_04", "Ability_Hunter_SniperShot", "Spell_Fire_FlameBolt", "Spell_Frost_FrostBolt02",
    "Spell_Frost_FrostNova", "Spell_Nature_Lightning", "Spell_Shadow_ShadowBolt", "Spell_Nature_Polymorph",
    "Spell_Arcane_Blink", "Spell_Arcane_PortalOrgrimmar", "INV_Misc_Rune_01", "Ability_Mount_RidingHorse",
    "INV_Misc_Food_15", "INV_Potion_54", "INV_Potion_76", "INV_Misc_Bag_08",
    "INV_Misc_Coin_01", "INV_Misc_Key_03", "INV_Misc_Map_01", "INV_Misc_Bone_HumanSkull_01",
    "Spell_Holy_SealOfMight", "INV_Misc_Head_Dragon_01",
}
TF.ICONS = {}
for i, name in ipairs(ICON_NAMES) do TF.ICONS[i] = "Interface\\Icons\\" .. name end
for i = 1, 8 do TF.ICONS[#TF.ICONS + 1] = "Interface\\TargetingFrame\\UI-RaidTargetingIcon_" .. i end   -- oyunun işaret simgeleri

function TF.ReplyIcon(index)
    local reply = DB and DB.replies[index]
    return (reply and reply.icon) or TF.ICONS[(index - 1) % 10 + 1]
end

function TF.GetReplies() return DB and DB.replies or {} end

function TF.AddReply(label, text)
    if #DB.replies >= MAX_REPLIES then
        Print(T("En fazla ") .. MAX_REPLIES .. T(" hazır mesaj olabilir; önce birini silin (Shift+sağ tık)."))
        return false
    end
    DB.replies[#DB.replies + 1] = { label = Utf8Cut(label, 60), text = Utf8Cut(text, 255), icon = TF.ICONS[#DB.replies % 10 + 1] }
    Fire("replies")
    Print(T("Hazır mesaj eklendi: ") .. Escape(label) .. " |cff999999->|r " .. Escape(text))
    return true
end

-- field: "label" (çarkta görünen yazı) · "text" (gönderilecek mesaj) · "icon" (doku yolu)
function TF.UpdateReply(index, field, value)
    local reply = DB.replies[index]
    if not reply or type(value) ~= "string" or value == "" then return end
    if field == "label" then value = Utf8Cut(value, 60) elseif field == "text" then value = Utf8Cut(value, 255) end
    if reply[field] == value then return end
    reply[field] = value
    Fire("replies")
end

function TF.MoveReply(index, delta)
    local other = index + delta
    if not (DB.replies[index] and DB.replies[other]) then return end
    DB.replies[index], DB.replies[other] = DB.replies[other], DB.replies[index]
    Fire("replies")
end

function TF.RemoveReply(index)
    local removed = table.remove(DB.replies, index)
    if removed then
        Fire("replies")
        Print(T("Hazır mesaj silindi: ") .. Escape(removed.label))
    end
end

-- Hazır mesajı sohbetin o anki kanalına gönderir. Eklentiler sohbete mesaj gönderemediği için
-- satırı köprü yazar; tuş gönderimi kapalıysa ya da bir yazı kutusu açıksa mesaj sohbet kutusuna
-- konur ve Enter size kalır. Köprüye verildiyse true döner.
--
-- Oyun, kısa sürede çok sayıda ya da art arda aynı mesajı spam sayar ve sohbet sunucusundan
-- düşürür ("disconnected from the Chat Server"). Bu yüzden hazır mesajlar seyreltilir.
local READY_GAP, READY_REPEAT_GAP = 2, 15        -- iki mesaj arası / aynı mesajın tekrarı arası (sn)
local lastReadyAt, lastReadyText = -1000, nil

function TF.SendNow(text)
    local focus = GetCurrentKeyBoardFocus and GetCurrentKeyBoardFocus()
    if not DB.autosend or IsSecret(focus) or focus ~= nil then
        TF.PutInChat(text)
        return false
    end
    if OfflineAlways() then                           -- çevrimdışı: satırı yazacak köprü yok, Enter size kalır
        TF.PutInChat(text)
        return false
    end
    local typeIt = T("Masaüstü programı yanıt vermiyor; mesaj sohbet kutusuna kondu, Enter ile gönderin.")
    if BridgeKnownDown() then                         -- köprü yok: satırı yazacak kimse yok, Enter size kalır
        TF.PutInChat(text)
        BridgeNotice(typeIt)
        return false
    end

    local now = GetTime()
    if text == lastReadyText and now - lastReadyAt < READY_REPEAT_GAP then
        Print(T("Bu mesajı az önce gönderdiniz. Aynı mesajı art arda göndermek oyunun spam korumasını tetikler."))
        return false
    elseif now - lastReadyAt < READY_GAP then
        Print(T("Çok hızlı: hazır mesajlar arasında birkaç saniye bekleyin."))
        return false
    end
    lastReadyAt, lastReadyText = now, text

    local box = (ChatFrameUtil and ChatFrameUtil.ChooseBoxForSend and ChatFrameUtil.ChooseBoxForSend())
        or (ChatEdit_ChooseBoxForSend and ChatEdit_ChooseBoxForSend())
        or (DEFAULT_CHAT_FRAME and DEFAULT_CHAT_FRAME.editBox)
    local chatType = box and box.GetAttribute and box:GetAttribute("chatType")
    if IsSecret(chatType) or type(chatType) ~= "string" then chatType = "SAY" end
    if chatType == "PARTY" and not IsInGroup() then chatType = "SAY" end
    if (chatType == "RAID" or chatType == "RAID_WARNING") and not IsInRaid() then chatType = "SAY" end
    if (chatType == "GUILD" or chatType == "OFFICER") and not IsInGuild() then chatType = "SAY" end
    if chatType == "INSTANCE_CHAT" and not IsInGroup(LE_PARTY_CATEGORY_INSTANCE) then chatType = "SAY" end

    local prefix = box and ChannelPrefix(box, chatType)        -- nil ise oyundaki son kanala gider
    local deadline = GetTime() + TYPE_WAIT
    passText, passTextUntil = text, deadline
    SendToApp(KIND_TYPE, (prefix and prefix .. " " or "") .. text)
    C_Timer.After(TYPE_WAIT, function()               -- köprü yazmadıysa mesaj sohbet kutusuna konur
        if passText ~= text or passTextUntil ~= deadline then return end
        passText = nil
        BridgeDown()
        TF.PutInChat(text)
        BridgeNotice(typeIt)
    end)
    return true
end

-- Uçtan uca dener: metin uygulamaya gider, çevirisi oyuna geri gelir.
function TF.Test()
    if DB.solo then F.SetSolo(false) end
    appDownAt = nil
    local sent = TF.Request("my", "[test]", "The connection works.", function(result)
        if result then
            Print(T("|cff66dd66Bağlantı çalışıyor.|r Gelen çeviri: ") .. Escape(result))
        else
            Print(T("|cffdd6666Köprü yanıt vermedi|r (") .. (TF.returnDiag or "?") .. T("). PolyglotChatTranslator.exe çalışıyor mu?"))
        end
    end)
    if not sent then
        SendToApp(KIND_PING, "ping", 5)
        Print(T("Tek yönlü test: kare 5 saniye sol üst köşede; masaüstü penceresinde \"Oyun bağlantısı çalışıyor\" yazmalı."))
    end
end

function TF.GetSetting(key) return DB and DB[key] end

-- Arayüz dilini değiştirir ("tr" ya da "en"). Hazır gelen mesajların hâlâ değiştirilmemiş
-- etiketleri de yeni dile çevrilir. Yazılar kurulurken okunduğu için arayüz yeniden yüklenir.
function TF.SetLanguage(language)
    DB.askLanguage = nil
    if not F.UI_LANGUAGES[language] or language == DB.uiLanguage then
        Fire("settings")
        return
    end
    for _, reply in ipairs(DB.replies or {}) do
        for _, default in ipairs(DEFAULT_REPLIES) do
            local turkish, english = default[1], EN[default[1]]
            if language == "en" and reply.label == turkish and english then reply.label = english end
            if language == "tr" and reply.label == english then reply.label = turkish end
        end
    end
    DB.uiLanguage = language
    Print(T("Arayüz dili değişiyor; arayüz yeniden yükleniyor."))
    if ReloadUI then ReloadUI() end
end

function TF.SetSetting(key, value)
    DB[key] = value
    if key == "auto" or key == "autosend" then passUntil, passText, pasteBox = nil, nil, nil end
    if key == "fixFont" then FixChatFonts() end
    if key == "cjkFont" then F.ApplyChatFont() end
    Fire("settings")
end

--------------------------------------------------------------------------------------------
-- Komutlar ve başlangıç
--------------------------------------------------------------------------------------------
local function OnOff(v) return v and T("|cff66dd66açık|r") or T("|cffdd6666kapalı|r") end

local function Toggle(key, label)
    TF.SetSetting(key, not DB[key])
    Print(label .. ": " .. OnOff(DB[key]))
end

-- Fork: the chat buttons stay invisible until the mouse is over them or the chat box is open.
function TF.FadeBar(on)
    if on == nil then on = DB.chatBarFade == false end   -- fork: on unless switched off (nil = on)
    TF.SetSetting("chatBarFade", on and true or false)
    if on then
        Print(T("The chat buttons now show only while the mouse is over them or you are typing. Back to always: /pct fade, or right-click the x."))
    else
        Print(T("The chat buttons are always shown again."))
    end
end

-- Fork: hides or shows the buttons next to the chat. Hiding says clearly how to get them back,
-- in a box that has to be clicked away and once more in the chat.
function TF.ShowBar(show)
    TF.SetSetting("chatBar", show and true or false)
    if show then
        Print(T("The chat buttons are shown again."))
        return
    end
    local hint = T("The chat buttons are hidden now. The translator keeps working.\n\nTo show them again: type |cffffd100/pct show|r in the chat, or hold Alt and click the Polyglot button at the minimap.")
    StaticPopupDialogs["POLYGLOTCHAT_HIDDEN"] = StaticPopupDialogs["POLYGLOTCHAT_HIDDEN"] or {
        text = "%s", button1 = OKAY or "OK", timeout = 0, whileDead = true, hideOnEscape = true, preferredIndex = 3,
    }
    StaticPopup_Show("POLYGLOTCHAT_HIDDEN", hint)
    Print((hint:gsub("\n\n", " ")))
end

-- Fork: bug reports and suggestions. The game cannot open a browser, so a box holds the address ready to copy.
TF.REPORT_URL = "https://github.com/Eifellayer/PolyglotChatTranslator/issues/new/choose"
function TF.Report()
    StaticPopupDialogs["POLYGLOTCHAT_REPORT"] = StaticPopupDialogs["POLYGLOTCHAT_REPORT"] or {
        text = "%s", button1 = OKAY or "OK", hasEditBox = true, editBoxWidth = 330,
        OnShow = function(self)
            local box = self.editBox or self.EditBox
            if not box then return end
            box:SetText(TF.REPORT_URL)
            box:HighlightText()
            box:SetFocus()
        end,
        EditBoxOnEscapePressed = function(self) self:GetParent():Hide() end,
        EditBoxOnEnterPressed = function(self) self:GetParent():Hide() end,
        timeout = 0, whileDead = true, hideOnEscape = true, preferredIndex = 3,
    }
    StaticPopup_Show("POLYGLOTCHAT_REPORT", T("Found a bug or have an idea? Copy this address with Ctrl+C and open it in your browser. German or English are both fine. Your version: ") .. tostring(TF.VERSION))
    PrintChat(TF.REPORT_URL)
end

SLASH_POLYGLOTCHAT1 = "/pct"
SLASH_POLYGLOTCHAT2 = "/polyglot"
SLASH_POLYGLOTCHAT3 = "/tf"                     -- fork: the old command keeps working
SlashCmdList.POLYGLOTCHAT = Safe(function(msg)
    -- Yalnızca A-Z küçültülür: string.lower bazı yerel ayarlarda UTF-8 baytlarını bozar ("sözlük" tanınmaz).
    local cmd = (msg or ""):match("^%s*(%S*)"):gsub("[A-Z]", function(c) return string.char(c:byte() + 32) end)
    if cmd == "lang" or cmd == "dil" or cmd == "language" then
        local language = (msg or ""):lower():match("^%s*%S+%s+(%a+)")
        language = ({ tr = "tr", turkce = "tr", ["türkçe"] = "tr", en = "en", english = "en", ingilizce = "en",
                      de = "de", deutsch = "de", german = "de", almanca = "de" })[language]
        if language then TF.SetLanguage(language) else Print(T("Usage: |cffffffff/tf lang de|r, |cffffffff/tf lang en|r or |cffffffff/tf lang tr|r")) end
        return
    end
    if cmd == "on" or cmd == "an" or cmd == "off" or cmd == "aus" then
        TF.SetActive(cmd == "on" or cmd == "an")
        Print(T("Translator") .. ": " .. OnOff(F.Active()))
        return
    end
    if cmd == "to" or cmd == "nach" then               -- /tf to da: the language your messages go out in
        local code = TF.LanguageCode((msg or ""):match("^%s*%S+%s+([%a%-]+)"))
        if code and not F.LanguageReady(code) then
            F.ForProgram(TF.LanguageName(code))
        elseif code and TF.SetWriteLanguage(code) then
            Print(T("You now write in: ") .. TF.LanguageName(code))
        else
            Print(T("Usage: |cffffffff/tf to en|r  (de, en, da, ru, fr, es, pl ...)"))
        end
        return
    end
    if cmd == "incoming" or cmd == "eingehend" then
        Toggle("autoIn", T("Translate foreign-language messages on their own"))
        return
    end
    if cmd == "font" or cmd == "schrift" then           -- /pct font: chat font that can show Japanese
        if F.AsianClient() then
            Print(T("This game client already shows Japanese; the chat font stays as it is."))
            return
        end
        TF.SetSetting("cjkFont", not (DB.cjkFont == true))
        Print(T("Chat font for Japanese") .. ": " .. OnOff(DB.cjkFont))
        return
    end
    if cmd == "review" or cmd == "check" or cmd == "lesen" or cmd == "prüfen" then   -- /pct review
        Toggle("review", T("Read first, then send"))
        return
    end
    if cmd == "fade" or cmd == "hover" or cmd == "maus" then            -- /pct fade
        TF.FadeBar()
        return
    end
    if cmd == "show" or cmd == "einblenden" or cmd == "hide" or cmd == "ausblenden" or cmd == "bar" then
        local show = cmd == "show" or cmd == "einblenden" or (cmd == "bar" and not DB.chatBar)
        TF.ShowBar(show)                                -- /pct hide, /pct show: the buttons next to the chat
        return
    end
    if cmd == "rp" then                                 -- /pct rp: roleplay mode on / off
        if not F.ForProgram(T("RP mode")) then Toggle("rpMode", T("RP mode")) end
        return
    end
    if cmd == "window" or cmd == "fenster" then          -- /pct window: show or hide the translation window
        if TF.Window then TF.Window.Toggle() end
        return
    end
    if cmd == "bug" or cmd == "report" or cmd == "feedback" or cmd == "melden" then   -- /pct bug: where to report
        TF.Report()
        return
    end
    if cmd == "solo" then                               -- /pct solo: as if there were no Windows program
        F.SetSolo(not DB.solo)
        Print(DB.solo and T("Trying it without the Windows program: only the built-in dictionary translates. Back: /pct solo")
            or T("The Windows program is used again."))
        return
    end
    if cmd == "hear" then                               -- /pct hear <text>: shown as if somebody had written it
        local text = (msg or ""):match("^%s*%S+%s+(.-)%s*$")
        if text and text ~= "" then
            F.heard = (F.heard or 0) - 1                 -- below zero: never the number of a real line
            F.HearLine(F.heard, { label = LABELS.SAY, author = "Test", text = text, kind = "SAY" })
        end
        return
    end
    if cmd == "collect" or cmd == "sammeln" then        -- /pct collect [clear]: chat lines for the dictionary
        local what = (msg or ""):match("^%s*%S+%s+(%a+)")
        if what == "clear" or what == "leeren" then
            DB.collectLog, DB.collectAgain = nil, nil
            Print(T("The collected chat lines are deleted."))
        else
            Toggle("collect", T("Collect chat lines"))
            PrintChat(T("A development tool, it does not improve your dictionary. Collected lines: %d. Without senders, whispers and guild chat, only on this PC. Delete them: /pct collect clear"):format(
                type(DB.collectLog) == "table" and #DB.collectLog or 0))
        end
        return
    end
    if cmd == "debug" then                              -- /tf debug [show|clear]
        local what = (msg or ""):match("^%s*%S+%s+(%a+)")
        if what == "show" or what == "zeigen" then
            local log = DB.debugLog or {}
            for i = math.max(1, #log - 14), #log do PrintChat(log[i]) end
            if #log == 0 then PrintChat(T("The debug log is empty.")) end
        elseif what == "clear" or what == "leeren" then
            DB.debugLog, DB.dictLog = {}, nil
            Print(T("The debug log is empty."))
        else
            Toggle("debug", T("Debug log"))
            if DB.debug then
                F.Log("debug log on, version %s", tostring(TF.VERSION))
                Print(T("Written on logout or /reload to WTF\\...\\SavedVariables\\PolyglotChatTranslator.lua. /tf debug show: the last entries."))
            end
        end
        return
    end
    if cmd == "hata" or cmd == "errors" then
        local errors = DB.errors or {}
        PrintChat(#errors == 0 and T("Kayıtlı hata yok.") or (#errors .. T(" hata kayıtlı; en yenisi: ") .. errors[1]:gsub("|", "||")))
        return
    end
    if cmd == "" and TF.ToggleWindow then
        TF.ToggleWindow()
    elseif cmd == "auto" or cmd == "oto" then
        Toggle("auto", T("Her mesajı çevir (kapalıyken yalnızca Shift+Enter çevirir)"))
    elseif cmd == "gonder" or cmd == "gönder" or cmd == "keys" then
        if not F.ForProgram(T("Let the Windows program send")) then
            Toggle("autosend", T("Tuş gönderimi (çeviriyi oyuna yaz / otomatik gönder)"))
        end
    elseif cmd == "etiket" or cmd == "tr" or cmd == "marker" then
        Toggle("marker", T("Mesajlardaki dil bağlantısı ([TR], [RU]...)"))
    elseif cmd == "offline" or cmd == "cevrimdisi" or cmd == "çevrimdışı" then
        local first, second = (msg or ""):match("^%s*%S+%s+([%a%-]+)%s+([%a%-]+)")
        local my, game = TF.LanguageCode(first), TF.LanguageCode(second)
        local extra = (msg or ""):match("^%s*%S+%s+(%S)")
        if my and game then
            TF.SetLanguages(my, game)
            Print(T("Diller: ") .. TF.LanguageName(my) .. " > " .. TF.LanguageName(game))
        elseif extra then
            Print(T("Kullanım: |cffffffff/tf offline tr en|r  (benim dilim, oyun dili: tr, en, de, fr, es, it, pt, ru, pl, ja...)"))
        else
            Toggle("offlineAlways", T("Her zaman çevrimdışı çevir"))
        end
    elseif cmd == "sözlük" or cmd == "sozluk" or cmd == "dict" or cmd == "dictionary" then
        -- Sözlük penceresi (UI.lua); /tf sözlük <sözcük> aramayla açar.
        if TF.ShowDictionary then TF.ShowDictionary((msg or ""):match("^%s*%S+%s+(.-)%s*$")) end
    elseif cmd == "görev" or cmd == "gorev" or cmd == "quest" then
        if TF.TranslateQuest then TF.TranslateQuest() end
    elseif cmd == "test" then
        TF.Test()
    elseif cmd == "kare" or cmd == "frame" then
        SendToApp(KIND_PING, "ping", 5)
        Print(T("Tanılama karesi 5 saniye sol üst köşede."))
    elseif cmd == "uygulama" or cmd == "app" then
        if not (F.Standalone() and F.ForProgram(T("Masaüstü penceresi"))) then TF.ToggleApp() end
    elseif cmd == "servis" or cmd == "service" then
        if F.Standalone() and F.ForProgram(T("Masaüstü penceresi")) then return end
        TF.ToggleApp("settings")
        Print(T("Çeviri servisinin ayarları masaüstünde açıldı (Alt+Tab): servis ve anahtar. Diller oyunda seçilir: /tf ayar."))
    elseif cmd == "kilit" or cmd == "lock" then
        Toggle("chatBarLocked", T("Sohbet düğmeleri kilidi"))
    elseif cmd == "ayar" or cmd == "ayarlar" or cmd == "settings" or cmd == "options" then
        if TF.OpenOptions then TF.OpenOptions("start") end
    elseif cmd == "setup" or cmd == "einrichtung" then
        if TF.OpenSetup then TF.OpenSetup() end
    elseif cmd == "cark" or cmd == "çark" or cmd == "wheel" then
        if PolyglotChatTranslator_Wheel then PolyglotChatTranslator_Wheel("down") end
    elseif cmd == "ekle" or cmd == "add" then
        local label = (msg or ""):match("^%s*%S+%s+(.-)%s*$") or ""
        if label == "" then
            Print(T("Kullanım: |cffffffff/tf ekle mesaj|r  (kendi dilinizde yazın; oyun diline otomatik çevrilir)"))
        elseif not TF.TranslateToGame(label, T("[hazır mesaj]"), function(result, how)
            if result then
                TF.AddReply(label, result)
            elseif how == "offline" then
                Print(T("Çevrimdışı sözlükte karşılık bulunamadı; hazır mesaj eklenmedi."))
            else
                Print(T("Çeviri gelmedi; hazır mesaj eklenmedi."))
            end
        end) then
            Print(T("Şu an çeviri alınamıyor (savaş, açık yazı kutusu ya da tuş gönderimi kapalı)."))
        end
    else
        PrintChat(T("Her mesajı çevir ") .. OnOff(DB.auto) .. T(" (kapalıyken Shift+Enter çevirir), tuş gönderimi ") .. OnOff(DB.autosend) .. T(", dil bağlantısı ") .. OnOff(DB.marker))
        PrintChat(T("|cffffffff/tf|r pencere  ·  |cffffffff/tf ayar|r ayarlar ve çark düzeni  ·  |cffffffff/tf cark|r hazır mesaj çarkı  ·  |cffffffff/tf ekle <mesaj>|r  ·  |cffffffff/tf auto|r  ·  |cffffffff/tf gonder|r  ·  |cffffffff/tf etiket|r  ·  |cffffffff/tf test|r  ·  |cffffffff/tf offline|r çevrimdışı  ·  |cffffffff/tf sözlük|r çevrimdışı sözlük  ·  |cffffffff/tf görev|r açık görevi çevir  ·  |cffffffff/tf uygulama|r masaüstü penceresi  ·  |cffffffff/tf lang en|r English"))
    end
end)

local events = CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("PLAYER_ENTERING_WORLD")
events:RegisterEvent("PLAYER_REGEN_ENABLED")
events:RegisterEvent("PLAYER_REGEN_DISABLED")
events:RegisterEvent("DISPLAY_SIZE_CHANGED")
events:RegisterEvent("UI_SCALE_CHANGED")
events:SetScript("OnEvent", Safe(function(self, event, arg1)
    if event == "ADDON_LOADED" then
        if arg1 ~= ADDON_NAME then return end
        PolyglotChatTranslatorDB = PolyglotChatTranslatorDB or {}
        DB = PolyglotChatTranslatorDB
        DB.stripOK = nil                                 -- önceki sürümün şerit kaydı (artık kullanılmıyor)
        -- Fork: on the first start "my language" is the game client's language (German on a German client,
        -- English on an English one), and so is the interface where it has one (German, English, Turkish).
        -- A Turkish "my language" left from the original's default only stays on a Turkish client. The
        -- desktop program follows the addon's languages; everything can be changed later (settings).
        if not DB.forkDefaults then
            DB.forkDefaults = 1
            local client = LocaleLanguage()
            DB.uiLanguage, DB.askLanguage = F.UI_LANGUAGES[client] and client or "en", nil
            if not TF.IsLanguage(DB.offlineMy) or (DB.offlineMy == "tr" and client ~= "tr") then
                DB.offlineMy = TF.IsLanguage(client) and client or "en"
                DB.bridgeMy = nil
            end
            if not TF.IsLanguage(DB.offlineGame) or DB.offlineGame == DB.offlineMy then
                DB.offlineGame = DB.offlineMy == "en" and "de" or "en"
            end
            DB.languagesSet = true
            DB.setupPending = true                       -- three questions, once (F.OfferSetup)
        end
        if not F.UI_LANGUAGES[DB.uiLanguage] then DB.uiLanguage = "en" end
        if DB.active == nil then DB.active = true end
        if DB.autoIn == nil then DB.autoIn = true end               -- foreign lines are translated on their own
        if DB.autoInEnglish == nil then DB.autoInEnglish = true end -- ... English ones too
        if DB.autoInPublic == nil then DB.autoInPublic = false end  -- ... but not public channels and yells
        if DB.programSeen == nil and (DB.bridgeFork ~= nil or DB.pushProgram or DB.bridgeMy) then DB.programSeen = true end
        F.AlonePublic()                               -- without a program: public channels too
        if not DB.windowDefault then                     -- once, also after an update: translations in their own window
            DB.windowDefault, DB.showWindow = 1, true
        end
        if DB.autoInCombat == nil then DB.autoInCombat = false end  -- in combat: show in the desktop window
        if DB.perPlayer == nil then DB.perPlayer = true end         -- whispers go out in the recipient's language
        if DB.spellcheck == nil then DB.spellcheck = true end       -- messages in my language: spelling corrected
        if type(DB.players) ~= "table" then DB.players = {} end
        if not DB.shiftEnterTranslates then           -- Enter olduğu gibi, Shift+Enter çevirerek gönderir
            DB.shiftEnterTranslates = true
            DB.auto = false
        end
        if DB.marker == nil then DB.marker = true end
        if DB.autosend == nil then DB.autosend = true end
        if DB.chatBar == nil then DB.chatBar = true end
        if DB.chatBarLocked == nil then DB.chatBarLocked = true end
        if DB.fixFont == nil then DB.fixFont = true end
        if DB.offlineAlways == nil then DB.offlineAlways = false end
        if DB.questAuto == nil then DB.questAuto = true end   -- görevler kendiliğinden çevrilir (ayarlardan kapatılır)
        if not TF.IsLanguage(DB.offlineMy) then DB.offlineMy = DB.uiLanguage == "tr" and "tr" or "de" end
        if not TF.IsLanguage(DB.offlineGame) then DB.offlineGame = "en" end
        -- Diller oyunda seçildiyse program onlara uyar: etiket, görev dili ve bellek baştan seçilen dille
        -- başlar, programın ilk yanıtı beklenmez. Program eski sürümse (bridgeFollows false) onun dili kalır.
        if DB.languagesSet and DB.bridgeFollows ~= false then DB.bridgeMy = DB.offlineMy end
        if TF.Offline and TF.Offline.SetUserPhrases then TF.Offline.SetUserPhrases(DB.userPhrases) end
        if type(DB.replies) ~= "table" then
            DB.replies = {}
            for i, reply in ipairs(DEFAULT_REPLIES) do DB.replies[i] = { label = T(reply[1]), text = reply[2] } end
        end
        for i, reply in ipairs(DB.replies) do            -- simgesi olmayan eski kayıtlara sırasına göre simge
            if not reply.icon then reply.icon = TF.ICONS[(i - 1) % 10 + 1] end
        end
        Fire("settings")
    elseif event == "PLAYER_LOGIN" then
        playerGUID = UnitGUID("player")
        Layout()
        SetupIncoming()
        SetupOutgoing()
        FixChatFonts()
        F.ApplyChatFont()
        C_Timer.After(5, Safe(function() F.ApplyChatFont() end))   -- fonts a chat addon builds after login
        F.BindPush()
        -- Remembered from the last session: lines go out at once and the program delivers them, without
        -- waiting for a first answer (asking needs the keyboard, which is not free while the player moves).
        if DB and DB.pushProgram then F.pushSeen = true end
    elseif event == "PLAYER_REGEN_DISABLED" then
        F.PushClose()
        F.CancelUnasked("combat")                        -- fork: the keys belong to the fight
        if TF.HideSetup then TF.HideSetup() end
    elseif event == "PLAYER_REGEN_ENABLED" then
        if not F.pushBound then                          -- fork: could not be bound during a fight
            F.BindPush()
            if F.pushBound then SendLanguages() end      -- the program may ask before it types from now on
        end
        F.ReleaseLines()                                 -- fork: incoming lines kept during the fight
        F.OfferSetup()
    elseif event == "PLAYER_ENTERING_WORLD" then
        self:UnregisterEvent("PLAYER_ENTERING_WORLD")
        C_Timer.After(3, function()
            SendToApp(KIND_PING, "ping")
            SendLanguages()                              -- program dilleri oyundan alır (seçildiyse)
        end)
        -- Fork: lines are only translated on their own once the desktop program has answered in this
        -- session. Ask it once after login (it answers without translating).
        C_Timer.After(6, Safe(function()
            if F.Active() and DB.autoIn then F.EnsurePing() end
        end))
        C_Timer.After(1, Safe(FixChatFonts))             -- sonradan oluşturulan yazma kutuları için
        C_Timer.After(8, Safe(function()
            F.Welcome()
            F.OfferSetup()
        end))
        C_Timer.After(25, Safe(function() TF.ProgramCheck() end))
    else
        Layout()
    end
end))
