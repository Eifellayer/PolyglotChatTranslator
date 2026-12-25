-- Fork: everything in one window (/pct, /pct settings, minimap button). It replaces the original's window and its
-- separate settings page: a list of pages on the left, the most important things on the first page.
--
-- Rule for the two colors of the speech bubbles, the same in the Windows program: parchment is always the
-- player's own language, blue is always the other one.

local TF = _G.PolyglotChatTranslator
local ui, style, F = TF.ui, TF.style, TF.F
local T = TF.T

local FRAME_NAME = "PolyglotChatTranslatorFrame"
local WIDTH, HEIGHT, RAIL, PAD = 820, 632, 196, 24
local W = WIDTH - RAIL - 2 * PAD                         -- width of a page's content
local BODY, SMALL, HEAD, TITLE = 14, 12, 19, 26

local frame, picker
local RefreshReplies, RefreshQuests, RefreshBridge

-- The pages, in the order of the list. Older names of the settings page's tabs still work (TF.OpenOptions).
local PAGES = {
    { key = "start", title = "Start" },
    { key = "own", title = "My messages" },
    { key = "replies", title = "Hazır mesajlar" },
    { key = "quests", title = "Görevler" },
    { key = "translate", title = "Translate a text" },
    { key = "dictionary", title = "Sözlük" },
    { key = "look", title = "Appearance" },
    { key = "help", title = "Help" },
}
local OLD_NAMES = { auto = "start", chat = "look" }

--------------------------------------------------------------------------------------------
-- Building blocks
--------------------------------------------------------------------------------------------
local function Heading(page, text, y)
    local fs = style.Text(page, text, HEAD, "text", "head")
    fs:SetPoint("TOPLEFT", 0, y)
    return fs
end

local function Note(parent, text, y, width, role)
    local fs = style.Text(parent, text, SMALL, role or "dim")
    fs:SetPoint("TOPLEFT", 0, y)
    fs:SetWidth(width or W)
    fs:SetWordWrap(true)
    fs:SetSpacing(3)
    return fs
end

local function Setting(key)
    return function() return TF.GetSetting(key) end, function(on) TF.SetSetting(key, on) end
end

