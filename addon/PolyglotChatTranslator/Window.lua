-- Polyglot Chat Translator: translations in a window of their own instead of the chat.
-- When chat lines come fast (an instance, a raid) the translations arrive a few seconds later and push
-- the original lines out of view. With this option on they are collected here, with time, channel and
-- author; the window can be moved, resized, scrolled with the mouse wheel and closed (it opens again on
-- the next translation). Position and size are kept in the saved settings.
local _, ns = ...
local TF = PolyglotChatTranslator
if not TF then return end
local T = TF.T

local W = { MAX_LINES = 300, NAME = "PolyglotChatTranslatorWindow" }
TF.Window = W

local function SavePlace(frame)
    local point, _, relativePoint, x, y = frame:GetPoint(1)
    TF.SetSetting("windowPlace", { point, relativePoint, x, y, frame:GetWidth(), frame:GetHeight() })
end

function W.Build()
    if W.frame then return W.frame end
    local ui = TF.ui
    local frame = ui and ui.Panel and ui.Panel(UIParent, 0.75) or CreateFrame("Frame", nil, UIParent, "BackdropTemplate")
    W.frame = frame
    _G[W.NAME] = frame
    frame:SetFrameStrata("MEDIUM")
    frame:SetClampedToScreen(true)
    frame:SetMovable(true)
    frame:SetResizable(true)
    if frame.SetResizeBounds then frame:SetResizeBounds(220, 90, 900, 700) end
    frame:EnableMouse(true)
    frame:RegisterForDrag("LeftButton")
    frame:SetScript("OnDragStart", frame.StartMoving)
    frame:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        SavePlace(self)
    end)
    local place = TF.GetSetting("windowPlace")
    if type(place) == "table" and place[1] then
        frame:SetPoint(place[1], UIParent, place[2], place[3], place[4])
        frame:SetSize(place[5] or 420, place[6] or 180)
    else
        frame:SetPoint("BOTTOMLEFT", UIParent, "BOTTOMLEFT", 20, 330)
        frame:SetSize(420, 180)
    end

    local title = ui and ui.Label and ui.Label(frame, T("Translations"), 12) or frame:CreateFontString(nil, "ARTWORK", "GameFontNormalSmall")
    if not (ui and ui.Label) then title:SetText(T("Translations")) end
    title:SetPoint("TOPLEFT", 8, -6)
    W.title = title

    local close = CreateFrame("Button", nil, frame, "UIPanelCloseButton")
    close:SetPoint("TOPRIGHT", 2, 2)
    close:SetSize(22, 22)
    close:SetScript("OnClick", function() frame:Hide() end)

    local lines = CreateFrame("ScrollingMessageFrame", nil, frame)
    lines:SetPoint("TOPLEFT", 8, -22)
    lines:SetPoint("BOTTOMRIGHT", -10, 8)
    if ChatFontNormal then lines:SetFontObject(ChatFontNormal) end
    lines:SetJustifyH("LEFT")
    lines:SetFading(false)
    lines:SetMaxLines(W.MAX_LINES)
    lines:SetIndentedWordWrap(true)
    lines:EnableMouseWheel(true)
    lines:SetScript("OnMouseWheel", function(self, delta)
        if IsShiftKeyDown and IsShiftKeyDown() then
            if delta > 0 then self:ScrollToTop() else self:ScrollToBottom() end
        elseif delta > 0 then self:ScrollUp() else self:ScrollDown() end
    end)
    W.lines = lines

    local grip = CreateFrame("Button", nil, frame)
    grip:SetSize(14, 14)
    grip:SetPoint("BOTTOMRIGHT", -2, 2)
    grip:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
    grip:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
    grip:SetPushedTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Down")
    grip:SetScript("OnMouseDown", function() frame:StartSizing("BOTTOMRIGHT") end)
    grip:SetScript("OnMouseUp", function()
        frame:StopMovingOrSizing()
        SavePlace(frame)
    end)
    frame:SetScript("OnUpdate", W.Tick)
    -- Same place and size as the window, always there, without a picture and without the mouse: clicks go through
    -- it to the game. It only looks where the pointer is.
    local zone = CreateFrame("Frame", nil, UIParent)
    zone:SetAllPoints(frame)
    zone:EnableMouse(false)
    zone:SetScript("OnUpdate", W.Watch)
    W.zone = zone
    W.history = W.history or {}
    frame:Hide()                                         -- the first translation or /pct window shows it
    return frame
end

-- The window hides by itself some seconds after the last translation (DB.windowHide, 0: it stays) and comes back
-- with the next one. Hidden means really hidden: it catches no clicks, and its lines are kept. While the mouse
-- is over it, the time starts again.
--
-- "Only under the mouse" (DB.windowHover): new translations are collected without opening the window. It appears
-- when the pointer rests on its place and hides soon after the pointer has left.
W.HIDE_DEFAULT, W.FADE = 20, 1.5
W.REST, W.LEAVE = 0.2, 1                                 -- seconds: pointer on the place, pointer gone
W.PEEK = 5                                               -- ... opened with /pct window
function W.HideAfter()
    local seconds = TF.GetSetting("windowHide")
    return type(seconds) == "number" and seconds or W.HIDE_DEFAULT
end

function W.HoverOnly()
    return TF.GetSetting("showWindow") and TF.GetSetting("windowHover") and true or false
end

function W.Touch()
    W.idle = 0
    if W.frame then W.frame:SetAlpha(1) end
end

function W.Tick(frame, elapsed)
    local after = W.HoverOnly() and W.LEAVE or W.HideAfter()
    if after == 0 or frame:IsMouseOver() then return W.Touch() end
    W.idle = (W.idle or 0) + elapsed
    if W.idle >= after + W.FADE then
        frame:Hide()
        W.Touch()
    elseif W.idle > after then
        frame:SetAlpha(1 - (W.idle - after) / W.FADE)
    end
end

-- Runs all the time, so it does next to nothing unless the window waits for the pointer. Turning the camera or
-- dragging something across does not open it, and after the cross was clicked the pointer has to leave first.
function W.Watch(zone, elapsed)
    if W.frame:IsShown() or not W.HoverOnly() then
        W.rest, W.left = 0, false
        return
    end
    if not zone:IsMouseOver() then
        W.rest, W.left = 0, true
        return
    end
    if not W.left then return end
    if (IsMouselooking and IsMouselooking()) or (IsMouseButtonDown and IsMouseButtonDown()) then
        W.rest = 0
        return
    end
    W.rest = (W.rest or 0) + elapsed
    if W.rest >= W.REST then
        W.Touch()
        W.frame:Show()
    end
end

-- Adds one translated line; opens the window if it was closed. Returns true when it was taken.
function W.Add(text)
    local frame = W.Build()
    W.history[#W.history + 1] = text
    if #W.history > W.MAX_LINES then table.remove(W.history, 1) end
    W.lines:AddMessage(text)
    if W.HoverOnly() then return true end                -- waits for the pointer
    W.Touch()
    if not frame:IsShown() then frame:Show() end
    return true
end

function W.Toggle()
    local frame = W.Build()
    W.Touch()
    if W.HoverOnly() then W.idle = -W.PEEK end           -- time to get there with the pointer
    if frame:IsShown() then frame:Hide() else frame:Show() end
end
