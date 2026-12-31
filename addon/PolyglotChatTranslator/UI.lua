-- PolyglotChatTranslator oyun içi arayüzü: pencere, hazır mesaj çarkı, sohbet sekmesi, minimap düğmesi.

local TF = _G.PolyglotChatTranslator
local T = TF.T

local WHEEL_NAME = "PolyglotChatTranslatorWheel"
local WHEEL_ACTION = "TRANSLATEFOREVER_WHEEL"
local ICON = "Interface\\Icons\\INV_Misc_Note_01"
local MARGIN = 16
local FONT, FONT_SMALL, FONT_TITLE = 14, 13, 16
local GOLD, WHITE, GREY, GREEN, RED = { 1, 0.82, 0 }, { 1, 1, 1 }, { 0.6, 0.6, 0.6 }, { 0.4, 0.87, 0.4 }, { 0.87, 0.4, 0.4 }
-- Tuş atama ekranında görünen adlar
BINDING_HEADER_TRANSLATEFOREVER = "Polyglot Chat Translator"
BINDING_NAME_TRANSLATEFOREVER_WHEEL = T("Hazır mesaj çarkı")
BINDING_NAME_TRANSLATEFOREVER_WINDOW = T("Pencereyi aç/kapat")

local style = TF.style                               -- fork: colors, buttons and shapes of this addon (Style.lua)
-- Fork: after an update that brings new files the game knows them only after a restart, not after /reload.
-- Chat translation (Core.lua) works without them; the windows wait for the restart.
if not style then
    C_Timer.After(5, function()
        DEFAULT_CHAT_FRAME:AddMessage("|cff5fb4d6Polyglot|r  " .. T("Polyglot was updated. Please close World of Warcraft completely and start it again, /reload is not enough."))
    end)
    return
end

--------------------------------------------------------------------------------------------
-- Yapı taşları
--------------------------------------------------------------------------------------------
-- Oyunun arayüz yazı tipinde bazı Türkçe harfler (ğ, ş, İ) yok; her yazı sohbet yazı tipiyle çizilir.
-- İnce, dar yazı tipleri (ör. "...-Regular.ttf") küçük boyda zor okunur; aynı ailenin kalını
-- ("...-Bold.ttf") yüklüyse o kullanılır, değilse normali kalır. target: yazı ya da yazı tipi nesnesi.
local function ApplyFont(target, size, flags)
    local file = ChatFontNormal:GetFont()
    target:SetFont(file, size, flags or "")
    local bold = type(file) == "string" and file:gsub("%-Regular%.", "-Bold.")
    if bold and bold ~= file and not target:SetFont(bold, size, flags or "") then
        target:SetFont(file, size, flags or "")
    end
    target:SetShadowColor(0, 0, 0, 1)                    -- gölge: açık zeminde de okunur
    target:SetShadowOffset(1, -1)
end

local function SetFont(fontString, size, color, flags)
    ApplyFont(fontString, size, flags)
    if color then fontString:SetTextColor(color[1], color[2], color[3]) end
end

local function Label(parent, text, size, color, flags)
    local fs = parent:CreateFontString(nil, "ARTWORK")
    SetFont(fs, size or FONT, color or GOLD, flags)
    fs:SetJustifyH("LEFT")
    fs:SetText(text)
    return fs
end

-- Fork: a flat box in the colors of the chosen theme instead of the game's tooltip border.
local FLAT = { bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 }
local function Panel(parent, alpha)
    local panel = CreateFrame("Frame", nil, parent, "BackdropTemplate")
    panel:SetBackdrop(FLAT)
    style.Paint(function()
        local r, g, b = style.Color("rail")
        panel:SetBackdropColor(r, g, b, alpha or 0.9)
        r, g, b = style.Color("edge")
        panel:SetBackdropBorderColor(r, g, b, 1)
    end)
    return panel
end