-- A switch with a name and a line that says what it does, below a thin rule. key: a setting, or a pair of
-- functions { get, set }. program: only the Windows program can do it, so the row is grey while there is none.
-- Returns the y below the row.
local function Row(page, y, title, note, key, program)
    local get, set
    if type(key) == "table" then get, set = key[1], key[2] else get, set = Setting(key) end
    style.Rule(page, y)
    local name = style.Text(page, title, BODY)
    name:SetPoint("TOPLEFT", 0, y - 8)
    local about = Note(page, note, y - 27, W - 62)
    local height = 27 + math.max(14, about:GetStringHeight() or 14) + 9
    local toggle = style.Toggle(page, get, set)
    toggle:SetPoint("TOPRIGHT", page, "TOPRIGHT", 0, y - (height - 24) / 2)
    toggle.name = title
    if program then
        local only = style.Text(page, T("Only with the Windows program."), SMALL, "gold")
        only:SetPoint("LEFT", name, "RIGHT", 10, 0)
        toggle.locked, toggle.refuse = F.NoProgram, function() F.ForProgram(title) end
        toggle.words = function(locked)
            name:SetRole(locked and "dim" or "text")
            only:SetShown(locked)
        end
    end
    frame.toggles[#frame.toggles + 1] = toggle
    return y - height, toggle
end

-- One of several choices: a card with a round mark. card:Choose(on) shows whether it is the chosen one.
local function Card(page, title, note, width, height, onClick)
    local card = CreateFrame("Button", nil, page)
    card:SetSize(width, height)
    local box = style.Box(card, 8, "win", "line")
    local ring = style.Shape(card, "Round", 20, "dim", "BORDER")
    ring:SetPoint("TOPLEFT", 14, -12)
    local hole = style.Shape(card, "Round", 16, "win", "ARTWORK")
    hole:SetPoint("CENTER", ring, "CENTER")
    local dot = style.Shape(card, "Round", 10, "gold", "OVERLAY")
    dot:SetPoint("CENTER", ring, "CENTER")
    style.Text(card, title, BODY):SetPoint("TOPLEFT", 44, -12)
    card.note = style.Text(card, note, SMALL, "dim")
    card.note:SetPoint("TOPLEFT", 44, -31)
    function card:Choose(on)
        self.chosen = on and true or false
        box:Set(on and "raise" or "win", on and "gold" or "line")
        ring:SetRole(on and "gold" or "dim")
        hole:SetRole(on and "raise" or "win")
        if on then dot:Show() else dot:Hide() end
    end
    card:SetScript("OnClick", TF.Safe(onClick))
    card:Choose(false)
    return card
end

-- Speech bubble that opens the list of languages. role: "mine" or "foreign".
local function Bubble(page, role, title, which)
    local bubble = CreateFrame("Button", nil, page)
    bubble:SetSize(W / 2 + 6, 88)
    if role == "foreign" then style.Fill(bubble, 16, "win", 0, -3) end      -- a gap where the two overlap
    style.Fill(bubble, 16, role, 1)
    local tail = style.Shape(bubble, "Tail", 11, role)
    if role == "mine" then
        tail:SetPoint("TOPLEFT", bubble, "BOTTOMLEFT", 26, 0)
    else
        tail:SetTexCoord(1, 0, 0, 1)
        tail:SetPoint("TOPRIGHT", bubble, "BOTTOMRIGHT", -26, 0)
    end
    local ink = role .. "Ink"
    style.Text(bubble, title, SMALL, ink):SetPoint("TOPLEFT", 18, -11)
    bubble.language = style.Text(bubble, "", 28, ink, "head")
    bubble.language:SetPoint("TOPLEFT", 18, -26)
    local caret = style.Shape(bubble, "Caret", 16, ink)
    caret:SetPoint("LEFT", bubble.language, "RIGHT", 8, -1)
    bubble.note = style.Text(bubble, "", SMALL, ink)
    bubble.note:SetPoint("TOPLEFT", 18, -62)
    bubble:SetScript("OnClick", TF.Safe(function(self) ui.OpenLanguages(self, which) end))
    ui.AddTip(bubble, { title, T("Click to choose from 35 languages. The Windows program follows by itself."),
        T("The built-in dictionary knows eight of them.") })
    return bubble
end

-- One channel to tick, with the channel's chat color.
local CHANNELS = {
    whisper = { "Whisper", 1, 0.5, 1 }, party = { "Party", 0.67, 0.67, 1 }, raid = { "Raid", 1, 0.5, 0.1 },
    guild = { "Guild", 0.25, 0.9, 0.25 }, say = { "Say", 1, 1, 1 }, yell = { "Yell", 1, 0.32, 0.32 },
    trade = { "Trade", 1, 0.75, 0.75 }, general = { "General", 1, 0.75, 0.75 }, lfg = { "Group search", 1, 0.75, 0.75 },
    emote = { "Emotes", 1, 0.55, 0.3 }, other = { "Other channels", 1, 0.75, 0.75 },
}
local function Chip(page, key)
    local def = CHANNELS[key]
    local chip = CreateFrame("Button", nil, page)
    local box = style.Box(chip, 6, "win", "line")
    local label = style.Text(chip, T(def[1]), 13)
    label:SetPoint("LEFT", 32, 0)
    chip:SetSize(math.ceil(label:GetStringWidth() or 60) + 43, 28)
    local square = chip:CreateTexture(nil, "BORDER")
    square:SetTexture("Interface\\Buttons\\WHITE8X8")
    square:SetSize(15, 15)
    square:SetPoint("LEFT", 10, 0)
    square:SetVertexColor(def[2], def[3], def[4])
    local hole = chip:CreateTexture(nil, "ARTWORK")
    hole:SetTexture("Interface\\Buttons\\WHITE8X8")
    hole:SetSize(11, 11)
    hole:SetPoint("CENTER", square, "CENTER")
    style.Paint(function() hole:SetVertexColor(style.Color("win")) end)
    local check = style.Shape(chip, "Check", 15, "black", "OVERLAY")
    check:SetPoint("CENTER", square, "CENTER")
    chip.key = key
    function chip:Update()
        local on = F.ChannelOn(self.key)
        self.value = on
        box:Set(on and "raise" or "win", on and "edge" or "line")
        label:SetRole(on and "text" or "dim")
        if on then check:Show() hole:Hide() else check:Hide() hole:Show() end
        self:SetAlpha(TF.GetSetting("autoIn") and 1 or 0.45)
    end
    chip:SetScript("OnClick", TF.Safe(function(self) F.SetChannel(self.key, not F.ChannelOn(self.key)) end))
    return chip
end

-- Lays widgets out in lines like words. Returns the y below them.
local function Flow(widgets, y, gap)
    local x = 0
    for _, widget in ipairs(widgets) do
        local width = widget:GetWidth()
        if type(width) ~= "number" then width = 100 end
        if x > 0 and x + width > W then x, y = 0, y - 28 - gap end
        widget:SetPoint("TOPLEFT", x, y)
        x = x + width + gap
    end
    return y - 28
end

local function TextBox(parent, height, y)
    local box = CreateFrame("Frame", nil, parent)
    box:SetSize(W, height)
    box:SetPoint("TOPLEFT", 0, y)
    style.Box(box, 8, "rail", "line")
    box.text = style.Text(box, "", BODY, "text", "chat")
    box.text:SetPoint("TOPLEFT", 12, -9)
    box.text:SetPoint("BOTTOMRIGHT", -12, 8)
    box.text:SetJustifyV("TOP")
    box.text:SetWordWrap(true)
    return box
end

--------------------------------------------------------------------------------------------
-- Start
--------------------------------------------------------------------------------------------
local HIDE_AFTER = { 10, 20, 40, 60, 0 }                 -- seconds, 0: the extra window stays

local function HideText()
    local seconds = TF.Window.HideAfter()
    return seconds == 0 and T("stays open") or T("%d seconds"):format(seconds)
end

local function BuildStart(page)
    local master = style.Toggle(page, function() return TF.GetSetting("active") ~= false end, TF.SetActive)
    master:SetPoint("TOPRIGHT", page, "TOPRIGHT", -36, 42)
    frame.toggles[#frame.toggles + 1] = master
    frame.master = style.Text(page, "", 15)
    frame.master:SetPoint("RIGHT", master, "LEFT", -10, 0)

    frame.myLanguage = Bubble(page, "mine", T("My language"), "offlineMy")
    frame.myLanguage:SetPoint("TOPLEFT", 0, 0)
    frame.myLanguage.note:SetText(T("How you read messages from others."))
    frame.gameLanguage = Bubble(page, "foreign", T("I write in"), "offlineGame")
    frame.gameLanguage:SetPoint("TOPRIGHT", 0, -16)
    frame.gameLanguage:SetFrameLevel((tonumber(frame.myLanguage:GetFrameLevel()) or 5) + 3)

    Heading(page, T("Who translates?"), -130)
    frame.withProgram = Card(page, T("With the Windows program"), T("Whole sentences in 35 languages"), W / 2 - 5, 74, function()
        if TF.GetSetting("solo") then F.SetSolo(false) end
        TF.SetSetting("offlineAlways", false)
        if F.Standalone() then                           -- nothing to switch to yet
            TF.Print(T("Download the free Windows program, install and start it. Polyglot then finds it by itself: ")
                .. TF.DOWNLOAD_URL .. "/releases/latest")
        end
    end)
    frame.withProgram:SetPoint("TOPLEFT", 0, -158)
    frame.programDot = style.Shape(frame.withProgram, "Round", 9, "dim")
    frame.programDot:SetPoint("TOPLEFT", 44, -53)
    frame.programState = style.Text(frame.withProgram, "", SMALL)
    frame.programState:SetPoint("LEFT", frame.programDot, "RIGHT", 7, 0)
    frame.addonOnly = Card(page, T("Only the addon"), T("Simple sentences in 8 languages"), W / 2 - 5, 74, function()
        F.SetSolo(true)
    end)
    frame.addonOnly:SetPoint("TOPRIGHT", 0, -158)
    style.Text(frame.addonOnly, T("Built-in dictionary"), SMALL, "dim"):SetPoint("TOPLEFT", 44, -50)

    Heading(page, T("Translate messages from others by itself"), -250)
    local auto = style.Toggle(page, Setting("autoIn"))
    auto:SetPoint("TOPRIGHT", 0, -249)
    frame.toggles[#frame.toggles + 1] = auto
    frame.chips = {}
    for i, key in ipairs(F.CHANNELS) do frame.chips[i] = Chip(page, key) end
    local y = Flow(frame.chips, -282, 8) - 14

    y = Row(page, y, T("English messages too"), T("Switch this off if you read English well."), "autoInEnglish")
    y = Row(page, y, T("Show translations in an extra window"),
        T("Otherwise they stand between the lines of the chat."), "showWindow")
    frame.hideLabel = style.Text(page, T("Hide it when nothing new comes, after:"), SMALL, "dim")
    frame.hideLabel:SetPoint("TOPLEFT", 0, y - 6)
    frame.hideAfter = style.Button(page, "", 126, function()
        local now = TF.Window.HideAfter()
        local nextOne = HIDE_AFTER[1]
        for i, seconds in ipairs(HIDE_AFTER) do
            if seconds == now then nextOne = HIDE_AFTER[i % #HIDE_AFTER + 1] end
        end
        TF.SetSetting("windowHide", nextOne)
    end)
    frame.hideAfter:SetPoint("LEFT", frame.hideLabel, "RIGHT", 10, 0)
    ui.AddTip(frame.hideAfter, { T("How long the extra window stays"), T("Click to change. While the mouse is over it, it does not hide.") })
end

--------------------------------------------------------------------------------------------
-- My messages
--------------------------------------------------------------------------------------------
local function BuildOwn(page)
    local y = 0
    y = Row(page, y, T("Translate every message"),
        T("Enter sends the translation, Shift+Enter sends exactly what you typed. Off: the other way round."), "auto")
    y = Row(page, y, T("Read first, then send"),
        T("The translation waits in the chat box until you press Enter again."), "review")
    y = Row(page, y, T("Whisper in the other player's language"),
        T("Polyglot remembers the language somebody last wrote to you in."), "perPlayer")
    y = Row(page, y, T("Check spelling"),
        T("Corrects messages in your own language before they are sent. Needs the Windows program with an AI."), "spellcheck", true)
    y = Row(page, y, T("Roleplay"),
        T("Rewrites your messages the way your character would talk. Needs the Windows program with an AI."), "rpMode", true)
    y = Row(page, y, T("Let the Windows program send"),
        T("It types the translation into the chat for you. Off: the translation waits in the clipboard, Ctrl+V inserts it."), "autosend", true)
    style.Rule(page, y)
    Heading(page, T("Good to know"), y - 18)
    Note(page, T("Start a message with \"!\" to send it exactly as typed.\nThe language buttons next to the chat choose the language you write in. Your own language there means: send as typed."), y - 46)
end

--------------------------------------------------------------------------------------------
-- Quick messages: list to edit and send, wheel
--------------------------------------------------------------------------------------------
local function ShowPicker(index, anchor)
    if not picker then
        picker = ui.Panel(UIParent, 0.98)
        picker:SetFrameStrata("TOOLTIP")
        picker:SetClampedToScreen(true)
        picker:EnableMouse(true)
        local columns, size, gap = 8, 30, 3
        picker:SetSize(columns * (size + gap) + gap + 8, math.ceil(#TF.ICONS / columns) * (size + gap) + gap + 38)
        style.Text(picker, T("Simge seçin"), 13):SetPoint("TOPLEFT", 9, -10)
        style.Button(picker, "", 26, function() picker:Hide() end, "Cross"):SetPoint("TOPRIGHT", -4, -4)
        for i, texture in ipairs(TF.ICONS) do
            local button = CreateFrame("Button", nil, picker)
            button:SetSize(size, size)
            button:SetPoint("TOPLEFT", 4 + gap + ((i - 1) % columns) * (size + gap), -34 - math.floor((i - 1) / columns) * (size + gap))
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

local function ReplyBox(page, width, field, index)
    local function Save(self)
        local text = self:GetText():match("^%s*(.-)%s*$")
        if text ~= "" and text ~= self.saved then TF.UpdateReply(index, field, text) end
    end
    local box = style.EditBox(page, width, 13, Save)
    box:SetScript("OnEnterPressed", TF.Safe(function(self)
        Save(self)
        self:ClearFocus()
    end))
    box:SetScript("OnEscapePressed", function(self)
        self:SetText(self.saved or "")
        self:ClearFocus()
    end)
    return box
end

local REPLY_ROW = 33
local function ReplyRow(page, index, y)
    local row = {}
    row.icon = CreateFrame("Button", nil, page)
    row.icon:SetSize(26, 26)
    row.icon:SetPoint("TOPLEFT", 0, y - 1)
    row.icon.texture = row.icon:CreateTexture(nil, "ARTWORK")
    row.icon.texture:SetAllPoints()
    row.icon:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
    row.icon:SetScript("OnClick", TF.Safe(function(self) ShowPicker(index, self) end))
    ui.AddTip(row.icon, { T("Simge"), T("Tıklayıp çarkta görünecek simgeyi seçin.") })

    row.label = ReplyBox(page, 130, "label", index)
    row.label:SetPoint("TOPLEFT", 32, y)
    row.text = ReplyBox(page, 168, "text", index)
    row.text:SetPoint("TOPLEFT", 167, y)

    row.translate = style.Button(page, T("Çevir"), 84, function()
        local label = row.label:GetText():match("^%s*(.-)%s*$")
        if label == "" then return end
        row.label:ClearFocus()                           -- the answer needs the keyboard to be free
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
    row.translate:SetPoint("TOPLEFT", 340, y - 1)
    ui.AddTip(row.translate, { T("Çevir"), T("Soldaki yazıyı oyun diline çevirip mesaj kutusuna yazar.") })

    row.send = style.Button(page, T("Send"), 66, function(_, mouseButton)
        local reply = TF.GetReplies()[index]
        if not reply then return end
        if mouseButton == "RightButton" then
            if IsShiftKeyDown() then TF.RemoveReply(index) end
        elseif IsShiftKeyDown() then
            TF.PutInChat(reply.text)
        else
            TF.SendNow(reply.text)
        end
    end)
    row.send:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    row.send:SetPoint("TOPLEFT", 428, y - 1)
    ui.AddTip(row.send, function()
        local reply = TF.GetReplies()[index]
        return { reply and reply.label or "", reply and TF.Escape(reply.text) or "",
            T("Tık: sohbetin şu anki kanalına gönder"), T("Shift+tık: sohbet kutusuna yaz") }
    end)
    row.up = style.Button(page, "", 24, function() TF.MoveReply(index, -1) end, "Caret", true)
    row.up:SetPoint("TOPLEFT", 498, y - 1)
    ui.AddTip(row.up, { T("Yukarı taşı") })
    row.down = style.Button(page, "", 24, function() TF.MoveReply(index, 1) end, "Caret")
    row.down:SetPoint("TOPLEFT", 525, y - 1)
    ui.AddTip(row.down, { T("Aşağı taşı") })
    row.delete = style.Button(page, "", 24, function() TF.RemoveReply(index) end, "Cross")
    row.delete:SetPoint("TOPLEFT", 552, y - 1)
    ui.AddTip(row.delete, { T("Sil") })
    row.widgets = { row.icon, row.label, row.text, row.translate, row.send, row.up, row.down, row.delete }
    return row
end

local function BuildReplies(page)
    Note(page, T("Short messages for one click. Type the name in your language, the text goes out as it stands."), 0)
    style.Text(page, T("Name"), SMALL, "dim"):SetPoint("TOPLEFT", 40, -26)
    style.Text(page, T("Message"), SMALL, "dim"):SetPoint("TOPLEFT", 175, -26)
    frame.replyRows, frame.replyButtons = {}, {}
    for i = 1, TF.MAX_REPLIES do
        local row = ReplyRow(page, i, -44 - (i - 1) * REPLY_ROW)
        frame.replyRows[i], frame.replyButtons[i] = row, row.send
    end
    frame.addReplyRow = style.Button(page, T("+ Yeni mesaj"), 150, function()
        if TF.AddReply(T("Yeni mesaj"), "New message") then
            local row = frame.replyRows[#TF.GetReplies()]
            row.label:SetFocus()
            row.label:HighlightText()
        end
    end)

    local below = CreateFrame("Frame", nil, page)        -- moves up while there are few messages
    below:SetSize(W, 100)
    frame.repliesBelow = below
    Heading(below, T("Hazır mesaj çarkı"), 0)
    Note(below, T("Hold the key, move the mouse to a message, let go. Right-click or Esc cancels."), -28)
    style.Text(below, T("Çark tuşu:"), BODY):SetPoint("TOPLEFT", 0, -54)
    local key = style.Button(below, ui.WheelKey(), 160, function(self, mouseButton)
        if mouseButton == "RightButton" then
            local old1, old2 = GetBindingKey(ui.WHEEL_ACTION)
            if old1 then SetBinding(old1) end
            if old2 then SetBinding(old2) end
            SaveBindings(GetCurrentBindingSet())
            self:SetText(ui.WheelKey())
        else
            ui.CaptureWheelKey(self)
        end
    end)
    key:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    key:SetPoint("TOPLEFT", 90, -50)
    ui.AddTip(key, { T("Hazır mesaj çarkı tuşu"), T("Tık: yeni tuş ata, sonra tuşa basın (Esc: vazgeç)"), T("Sağ tık: atamayı kaldır") })
    style.Button(below, T("Çarkı aç"), 110, function() PolyglotChatTranslator_Wheel("down", "click") end)
        :SetPoint("LEFT", key, "RIGHT", 8, 0)
end

RefreshReplies = function()
    if not frame then return end
    local replies = TF.GetReplies()
    for i, row in ipairs(frame.replyRows) do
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
    local y = -44 - #replies * REPLY_ROW - 2
    frame.addReplyRow:ClearAllPoints()
    frame.addReplyRow:SetPoint("TOPLEFT", 0, y)
    frame.addReplyRow:SetOn(#replies < TF.MAX_REPLIES)
    frame.repliesBelow:ClearAllPoints()
    frame.repliesBelow:SetPoint("TOPLEFT", 0, y - 44)
    if picker and picker:IsShown() and not replies[picker.index] then picker:Hide() end
end

--------------------------------------------------------------------------------------------
-- Quests
--------------------------------------------------------------------------------------------
local FROM = {
    bridge = "masaüstü programındaki \"Benim dilim\"",
    pack = "kurulu tek görev paketi",
    offline = "çevrimdışı sözlükteki \"Benim dilim\"",
}
local QUEST_FONTS = {
    ["game-letters"] = "Yazı tipi: oyunun kendi yazı tipi; yazı tipinde olmayan harfler en yakın harfle yazılır (ş, ğ, ı: s, g, i).",
    game = "Yazı tipi: oyunun kendi yazı tipi.",
    open = "Yazı tipi: dilin bütün harflerini içeren açık lisanslı yazı tipi (Alegreya, Metamorphous).",
}

local function BuildQuests(page)
    local y = Row(page, 0, T("Görevleri kendiliğinden çevir"),
        T("Quests with a known translation open in your language. Off: the blue language button in the quest window translates."), "questAuto")
    style.Button(page, T("Açık görevi çevir"), 190, function() TF.TranslateQuest() end):SetPoint("TOPLEFT", 0, y - 4)

    local q = {}
    frame.quest = q
    y = y - 56
    Heading(page, T("Görev paketi"), y)
    q.language = Note(page, "", y - 30, W, "text")
    q.pack = Note(page, "", y - 52)
    q.font = Note(page, "", y - 88)
    q.packs = Note(page, "", y - 122)

    y = y - 160
    Heading(page, T("Görev kütüphanesi"), y)
    Note(page, T("Quests the Windows program has translated are kept here, for all your characters."), y - 30)
    q.library = style.Text(page, "", BODY)
    q.library:SetPoint("TOPLEFT", 0, y - 60)
    -- cannot be undone: the first click asks, a second one within a few seconds clears
    q.clear = style.Button(page, T("Kütüphaneyi temizle"), 210, function(self)
        if not q.armed then
            q.armed = true
            self:SetText(T("Emin misiniz? Yine tıklayın"))
            C_Timer.After(4, function()
                if q.armed then
                    q.armed = false
                    self:SetText(T("Kütüphaneyi temizle"))
                end
            end)
            return
        end
        q.armed = false
        self:SetText(T("Kütüphaneyi temizle"))
        local removed = TF.ClearQuestLibrary()
        TF.Print(T("Görev kütüphanesi temizlendi: ") .. removed .. T(" görev silindi. Paketteki çeviriler duruyor."))
        RefreshQuests()
    end)
    q.clear:SetPoint("TOPRIGHT", 0, y - 55)
    ui.AddTip(q.clear, { T("Kütüphaneyi temizle"), T("Bu dildeki kayıtlı görev çevirilerini siler."),
        T("Görev paketindeki çeviriler silinmez.") })
end

local function Say(fs, text, role)
    fs:SetText(text)
    fs:SetRole(role)
end

RefreshQuests = function()
    local q = frame and frame.quest
    if not (q and TF.QuestStatus) then return end
    local s = TF.QuestStatus(frame.selected == "quests")
    Say(q.language, T("Görev dili: ") .. s.name .. " (" .. T(FROM[s.from]) .. ")", "text")
    if s.retail then
        Say(q.pack, T("Retail'de görev paketleri kullanılmaz; görevler masaüstü programıyla çevrilir."), "dim")
    elseif s.packInstalled then
        local text = T("Kurulu: ") .. s.packName
        if s.count then text = text .. ", " .. s.count .. T(" görev") end
        if s.build then text = text .. ", WoW Forever " .. s.build end
        Say(q.pack, text, "good")
    elseif s.packName then
        Say(q.pack, T("Kurulu değil: CurseForge'dan \"%s\" eklentisini kurun; görevlerin çoğu masaüstü programı olmadan çevrilir."):format(s.packName), "warn")
    else
        Say(q.pack, T("Bu dil için görev paketi yok; görevler masaüstü programıyla çevrilir."), "dim")
    end
    Say(q.font, T(QUEST_FONTS[s.font]), "dim")
    local others = {}
    for _, code in ipairs(s.installed) do others[#others + 1] = code:upper() end
    Say(q.packs, #others > 1 and (T("Kurulu görev paketleri: ") .. table.concat(others, ", ")) or "", "dim")
    Say(q.library, T("Bu dilde kayıtlı: ") .. s.library .. T(" görev"), s.library > 0 and "text" or "dim")
    if not q.armed then q.clear:SetOn(s.library > 0) end
end

--------------------------------------------------------------------------------------------
-- Translate a text: a line clicked in the chat, and own text into the other language
--------------------------------------------------------------------------------------------
local function BuildTranslate(page)
    frame.originalLabel = Heading(page, T("Gelen mesaj"), 0)
    frame.original = TextBox(page, 64, -28)
    frame.original.text:SetText(T("Sohbette bir mesajın sonundaki dil bağlantısına ([TR], [RU]...) tıklayın."))
    Heading(page, T("Çevirisi"), -108)
    frame.translation = TextBox(page, 64, -136)

    Heading(page, T("Yaz ve çevir"), -226)
    local input = style.EditBox(page, W - 118, BODY)
    input:SetPoint("TOPLEFT", 0, -254)
    frame.input = input
    frame.output = TextBox(page, 64, -292)

    local function Translate()
        local prefix, message = TF.SplitCommand(input:GetText())
        if not message:find("%S") then return end
        input:ClearFocus()                               -- the answer needs the keyboard to be free
        frame.result, frame.prefix, frame.source = nil, prefix, message
        frame.toChat:SetOn(false)
        frame.addReply:SetOn(false)
        frame.output.text:SetText(T("|cffaaaaaaçevriliyor...|r"))
        local how = TF.TranslateOutgoing(message, function(result)
            if result then
                frame.result = result
                frame.output.text:SetText(TF.Escape(result))
                frame.toChat:SetOn(true)
                frame.addReply:SetOn(true)
            else
                frame.output.text:SetText(T("|cffdd6666Çeviri gelmedi. Masaüstü köprüsü açık mı?|r"))
            end
        end)
        if how == "clipboard" then
            frame.output.text:SetText(T("|cffaaaaaaÇeviri panoya geliyor: sohbette Ctrl+V.|r"))
        elseif how == "offline" and not frame.result then
            frame.output.text:SetText(T("|cffdd6666Çevrimdışı sözlükte karşılık bulunamadı.|r"))
        end
    end
    input:SetScript("OnEnterPressed", TF.Safe(Translate))
    input:SetScript("OnEscapePressed", input.ClearFocus)
    style.Button(page, T("Çevir"), 110, Translate):SetPoint("TOPRIGHT", 0, -255)

    frame.toChat = style.Button(page, T("Sohbete yaz"), 130, function()
        if frame.result then TF.PutInChat((frame.prefix and frame.prefix .. " " or "") .. frame.result) end
    end)
    frame.toChat:SetPoint("TOPLEFT", 0, -366)
    frame.toChat:SetOn(false)
    ui.AddTip(frame.toChat, { T("Sohbete yaz"), T("Çeviriyi sohbet kutusuna koyar; Enter ile gönderirsiniz.") })
    frame.addReply = style.Button(page, T("Hazır mesaja ekle"), 210, function()
        if frame.result then TF.AddReply(frame.source, frame.result) end
    end)
    frame.addReply:SetPoint("LEFT", frame.toChat, "RIGHT", 8, 0)
    frame.addReply:SetOn(false)
    Note(page, T("/p, /g or /w Name in front of your text chooses the channel."), -404)
end

--------------------------------------------------------------------------------------------
-- Dictionary and memory
--------------------------------------------------------------------------------------------
local function BuildDictionary(page)
    Note(page, T("The dictionary in the addon translates game chat without the Windows program: English, German, French, Spanish, Italian, Portuguese, Russian and Turkish."), 0)
    style.Button(page, T("Look into the dictionary"), 230, function() TF.ShowDictionary() end):SetPoint("TOPLEFT", 0, -46)

    Heading(page, T("Çeviri belleği"), -100)
    Note(page, T("Short messages the Windows program has translated. The same message is answered from here at once. Put them into the dictionary and they work without the program too."), -130)
    frame.memory = style.Text(page, "", BODY)
    frame.memory:SetPoint("TOPLEFT", 0, -178)
    StaticPopupDialogs["TRANSLATEFOREVER_CLEAR_MEMORY"] = {
        text = "%s", button1 = YES, button2 = NO,
        OnAccept = function() TF.ClearMemory() end,
        timeout = 0, whileDead = true, hideOnEscape = true, preferredIndex = 3,
    }
    frame.addMemory = style.Button(page, T("Sözlüğe ekle"), 180, function()
        if TF.MemoryCount() == 0 then
            TF.Print(T("Çeviri belleği boş: önce masaüstü programıyla birkaç mesaj çevirin."))
            return
        end
        local finished = TF.AddMemoryToDictionary(function(added)
            if added > 0 then
                TF.Print(added .. T(" çeviri sözlüğe eklendi. Masaüstü programı kapalıyken de çevrilir."))
            else
                TF.Print(T("Bellekteki çevirilerin hepsi zaten sözlükte."))
            end
        end)
        if not finished then TF.Print(T("Adding the translations to the dictionary, this takes a few seconds.")) end
    end)
    frame.addMemory:SetPoint("TOPLEFT", 0, -208)
    frame.clearMemory = style.Button(page, T("Belleği temizle"), 180, function()
        local count = TF.MemoryCount()
        if count == 0 then
            TF.Print(T("Çeviri belleği zaten boş."))
            return
        end
        StaticPopup_Show("TRANSLATEFOREVER_CLEAR_MEMORY",
            T("Çeviri belleğindeki ") .. count .. T(" çeviri silinsin mi?") .. "\n" .. T("Sözlüğe eklenenler silinmez."))
    end)
    frame.clearMemory:SetPoint("LEFT", frame.addMemory, "RIGHT", 8, 0)
    ui.AddTip(frame.clearMemory, { T("Belleği temizle"),
        T("Temizlemek, yanlış saklanan çevirileri siler. Sözlüğe eklenenler silinmez.") })
end

--------------------------------------------------------------------------------------------
-- Appearance
--------------------------------------------------------------------------------------------
local THEME_NAMES = { night = "Night blue", graphite = "Dark grey and gold" }

local function BuildLook(page)
    frame.themes = {}
    for i, name in ipairs(style.ORDER) do
        local card = Card(page, T(THEME_NAMES[name]), "", W / 2 - 5, 46, function() TF.SetSetting("theme", name) end)
        card:SetPoint(i == 1 and "TOPLEFT" or "TOPRIGHT", 0, 0)
        for j, role in ipairs({ "on", "edge", "rail" }) do        -- a taste of the theme's own colors
            local swatch = CreateFrame("Frame", nil, card)
            swatch:SetSize(18, 18)
            swatch:SetPoint("TOPRIGHT", -14 - (j - 1) * 13, -14)
            style.Fill(swatch, 9, role, 1, 1, name)
        end
        frame.themes[name] = card
    end

    style.Text(page, T("Language of the window"), BODY):SetPoint("TOPLEFT", 0, -64)
    local x = 0
    for _, entry in ipairs({ { "en", "English" }, { "tr", "Türkçe" }, { "de", "Deutsch" } }) do
        local button = style.Button(page, entry[2], 80, function() TF.SetLanguage(entry[1]) end)
        button:SetPoint("TOPRIGHT", x, -59)
        button:SetSelected(TF.GetSetting("uiLanguage") == entry[1])
        x = x - 86
    end
    style.Text(page, T("Size of the window"), BODY):SetPoint("TOPLEFT", 0, -96)
    local function Resize(delta)
        local scale = math.min(1.5, math.max(0.7, (TF.GetSetting("scale") or 1) + delta))
        TF.SetSetting("scale", scale)
        frame:SetScale(scale)
    end
    local bigger = style.Button(page, T("Larger"), 80, function() Resize(0.1) end)
    bigger:SetPoint("TOPRIGHT", 0, -91)
    style.Button(page, T("Smaller"), 80, function() Resize(-0.1) end):SetPoint("RIGHT", bigger, "LEFT", -6, 0)

    local y = -128
    y = Row(page, y, T("Buttons next to the chat"),
        T("Switch the translator on and off, choose a language, open quick messages."), "chatBar")
    y = Row(page, y, T("Show them only under the mouse"),
        T("They appear when the mouse is over them or you are typing."),
        { function() return TF.GetSetting("chatBarFade") ~= false end, function(on) TF.SetSetting("chatBarFade", on) end })
    y = Row(page, y, T("Lock their place"), T("Off: drag them by the lock."), "chatBarLocked")
    y = Row(page, y, T("Language link at the end of a line"),
        T("A click translates the line. Without the link nothing is translated by itself either."), "marker")
    y = Row(page, y, T("In combat: show in the Windows program"),
        T("Off: messages from others wait and are translated after the fight."), "autoInCombat", true)
    y = Row(page, y, T("Japanese in the chat"), T("Uses a chat font that has Japanese letters instead of boxes."), "cjkFont")
    Row(page, y, T("Repair missing letters"),
        T("For the chat box and speech bubbles, if letters show as boxes."), "fixFont")
end

--------------------------------------------------------------------------------------------
-- Help
--------------------------------------------------------------------------------------------
local function BuildHelp(page)
    Heading(page, T("First steps"), 0)
    local steps = Note(page, T("1. Choose your language on the page Start.\n2. That is all: messages in other languages are translated by itself.\n3. For whole sentences and more languages, start the free Windows program and leave it running next to the game."), -28)

    local y = -28 - math.max(66, steps:GetStringHeight() or 66) - 18
    Heading(page, T("Masaüstü programı"), y)
    frame.status = style.Text(page, "", SMALL, "dim")
    frame.status:SetPoint("TOPRIGHT", 0, y - 6)
    style.Button(page, T("Bağlantıyı dene"), 170, TF.Test):SetPoint("TOPLEFT", 0, y - 32)
    local show = style.Button(page, T("Show its window"), 170, function() TF.ToggleApp() end)
    show:SetPoint("TOPLEFT", 178, y - 32)
    local open = style.Button(page, T("Open its settings"), 170, function()
        TF.ToggleApp("settings")
        TF.Print(T("The settings of the Windows program are open on the desktop (Alt+Tab)."))
    end)
    open:SetPoint("TOPLEFT", 356, y - 32)
    frame.programButtons = { show, open }

    Heading(page, T("If nothing is translated"), y - 80)
    local note = Note(page, T("Is the translator on, and is the channel ticked on the page Start?\nWith the Windows program: is it running, and is the game the window in front?\nIn battlegrounds, boss fights and Mythic+ the game hides the chat from addons. Nothing can be translated there."), y - 108)
    y = y - 108 - math.max(48, note:GetStringHeight() or 48) - 16
    y = Row(page, y, T("Keep a debug log"),
        T("Notes what happens to each line. Saved on logout or /reload. /pct debug show prints the last entries."), "debug")
    style.Rule(page, y)
    style.Button(page, T("Report a bug or suggest an improvement"), 330, function() TF.Report() end):SetPoint("TOPLEFT", 0, y - 14)
end

--------------------------------------------------------------------------------------------
-- The window
--------------------------------------------------------------------------------------------
RefreshBridge = function()
    if not frame then return end
    local alone = F.NoProgram()
    local alive = TF.bridgeAlive
    local text, role = T("Not checked yet"), "dim"
    if TF.GetSetting("solo") or TF.GetSetting("offlineAlways") then
        text = T("Not in use")
    elseif alive then
        text, role = T("Connected"), "good"
    elseif F.Standalone() then
        text = T("Not found yet")
    elseif alive == false then
        text, role = T("Does not answer"), "bad"
    end
    frame.withProgram:Choose(not alone)
    frame.addonOnly:Choose(alone)
    frame.programDot:SetRole(role)
    frame.programState:SetText(text)
    Say(frame.status, text, role)
end

local function Refresh()
    if not frame then return end
    for _, toggle in ipairs(frame.toggles) do
        toggle:Update()
        if toggle.locked then toggle.words(toggle.locked()) end
    end
    for _, button in ipairs(frame.programButtons) do button:SetOn(not F.Standalone()) end
    for _, chip in ipairs(frame.chips) do chip:Update() end
    for name, card in pairs(frame.themes) do card:Choose(style.Theme() == name) end
    frame.master:SetText(TF.GetSetting("active") ~= false and T("Translator on") or T("Translator off"))
    frame.myLanguage.language:SetText(TF.LanguageName(TF.GetSetting("offlineMy")))
    frame.gameLanguage.language:SetText(TF.LanguageName(TF.GetSetting("offlineGame")))
    frame.gameLanguage.note:SetText(TF.GetSetting("auto") and T("How your messages are sent.") or T("With Shift+Enter. Enter sends as typed."))
    frame.hideAfter:SetText(HideText())
    frame.hideAfter:SetOn(TF.GetSetting("showWindow"))
    frame.hideLabel:SetAlpha(TF.GetSetting("showWindow") and 1 or 0.45)
    RefreshBridge()
    frame.RefreshPages()
end

local function RefreshMemory()
    if not (frame and frame.memory and TF.MemoryCount) then return end
    local count = TF.MemoryCount()
    local text = T("Kayıtlı: ") .. count .. T(" çeviri")
    local own = TF.UserPhraseCount and TF.UserPhraseCount() or 0
    if own > 0 then text = text .. " (" .. T("sözlükte: ") .. own .. ")" end
    Say(frame.memory, text, count > 0 and "text" or "dim")
end

local function SelectPage(key)
    key = OLD_NAMES[key] or key
    if not frame.pages[key] then key = "start" end
    frame.selected = key
    for name, page in pairs(frame.pages) do
        if name == key then page:Show() else page:Hide() end
        frame.tabs[name]:Look()
    end
    for _, def in ipairs(PAGES) do
        if def.key == key then frame.title:SetText(T(def.title)) end
    end
    ui.CloseLanguages()
    if picker then picker:Hide() end
    if key == "quests" then RefreshQuests() end
end

local function NavItem(def, index)
    local item = CreateFrame("Button", nil, frame)
    item:SetSize(RAIL - 1, 38)
    item:SetPoint("TOPLEFT", 1, -84 - (index - 1) * 38)
    local ground = item:CreateTexture(nil, "BACKGROUND", nil, 5)
    ground:SetAllPoints()
    ground:SetTexture("Interface\\Buttons\\WHITE8X8")
    style.Paint(function() ground:SetVertexColor(style.Color("win")) end)
    local mark = item:CreateTexture(nil, "ARTWORK")
    mark:SetTexture("Interface\\Buttons\\WHITE8X8")
    mark:SetPoint("TOPLEFT")
    mark:SetPoint("BOTTOMRIGHT", item, "BOTTOMLEFT", 3, 0)
    style.Paint(function() mark:SetVertexColor(style.Color("gold")) end)
    local label = style.Text(item, T(def.title), 15, "dim")
    label:SetPoint("LEFT", 20, 0)
    function item:Look()
        local on = frame.selected == def.key
        if on then ground:Show() mark:Show() else ground:Hide() mark:Hide() end
        label:SetRole((on or self.over) and "text" or "dim")
    end
    item:SetScript("OnEnter", function(self) self.over = true self:Look() end)
    item:SetScript("OnLeave", function(self) self.over = false self:Look() end)
    item:SetScript("OnClick", TF.Safe(function() SelectPage(def.key) end))
    return item
end

local BUILD = { start = BuildStart, own = BuildOwn, replies = BuildReplies, quests = BuildQuests,
                translate = BuildTranslate, dictionary = BuildDictionary, look = BuildLook, help = BuildHelp }

local function Build()
    frame = style.Window(FRAME_NAME, WIDTH, HEIGHT, "window")
    frame.toggles, frame.pages, frame.tabs = {}, {}, {}
    local rail = CreateFrame("Frame", nil, frame)        -- darker list on the left; its right edge stays straight
    rail:SetPoint("TOPLEFT", 1, -1)
    rail:SetPoint("BOTTOMLEFT", 1, 1)
    rail:SetWidth(RAIL)
    rail:SetFrameLevel(tonumber(frame:GetFrameLevel()) or 1)
    style.Fill(rail, 9, "rail", 2)
    local edge = rail:CreateTexture(nil, "BACKGROUND", nil, 3)
    edge:SetTexture("Interface\\Buttons\\WHITE8X8")
    edge:SetPoint("TOPRIGHT")
    edge:SetPoint("BOTTOMLEFT", rail, "BOTTOMRIGHT", -9, 0)
    style.Paint(function() edge:SetVertexColor(style.Color("rail")) end)

    local emblem = frame:CreateTexture(nil, "ARTWORK")
    emblem:SetTexture(style.MEDIA .. "Emblem.tga")
    emblem:SetSize(46, 46)
    emblem:SetPoint("TOPLEFT", 16, -18)
    style.Text(frame, "Polyglot", 23, "gold", "head"):SetPoint("TOPLEFT", 72, -20)
    style.Text(frame, "Chat Translator", SMALL, "dim"):SetPoint("TOPLEFT", 72, -46)
    if TF.VERSION ~= "" then
        style.Text(frame, "Version " .. TF.VERSION, SMALL, "dim"):SetPoint("BOTTOMLEFT", 20, 14)
    end
    frame.title = style.Text(frame, "", TITLE, "text", "head")
    frame.title:SetPoint("TOPLEFT", RAIL + PAD, -20)

    frame.RefreshPages = function()
        RefreshQuests()
        RefreshMemory()
    end
    for i, def in ipairs(PAGES) do
        local page = CreateFrame("Frame", nil, frame)
        page:SetPoint("TOPLEFT", RAIL + PAD, -64)
        page:SetSize(W, HEIGHT - 64 - 16)
        frame.pages[def.key] = page
        BUILD[def.key](page)
        frame.tabs[def.key] = NavItem(def, i)
    end
    frame.SelectTab = SelectPage
    frame:HookScript("OnShow", TF.Safe(function() Refresh() end))
    frame:HookScript("OnHide", function()
        ui.CloseLanguages()
        if picker then picker:Hide() end
    end)
    SelectPage("start")
    frame:Hide()
end

function TF.ToggleWindow()
    if not frame then
        Build()
        Refresh()
        RefreshReplies()
    end
    if frame:IsShown() then frame:Hide() else frame:Show() end
end

-- Opens the window on a page ("start", "own", "replies", "quests", "translate", "dictionary", "look", "help").
function TF.OpenOptions(page)
    if not (frame and frame:IsShown()) then TF.ToggleWindow() end
    if type(page) == "string" and page ~= "" then SelectPage(page) end
end

TF.On("replies", function() RefreshReplies() end)
TF.On("settings", Refresh)
TF.On("memory", RefreshMemory)
TF.On("bridge", function(alive)
    TF.bridgeAlive = alive
    RefreshBridge()
end)
TF.On("original", function(m)
    if not frame then return end
    frame.originalLabel:SetText(T("Gelen mesaj") .. "  |cff999999" .. TF.Escape(m.label) .. ", " .. TF.Escape(m.author) .. "|r")
    frame.original.text:SetText(TF.Escape(m.text))
    frame.translation.text:SetText(T("|cff999999çevriliyor...|r"))
end)
TF.On("translation", function(_, result)
    if frame then frame.translation.text:SetText(result) end
end)

-- The game's list of addons at the minimap (TOC: AddonCompartmentFunc)
function PolyglotChatTranslator_OnAddonCompartmentClick()
    TF.ToggleWindow()
end

--------------------------------------------------------------------------------------------
-- The game's own page (Options > AddOns) only leads here: nobody has to look in two places.
--------------------------------------------------------------------------------------------
local signpost = CreateFrame("Frame", "PolyglotChatTranslatorOptions")
signpost.name, signpost.built = "Polyglot Chat Translator", false
signpost:Hide()
signpost:SetScript("OnShow", TF.Safe(function(self)
    if self.built then return end
    self.built = true
    ui.Label(self, "Polyglot Chat Translator", 17):SetPoint("TOPLEFT", 16, -16)
    ui.Label(self, T("All settings are in the addon's own window. You can also open it with /pct."), 13, { 1, 1, 1 }):SetPoint("TOPLEFT", 16, -46)
    self.open = style.Button(self, T("Open the window"), 200, function()
        if SettingsPanel and HideUIPanel and not InCombatLockdown() then pcall(HideUIPanel, SettingsPanel) end
        TF.OpenOptions("start")
    end)
    self.open:SetPoint("TOPLEFT", 16, -76)
end))
if Settings and Settings.RegisterCanvasLayoutCategory and Settings.RegisterAddOnCategory then
    local ok, category = pcall(Settings.RegisterCanvasLayoutCategory, signpost, "Polyglot Chat Translator")
    if ok and category then pcall(Settings.RegisterAddOnCategory, category) end
elseif InterfaceOptions_AddCategory then
    pcall(InterfaceOptions_AddCategory, signpost)
end
