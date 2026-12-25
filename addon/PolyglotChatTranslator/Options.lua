-- PolyglotChatTranslator ayar sayfası: oyunun Options > AddOns listesinde görünür.
-- Üç sekme: Sohbet (sohbet çevirisi, sohbet düğmeleri, çevrimdışı sözlük, masaüstü programı),
-- Görevler (kendiliğinden çeviri, görev paketinin durumu, görev kütüphanesi) ve Hazır mesajlar
-- (çarkın düzenleyicisi: simge, çarkta görünen yazı, gönderilecek mesaj).

local TF = _G.PolyglotChatTranslator
local ui = TF.ui
local T = TF.T

local ROW_HEIGHT, LEFT = 28, 16
local ICON_X, LABEL_X, TEXT_X, TRANSLATE_X, UP_X, DOWN_X, DELETE_X = LEFT, LEFT + 36, LEFT + 196, LEFT + 440, LEFT + 498, LEFT + 524, LEFT + 550
local COLUMN = 300                                       -- iki sütunlu işaret kutularında sağ sütun
local PAGE_TOP = -100                                    -- sekmelerin altı
local GREY, WHITE = { 0.7, 0.7, 0.7 }, { 1, 1, 1 }
local GREEN, ORANGE, RED = { 0.4, 0.87, 0.4 }, { 1, 0.6, 0.2 }, { 0.87, 0.4, 0.4 }

local panel = CreateFrame("Frame", "PolyglotChatTranslatorOptions")
panel.name = "PolyglotChatTranslator"
panel:Hide()
-- Hafif koyu zemin: Options penceresinin arkasındaki oyun dünyası yazıları karıştırmasın.
local backdrop = panel:CreateTexture(nil, "BACKGROUND")
backdrop:SetColorTexture(0, 0, 0, 0.55)
backdrop:SetAllPoints()
TF.optionsPanel = panel

local rows, checks, addButton, picker = {}, {}, nil, nil
local myLanguageButton, gameLanguageButton, bridgeStatus
local pages, tabs, selectedTab = {}, {}, "auto"         -- fork: opens on the everyday settings
local quest = {}                                         -- Görevler sekmesinin yazıları ve düğmeleri