-- Oyunun kendi ipucu kutusu Türkçe harfleri bozduğu için küçük bir ipucu kutusu.
local tip
local function ShowTip(owner, lines)
    if not tip then
        tip = Panel(UIParent, 0.92)
        tip:SetFrameStrata("TOOLTIP")
        tip:SetClampedToScreen(true)
        tip.lines = {}
    end
    local width = 0
    for i, text in ipairs(lines) do
        local fs = tip.lines[i]
        if not fs then
            fs = Label(tip, "", FONT_SMALL)
            fs:SetPoint("TOPLEFT", 9, -8 - (i - 1) * 17)
            tip.lines[i] = fs
        end
        SetFont(fs, FONT_SMALL, i == 1 and GOLD or WHITE)
        fs:SetText(text)
        fs:Show()
        width = math.max(width, fs:GetStringWidth() or 0)
    end
    for i = #lines + 1, #tip.lines do tip.lines[i]:Hide() end
    tip:SetSize(width + 18, #lines * 17 + 14)
    tip:ClearAllPoints()
    tip:SetPoint("BOTTOMLEFT", owner, "TOPLEFT", 0, 2)
    tip:Show()
end

local function HideTip()
    if tip then tip:Hide() end
end

local function AddTip(widget, lines)
    widget:HookScript("OnEnter", function(self) ShowTip(self, type(lines) == "function" and lines(self) or lines) end)
    widget:HookScript("OnLeave", HideTip)
end

-- Bilgi mesajları sohbete yazılmaz; ekranın üstünde birkaç saniye görünüp kaybolur.
local toast, toastToken = nil, 0
TF.On("notify", function(message)
    if not toast then
        toast = Panel(UIParent, 0.88)
        toast:SetFrameStrata("DIALOG")
        toast:SetPoint("TOP", UIParent, "TOP", 0, -150)
        toast.text = Label(toast, "", FONT, WHITE)
        toast.text:SetPoint("TOPLEFT", 12, -9)
        toast.text:SetWidth(440)
        toast.text:SetWordWrap(true)
    end
    toast.text:SetText("|cff5fb4d6PolyglotChatTranslator|r  " .. message)
    toast:SetSize(464, math.max(18, toast.text:GetStringHeight() or 18) + 18)
    toast:Show()
    toastToken = toastToken + 1
    local token = toastToken
    C_Timer.After(4.5, function()
        if token == toastToken then toast:Hide() end
    end)
end)

-- Fork: buttons in the addon's own look. button:SetOn(false) düğmeyi pasif yapar.
local Button = style.Button

-- Dil listesi: düğmenin altında açılır. which:
--   "offlineMy" / "offlineGame": benim dilim / oyun dili. Masaüstü programının 35 dili listelenir, seçim
--     TF.SetLanguages ile kaydedilir ve programa gönderilir. Çevrimdışı sözlüğün bilmedikleri gri yazılır.
--   { codes = {...}, current = kod, pick = function(kod) end }: başka bir seçim (sözlük penceresinin
--     yalnızca görünüm dilleri).
-- Diller sütunlar halinde dizilir. Liste dışına tıklamak ya da aynı düğmeye yeniden tıklamak kapatır.
local languageMenu
local LANGUAGE_W, LANGUAGE_H, LANGUAGE_ROWS = 176, 20, 12
local function CloseLanguages()
    if languageMenu then languageMenu:Hide() end
end

local function LanguageItem(menu, i)
    local item = menu.items[i]
    if item then return item end
    item = CreateFrame("Button", nil, menu)
    item:SetSize(LANGUAGE_W - 6, LANGUAGE_H)
    item:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
    item.label = Label(item, "", FONT_SMALL)
    item.label:SetPoint("LEFT", 8, 0)
    item:SetScript("OnClick", TF.Safe(function(self)
        menu:Hide()
        if not TF.F.LanguageReady(self.code) then         -- fork: only the addon translates
            TF.F.ForProgram(TF.LanguageName(self.code))
        elseif menu.pick then
            menu.pick(self.code)
        end
    end))
    menu.items[i] = item
    return item
end

local function OpenLanguages(button, which)
    if not languageMenu then
        local menu = Panel(UIParent, 0.95)
        menu:SetFrameStrata("FULLSCREEN_DIALOG")
        menu:SetClampedToScreen(true)
        menu:EnableMouse(true)
        menu:Hide()
        menu.items = {}
        menu.footer = Label(menu, "", FONT_SMALL - 1, GREY)
        menu.footer:SetPoint("BOTTOMLEFT", 12, 7)
        menu:SetScript("OnShow", function(self) pcall(self.RegisterEvent, self, "GLOBAL_MOUSE_DOWN") end)
        menu:SetScript("OnHide", function(self) pcall(self.UnregisterEvent, self, "GLOBAL_MOUSE_DOWN") end)
        menu:SetScript("OnEvent", function(self)
            if not (self:IsMouseOver() or (self.owner and self.owner:IsMouseOver())) then self:Hide() end
        end)
        languageMenu = menu
    end
    local menu = languageMenu
    if menu:IsShown() and menu.owner == button then menu:Hide() return end
    local codes, current, pick
    if type(which) == "table" then
        codes, current, pick = which.codes or {}, which.current, which.pick
    else
        codes, current = TF.LANGUAGES or {}, TF.GetSetting(which)
        pick = function(code)
            if which == "offlineMy" then TF.SetLanguages(code, nil) else TF.SetLanguages(nil, code) end
        end
    end
    menu.owner, menu.pick = button, pick
    local inDictionary = TF.Offline and TF.Offline.IS_LANG or {}
    local grey = false
    for i, code in ipairs(codes) do
        local item = LanguageItem(menu, i)
        item.code = code
        item:ClearAllPoints()
        item:SetPoint("TOPLEFT", 5 + math.floor((i - 1) / LANGUAGE_ROWS) * LANGUAGE_W, -6 - ((i - 1) % LANGUAGE_ROWS) * LANGUAGE_H)
        local name = TF.LanguageName(code)
        if code == current then
            item.label:SetText("|cffffd100> " .. name .. "|r")
        elseif inDictionary[code] then
            item.label:SetText("   " .. name)
        else
            item.label:SetText("   |cff8c8c8c" .. name .. "|r")
        end
        grey = grey or not inDictionary[code]
        item:Show()
    end
    for i = #codes + 1, #menu.items do menu.items[i]:Hide() end
    menu.footer:SetText(grey and T("Gri diller çevrimdışı sözlükte yok: yalnızca masaüstü programıyla çevrilir.") or "")
    local columns, rows = math.max(1, math.ceil(#codes / LANGUAGE_ROWS)), math.min(#codes, LANGUAGE_ROWS)
    menu:SetSize(columns * LANGUAGE_W + 6, rows * LANGUAGE_H + 12 + (grey and 18 or 0))
    menu:SetScale(button:GetEffectiveScale() / UIParent:GetEffectiveScale())
    menu:ClearAllPoints()
    menu:SetPoint("TOPLEFT", button, "BOTTOMLEFT", 0, -2)
    menu:Show()
end

TF.ui = { Label = Label, Panel = Panel, Button = Button, AddTip = AddTip,   -- Menu.lua, Quest.lua, Window.lua
          OpenLanguages = OpenLanguages, CloseLanguages = CloseLanguages }

--------------------------------------------------------------------------------------------
-- Hazır mesaj çarkı. Tuşa basılı tutup fareyi mesaja doğru çekin ve bırakın; ya da tuşa basıp
-- bırakın, sonra tıklayın. Sağ tık, Esc ya da ortaya tıklamak vazgeçer.
--
-- Görünüm: oyunun kendi çark menüsünün çizimleri (sekiz dilimli zemin ve seçili dilim vurgusu)
-- kullanılır. Bu çizimler istemcide yoksa ya da sekizden fazla mesaj varsa sade düzene düşer.
--------------------------------------------------------------------------------------------
local AskLanguage                                    -- dosyanın sonunda tanımlanır
local wheel
local ICON_SIZE, MOVE_SQ = 44, 144
local NATIVE_SLOTS, NATIVE_RADIUS = 8, 150           -- oyunun çark çizimi sekiz dilimlidir, dilimler 150 uzakta

local function HasAtlas(name)
    return C_Texture and C_Texture.GetAtlasInfo and C_Texture.GetAtlasInfo(name) ~= nil
end

local function CursorPosition()
    local x, y = GetCursorPosition()
    local scale = UIParent:GetEffectiveScale()
    return x / scale, y / scale
end

local function Slots()
    return wheel.native and NATIVE_SLOTS or math.max(wheel.count, 1)
end

local function SlotAngle(index)                      -- tepeden başlar, saat yönünde
    return math.pi / 2 - (index - 1) * 2 * math.pi / Slots()
end

-- İmlecin gösterdiği mesajın sırası (ortadaysa ya da boş dilimdeyse nil) ve imlecin açısı.
local function Aimed()
    local cx, cy = wheel.hub:GetCenter()
    local x, y = CursorPosition()
    local dx, dy = x - cx, y - cy
    if wheel.count == 0 or dx * dx + dy * dy <= wheel.deadZoneSq then return nil end
    local angle = math.atan2(dy, dx)
    local step = 2 * math.pi / Slots()
    local clockwiseFromTop = (math.pi / 2 - angle) % (2 * math.pi)
    local index = math.floor((clockwiseFromTop + step / 2) / step) % Slots() + 1
    if index > wheel.count then return nil, angle end
    return index, angle
end

local function Choose(index)
    local reply = TF.GetReplies()[index]
    wheel:Hide()
    if not reply then return end
    if PlaySound and SOUNDKIT and SOUNDKIT.IG_MAINMENU_OPTION_CHECKBOX_ON then
        PlaySound(SOUNDKIT.IG_MAINMENU_OPTION_CHECKBOX_ON)
    end
    TF.SendNow(reply.text)
end

-- Simgeyi ve çevresindeki halkayı verilen oranda büyütür (seçili mesaj biraz büyür).
local function SizeItem(item, factor)
    local size = ICON_SIZE * factor
    item.icon:SetSize(size, size)
    item.ring:ClearAllPoints()
    if wheel.talentRim then
        item.ring:SetPoint("CENTER")
        item.ring:SetSize(size * 1.13, size * 1.13)
    else
        item.ring:SetPoint("TOPLEFT", item, "CENTER", -size * 0.775, size * 0.775)
        item.ring:SetSize(size * 2.65, size * 2.65)
    end
    item.glow:SetSize(size * 1.9, size * 1.9)
end

local function WheelItem(index)
    local item = wheel.items[index]
    if not item then
        item = CreateFrame("Frame", nil, wheel.hub)
        item:SetSize(60, 60)
        item.icon = item:CreateTexture(nil, "ARTWORK")
        item.icon:SetPoint("CENTER")
        item.icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
        if item.CreateMaskTexture then               -- simgeyi yuvarlak keser
            local mask = item:CreateMaskTexture()
            mask:SetTexture("Interface\\CharacterFrame\\TempPortraitAlphaMask", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
            mask:SetAllPoints(item.icon)
            item.icon:AddMaskTexture(mask)
        end
        item.ring = item:CreateTexture(nil, "OVERLAY")
        if wheel.talentRim then
            item.ring:SetAtlas(wheel.rimIdle)
            item.ring:SetVertexColor(0.92, 0.76, 0.52)   -- gümüş halkayı arayüzün bronzuna yaklaştırır
        else
            item.ring:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
        end
        item.glow = item:CreateTexture(nil, "OVERLAY", nil, 2)   -- seçili mesajın altın parlaması
        item.glow:SetTexture("Interface\\Buttons\\UI-ActionButton-Border")
        item.glow:SetBlendMode("ADD")
        item.glow:SetVertexColor(1, 0.82, 0.2)
        item.glow:SetPoint("CENTER")
        item.glow:Hide()
        item.plate = wheel.hub:CreateTexture(nil, "BACKGROUND", nil, 2)   -- yazının arkasındaki koyu şerit
        item.plate:SetColorTexture(0, 0, 0, 0.6)
        item.label = Label(wheel.hub, "", 14, WHITE, "OUTLINE")
        item.plate:SetPoint("TOPLEFT", item.label, "TOPLEFT", -5, 3)
        item.plate:SetPoint("BOTTOMRIGHT", item.label, "BOTTOMRIGHT", 5, -3)
        wheel.items[index] = item
    end
    return item
end

local function Highlight(index)
    if wheel.aimed == index then return end
    wheel.aimed = index
    for i, item in ipairs(wheel.items) do
        local on = i == index
        SizeItem(item, on and 1.18 or 1)
        if on then item.glow:Show() else item.glow:Hide() end
        item.label:SetTextColor(1, on and 0.82 or 1, on and 0 or 1)
        if wheel.talentRim then item.ring:SetAtlas(on and wheel.rimSelected or wheel.rimIdle) end
    end

    local reply = index and TF.GetReplies()[index]
    wheel.centerLabel:SetText(reply and TF.Escape(reply.label) or "")      -- ortada: seçili mesaj ve İngilizcesi
    wheel.preview:SetText(reply and TF.Escape(reply.text) or "")
    if reply then wheel.cancel:Hide() else wheel.cancel:Show() end

    if wheel.segment then                            -- oyunun çarkındaki "seçili dilim" vurgusu
        if index and wheel.native then
            local angle = SlotAngle(index)
            wheel.segment:ClearAllPoints()
            wheel.segment:SetPoint("CENTER", wheel.hub, "CENTER", NATIVE_RADIUS * math.cos(angle), NATIVE_RADIUS * math.sin(angle))
            wheel.segment:SetRotation(angle - math.rad(270))
            wheel.segment:Show()
        else
            wheel.segment:Hide()
        end
    end
end

-- wheel: bütün ekranı kaplayan tıklama alanı (ekranın neresine tıklanırsa tıklansın imlecin
-- yönündeki mesaj seçilir).  wheel.hub: çarkın çizildiği, imlecin olduğu yere konan merkez.
local function BuildWheel()
    wheel = CreateFrame("Frame", WHEEL_NAME, UIParent)
    table.insert(UISpecialFrames, WHEEL_NAME)            -- Esc ile kapanır
    wheel:SetAllPoints(UIParent)
    wheel:SetFrameStrata("FULLSCREEN_DIALOG")
    wheel:EnableMouse(true)
    wheel:Hide()
    wheel.items, wheel.lines, wheel.count = {}, {}, 0
    wheel.pointer, wheel.segment, wheel.native, wheel.deadZoneSq = false, false, false, 900

    local dim = wheel:CreateTexture(nil, "BACKGROUND")   -- çark açıkken oyun biraz kararır
    dim:SetAllPoints()
    dim:SetColorTexture(0, 0, 0, 0.3)

    local hub = CreateFrame("Frame", nil, wheel)
    hub:SetSize(460, 460)
    wheel.hub = hub

    wheel.nativeArt = HasAtlas("gamepad-radial-menu-wheelbg") and HasAtlas("gamepad-radial-menu-selected")
    wheel.talentRim = HasAtlas("talents-node-circle-gray")
    wheel.rimIdle = "talents-node-circle-gray"
    wheel.rimSelected = HasAtlas("talents-node-circle-yellow") and "talents-node-circle-yellow" or wheel.rimIdle

    wheel.background = hub:CreateTexture(nil, "BACKGROUND")
    wheel.background:SetPoint("CENTER")
    if wheel.nativeArt then
        wheel.segment = hub:CreateTexture(nil, "BORDER")
        wheel.segment:SetAtlas("gamepad-radial-menu-selected", true)
        wheel.segment:Hide()
    end
    if HasAtlas("Radial_Wheel_Select_Pointer") then      -- sade düzende imlecin yönünü gösteren ok
        wheel.pointer = hub:CreateTexture(nil, "BORDER")
        wheel.pointer:SetAtlas("Radial_Wheel_Select_Pointer", true)
        wheel.pointer:SetPoint("CENTER")
        wheel.pointer:Hide()
    end

    wheel.cancel = hub:CreateTexture(nil, "ARTWORK")
    wheel.cancel:SetPoint("CENTER")
    if HasAtlas("Radial_Wheel_Icon_Close") then
        wheel.cancel:SetAtlas("Radial_Wheel_Icon_Close", true)
    else
        wheel.cancel:SetTexture("Interface\\Buttons\\UI-GroupLoot-Pass-Up")
        wheel.cancel:SetSize(30, 30)
    end

    wheel.centerLabel = Label(hub, "", 16, GOLD, "OUTLINE")
    wheel.centerLabel:SetPoint("BOTTOM", hub, "CENTER", 0, 2)
    wheel.centerLabel:SetWidth(150)
    wheel.centerLabel:SetJustifyH("CENTER")
    wheel.centerLabel:SetWordWrap(false)
    wheel.preview = Label(hub, "", 13, GREEN, "OUTLINE")  -- gönderilecek İngilizce mesaj
    wheel.preview:SetPoint("TOP", hub, "CENTER", 0, -2)
    wheel.preview:SetWidth(150)
    wheel.preview:SetJustifyH("CENTER")
    wheel.preview:SetWordWrap(true)
    if wheel.preview.SetMaxLines then wheel.preview:SetMaxLines(3) end

    wheel.empty = Label(hub, T("Hazır mesaj yok. /tf ayar ile ekleyin."), 15, WHITE, "OUTLINE")
    wheel.empty:SetPoint("TOP", hub, "CENTER", 0, -30)

    if hub.CreateAnimationGroup then                     -- açılırken kısa bir belirme
        local intro = hub:CreateAnimationGroup()
        local fade = intro:CreateAnimation("Alpha")
        fade:SetFromAlpha(0)
        fade:SetToAlpha(1)
        fade:SetDuration(0.12)
        wheel.intro = intro
    end

    wheel:SetScript("OnUpdate", TF.Safe(function()
        local index, angle = Aimed()
        Highlight(index)
        if wheel.pointer then
            if angle and not wheel.native then
                wheel.pointer:SetRotation(angle)
                wheel.pointer:Show()
            else
                wheel.pointer:Hide()
            end
        end
    end))
    wheel:SetScript("OnMouseUp", TF.Safe(function(_, mouseButton)
        local index = mouseButton ~= "RightButton" and Aimed() or nil
        if index then Choose(index) else wheel:Hide() end
    end))
end

local function ShowWheel(mode)
    if not wheel then BuildWheel() end
    local replies = TF.GetReplies()
    local count = math.min(#replies, TF.MAX_REPLIES)
    wheel.count, wheel.mode, wheel.aimed = count, mode, false
    wheel.native = wheel.nativeArt and count <= NATIVE_SLOTS
    wheel.deadZoneSq = wheel.native and 2500 or 900
    local radius = wheel.native and NATIVE_RADIUS or (96 + math.max(0, count - 4) * 8)

    if wheel.native then
        wheel.background:SetAtlas("gamepad-radial-menu-wheelbg", true)
        wheel.background:SetVertexColor(1, 1, 1, 1)
    elseif HasAtlas("Radial_Wheel_BG") then
        wheel.background:SetAtlas("Radial_Wheel_BG", true)
        wheel.background:SetVertexColor(1, 1, 1, 1)
    else                                                 -- yedek: yarı saydam koyu daire
        wheel.background:SetTexture("Interface\\CharacterFrame\\TempPortraitAlphaMask")
        wheel.background:SetVertexColor(0, 0, 0, 0.6)
        wheel.background:SetSize(2 * radius + 130, 2 * radius + 130)
    end

    for i = 1, count do
        local item = WheelItem(i)
        local angle = SlotAngle(i)
        local cos, sin = math.cos(angle), math.sin(angle)
        item:ClearAllPoints()
        item:SetPoint("CENTER", wheel.hub, "CENTER", cos * radius, sin * radius)
        item.icon:SetTexture(TF.ReplyIcon(i))
        SizeItem(item, 1)
        item.label:SetText(TF.Escape(replies[i].label))
        item.label:ClearAllPoints()
        if wheel.native then                             -- oyunun çarkındaki gibi: yazı simgenin altında
            item.label:SetPoint("TOP", item, "CENTER", 0, -ICON_SIZE * 0.62)
            item.label:SetWidth(104)
            item.label:SetJustifyH("CENTER")
            item.label:SetWordWrap(false)
            item.plate:Hide()
        else                                             -- sade düzen: yazı simgenin dışa bakan yanında
            item.label:SetWidth(0)
            if cos > 0.35 then
                item.label:SetPoint("LEFT", item, "CENTER", ICON_SIZE * 0.72, 0)
            elseif cos < -0.35 then
                item.label:SetPoint("RIGHT", item, "CENTER", -ICON_SIZE * 0.72, 0)
            elseif sin > 0 then
                item.label:SetPoint("BOTTOM", item, "CENTER", 0, ICON_SIZE * 0.72)
            else
                item.label:SetPoint("TOP", item, "CENTER", 0, -ICON_SIZE * 0.72)
            end
            item.plate:Show()
        end
        item:Show()
        item.label:Show()

        if wheel.hub.CreateLine then                     -- sade düzende düğmelerin arasındaki çizgiler
            local line = wheel.lines[i] or wheel.hub:CreateLine(nil, "BORDER")
            wheel.lines[i] = line
            if wheel.native then
                line:Hide()
            else
                local between = angle + math.pi / count
                line:SetColorTexture(1, 0.82, 0.4, 0.25)
                line:SetThickness(1.5)
                line:SetStartPoint("CENTER", wheel.hub, math.cos(between) * 40, math.sin(between) * 40)
                line:SetEndPoint("CENTER", wheel.hub, math.cos(between) * (radius + 30), math.sin(between) * (radius + 30))
                line:Show()
            end
        end
    end
    for i = count + 1, #wheel.items do
        wheel.items[i]:Hide()
        wheel.items[i].label:Hide()
        wheel.items[i].plate:Hide()
    end
    for i = count + 1, #wheel.lines do wheel.lines[i]:Hide() end
    if count == 0 then wheel.empty:Show() else wheel.empty:Hide() end
    wheel.centerLabel:SetText("")
    wheel.preview:SetText("")
    wheel.cancel:Show()
    if wheel.segment then wheel.segment:Hide() end

    local x, y = CursorPosition()
    wheel.openX, wheel.openY = x, y
    -- Çark ekranın kenarından taşmasın: merkez, kenarlardan içeride tutulur.
    local width, height = UIParent:GetWidth(), UIParent:GetHeight()
    local marginX, marginY = radius + 130, radius + 80
    if type(width) == "number" and width > 2 * marginX then x = math.min(math.max(x, marginX), width - marginX) end
    if type(height) == "number" and height > 2 * marginY then y = math.min(math.max(y, marginY), height - marginY) end
    wheel.hub:ClearAllPoints()
    wheel.hub:SetPoint("CENTER", UIParent, "BOTTOMLEFT", x, y)
    wheel:Show()
    if wheel.intro then wheel.intro:Play() end
end
ShowWheel = TF.Safe(ShowWheel)

-- Tuş ataması. Basılı tutup fare çekilerek bırakılırsa gösterilen mesaj gönderilir; fare
-- oynatılmadan bırakılırsa çark açık kalır ve tıklamayı bekler. Tuşa yeniden basmak kapatır.
PolyglotChatTranslator_Wheel = TF.Safe(function(keystate, mode)
    if keystate ~= "up" then
        if wheel and wheel:IsShown() then wheel:Hide() else ShowWheel(mode or "hold") end
        return
    end
    if not (wheel and wheel:IsShown()) or wheel.mode ~= "hold" then return end
    wheel.mode = "click"
    local x, y = CursorPosition()
    local dx, dy = x - wheel.openX, y - wheel.openY
    local index = Aimed()
    if index and dx * dx + dy * dy >= MOVE_SQ then Choose(index) end
end)

--------------------------------------------------------------------------------------------
-- Pencere
--------------------------------------------------------------------------------------------
local MODIFIER_KEYS = { LSHIFT = true, RSHIFT = true, LCTRL = true, RCTRL = true, LALT = true, RALT = true, LMETA = true, RMETA = true }

local function WheelKey()
    return (GetBindingKey and GetBindingKey(WHEEL_ACTION)) or T("Atanmadı")
end

local function CaptureWheelKey(button)
    if InCombatLockdown() then
        TF.Print(T("Savaştayken tuş atanamaz."))
        return
    end
    button:SetText(T("Bir tuşa basın..."))
    button:EnableKeyboard(true)
    button:SetScript("OnKeyDown", function(self, key)
        if MODIFIER_KEYS[key] then return end
        self:EnableKeyboard(false)
        self:SetScript("OnKeyDown", nil)
        if key ~= "ESCAPE" then
            local combo = (IsAltKeyDown() and "ALT-" or "") .. (IsControlKeyDown() and "CTRL-" or "")
                .. (IsShiftKeyDown() and "SHIFT-" or "") .. key
            local old1, old2 = GetBindingKey(WHEEL_ACTION)
            if old1 then SetBinding(old1) end
            if old2 then SetBinding(old2) end
            SetBinding(combo, WHEEL_ACTION)
            SaveBindings(GetCurrentBindingSet())
        end
        self:SetText(WheelKey())
    end)
end

-- Fork: the window itself (settings, own translations, quick messages, quests) is in Menu.lua.
TF.ui.WheelKey, TF.ui.CaptureWheelKey, TF.ui.WHEEL_ACTION = WheelKey, CaptureWheelKey, WHEEL_ACTION

--------------------------------------------------------------------------------------------
-- Çevrimdışı sözlük penceresi (/tf sözlük, /tf dict): kendi dilinizdeki yazılış ve oyun dilindeki
-- karşılığı iki sütunda; bölümler, arama, dil seçimi. Satıra tıklamak karşılığı sohbet kutusuna yazar.
--------------------------------------------------------------------------------------------
local DICT_NAME = "PolyglotChatTranslatorDictionary"
local DICT_WIDTH, DICT_HEIGHT, DICT_ROWS, DICT_ROW = 560, 600, 16, 22
local DICT_SECTIONS = {
    { key = "phrases", title = "İfadeler", hint = "Hazır ifadeler: yazdığınız ifade, karşılığıyla değiştirilir." },
    { key = "nouns", title = "İsimler", hint = "İsimler kalıplardaki ... yerine gelir; ekli hâlleri de tanınır (zindana, gruba)." },
    { key = "templates", title = "Kalıplar", hint = "Kalıplarda ... yerine bir isim ya da ad gelir: ... lazım = need ..." },
    { key = "kept", title = "Kısaltmalar", hint = "Kısaltmalar her dilde aynı yazılır; çeviride olduğu gibi kalır." },
}
local dict

-- Kalıplardaki %s, %1, %2 "..." olarak gösterilir; | işareti sohbet kodu sayılmasın diye ikilenir.
local function DictText(s)
    return ((s or ""):gsub("%%[s%d]", "..."):gsub("|", "||"))
end

-- Sözlük penceresinin dilleri yalnızca görünümdür (dict.my, dict.game): değiştirmek ve "Değiştir" asıl
-- dilleri (masaüstü programının da kullandığı) değiştirmez. Pencere açılınca asıl dillerle başlar;
-- sözlükte olmayan dilin yerine İngilizce gösterilir.
local function DictionaryLanguages()
    local IS_LANG = TF.Offline and TF.Offline.IS_LANG or {}
    local my, game = TF.GetSetting("offlineMy"), TF.GetSetting("offlineGame")
    dict.my = IS_LANG[my] and my or "en"
    dict.game = IS_LANG[game] and game or "en"
end

local function FillDictionary()
    if not (dict and TF.Offline) then return end
    if not dict.my then DictionaryLanguages() end
    local my, game = dict.my, dict.game
    local list = TF.Offline.List(my, game, dict.query)
    dict.myLanguage:SetText(T("Benim dilim: ") .. TF.LanguageName(my))
    dict.gameLanguage:SetText(T("Oyun dili: ") .. TF.LanguageName(game))
    dict.leftHeader:SetText(TF.LanguageName(my))
    dict.rightHeader:SetText(my == game and "" or TF.LanguageName(game))

    -- Aramada seçili bölümde sonuç yoksa sonucu olan ilk bölüme geçilir.
    if dict.query ~= "" and #list[dict.section] == 0 then
        for _, section in ipairs(DICT_SECTIONS) do
            if #list[section.key] > 0 then dict.section = section.key break end
        end
    end
    for _, tab in ipairs(dict.tabs) do
        tab:SetText(T(tab.section.title) .. " (" .. #list[tab.section.key] .. ")")
        tab:SetSelected(tab.section.key == dict.section)
        if tab.section.key == dict.section then dict.hint:SetText(T(tab.section.hint)) end
    end

    local items = list[dict.section]
    dict.items = items
    dict.offset = math.max(0, math.min(dict.offset, #items - DICT_ROWS))
    for i, row in ipairs(dict.rows) do
        local item = items[dict.offset + i]
        if item then
            row.left:SetText(DictText(item[1]))
            row.right:SetText(DictText(item[2]))
            -- Tıklayınca sohbet kutusuna yazılan: karşılık (yoksa yazılışın kendisi); kalıplar yazılmaz.
            row.put = dict.section ~= "templates" and (item[2] or item[1]) or false
            row:Show()
        else
            row.put = false
            row:Hide()
        end
    end
    if #items == 0 then
        dict.empty:SetText(dict.query ~= "" and (T("Sözlükte bulunamadı: ") .. DictText(dict.query)) or "")
    else
        dict.empty:SetText("")
    end
    local first = #items == 0 and 0 or dict.offset + 1
    dict.position:SetText(first .. "-" .. math.min(dict.offset + DICT_ROWS, #items) .. " / " .. #items)
    dict.previous:SetOn(dict.offset > 0)
    dict.next:SetOn(dict.offset + DICT_ROWS < #items)
end

local function ScrollDictionary(delta)
    dict.offset = dict.offset + delta
    FillDictionary()
end

local function BuildDictionary()
    dict = style.Window(DICT_NAME, DICT_WIDTH, DICT_HEIGHT, "dictWindow")   -- fork: own look (Style.lua)
    dict:SetScript("OnHide", CloseLanguages)
    style.Text(dict, T("Çevrimdışı sözlük"), 22, "text", "head"):SetPoint("TOPLEFT", MARGIN, -14)
    dict.query, dict.section, dict.offset = "", "phrases", 0

    Label(dict, T("Masaüstü programı olmadan çeviren, eklentinin içindeki sözlük"), FONT_SMALL, GREY):SetPoint("TOPLEFT", MARGIN, -40)
    local inner = DICT_WIDTH - 2 * MARGIN

    -- Diller: tıklayınca dil listesi açılır; "Değiştir" iki dili yer değiştirir.
    local languageTip = { T("Listelenen diller"), T("Yalnızca bu pencerede, hangi dilden hangi dile listeleneceğini seçer. Çeviri dilleriniz Polyglot Chat Translator penceresinin Ayarlar sekmesindedir.") }
    local function Pick(self, key)
        OpenLanguages(self, { codes = TF.Offline.LANGS, current = dict[key], pick = function(code)
            dict[key] = code
            FillDictionary()
        end })
    end
    dict.myLanguage = Button(dict, "", 200, function(self) Pick(self, "my") end)
    dict.myLanguage:SetPoint("TOPLEFT", MARGIN, -62)
    AddTip(dict.myLanguage, languageTip)
    dict.gameLanguage = Button(dict, "", 200, function(self) Pick(self, "game") end)
    dict.gameLanguage:SetPoint("LEFT", dict.myLanguage, "RIGHT", 4, 0)
    AddTip(dict.gameLanguage, languageTip)
    local swap = Button(dict, T("Değiştir"), inner - 408, function()
        dict.my, dict.game = dict.game, dict.my
        FillDictionary()
    end)
    swap:SetPoint("LEFT", dict.gameLanguage, "RIGHT", 4, 0)
    AddTip(swap, { T("Değiştir"), T("Listelenen iki dili yer değiştirir; çeviri dillerinize dokunmaz.") })

    -- Arama: iki dilin yazılışlarında aranır, aksan ve büyük harf fark etmez.
    Label(dict, T("Ara:"), FONT, WHITE):SetPoint("TOPLEFT", MARGIN, -104)
    local search = style.EditBox(dict, inner - 46, FONT)
    search:SetPoint("TOPLEFT", MARGIN + 46, -98)
    search:SetMaxLetters(60)
    search:SetScript("OnTextChanged", TF.Safe(function(self)
        dict.query = (self:GetText() or ""):match("^%s*(.-)%s*$")
        dict.offset = 0
        FillDictionary()
    end))
    search:SetScript("OnEscapePressed", search.ClearFocus)
    search:SetScript("OnEnterPressed", search.ClearFocus)
    AddTip(search, { T("Ara"), T("Kendi dilinizde ya da oyun dilinde yazın: lazım, portal, bye...") })
    dict.search = search

    -- Bölümler
    local gap = 4
    local tabWidth = (inner - gap * (#DICT_SECTIONS - 1)) / #DICT_SECTIONS
    dict.tabs = {}
    for i, section in ipairs(DICT_SECTIONS) do
        local tab = Button(dict, "", tabWidth, function()
            dict.section, dict.offset = section.key, 0
            FillDictionary()
        end)
        tab.section = section
        tab:SetPoint("TOPLEFT", MARGIN + (i - 1) * (tabWidth + gap), -134)
        dict.tabs[i] = tab
    end
    dict.hint = Label(dict, "", FONT_SMALL, GREY)
    dict.hint:SetPoint("TOPLEFT", MARGIN + 2, -166)
    dict.hint:SetWidth(inner)

    -- Liste: iki sütun, fare tekerleğiyle kayar
    local top, half = -190, inner / 2
    dict.leftHeader = Label(dict, "", FONT_SMALL)
    dict.leftHeader:SetPoint("TOPLEFT", MARGIN + 6, top)
    dict.rightHeader = Label(dict, "", FONT_SMALL)
    dict.rightHeader:SetPoint("TOPLEFT", MARGIN + half + 6, top)
    local box = Panel(dict, 0.5)
    box:SetPoint("TOPLEFT", MARGIN - 4, top - 16)
    box:SetSize(inner + 8, DICT_ROWS * DICT_ROW + 8)
    box:EnableMouseWheel(true)
    box:SetScript("OnMouseWheel", function(_, delta) ScrollDictionary(-delta * 3) end)
    dict.rows = {}
    for i = 1, DICT_ROWS do
        local row = CreateFrame("Button", nil, box)
        row:SetSize(inner, DICT_ROW)
        row:SetPoint("TOPLEFT", 4, -4 - (i - 1) * DICT_ROW)
        local stripe = row:CreateTexture(nil, "BACKGROUND")
        stripe:SetAllPoints()
        stripe:SetColorTexture(1, 1, 1, i % 2 == 0 and 0.05 or 0)
        row:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
        row.left = Label(row, "", FONT, WHITE)
        row.left:SetPoint("LEFT", 6, 0)
        row.left:SetWidth(half - 12)
        row.left:SetWordWrap(false)
        row.right = Label(row, "", FONT, GREEN)
        row.right:SetPoint("LEFT", half + 2, 0)
        row.right:SetWidth(half - 12)
        row.right:SetWordWrap(false)
        row:EnableMouseWheel(true)
        row:SetScript("OnMouseWheel", function(_, delta) ScrollDictionary(-delta * 3) end)
        row:SetScript("OnClick", TF.Safe(function(self)
            if self.put then TF.PutInChat(self.put) end
        end))
        AddTip(row, function(self)
            local lines = { self.left:GetText() or "" }
            if (self.right:GetText() or "") ~= "" then lines[2] = "|cff66dd66" .. self.right:GetText() .. "|r" end
            lines[#lines + 1] = self.put and T("Tık: sohbet kutusuna yaz") or T("Kalıp: ... yerine bir isim yazın")
            return lines
        end)
        dict.rows[i] = row
    end
    dict.empty = Label(box, "", FONT, GREY)
    dict.empty:SetPoint("TOP", 0, -24)

    -- Sayfa düğmeleri
    dict.previous = Button(dict, "<", 34, function() ScrollDictionary(-DICT_ROWS) end)
    dict.previous:SetPoint("BOTTOMLEFT", MARGIN, 14)
    AddTip(dict.previous, { T("Önceki sayfa") })
    dict.next = Button(dict, ">", 34, function() ScrollDictionary(DICT_ROWS) end)
    dict.next:SetPoint("LEFT", dict.previous, "RIGHT", 4, 0)
    AddTip(dict.next, { T("Sonraki sayfa") })
    dict.position = Label(dict, "", FONT_SMALL, GREY)
    dict.position:SetPoint("LEFT", dict.next, "RIGHT", 8, 0)
    Label(dict, T("Tık: sohbet kutusuna yaz  ·  Tekerlek: kaydır"), FONT_SMALL, GREY):SetPoint("BOTTOMRIGHT", -MARGIN, 20)
    dict:Hide()
end

-- /tf sözlük [arama]: pencereyi açar (aramayla) ya da kapatır.
function TF.ShowDictionary(query)
    if not dict then BuildDictionary() end
    query = query and query:match("^%s*(.-)%s*$") or ""
    if query == "" and dict:IsShown() then
        dict:Hide()
        return
    end
    dict.search:SetText(query)                       -- OnTextChanged listeyi doldurur
    dict.query, dict.offset = query, 0
    if not dict:IsShown() then DictionaryLanguages() end   -- açılınca asıl dillerle başlar
    FillDictionary()
    dict:Show()
end

TF.On("settings", function()
    if dict and dict:IsShown() then FillDictionary() end
end)

--------------------------------------------------------------------------------------------
-- Sohbet çubuğu: sohbet sekmelerinin yanında "Çeviri" sekmesi ve "Hazır" düğmesi
--------------------------------------------------------------------------------------------
local chatBar

-- Fork: the bar comes in two looks. New: a panel with round corners in the colors of the chosen theme, like the
-- settings window (Style.lua). The language you write in is filled: gold = your own, blue = another one, as
-- everywhere in the addon. Old ("chatBarClassic"): golden icons and words with a line under them, as before.
-- Each look is built once, when it is first shown; both can lie flat or stand upright ("chatBarVertical").
local ICON_DIR = "Interface\\AddOns\\PolyglotChatTranslator\\Icons\\"
local bars = {}                                  -- by look: false = new, true = old

local function TabLook(tab, selected)
    tab.selected = selected and true or false
    tab:Look()
end

-- Kilit açıkken düğmeler herhangi birinden (ya da kilit simgesinden) tutulup sürüklenir.
-- Sohbet sekmelerinin yanına yaklaştırılıp bırakılırsa mıknatıs gibi oraya yapışır.
local lastLockNote = -100
local SNAP_DISTANCE = 60                         -- sekmelerin yanındaki yere bu kadar yakınsa yapışır
local RightmostChatTab                           -- aşağıda tanımlanır

-- Düğmelerin sekmelerin yanındaki yeri: son sohbet sekmesinin sağ alt köşesi (ekran pikseli).
local function DockPoint()
    local tab = RightmostChatTab()
    if not tab then return nil end
    local right, bottom, scale = tab:GetRight(), tab:GetBottom(), tab:GetEffectiveScale()
    if type(right) ~= "number" or type(bottom) ~= "number" or type(scale) ~= "number" then return nil end
    return right * scale, bottom * scale
end

local function StartBarDrag()
    if TF.GetSetting("chatBarLocked") then
        if GetTime() - lastLockNote > 5 then             -- her denemede değil, arada bir hatırlat
            lastLockNote = GetTime()
            TF.Print(T("Düğmeler kilitli. Taşımak için soldaki kilit simgesine tıklayın."))
        end
        return
    end
    chatBar.moving = true
    chatBar:StartMoving()
end

local function StopBarDrag()
    if not chatBar.moving then return end
    chatBar.moving = false
    chatBar:StopMovingOrSizing()

    local dockX, dockY = DockPoint()
    local left, bottom, scale = chatBar:GetLeft(), chatBar:GetBottom(), chatBar:GetEffectiveScale()
    if dockX and type(left) == "number" and type(bottom) == "number" and type(scale) == "number" then
        local dx, dy = left * scale - dockX, bottom * scale - dockY
        local limit = SNAP_DISTANCE * UIParent:GetEffectiveScale()
        if dx * dx + dy * dy <= limit * limit then
            TF.SetSetting("chatBarPos", false)           -- yapıştı: sekmelerle birlikte durur ve boyutlanır
            TF.Print(T("Düğmeler sohbet sekmelerine yapıştı."))
            return
        end
    end
    local point, _, relativePoint, x, y = chatBar:GetPoint(1)
    TF.SetSetting("chatBarPos", { point, relativePoint, x, y })
end

-- Fork: the lock is dim (old look: hidden) while it is locked, bright when the bar can be dragged.
local function ShowLock(hover)
    if not (chatBar and chatBar.lock) then return end
    local locked = TF.GetSetting("chatBarLocked")
    chatBar.lock:Light(not locked, hover)
end

-- What every part of the bar can do: be dragged when unlocked, light up under the mouse.
local function BarPart(width, height)
    local part = CreateFrame("Button", nil, chatBar)
    part:SetSize(width, height)
    part.wide, part.tall = width, height
    part.selected, part.over, part.more, part.chip = false, false, false, false
    part:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    part:RegisterForDrag("LeftButton")
    part:SetScript("OnDragStart", TF.Safe(StartBarDrag))
    part:SetScript("OnDragStop", TF.Safe(StopBarDrag))
    part:HookScript("OnEnter", function(self) self.over = true self:Look() ShowLock(true) end)
    part:HookScript("OnLeave", function(self) self.over = false self:Look() ShowLock(false) end)
    return part
end

local function HiddenLabel(part, text)                   -- görünmez; durumu ve ipucu adını tutar
    part.label = Label(part, text, FONT_SMALL)
    part.label:Hide()
end

local function Underline(part, inset, top, bottom)       -- the old look's golden line
    part.mark = part:CreateTexture(nil, "OVERLAY")
    part.mark:SetColorTexture(1, 0.82, 0, 0.9)
    part.mark:SetPoint("TOPLEFT", part, "BOTTOMLEFT", inset, top)
    part.mark:SetPoint("BOTTOMRIGHT", part, "BOTTOMRIGHT", -inset, bottom)
end

local OLD, NEW = {}, {}                                  -- how each look makes the parts of the bar
local function Make() return chatBar.classic and OLD or NEW end

-- Old look: a golden medallion (Icons/*.tga), grey while it is off.
function OLD.Icon(text, name)
    local tab = BarPart(18, 18)
    tab.icon = tab:CreateTexture(nil, "ARTWORK")
    tab.icon:SetAllPoints()
    tab.icon:SetTexture(ICON_DIR .. name)
    tab:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight", "ADD")
    Underline(tab, 1, -1, -3)
    function tab:Look()
        local lit = self.selected or self.over or name == "quick"
        self.icon:SetDesaturated(not lit)
        self.icon:SetAlpha(lit and 1 or 0.6)
        self.mark:SetShown(self.selected)
    end
    HiddenLabel(tab, text)
    tab:Look()
    return tab
end

function OLD.Switch() return OLD.Icon("", "translate") end

-- kind: "language", "option" (on or off) or "action" (always bright, never on).
local OLD_WIDTH = { language = 22, action = 40 }
function OLD.Chip(text, kind)
    local chip = BarPart(OLD_WIDTH[kind] or (text == "RP" and 22 or 38), 18)
    chip.chip = true
    chip:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
    chip.label = Label(chip, text, FONT_SMALL, GREY, "OUTLINE")
    chip.label:SetPoint("CENTER", 0, 0)
    Underline(chip, 3, 1, -1)
    function chip:Look()
        local color = kind == "action" and WHITE or self.selected and GOLD or GREY
        self.label:SetTextColor(color[1], color[2], color[3])
        self.mark:SetShown(self.selected)
    end
    function chip:SetLabel(value) self.label:SetText(value) end
    chip:Look()
    return chip
end

function OLD.Cross()
    local cross = BarPart(16, 18)
    cross:SetHighlightTexture("Interface\\QuestFrame\\UI-QuestTitleHighlight", "ADD")
    cross.label = Label(cross, "x", FONT_SMALL, GREY, "OUTLINE")
    cross.label:SetPoint("CENTER", 0, 0)
    function cross:Look() end
    return cross
end

-- New look: the main switch, the same as in the settings window, only smaller.
local CHIP_H = 20
function NEW.Switch()
    local tab = BarPart(32, 18)
    local track = style.Fill(tab, 9, "line")
    local knob = style.Shape(tab, "Round", 12, "knob")
    function tab:Look()
        track:SetRole(self.selected and "on" or self.over and "edge" or "line")
        knob:ClearAllPoints()
        knob:SetPoint("LEFT", self, "LEFT", self.selected and 17 or 3, 0)
        knob:SetRole(self.selected and "knob" or "dim")
    end
    HiddenLabel(tab, "")
    tab:Look()
    return tab
end

-- Two plain pictures, drawn from the shapes that the settings window uses: a screen and a speech bubble.
function NEW.Icon(text, name)
    local tab = BarPart(22, CHIP_H)
    local picture = CreateFrame("Frame", nil, tab)
    picture:SetPoint("CENTER", 0, 2)
    local body, inner, foot
    if name == "desktop" then
        picture:SetSize(16, 11)
        body, inner = style.Fill(picture, 2, "dim", 1), style.Fill(picture, 1, "win", 2, 2)
        foot = picture:CreateTexture(nil, "ARTWORK")
        foot:SetTexture("Interface\\Buttons\\WHITE8X8")
        foot:SetSize(8, 2)
        foot:SetPoint("TOP", picture, "BOTTOM", 0, -1)
        function foot:SetRole(role) self:SetVertexColor(style.Color(role)) end
    else
        picture:SetSize(17, 12)
        body = style.Fill(picture, 5, "dim", 1)
        foot = style.Shape(picture, "Tail", 5, "dim")
        foot:SetPoint("TOPLEFT", picture, "BOTTOMLEFT", 4, 0)
    end
    function tab:Look()
        local role = self.selected and "on" or self.over and "text" or "dim"
        body:SetRole(role)
        foot:SetRole(role)
        if inner then inner:SetRole(self.selected and "on" or "win") end
    end
    style.Paint(function() tab:Look() end)
    HiddenLabel(tab, text)
    return tab
end

local ROLES = {                                          -- fill, line and text color of a chip
    language = function(chip)
        if chip.selected then
            local role = chip.code == TF.GetSetting("offlineMy") and "mine" or "foreign"
            return role, role, role .. "Ink"
        end
        return "raise", chip.over and "edge" or "line", "text"
    end,
    option = function(chip)
        if chip.selected then return "on", "on", "knob" end
        return "raise", chip.over and "edge" or "line", chip.over and "text" or "dim"
    end,
    action = function(chip) return "raise", chip.over and "text" or "edge", "text" end,
}

function NEW.Chip(text, kind)
    local chip = BarPart(26, CHIP_H)
    chip.chip = true                                     -- may be made wider
    local box = style.Box(chip, 6, "raise", "line")
    chip.label = style.Text(chip, "", 13, "dim")
    chip.label:SetPoint("CENTER")
    chip.label:SetWordWrap(false)
    function chip:Look()
        local fill, edge, ink = ROLES[kind](self)
        box:Set(fill, edge)
        self.label:SetRole(ink)
    end
    function chip:SetLabel(value)
        self.label:SetText(value)
        local width = self.label:GetStringWidth()
        self.wide = math.max(24, math.ceil(type(width) == "number" and width or 24) + 10)
        self:SetWidth(self.wide)
    end
    chip:SetLabel(text)
    chip:Look()
    return chip
end

function NEW.Cross()
    local button = BarPart(14, CHIP_H)
    local cross = style.Shape(button, "Cross", 11, "dim")
    cross:SetPoint("CENTER")
    function button:Look() cross:SetRole(self.over and "text" or "dim") end
    return button
end

-- "Masaüstü" seçiliyken masaüstü çeviri penceresi görünür; başka bir sohbet sekmesine geçince gizlenir.
local function SelectAppTab(selected)
    if not chatBar or chatBar.selected == selected then return end
    chatBar.selected = selected
    TabLook(chatBar.appTab, selected)
    TF.ToggleApp(selected and "show" or "hide")
end

function RightmostChatTab()
    local count = (Constants and Constants.ChatFrameConstants and Constants.ChatFrameConstants.MaxChatWindows)
        or NUM_CHAT_WINDOWS or 10
    local best, bestRight
    for i = 1, count do
        local tab, chatFrame = _G["ChatFrame" .. i .. "Tab"], _G["ChatFrame" .. i]
        if tab and chatFrame and chatFrame.isDocked and tab:IsShown() then
            local right = tab:GetRight()
            if type(right) == "number" and (not bestRight or right > bestRight) then best, bestRight = tab, right end
        end
    end
    return best
end

-- Fork: chooses the language to write in (reply button or the list of all languages) and says what follows.
function TF.ui.ChooseWrite(code)
    if not TF.F.LanguageReady(code) then TF.F.ForProgram(TF.LanguageName(code)) return end
    if not TF.SetWriteLanguage(code) then return end
    if code == TF.GetSetting("offlineMy") then
        TF.Print(T("You write in %s: messages go out as typed."):format(TF.LanguageName(code)))
    else
        TF.Print(T("You write in %s: Enter translates and sends, Shift+Enter sends as typed."):format(TF.LanguageName(code)))
    end
end

-- Fork: a reply language button. Filled (old look: gold) = the language you write in right now.
local function LanguageButton(index)
    local button = chatBar.languages[index]
    if button then return button end
    button = Make().Chip("", "language")
    button:SetScript("OnClick", TF.Safe(function(self)
        if self.more == true then                        -- the list of all languages
            OpenLanguages(self, { codes = TF.LANGUAGES, current = TF.WriteLanguage(), pick = TF.ui.ChooseWrite })
            return
        end
        if self.code then TF.ui.ChooseWrite(self.code) end
    end))
    AddTip(button, function(self)
        if self.more == true then
            return { T("All languages"), T("Click: choose any language to write in, for example Japanese or Chinese."),
                     T("Needs the Windows program; your game may show some scripts as boxes.") }
        end
        local name = TF.LanguageName(self.code)
        if self.code == TF.GetSetting("offlineMy") then
            return { name, T("Click: send what you type as it is (your own language).") }
        end
        return { name, T("Click: from now on your messages are translated into this language."),
                 T("Buttons appear for the languages seen in the chat.") }
    end)
    chatBar.languages[index] = button
    return button
end

-- Fork: "read first, then send" switch after the language buttons. Filled (old look: gold) = on:
-- a translated message waits in the chat box until the player sends it.
local function ReviewButton()
    local button = chatBar.review
    if button then return button end
    button = Make().Chip(T("Check"), "option")
    button:SetScript("OnClick", TF.Safe(function()
        local on = not (TF.GetSetting("review") == true)
        TF.SetSetting("review", on)
        TF.Print(on and T("Read first, then send: your translation is put into the chat box, Enter sends it.")
            or T("Translations are sent right away again."))
    end))
    AddTip(button, function()
        return { T("Read first, then send"),
                 T("On: your translated message is not sent by itself. It waits in the chat box, you read it and press Enter."),
                 T("Off: it is sent right away.") }
    end)
    chatBar.review = button
    return button
end

-- Fork: "RP" switch next to it: own messages are rewritten in the voice of the character (/pct rp).
local function RpButton()
    local button = chatBar.rp
    if button then return button end
    button = Make().Chip("RP", "option")
    button:SetScript("OnClick", TF.Safe(function()
        if TF.F.ForProgram(T("RP mode")) then return end
        local on = not (TF.GetSetting("rpMode") == true)
        TF.SetSetting("rpMode", on)
        TF.Print(on and T("RP mode on: your messages are written in the voice of your character.")
            or T("RP mode off: your messages go out as you type them."))
    end))
    AddTip(button, function()
        if TF.F.NoProgram() then return { T("RP mode"), T("Only with the Windows program.") } end
        return { T("RP mode"),
                 T("On: your messages in say, yell, emote, whisper, party and raid are written the way your character talks, in the language of the button you chose."),
                 T("Off: they go out as you type them. Start a message with (( for out of character.") }
    end)
    chatBar.rp = button
    return button
end

-- Fork: "Menu" opens the window with all settings. It stays there when the translator is off.
local function MenuButton()
    local button = chatBar.menu
    if button then return button end
    button = Make().Chip(T("Menu"), "action")
    button:SetScript("OnClick", TF.Safe(function() TF.ToggleWindow() end))
    AddTip(button, function()
        return { T("Menu"), T("Click: open or close the window with all settings.") }
    end)
    chatBar.menu = button
    return button
end

-- Fork: a small "x" at the end of the bar hides all chat buttons; TF.ShowBar says how to get them back.
local function HideButton()
    local button = chatBar.hide
    if button then return button end
    button = Make().Cross()
    button:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then TF.FadeBar() else TF.ShowBar(false) end
    end))
    AddTip(button, function()
        return { T("Hide the chat buttons"), T("The translator keeps working."),
                 T("Show them again: /pct show, or Alt+click the minimap button."),
                 T("Right-click: show the buttons only while the mouse is over them or you are typing.") }
    end)
    chatBar.hide = button
    return button
end

local function RefreshLanguageButtons()
    local codes = (TF.Active() and TF.ReplyLanguages) and TF.ReplyLanguages() or {}
    local write = TF.WriteLanguage and TF.WriteLanguage()
    for i, code in ipairs(codes) do
        local button = LanguageButton(i)
        button.code = code
        button:SetLabel((code:match("^%a+") or code):upper())
        button.selected, button.more = code == write, false
        button:Look()
        button:SetAlpha(TF.F.LanguageReady(code) and 1 or 0.4)
        button:Show()
    end
    for i = #codes + 1, #chatBar.languages do chatBar.languages[i]:Hide() end
    -- Fork: one more button after them opens the list of all languages (write in any of them)
    if #codes > 0 then
        local more = LanguageButton(#codes + 1)
        more.code, more.more, more.selected = nil, true, false
        more:SetLabel("+")
        more:Look()
        more:SetAlpha(1)
        more:Show()
    end
    local review = ReviewButton()
    review:SetLabel(T("Check"))
    review.selected = TF.GetSetting("review") == true
    review:Look()
    review:SetShown(#codes > 0)
    local rp = RpButton()
    rp:SetLabel("RP")
    rp.selected = TF.GetSetting("rpMode") == true and not TF.F.NoProgram()
    rp:Look()
    rp:SetAlpha(TF.F.NoProgram() and 0.4 or 1)
    rp:SetShown(#codes > 0)
end

-- Fork: the groups of the bar in their order. The new look puts the languages first, right after the switch.
local function BarGroups()
    local bar, menu, hide = chatBar, MenuButton(), HideButton()
    menu:SetLabel(T("Menu"))
    if bar.classic then
        return { { bar.autoToggle, bar.appTab, bar.quick }, bar.languages, { bar.review, bar.rp }, { menu }, { hide, bar.lock } }
    end
    return { { bar.autoToggle }, bar.languages, { bar.review, bar.rp }, { bar.appTab, bar.quick }, { menu, bar.lock, hide } }
end

local function Shown(group)
    local parts = {}
    for _, part in ipairs(group) do
        if part:IsShown() then parts[#parts + 1] = part end
    end
    return parts
end

-- pad: around everything, gap: between parts, group: between groups (with a line in the new look), and the
-- narrowest an upright bar gets.
local SPACE = {
    [false] = { pad = 6, gap = 3, group = 9, narrow = 61 },
    [true] = { pad = 4, gap = 3, group = 6, narrow = 46 },
}

local function LayFlat(space)
    local x, rules, tall = space.pad, 0, 0
    for _, group in ipairs(BarGroups()) do
        local parts = Shown(group)
        if #parts > 0 then
            if x > space.pad then
                rules = rules + 1
                chatBar.rules[rules]:Lay("LEFT", x + math.floor(space.group / 2), 0, 1, 14)
                x = x + space.group
            end
            for i, part in ipairs(parts) do
                part:ClearAllPoints()
                part:SetPoint("LEFT", chatBar, "LEFT", x, 0)
                if part.chip then part:SetWidth(part.wide) end
                x = x + part.wide + (i < #parts and space.gap or 0)
                tall = math.max(tall, part.tall)
            end
        end
    end
    chatBar:SetSize(x + space.pad, tall + 2 * (space.pad - 1))
    return rules
end

-- Upright: one group below the other, small parts two in a line, so that the bar stays narrow and short.
local function LayUpright(space)
    local wide = space.narrow
    local groups = BarGroups()
    for _, group in ipairs(groups) do
        for _, part in ipairs(Shown(group)) do wide = math.max(wide, part.wide) end
    end
    local half = (wide - space.gap) / 2
    local y, rules = space.pad, 0
    for _, group in ipairs(groups) do
        local parts = Shown(group)
        if #parts > 0 then
            if y > space.pad then
                rules = rules + 1
                chatBar.rules[rules]:Lay("TOP", 0, -(y + math.floor(space.group / 2)), wide - 8, 1)
                y = y + space.group
            end
            local i = 1
            while i <= #parts do
                local part, mate = parts[i], parts[i + 1]
                if not (mate and part.wide <= half and mate.wide <= half) then mate = nil end
                local tall = math.max(part.tall, mate and mate.tall or 0)
                for side, one in ipairs({ part, mate }) do
                    one:ClearAllPoints()
                    -- chips fill their place, pictures keep their size in the middle of it
                    if one.chip then one:SetWidth(mate and half or wide) end
                    local middle = mate and (side == 1 and -1 or 1) * (half + space.gap) / 2 or 0
                    one:SetPoint("CENTER", chatBar, "TOP", middle, -(y + tall / 2))
                end
                i = i + (mate and 2 or 1)
                y = y + tall + (i <= #parts and space.gap or 0)
            end
        end
    end
    chatBar:SetSize(wide + 2 * space.pad, y + space.pad)
    return rules
end

local function FitTabs()
    local lay = TF.GetSetting("chatBarVertical") == true and LayUpright or LayFlat
    local rules = lay(SPACE[chatBar.classic])
    for i = rules + 1, #chatBar.rules do chatBar.rules[i]:Hide() end
end

-- Kullanıcı düğmeleri taşıdıysa oraya; taşımadıysa (ya da sekmelere yapıştırdıysa) sohbet
-- sekmelerinin yanına, onların ölçeğinde yerleştirir.
local function PlaceChatBar()
    if not chatBar or chatBar.moving then return end     -- sürüklenirken yerinden oynatma
    chatBar:ClearAllPoints()
    FitTabs()
    local saved = TF.GetSetting("chatBarPos")
    if type(saved) == "table" and saved[1] then
        chatBar:SetScale(1)
        chatBar:SetPoint(saved[1], UIParent, saved[2], saved[3], saved[4])
        return
    end
    local tab = RightmostChatTab()
    if tab then
        local tabScale, uiScale = tab:GetEffectiveScale(), UIParent:GetEffectiveScale()
        if type(tabScale) == "number" and type(uiScale) == "number" and uiScale > 0 then
            chatBar:SetScale(tabScale / uiScale)         -- sohbet penceresi küçültülüp büyütülmüşse ona uyar
        end
        chatBar:SetPoint("BOTTOMLEFT", tab, "BOTTOMRIGHT", 2, 0)
    elseif ChatFrame1 then
        chatBar:SetScale(1)
        chatBar:SetPoint("BOTTOMLEFT", ChatFrame1, "TOPLEFT", 150, 2)
    else
        chatBar:SetScale(1)
        chatBar:SetPoint("BOTTOMLEFT", UIParent, "BOTTOMLEFT", 180, 220)
    end
end

-- Fork: with "chatBarFade" (on unless set to false) the bar is invisible until the mouse is over it or the chat box is open.
-- It stays shown while it is dragged and while the desktop tab is selected.
function TF.ui.BarAlpha(fade, over, typing, busy)
    if fade and not (over or typing or busy) then return 0 end
    return 1
end

local function FadeChatBar(self, elapsed)
    self.fadeWait = (self.fadeWait or 0) + (elapsed or 0)
    if self.fadeWait < 0.1 then return end
    self.fadeWait = 0
    local typing = type(ChatEdit_GetActiveWindow) == "function" and ChatEdit_GetActiveWindow() ~= nil
    -- The area is a little larger than the bar, so that it is easy to find again.
    local over = self:IsMouseOver(12, -12, -12, 12) and true or false
    local want = TF.ui.BarAlpha(TF.GetSetting("chatBarFade") ~= false, over, typing,
        (self.moving or self.selected) and true or false)
    if self.fadeAlpha ~= want then
        self.fadeAlpha = want
        self:SetAlpha(want)
    end
end

local function BuildChatBar(classic)
    chatBar = CreateFrame("Frame", "PolyglotChatTranslatorChatBar" .. (classic and "Old" or ""), UIParent)
    bars[classic] = chatBar
    chatBar.classic = classic
    chatBar:SetScript("OnUpdate", FadeChatBar)
    chatBar:SetSize(100, 28)
    if not classic then style.Box(chatBar, 9, "win", "edge") end
    chatBar.rules = {}
    for i = 1, 5 do
        local rule = chatBar:CreateTexture(nil, "ARTWORK")
        rule:SetTexture("Interface\\Buttons\\WHITE8X8")
        style.Paint(function() rule:SetVertexColor(style.Color("line")) end)
        function rule:Lay(point, x, y, width, height)
            self:ClearAllPoints()
            self:SetPoint(point, chatBar, point, x, y)
            self:SetSize(width, height)
            if classic then self:Hide() else self:Show() end
        end
        chatBar.rules[i] = rule
    end
    -- Sohbet sekmelerinin (LOW) üstünde: sekmelerin görünmeyen üst kısmı simgeleri örtüp fareyi almasın.
    chatBar:SetFrameStrata("MEDIUM")
    chatBar:SetMovable(true)
    chatBar:SetClampedToScreen(true)
    chatBar.selected, chatBar.moving = false, false
    chatBar.languages = {}                           -- fork: reply language buttons
    chatBar.menu, chatBar.review, chatBar.rp, chatBar.hide = false, false, false, false

    -- Kilit: tıklayınca kilitler/açar. Kilit açıkken düğmeler sürüklenerek taşınır.
    local lock = CreateFrame("Button", nil, chatBar)
    lock:SetSize(16, 16)
    lock.wide, lock.tall, lock.chip = 16, 16, false
    if classic then
        lock:SetHighlightTexture("Interface\\Buttons\\ButtonHilight-Square")
        local icon = lock:CreateTexture(nil, "ARTWORK")
        icon:SetAllPoints()
        function lock:Light(open, hover) self:SetAlpha(open and 1 or (hover and 0.8 or 0)) end
        function lock:ShowLocked(locked)
            icon:SetTexture(locked and "Interface\\Buttons\\LockButton-Locked-Up" or "Interface\\Buttons\\LockButton-Unlocked-Up")
        end
    else                                                 -- fork: a plain lock; open = its bow is moved to the side
        local bow, body = CreateFrame("Frame", nil, lock), CreateFrame("Frame", nil, lock)
        bow:SetSize(8, 9)
        body:SetSize(11, 7)
        body:SetPoint("CENTER", 0, -3)
        local bend = style.Fill(bow, 4, "dim", 1)
        style.Fill(bow, 2, "win", 2, 2)
        local block = style.Fill(body, 2, "dim", 3)
        function lock:Light(open, hover)
            local role = (open or hover) and "text" or "edge"
            bend:SetRole(role)
            block:SetRole(role)
        end
        function lock:ShowLocked(locked)
            bow:ClearAllPoints()
            bow:SetPoint("BOTTOM", body, "TOP", locked and 0 or 5, -4)
        end
    end
    lock:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    lock:RegisterForDrag("LeftButton")
    lock:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then
            TF.SetSetting("chatBarPos", false)           -- sohbet sekmelerinin yanına geri döner
        else
            local locked = not TF.GetSetting("chatBarLocked")
            TF.SetSetting("chatBarLocked", locked)
            TF.Print(locked and T("Düğmeler |cffdd6666kilitlendi|r.")
                or T("Düğmeler |cff66dd66kilitli değil|r: herhangi birinden tutup sürükleyin, sonra kilide tıklayıp sabitleyin."))
        end
    end))
    lock:SetScript("OnDragStart", TF.Safe(StartBarDrag))
    lock:SetScript("OnDragStop", TF.Safe(StopBarDrag))
    lock:HookScript("OnEnter", function() ShowLock(true) end)
    lock:HookScript("OnLeave", function() ShowLock(false) end)
    AddTip(lock, function()
        if TF.GetSetting("chatBarLocked") then
            return { T("Düğmeler kilitli"), T("Tık: kilidi aç, sonra düğmeleri sürükleyip taşıyın"), T("Sağ tık: sohbet sekmelerinin yanına geri al") }
        end
        return { T("Düğmeler kilitli değil"), T("Düğmelerden birini tutup istediğiniz yere sürükleyin."), T("Sohbet sekmelerine yaklaştırıp bırakırsanız oraya yapışır."), T("Tık: kilitle"), T("Sağ tık: sohbet sekmelerinin yanına geri al") }
    end)
    chatBar.lock = lock

    -- "Çevir" düğmesi: açıkken yazdıklarınız İngilizceye çevrilir, kapalıyken olduğu gibi gider.
    chatBar.autoToggle = Make().Switch()
    chatBar.autoToggle:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then
            TF.ToggleWindow()
            return
        end
        -- Fork: this button is the translator's main switch; the language buttons choose the reply language.
        local on = not TF.Active()
        TF.SetActive(on)
        TF.Print(on and T("Translator |cff66dd66on|r: foreign messages are translated, the language buttons choose your reply language.")
            or T("Translator |cffdd6666off|r: nothing is translated on its own, your messages go out as typed."))
    end))
    AddTip(chatBar.autoToggle, function(self)
        return {
            self.label:GetText(), T("On: foreign messages are translated on their own; the language buttons choose what you write in."),
            T("Off: nothing runs in the background. A click on a [DE] link still translates that line."),
            T("Sağ tık: Polyglot Chat Translator penceresi"),
        }
    end)

    chatBar.appTab = Make().Icon(T("Masaüstü"), "desktop")
    chatBar.appTab:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then TF.ToggleWindow() return end
        if TF.F.Standalone() and TF.F.ForProgram(T("Masaüstü penceresi")) then return end
        SelectAppTab(not chatBar.selected)
    end))
    AddTip(chatBar.appTab, {
        T("Masaüstü penceresi"), T("Seçiliyken masaüstü çeviri penceresi görünür;"), T("başka bir sohbet sekmesine geçince gizlenir."),
        T("Sağ tık: Polyglot Chat Translator penceresi"),
    })

    local quick = Make().Icon(T("Hazır"), "quick")
    chatBar.quick = quick
    quick:SetScript("OnClick", TF.Safe(function(_, mouseButton)
        if mouseButton == "RightButton" then TF.ToggleWindow() else PolyglotChatTranslator_Wheel("down", "click") end
    end))
    AddTip(quick, { T("Hazır mesajlar"), T("Tık: mesaj çarkını aç, seçtiğiniz mesaj gönderilir."), T("Sağ tık: mesaj ekle / sil (pencere)") })

end

local barHooks = false
local function HookChatTabs()
    if barHooks then return end
    barHooks = true
    -- Gerçek bir sohbet sekmesi seçilince "Masaüstü" bırakılır.
    local function Deselect() SelectAppTab(false) end
    if type(FCFDock_SelectWindow) == "function" then hooksecurefunc("FCFDock_SelectWindow", Deselect) end
    if type(FCF_Tab_OnClick) == "function" then hooksecurefunc("FCF_Tab_OnClick", Deselect) end
    if type(FCFDock_UpdateTabs) == "function" then hooksecurefunc("FCFDock_UpdateTabs", PlaceChatBar) end
end

-- Fork: puts the bar in the chosen look in place of the other one.
local function UseChosenLook()
    local classic = TF.GetSetting("chatBarClassic") == true
    if chatBar and chatBar.classic == classic then return end
    local before = chatBar
    if bars[classic] then chatBar = bars[classic] else BuildChatBar(classic) end
    if before then
        before:Hide()
        chatBar.selected = before.selected               -- the desktop window stays as it is
        TabLook(chatBar.appTab, before.selected)
        before.selected = false
    end
    _G.PolyglotChatTranslatorChatBar = chatBar
    HookChatTabs()
end

local function RefreshChatBar()
    if TF.GetSetting("chatBar") then
        UseChosenLook()
        local on = TF.Active()
        chatBar.autoToggle.label:SetText(on and T("Translator: on") or T("Translator: off"))
        TabLook(chatBar.autoToggle, on)
        chatBar.appTab:SetAlpha(TF.F.Standalone() and 0.4 or 1)
        if TF.GetSetting("chatBarQuick") == false then chatBar.quick:Hide() else chatBar.quick:Show() end
        RefreshLanguageButtons()
        local locked = TF.GetSetting("chatBarLocked") and true or false
        chatBar.lock:ShowLocked(locked)
        ShowLock(false)
        PlaceChatBar()
        chatBar:Show()
    elseif chatBar then
        SelectAppTab(false)
        chatBar:Hide()
    end
end

TF.On("settings", function()
    RefreshChatBar()
end)

--------------------------------------------------------------------------------------------
-- Minimap düğmesi: sol tık pencere, sağ tık masaüstü penceresi, sürükleyerek taşınır
--------------------------------------------------------------------------------------------
local function CreateMinimapButton()
    if not Minimap then return end
    local button = CreateFrame("Button", "PolyglotChatTranslatorMinimapButton", Minimap)
    button:SetSize(31, 31)
    button:SetFrameStrata("MEDIUM")
    button:SetFrameLevel(8)
    button:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    button:RegisterForDrag("LeftButton")
    button:SetHighlightTexture("Interface\\Minimap\\UI-Minimap-ZoomButton-Highlight")

    local icon = button:CreateTexture(nil, "BACKGROUND")
    icon:SetTexture(ICON)
    icon:SetSize(20, 20)
    icon:SetPoint("CENTER")
    icon:SetTexCoord(0.07, 0.93, 0.07, 0.93)
    local ring = button:CreateTexture(nil, "OVERLAY")
    ring:SetTexture("Interface\\Minimap\\MiniMap-TrackingBorder")
    ring:SetSize(53, 53)
    ring:SetPoint("TOPLEFT")

    local function Place()
        local angle = math.rad(TF.GetSetting("minimapAngle") or 215)
        local radius = Minimap:GetWidth() / 2 + 6
        button:ClearAllPoints()
        button:SetPoint("CENTER", Minimap, "CENTER", math.cos(angle) * radius, math.sin(angle) * radius)
    end

    local function FollowCursor()
        local mx, my = Minimap:GetCenter()
        local cx, cy = GetCursorPosition()
        local scale = Minimap:GetEffectiveScale()
        TF.SetSetting("minimapAngle", math.deg(math.atan2(cy / scale - my, cx / scale - mx)))
        Place()
    end

    button:SetScript("OnDragStart", function(self) self:SetScript("OnUpdate", FollowCursor) end)
    button:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)
    button:SetScript("OnClick", function(_, mouseButton)
        if IsAltKeyDown and IsAltKeyDown() then           -- fork: show / hide the chat buttons
            TF.ShowBar(not TF.GetSetting("chatBar"))
        elseif IsShiftKeyDown and IsShiftKeyDown() then   -- fork: pause / resume the translator
            local on = not TF.Active()
            TF.SetActive(on)
            TF.Print(T("Translator") .. ": " .. (on and T("|cff66dd66açık|r") or T("|cffdd6666kapalı|r")))
        elseif mouseButton == "RightButton" then
            if not (TF.F.Standalone() and TF.F.ForProgram(T("Masaüstü penceresi"))) then TF.ToggleApp() end
        else
            TF.ToggleWindow()
        end
    end)
    button:SetScript("OnEnter", function(self)
        ShowTip(self, { "PolyglotChatTranslator", T("Sol tık: pencere"), T("Sağ tık: masaüstü penceresi"),
                        T("Shift+click: translator on / off"), T("Alt+click: show / hide the chat buttons"),
                        T("Sürükle: düğmeyi taşı") })
    end)
    button:SetScript("OnLeave", HideTip)
    Place()
end

--------------------------------------------------------------------------------------------
-- İlk kurulumda arayüz dili sorusu
--------------------------------------------------------------------------------------------
AskLanguage = function()
    local dialog = Panel(UIParent, 0.95)
    dialog:SetFrameStrata("DIALOG")
    dialog:SetSize(380, 132)
    dialog:SetPoint("CENTER", 0, 120)
    Label(dialog, "PolyglotChatTranslator", FONT_TITLE):SetPoint("TOP", 0, -14)
    local question = Label(dialog, "Choose the interface language.\nArayüz dilini seçin.", FONT, WHITE)
    question:SetPoint("TOP", 0, -42)
    question:SetJustifyH("CENTER")
    local function Choose(language)
        dialog:Hide()
        TF.SetLanguage(language)
    end
    Button(dialog, "English", 130, function() Choose("en") end):SetPoint("BOTTOMRIGHT", dialog, "BOTTOM", -6, 16)
    Button(dialog, "Türkçe", 130, function() Choose("tr") end):SetPoint("BOTTOMLEFT", dialog, "BOTTOM", 6, 16)
end

local loader = CreateFrame("Frame")
loader:RegisterEvent("PLAYER_LOGIN")
loader:RegisterEvent("PLAYER_ENTERING_WORLD")
loader:SetScript("OnEvent", TF.Safe(function(self, event)
    if event == "PLAYER_LOGIN" then
        BINDING_NAME_TRANSLATEFOREVER_WHEEL = T("Hazır mesaj çarkı")      -- dil artık belli
        BINDING_NAME_TRANSLATEFOREVER_WINDOW = T("Pencereyi aç/kapat")
        CreateMinimapButton()
        RefreshChatBar()
    else
        self:UnregisterEvent("PLAYER_ENTERING_WORLD")
        C_Timer.After(2, function()
            PlaceChatBar()                               -- sohbet sekmeleri yerleştikten sonra yeniden hizala
            if TF.GetSetting("askLanguage") then AskLanguage() end
        end)
    end
end))