--------------------------------------------------------------------------------------------
-- Simge seçici
--------------------------------------------------------------------------------------------
local function ShowPicker(index, anchor)
    if not picker then
        picker = ui.Panel(UIParent, 0.97)
        picker:SetFrameStrata("TOOLTIP")
        picker:SetClampedToScreen(true)
        picker:EnableMouse(true)
        local columns, size, gap = 8, 30, 3
        picker:SetSize(columns * (size + gap) + gap + 8, math.ceil(#TF.ICONS / columns) * (size + gap) + gap + 34)
        ui.Label(picker, T("Simge seçin"), 13):SetPoint("TOPLEFT", 8, -7)
        ui.Button(picker, "X", 24, function() picker:Hide() end):SetPoint("TOPRIGHT", -4, -4)
        for i, texture in ipairs(TF.ICONS) do
            local button = CreateFrame("Button", nil, picker)
            button:SetSize(size, size)
            button:SetPoint("TOPLEFT", 4 + gap + ((i - 1) % columns) * (size + gap), -30 - math.floor((i - 1) / columns) * (size + gap))
            local icon = button:CreateTexture(nil, "ARTWORK")
            icon:SetAllPoints()
            icon:SetTexture(texture)
            button:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
            button:SetScript("OnClick", TF.Safe(function()
                TF.UpdateReply(picker.index, "icon", texture)
                picker:Hide()
            end))
        end
    end
    if picker:IsShown() and picker.index == index then
        picker:Hide()
        return
    end
    picker.index = index
    picker:ClearAllPoints()
    picker:SetPoint("TOPLEFT", anchor, "TOPRIGHT", 6, 0)
    picker:Show()
end

--------------------------------------------------------------------------------------------
-- Yardımcılar
--------------------------------------------------------------------------------------------
-- Bölüm başlığı: altın yazı, yanında gri açıklama, altında ince çizgi.
local function Section(parent, text, y, note)
    local header = ui.Label(parent, text, 15)
    header:SetPoint("TOPLEFT", LEFT, y)
    if note then ui.Label(parent, note, 12, GREY):SetPoint("LEFT", header, "RIGHT", 12, 0) end
    local line = parent:CreateTexture(nil, "ARTWORK")
    line:SetColorTexture(1, 0.82, 0, 0.25)
    line:SetHeight(1)
    line:SetPoint("TOPLEFT", parent, "TOPLEFT", LEFT, y - 19)
    line:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -LEFT, y - 19)
    return header
end

-- Ayar işaret kutuları; settings: { anahtar, yazı, ipucu }. İki sütun, columns = 1 ise tek sütun.
local function Checks(parent, settings, y, columns)
    columns = columns or 2
    for i, setting in ipairs(settings) do
        local check = ui.Check(parent, setting[2], setting[1], { setting[2], setting[3] })
        check:SetPoint("TOPLEFT", LEFT - 2 + ((i - 1) % columns) * COLUMN, y - math.floor((i - 1) / columns) * 28)
        -- Uzun yazı yandaki sütunun altına taşmasın: sığmayan kısım "..." olur, tamamı ipucunda.
        check.label:SetWidth(columns == 1 and 560 or 266)
        check.label:SetWordWrap(false)
        check.label:SetJustifyH("LEFT")
        checks[#checks + 1] = check
    end
end

-- Gri, sarmalı açıklama yazısı.
local function Note(parent, text, y, width)
    local fs = ui.Label(parent, text, 12, GREY)
    fs:SetPoint("TOPLEFT", LEFT, y)
    fs:SetWidth(width or 590)
    fs:SetWordWrap(true)
    return fs
end

--------------------------------------------------------------------------------------------
-- Hazır mesaj satırları
--------------------------------------------------------------------------------------------
local function EditBox(parent, width, onSave)
    local box = CreateFrame("EditBox", nil, parent, "InputBoxTemplate")
    box:SetAutoFocus(false)
    box:SetSize(width, 24)
    box:SetFont(ChatFontNormal:GetFont(), 13, "")
    box:SetMaxLetters(255)
    local function Save(self)
        local text = self:GetText():match("^%s*(.-)%s*$")
        if text ~= "" and text ~= self.saved then onSave(text) end
    end
    box:SetScript("OnEnterPressed", TF.Safe(function(self)
        Save(self)
        self:ClearFocus()
    end))
    box:SetScript("OnEditFocusLost", TF.Safe(Save))
    box:SetScript("OnEscapePressed", function(self)
        self:SetText(self.saved or "")
        self:ClearFocus()
    end)
    return box
end

local function Row(parent, index, y)
    local row = {}
    row.icon = CreateFrame("Button", nil, parent)
    row.icon:SetSize(26, 26)
    row.icon:SetPoint("TOPLEFT", ICON_X, y)
    row.icon.texture = row.icon:CreateTexture(nil, "ARTWORK")
    row.icon.texture:SetAllPoints()
    row.icon:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
    row.icon:SetScript("OnClick", TF.Safe(function(self) ShowPicker(index, self) end))
    ui.AddTip(row.icon, { T("Simge"), T("Tıklayıp çarkta görünecek simgeyi seçin.") })

    row.label = EditBox(parent, 150, function(text) TF.UpdateReply(index, "label", text) end)
    row.label:SetPoint("TOPLEFT", LABEL_X + 6, y - 1)
    row.text = EditBox(parent, 232, function(text) TF.UpdateReply(index, "text", text) end)
    row.text:SetPoint("TOPLEFT", TEXT_X + 6, y - 1)

    row.translate = ui.Button(parent, T("Çevir"), 52, function()
        local label = row.label:GetText():match("^%s*(.-)%s*$")
        if label == "" then return end
        row.label:ClearFocus()                           -- çevirinin geri dönebilmesi için odak bırakılır
        row.text:ClearFocus()
        TF.UpdateReply(index, "label", label)
        local sent, reason = TF.TranslateToGame(label, T("[hazır mesaj]"), function(result, how)
            if result then
                TF.UpdateReply(index, "text", result)
            elseif how == "offline" then
                TF.Print(T("Çevrimdışı sözlükte karşılık bulunamadı."))
            else
                TF.Print(T("Çeviri gelmedi; masaüstü köprüsü açık mı?"))
            end
        end)
        if not sent then TF.Print(T("Şu an çeviri alınamıyor (") .. reason .. ").") end
    end)
    row.translate:SetPoint("TOPLEFT", TRANSLATE_X, y)
    ui.AddTip(row.translate, { T("Çevir"), T("Soldaki yazıyı oyun diline çevirip mesaj kutusuna yazar.") })

    row.up = ui.Button(parent, "^", 22, function() TF.MoveReply(index, -1) end)
    row.up:SetPoint("TOPLEFT", UP_X, y)
    ui.AddTip(row.up, { T("Yukarı taşı") })
    row.down = ui.Button(parent, "v", 22, function() TF.MoveReply(index, 1) end)
    row.down:SetPoint("TOPLEFT", DOWN_X, y)
    ui.AddTip(row.down, { T("Aşağı taşı") })
    row.delete = ui.Button(parent, T("Sil"), 38, function() TF.RemoveReply(index) end)
    row.delete:SetPoint("TOPLEFT", DELETE_X, y)

    row.widgets = { row.icon, row.label, row.text, row.translate, row.up, row.down, row.delete }
    return row
end

--------------------------------------------------------------------------------------------
-- Durum yazıları
--------------------------------------------------------------------------------------------
local function Paint(fs, text, color)
    fs:SetText(text)
    fs:SetTextColor(color[1], color[2], color[3])
end

local function RefreshBridge()
    if not bridgeStatus then return end
    local alive = TF.bridgeAlive
    if alive == nil then
        Paint(bridgeStatus, T("Köprü: henüz denenmedi"), GREY)
    elseif alive then
        Paint(bridgeStatus, T("Köprü: bağlı"), GREEN)
    else
        Paint(bridgeStatus, T("Köprü: uygulama yanıt vermiyor"), RED)
    end
end

local FROM = {
    bridge = "masaüstü programındaki \"Benim dilim\"",
    pack = "kurulu tek görev paketi",
    offline = "çevrimdışı sözlükteki \"Benim dilim\"",
}
local FONTS = {
    ["game-letters"] = "Yazı tipi: oyunun kendi yazı tipi; yazı tipinde olmayan harfler en yakın harfle yazılır (ş, ğ, ı: s, g, i).",
    game = "Yazı tipi: oyunun kendi yazı tipi.",
    open = "Yazı tipi: dilin bütün harflerini içeren açık lisanslı yazı tipi (Alegreya, Metamorphous).",
}

local function Thousands(n)
    local s = tostring(n)
    while true do
        local changed
        s, changed = s:gsub("^(%d+)(%d%d%d)", "%1.%2")
        if changed == 0 then return s end
    end
end

local function RefreshQuests()
    if not quest.language or not TF.QuestStatus then return end
    local s = TF.QuestStatus(selectedTab == "quests")
    Paint(quest.language, T("Görev dili: ") .. s.name .. " (" .. s.lang:upper() .. ")  |cff999999·  "
        .. T(FROM[s.from]) .. "|r", WHITE)

    if s.retail then
        Paint(quest.pack, T("Retail'de görev paketleri kullanılmaz; görevler masaüstü programıyla çevrilir."), GREY)
    elseif s.packInstalled then
        local text = T("Kurulu: ") .. s.packName
        if s.count then text = text .. "  ·  " .. Thousands(s.count) .. T(" görev") end
        if s.build then text = text .. "  ·  WoW Forever " .. s.build end
        Paint(quest.pack, text, GREEN)
    elseif s.packName then
        Paint(quest.pack, T("Kurulu değil: CurseForge'dan \"%s\" eklentisini kurun; görevlerin çoğu masaüstü programı olmadan çevrilir."):format(s.packName), ORANGE)
    else
        Paint(quest.pack, T("Bu dil için görev paketi yok; görevler masaüstü programıyla çevrilir."), GREY)
    end

    local others = {}
    for _, code in ipairs(s.installed) do others[#others + 1] = code:upper() end
    if #others > 1 then
        Paint(quest.packs, T("Kurulu görev paketleri: ") .. table.concat(others, ", ")
            .. T("  (hangisinin kullanılacağını görev dili belirler)"), GREY)
    else
        quest.packs:SetText("")
    end
    quest.box:SetHeight(#others > 1 and 100 or 80)       -- boş satır kalmasın
    Paint(quest.font, T(FONTS[s.font]), GREY)

    Paint(quest.library, T("Bu dilde kayıtlı: ") .. s.library .. T(" görev"), s.library > 0 and WHITE or GREY)
    if not quest.armed then quest.clear:SetOn(s.library > 0) end
end

local function Refresh()
    if #rows == 0 then return end
    for _, check in ipairs(checks) do check:SetChecked(TF.GetSetting(check.key) and true or false) end
    myLanguageButton:SetText(T("Benim dilim: ") .. TF.LanguageName(TF.GetSetting("offlineMy")))
    gameLanguageButton:SetText(T("Oyun dili: ") .. TF.LanguageName(TF.GetSetting("offlineGame")))
    RefreshBridge()
    RefreshQuests()

    local replies = TF.GetReplies()
    for i, row in ipairs(rows) do
        local reply = replies[i]
        for _, widget in ipairs(row.widgets) do
            if reply then widget:Show() else widget:Hide() end
        end
        if reply then
            row.icon.texture:SetTexture(TF.ReplyIcon(i))
            row.label.saved, row.text.saved = reply.label, reply.text
            if not row.label:HasFocus() then row.label:SetText(reply.label) end
            if not row.text:HasFocus() then row.text:SetText(reply.text) end
            row.up:SetOn(i > 1)
            row.down:SetOn(i < #replies)
        end
    end
    addButton:ClearAllPoints()
    addButton:SetPoint("TOPLEFT", LEFT, rows[1].y - #replies * ROW_HEIGHT - 4)
    addButton:SetOn(#replies < TF.MAX_REPLIES)
    if picker and picker:IsShown() and not replies[picker.index] then picker:Hide() end
end

--------------------------------------------------------------------------------------------
-- Sekmeler
--------------------------------------------------------------------------------------------
local function SelectTab(name)
    if not pages[name] then name = "chat" end
    selectedTab = name
    for key, page in pairs(pages) do
        if key == name then page:Show() else page:Hide() end
        local tab = tabs[key]
        if key == name then tab:LockHighlight() else tab:UnlockHighlight() end
        tab.mark:SetShown(key == name)
    end
    ui.CloseLanguages()
    if picker then picker:Hide() end
    if name == "quests" then RefreshQuests() end
end

local function Page(name)
    local page = CreateFrame("Frame", nil, panel)
    page:SetPoint("TOPLEFT", panel, "TOPLEFT", 0, PAGE_TOP)
    page:SetPoint("BOTTOMRIGHT", panel, "BOTTOMRIGHT", 0, 0)
    pages[name] = page
    return page
end

local function Tab(name, text, x, width)
    local tab = ui.Button(panel, text, width or 150, function() SelectTab(name) end)
    tab:SetPoint("TOPLEFT", x, -64)
    tab.mark = tab:CreateTexture(nil, "OVERLAY")         -- seçiliyken altında altın çizgi
    tab.mark:SetColorTexture(1, 0.82, 0, 0.9)
    tab.mark:SetHeight(2)
    tab.mark:SetPoint("TOPLEFT", tab, "BOTTOMLEFT", 6, -1)
    tab.mark:SetPoint("TOPRIGHT", tab, "BOTTOMRIGHT", -6, -1)
    tabs[name] = tab
    return tab
end

--------------------------------------------------------------------------------------------
-- Sayfalar
--------------------------------------------------------------------------------------------
local function BuildChat(page)
    Section(page, T("Sohbet çevirisi"), 0)
    Checks(page, {
        { "auto", T("Her mesajı çevir"), T("Kapalı: Enter olduğu gibi gönderir, Shift+Enter çevirir. Açık: tam tersi.") },
        { "marker", T("Gelen mesajlara dil bağlantısı ekle"), T("Bağlantıya tıklayınca mesajın çevirisi sohbete yazılır.") },
        { "autosend", T("Tuş gönderimi (köprü oyuna yazar)"), T("Kapalıyken çeviriler panoda ve masaüstü penceresinde kalır.") },
        { "offlineAlways", T("Her zaman çevrimdışı çevir"), T("Açıkken çeviriyi eklentinin içindeki sözlük yapar (8 dil, oyun ifadeleri). Kapalıyken sözlük yalnızca masaüstü programı yanıt vermezse kullanılır.") },
    }, -26)

    Section(page, T("Sohbet düğmeleri ve yazı"), -96)
    Checks(page, {
        { "chatBar", T("Sohbet düğmeleri (Çevir, Masaüstü, Hazır)"), T("Sohbet sekmelerinin yanındaki düğmeleri gösterir.") },
        { "chatBarLocked", T("Sohbet düğmelerini kilitle"), T("Kilit açıkken düğmeler, başlarındaki kilit simgesinden sürüklenerek taşınır.") },
        { "cjkFont", T("Chat font that can show Japanese"), T("The game's chat font has no hiragana and katakana: they show as boxes. This uses a font that comes with the addon for chat text. Not needed and not used on Chinese, Korean and Japanese game clients.") },
        { "fixFont", T("Türkçe harfleri düzelt (yazma kutusu, balonlar)"), T("Sohbet yazma kutusunun ya da konuşma balonlarının yazı tipinde ş, ğ gibi harfler yoksa (kutucuk çıkıyorsa) sohbetin yazı tipini kullanır.") },
    }, -122)

    -- Çeviri dilleri: düğmeye tıklayınca dil listesi açılır (UI.lua); seçilen dil kaydedilir ve masaüstü
    -- programına gönderilir.
    Section(page, T("Diller"), -192, T("Masaüstü programı da bunları kullanır"))
    local languageTip = { T("Diller"), T("Tıklayınca dil listesi açılır. Masaüstü programı da bu dilleri kullanır; çevrimdışı sözlük bunların sekizini bilir.") }
    myLanguageButton = ui.Button(page, "", 180, function()
        ui.OpenLanguages(myLanguageButton, "offlineMy")
    end)
    myLanguageButton:SetPoint("TOPLEFT", LEFT, -220)
    ui.AddTip(myLanguageButton, languageTip)
    gameLanguageButton = ui.Button(page, "", 180, function()
        ui.OpenLanguages(gameLanguageButton, "offlineGame")
    end)
    gameLanguageButton:SetPoint("TOPLEFT", LEFT + 186, -220)
    ui.AddTip(gameLanguageButton, languageTip)
    ui.Button(page, T("Sözlük"), 100, function() TF.ShowDictionary() end):SetPoint("TOPLEFT", LEFT + 372, -220)

    local header = Section(page, T("Masaüstü programı"), -266)
    bridgeStatus = ui.Label(page, "", 12, GREY)
    bridgeStatus:SetPoint("LEFT", header, "RIGHT", 12, 0)
    ui.Button(page, T("Pencereyi aç"), 120, TF.ToggleWindow):SetPoint("TOPLEFT", LEFT, -294)
    ui.Button(page, T("Bağlantıyı dene"), 130, TF.Test):SetPoint("TOPLEFT", LEFT + 126, -294)
    local service = ui.Button(page, T("Çeviri servisi"), 220, function()
        TF.ToggleApp("settings")
        TF.Print(T("Çeviri servisinin ayarları masaüstünde açıldı (Alt+Tab): servis ve anahtar. Diller oyunda seçilir: /tf ayar."))
    end)
    service:SetPoint("TOPLEFT", LEFT + 262, -294)
    ui.AddTip(service, {
        T("Çeviri servisi"), T("Masaüstü köprüsünün ayar penceresini açar:"),
        T("çeviri servisi (Google Translate ya da bir yapay zekâ) ve kendi API anahtarınız."),
        T("Diller burada, yukarıda seçilir."),
    })
    Note(page, T("Masaüstü programı (PolyglotChatTranslator.exe) sohbeti ve paketlerde olmayan görevleri çevirir. Penceresi oyunun sol üst köşesini örtmemeli."), -330)
    Section(page, T("Troubleshooting"), -380)
    Checks(page, {
        { "debug", T("Keep a debug log"), T("Notes what happens to each chat line (recognised language, waiting, sent, answer). Written on logout or /reload to WTF\\...\\SavedVariables\\PolyglotChatTranslator.lua. Also: /tf debug, /tf debug show, /tf debug clear.") },
    }, -406, 1)
end

-- Fork: what is translated on its own
local function BuildAuto(page)
    Section(page, T("Translator"), 0)
    Checks(page, {
        { "active", T("Translator on (main switch, also the first chat button)"), T("Off: nothing is translated on its own and nothing runs in the background; your messages go out as typed. A click on a [DE] link still translates that line.") },
    }, -26, 1)

    Section(page, T("Incoming messages"), -66, T("read everything in your language"))
    Checks(page, {
        { "autoIn", T("Translate foreign-language messages on their own"), T("Say, party, raid, instance, guild and whispers: a line that is not in your language is followed by its translation and the language it came from. The built-in dictionary knows typical game chat; the desktop program translates everything.") },
        { "autoInEnglish", T("... English ones too"), T("Off: English lines are left alone (click their [DE] link when you want one translated).") },
        { "autoInPublic", T("... also public channels, yells and emotes"), T("Trade, General, LookingForGroup and yells. With the desktop program every translation takes about a second and one runs at a time; the built-in dictionary answers at once.") },
        { "showWindow", T("Show translations in a window of their own"), T("Instead of the chat, translations are collected in a movable window with time and channel, so a fast chat stays readable. Close it with the X; it opens again with the next translation. Also: /pct window.") },
        { "autoInCombat", T("In combat: show in the desktop window"), T("Incoming lines pause during combat and are translated right after it. On: they are shown in the desktop window during the fight instead. What you write is always translated.") },
    }, -92, 1)
    Note(page, T("With the desktop program: it translates a line in the background and brings the result into the game by itself, also while you move. The game's keyboard is held for an instant for that. While you type it waits and tries again for up to a minute; otherwise the line keeps its link."), -236)

    Section(page, T("Your replies"), -290, T("language buttons next to the chat"))
    Checks(page, {
        { "perPlayer", T("Whispers go out in the recipient's language"), T("The addon remembers the language each player last wrote in. A whisper to that player is translated into it, whatever language button is chosen. Shift+Enter sends as typed.") },
        { "review", T("Read first, then send: translations wait in the chat box"), T("On: your translated message is not sent by itself. It is put into the chat box, you read it, change it if you like and send it with Enter. Off: it is sent right away. Also the button next to the language buttons, or /pct review.") },
        { "rpMode", T("RP mode: messages go out as roleplay speech"), T("For roleplay servers: you type normally, and a message in your language in say, yell, emote, whisper, party or raid is rewritten by the desktop program as your character would say it. Text in ((double parentheses)) and messages starting with \"!\" go out as typed. Needs an AI service, such as the built-in local AI. Also: /pct rp.") },
        { "spellcheck", T("Check the spelling of messages in your language"), T("A message that goes out untranslated (your own language) is first corrected by the desktop program: spelling, grammar and punctuation, the wording stays. Needs an AI service there, such as the built-in local AI. Start a message with \"!\" to send it as typed.") },
    }, -316, 1)

    Note(page, T("The chat buttons show your language, English and the languages recognised in the chat (for example RU after someone wrote Russian). Click one to write in it; click your own language to send as typed. Also: /pct to ru, /pct on, /pct off."), -434)
end

local function BuildQuests(page)
    Section(page, T("Görev çevirisi"), 0)
    Checks(page, {
        { "questAuto", T("Görevleri kendiliğinden çevir"), T("Açık: paketteki ve daha önce çevrilmiş görevler açılınca çevrili görünür. Kapalı: görevler özgün metniyle açılır; görev penceresindeki dil düğmesiyle istediğinizi çevirebilirsiniz.") },
    }, -26, 1)
    Note(page, T("Açıkken paketteki ve daha önce çevrilmiş görevler, görev penceresi açılır açılmaz kendi dilinizde görünür. Görev penceresindeki mavi dil düğmesi açık görevi çevirir ya da özgün metne döndürür."), -58)

    Section(page, T("Görev paketi"), -104, T("Masaüstü programı olmadan çeviri"))
    local box = ui.Panel(page, 0.45)
    quest.box = box
    box:SetPoint("TOPLEFT", LEFT, -130)
    box:SetSize(590, 104)
    quest.language = ui.Label(box, "", 13, WHITE)
    quest.language:SetPoint("TOPLEFT", 10, -10)
    quest.pack = ui.Label(box, "", 13, WHITE)
    quest.pack:SetPoint("TOPLEFT", 10, -32)
    quest.pack:SetWidth(570)
    quest.pack:SetWordWrap(false)
    quest.font = ui.Label(box, "", 12, GREY)
    quest.font:SetPoint("TOPLEFT", 10, -56)
    quest.packs = ui.Label(box, "", 12, GREY)            -- yalnızca birden çok paket kuruluysa
    quest.packs:SetPoint("TOPLEFT", 10, -76)
    quest.font:SetWidth(570)
    quest.font:SetWordWrap(false)

    Section(page, T("Görev kütüphanesi"), -252)
    Note(page, T("Masaüstü programıyla çevrilen görevler burada saklanır (hesap geneli): aynı görev başka bir karakterle açılınca yeniden çevrilmez, hemen gelir."), -278)
    quest.library = ui.Label(page, "", 13, WHITE)
    quest.library:SetPoint("TOPLEFT", LEFT, -326)
    -- Silmek geri alınamaz: ilk tıklama sorar, birkaç saniye içinde ikinci tıklama siler.
    quest.clear = ui.Button(page, T("Kütüphaneyi temizle"), 180, function(self)
        if not quest.armed then
            quest.armed = true
            self:SetText(T("Emin misiniz? Yine tıklayın"))
            C_Timer.After(4, function()
                if quest.armed then
                    quest.armed = false
                    self:SetText(T("Kütüphaneyi temizle"))
                end
            end)
            return
        end
        quest.armed = false
        self:SetText(T("Kütüphaneyi temizle"))
        local removed = TF.ClearQuestLibrary()
        TF.Print(T("Görev kütüphanesi temizlendi: ") .. removed .. T(" görev silindi. Paketteki çeviriler duruyor."))
        RefreshQuests()
    end)
    quest.clear:SetPoint("TOPLEFT", LEFT + 300, -320)
    ui.AddTip(quest.clear, { T("Kütüphaneyi temizle"), T("Bu dildeki kayıtlı görev çevirilerini siler."),
        T("Görev paketindeki çeviriler silinmez."), T("Silmek için iki kez tıklayın.") })
end

local function BuildReplies(page)
    Section(page, T("Hazır mesajlar (çark)"), 0, T("Yazıp Enter'a basın; hemen kaydedilir ve çarka yansır."))
    ui.Label(page, T("Simge"), 12, GREY):SetPoint("TOPLEFT", ICON_X, -26)
    ui.Label(page, T("Çarkta görünen yazı"), 12, GREY):SetPoint("TOPLEFT", LABEL_X, -26)
    ui.Label(page, T("Gönderilecek mesaj (oyun dilinde)"), 12, GREY):SetPoint("TOPLEFT", TEXT_X, -26)

    for i = 1, TF.MAX_REPLIES do
        local y = -44 - (i - 1) * ROW_HEIGHT
        rows[i] = Row(page, i, y)
        rows[i].y = y
    end
    addButton = ui.Button(page, T("+ Yeni mesaj"), 120, function()
        if TF.AddReply(T("Yeni mesaj"), "New message") then
            local row = rows[#TF.GetReplies()]
            row.label:SetFocus()
            row.label:HighlightText()
        end
    end)
    ui.AddTip(addButton, { T("Yeni mesaj"), T("Yazıyı kendi dilinizde girin, sonra satırdaki Çevir ile oyun dilindeki karşılığını doldurun."), T("En fazla ") .. TF.MAX_REPLIES .. T(" mesaj.") })
    ui.Button(page, T("Çarkı aç"), 100, function() PolyglotChatTranslator_Wheel("down", "click") end)
        :SetPoint("LEFT", addButton, "RIGHT", 8, 0)
end

-- Fork: a short guide inside the game, so nobody has to look up the web page for the first steps.
local function BuildHelp(page)
    Section(page, T("First steps"), 0)
    -- Fork: reporting must be easy to find; the button shows the address ready to copy (same as /pct bug)
    ui.Button(page, T("Report a bug or suggest an improvement"), 290, function() TF.Report() end)
        :SetPoint("TOPRIGHT", page, "TOPRIGHT", -LEFT, 6)
    Note(page, T("1. Start the Windows program \"Polyglot Chat Translator\" and leave it running next to the game. The addon cannot reach the internet; the program does the translating.\n2. Type /pct test here. \"The connection works\" means both have found each other.\n3. That is all: lines in another language in party, raid, guild, say and whispers are now followed by their translation."), -28)

    Section(page, T("Every day"), -122)
    Note(page, T("Translator on or off: the first chat button, or /pct on and /pct off.\nReply in another language: click a language button next to the chat (for example RU), or /pct to ru. Click your own language to write as typed again.\nTranslate a single line: click the link at its end, for example [EN>DE].\nSend one message exactly as typed: start it with \"!\" or press Shift+Enter.\nTranslations in a window of their own: /pct window. Roleplay speech: /pct rp."), -150)

    Section(page, T("If nothing is translated"), -262)
    Note(page, T("Is the Windows program running, and is the game the window in front? Translations only arrive then.\nIs the translator on (first chat button), and \"Translate foreign-language messages on their own\" ticked on the first tab?\nGeneral, Trade and yells are only translated when you tick public channels.\nIn battlegrounds, boss fights and Mythic+ the game hides the chat from addons; nothing can be translated there.\nStill stuck: /pct debug switches a log on, /pct debug show prints its last entries. /pct bug shows where to report it."), -290)

    Section(page, T("Without internet"), -398)
    Note(page, T("In the Windows program, open Settings, choose the built-in local AI and click the set-up button. It downloads a language model once; after that everything runs on your own computer."), -426)
end

local function Build()
    local title = ui.Label(panel, "Polyglot Chat Translator", 17)
    title:SetPoint("TOPLEFT", LEFT, -14)
    ui.Label(panel, TF.VERSION, 12, GREY):SetPoint("TOPRIGHT", panel, "TOPRIGHT", -LEFT, -40)

    -- Arayüz dili: seçili olan pasif görünür; değişince arayüz yeniden yüklenir.
    ui.Label(panel, T("Arayüz dili:"), 13, GREY):SetPoint("TOPLEFT", LEFT + 255, -19)
    local german = ui.Button(panel, "Deutsch", 84, function() TF.SetLanguage("de") end)
    german:SetPoint("TOPLEFT", LEFT + 332, -12)
    german:SetOn(TF.GetSetting("uiLanguage") ~= "de")
    local turkish = ui.Button(panel, "Türkçe", 84, function() TF.SetLanguage("tr") end)
    turkish:SetPoint("TOPLEFT", LEFT + 420, -12)
    turkish:SetOn(TF.GetSetting("uiLanguage") ~= "tr")
    local english = ui.Button(panel, "English", 84, function() TF.SetLanguage("en") end)
    english:SetPoint("TOPLEFT", LEFT + 508, -12)
    english:SetOn(TF.GetSetting("uiLanguage") ~= "en")
    ui.Label(panel, T("Window: /pct  ·  This page: /pct settings  ·  First steps: tab \"Help\""), 12, GREY):SetPoint("TOPLEFT", LEFT, -40)

    -- Fork: the everyday settings come first, the guide last
    Tab("auto", T("Translate"), LEFT, 120)
    Tab("chat", T("Sohbet"), LEFT + 124, 120)
    Tab("replies", T("Hazır mesajlar"), LEFT + 248, 130)
    Tab("quests", T("Görevler"), LEFT + 382, 110)
    Tab("help", T("Help"), LEFT + 496, 110)
    BuildAuto(Page("auto"))
    BuildHelp(Page("help"))
    BuildChat(Page("chat"))
    BuildQuests(Page("quests"))
    BuildReplies(Page("replies"))
    SelectTab(selectedTab)

    panel:HookScript("OnHide", ui.CloseLanguages)
end

panel:SetScript("OnShow", TF.Safe(function()
    if #rows == 0 then Build() end
    Refresh()
end))
panel:SetScript("OnHide", function()
    if picker then picker:Hide() end
end)
TF.On("replies", Refresh)
TF.On("settings", Refresh)
TF.On("bridge", function() RefreshBridge() end)

-- Options > AddOns listesine kayıt
local category
if Settings and Settings.RegisterCanvasLayoutCategory and Settings.RegisterAddOnCategory then
    local ok, result = pcall(Settings.RegisterCanvasLayoutCategory, panel, "Polyglot Chat Translator")
    if ok and result then
        category = result
        pcall(Settings.RegisterAddOnCategory, category)
    end
elseif InterfaceOptions_AddCategory then
    pcall(InterfaceOptions_AddCategory, panel)
end

-- Ayar sayfasını açar (/tf ayar ve penceredeki Ayarlar düğmesi). tab: "chat", "quests" ya da "replies".
function TF.OpenOptions(tab)
    if type(tab) == "string" and tab ~= "" then         -- düğmeden çağrılınca ilk değer düğmedir
        selectedTab = tab
        if #rows > 0 then SelectTab(tab) end
    end
    if category and Settings and Settings.OpenToCategory then
        pcall(Settings.OpenToCategory, category.GetID and category:GetID() or category.ID)
    elseif InterfaceOptionsFrame_OpenToCategory then
        pcall(InterfaceOptionsFrame_OpenToCategory, panel)
    else
        TF.Print(T("Ayar sayfası: Esc > Options > AddOns > Polyglot Chat Translator"))
    end
end
TF.SelectOptionsTab = function(tab) SelectTab(tab) end     -- testler için
