-- Fork: the addon's own look. Colors (two themes to choose from), fonts, and the building blocks of the window:
-- round corners, buttons, switches, text fields. Every part registers how it is painted, so choosing another
-- theme repaints everything at once, without a reload.
--
-- The shapes in Media/*.tga are white and get their color here (docs/logo/make_menu_art.py draws them).

local TF = _G.PolyglotChatTranslator
local style = {}
TF.style = style

local FOLDER = "Interface\\AddOns\\PolyglotChatTranslator\\"
local WHITE8 = "Interface\\Buttons\\WHITE8X8"
style.MEDIA = FOLDER .. "Media\\"
local FONTS = { body = FOLDER .. "Fonts\\PolyglotSansJP-Regular.ttf", head = FOLDER .. "Fonts\\Alegreya.ttf" }

local function Hex(hex)
    return { tonumber(hex:sub(1, 2), 16) / 255, tonumber(hex:sub(3, 4), 16) / 255, tonumber(hex:sub(5, 6), 16) / 255 }
end

-- Same roles and values as app/theme.py (the Windows program). mine: the player's language, foreign: any other.
style.THEMES = {
    night = {
        win = Hex("18213a"), rail = Hex("111829"), raise = Hex("222d4c"), line = Hex("33416a"), edge = Hex("4a5c8f"),
        text = Hex("e9edf7"), dim = Hex("a3b0cf"), on = Hex("4d9be6"),
    },
    graphite = {
        win = Hex("26282d"), rail = Hex("1c1e22"), raise = Hex("33363d"), line = Hex("454952"), edge = Hex("5d626e"),
        text = Hex("eeeeec"), dim = Hex("adb1ba"), on = Hex("c9973a"),
    },
}
style.ORDER = { "night", "graphite" }
local SHARED = {
    mine = Hex("e6d2a0"), mineInk = Hex("3a2a12"), foreign = Hex("bfd9f3"), foreignInk = Hex("14305c"),
    gold = Hex("e3b24f"), goldInk = Hex("2c1f06"), good = Hex("6fd08c"), warn = Hex("f0a050"), bad = Hex("ee7b6e"),
    knob = Hex("ffffff"), black = Hex("000000"),
}

function style.Theme()
    local name = TF.GetSetting and TF.GetSetting("theme")
    return style.THEMES[name] and name or "night"
end

function style.Color(role, theme)
    local color = style.THEMES[theme or style.Theme()][role] or SHARED[role]
    return color[1], color[2], color[3]
end

local painters, painted = {}, nil
-- Runs fn now and again whenever the theme changes.
function style.Paint(fn)
    painters[#painters + 1] = fn
    painted = painted or style.Theme()
    fn()
end

TF.On("settings", function()
    if not painted or painted == style.Theme() then return end
    painted = style.Theme()
    for _, fn in ipairs(painters) do fn() end
end)

--------------------------------------------------------------------------------------------
-- Text and shapes
--------------------------------------------------------------------------------------------
-- kind: "body" (default), "head" or "chat" (the player's chat font: for text that players wrote).
function style.SetFont(target, size, kind)
    local file = FONTS[kind or "body"]
    if not (file and target:SetFont(file, size, "")) then target:SetFont((ChatFontNormal:GetFont()), size, "") end
end

function style.Text(parent, text, size, role, kind)
    local fs = parent:CreateFontString(nil, "ARTWORK")
    style.SetFont(fs, size or 14, kind)
    fs:SetJustifyH("LEFT")
    fs.role = role or "text"
    function fs:SetRole(name)
        self.role = name
        self:SetTextColor(style.Color(name))
    end
    style.Paint(function() fs:SetTextColor(style.Color(fs.role)) end)
    fs:SetText(text or "")
    return fs
end

local CORNERS = {
    { "TOPLEFT", 1, -1, 0, 0.5, 0, 0.5 }, { "TOPRIGHT", -1, -1, 0.5, 1, 0, 0.5 },
    { "BOTTOMLEFT", 1, 1, 0, 0.5, 0.5, 1 }, { "BOTTOMRIGHT", -1, 1, 0.5, 1, 0.5, 1 },
}

-- A filled area with round corners behind a frame's content. inset: distance to the frame's edge (negative:
-- larger than the frame). sub: which of several fills lies on top.
function style.Fill(frame, radius, role, sub, inset, theme)
    inset = inset or 0
    local fill = { role = role, parts = {} }
    local function Part(file)
        local part = frame:CreateTexture(nil, "BACKGROUND", nil, sub or 0)
        part:SetTexture(file)
        fill.parts[#fill.parts + 1] = part
        return part
    end
    for _, c in ipairs(CORNERS) do
        local part = Part(style.MEDIA .. "Round.tga")
        part:SetTexCoord(c[4], c[5], c[6], c[7])
        part:SetSize(radius, radius)
        part:SetPoint(c[1], frame, c[1], c[2] * inset, c[3] * inset)
    end
    local middle, left, right = Part(WHITE8), Part(WHITE8), Part(WHITE8)
    middle:SetPoint("TOPLEFT", frame, "TOPLEFT", inset + radius, -inset)
    middle:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -inset - radius, inset)
    left:SetPoint("TOPLEFT", frame, "TOPLEFT", inset, -inset - radius)
    left:SetPoint("BOTTOMRIGHT", frame, "BOTTOMLEFT", inset + radius, inset + radius)
    right:SetPoint("TOPLEFT", frame, "TOPRIGHT", -inset - radius, -inset - radius)
    right:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -inset, inset + radius)
    function fill:SetRole(name)
        self.role = name
        local r, g, b = style.Color(name, theme)
        for _, part in ipairs(self.parts) do part:SetVertexColor(r, g, b, 1) end
    end
    style.Paint(function() fill:SetRole(fill.role) end)
    return fill
end

-- Area with a thin line around it.
function style.Box(frame, radius, role, lineRole)
    local box = { line = style.Fill(frame, radius, lineRole or "line", 0), fill = style.Fill(frame, radius - 1, role, 1, 1) }
    function box:Set(fillRole, edgeRole)
        self.fill:SetRole(fillRole)
        self.line:SetRole(edgeRole)
    end
    return box
end

-- One of the white shapes in Media, in a color.
function style.Shape(frame, name, size, role, layer)
    local shape = frame:CreateTexture(nil, layer or "ARTWORK")
    shape:SetTexture(style.MEDIA .. name .. ".tga")
    shape:SetSize(size, size)
    function shape:SetRole(to)
        self.role = to
        self:SetVertexColor(style.Color(to))
    end
    shape.role = role
    style.Paint(function() shape:SetRole(shape.role) end)
    return shape
end

function style.Rule(frame, y)
    local rule = frame:CreateTexture(nil, "ARTWORK")
    rule:SetTexture(WHITE8)
    rule:SetHeight(1)
    rule:SetPoint("TOPLEFT", frame, "TOPLEFT", 0, y)
    rule:SetPoint("TOPRIGHT", frame, "TOPRIGHT", 0, y)
    style.Paint(function() rule:SetVertexColor(style.Color("line")) end)
    return rule
end

--------------------------------------------------------------------------------------------
-- Controls
--------------------------------------------------------------------------------------------
-- button:SetOn(false) greys a button out, button:SetSelected(true) marks it as the chosen one.
function style.Button(parent, text, width, onClick, shape, flip)
    local button = CreateFrame("Button", nil, parent)
    button:SetSize(width, 26)
    local box = style.Box(button, 6, "raise", "edge")
    local label
    if shape then
        label = style.Shape(button, shape, 14, "text")
        label:SetPoint("CENTER")
        if flip then label:SetTexCoord(0, 1, 1, 0) end
    else
        label = style.Text(button, "", 13)
        label:SetPoint("CENTER")
        label:SetWidth(width - 10)
        label:SetJustifyH("CENTER")
        label:SetWordWrap(false)
        button:SetFontString(label)
        button:SetText(text ~= "" and text or " ")
    end
    button.on, button.selected, button.over = true, false, false
    local function Look()
        box:Set(button.on and "raise" or "win", (button.selected and "gold") or (button.on and button.over and "text")
            or (button.on and "edge") or "line")
        label:SetRole(button.on and "text" or "dim")
        label:SetAlpha(button.on and 1 or 0.6)
    end
    function button:SetOn(on)
        self.on = on and true or false
        if self.on then self:Enable() else self:Disable() end
        Look()
    end
    function button:SetSelected(on)
        self.selected = on and true or false
        Look()
    end
    button:HookScript("OnEnter", function() button.over = true Look() end)
    button:HookScript("OnLeave", function() button.over = false Look() end)
    button:SetScript("OnClick", TF.Safe(function(self, ...)
        if self.on then return onClick(self, ...) end
    end))
    return button
end

-- On/off switch. get(): the current value, set(value): called on a click. toggle:Update() shows the value.
-- toggle.locked(): true while the switch has no effect; it is shown as off and a click calls toggle.refuse().
function style.Toggle(parent, get, set)
    local toggle = CreateFrame("Button", nil, parent)
    toggle:SetSize(42, 24)
    local track = style.Fill(toggle, 12, "line")
    local knob = style.Shape(toggle, "Round", 18, "knob")
    function toggle:Update()
        local locked = self.locked and self.locked() or false
        local on = not locked and get() and true or false
        self.value = on
        self:SetAlpha(locked and 0.4 or 1)
        track:SetRole(on and "on" or "line")
        knob:ClearAllPoints()
        knob:SetPoint("LEFT", self, "LEFT", on and 21 or 3, 0)
        knob:SetRole(on and "knob" or "dim")
    end
    toggle.locked, toggle.refuse = false, false
    toggle:SetScript("OnClick", TF.Safe(function(self)
        if self.locked and self.locked() then return self.refuse() end
        set(not (get() and true or false))
        self:Update()
    end))
    toggle:Update()
    return toggle
end

-- lost(box): called when the keyboard leaves the box.
function style.EditBox(parent, width, size, lost)
    local box = CreateFrame("EditBox", nil, parent)
    box:SetAutoFocus(false)
    box:SetSize(width, 28)
    box:SetTextInsets(8, 8, 0, 0)
    box:SetFont((ChatFontNormal:GetFont()), size or 14, "")   -- what is typed here can be any language
    style.Paint(function() box:SetTextColor(style.Color("text")) end)
    box:SetMaxLetters(255)
    local skin = style.Box(box, 6, "rail", "line")
    box:SetScript("OnEditFocusGained", function() skin:Set("rail", "gold") end)
    box:SetScript("OnEditFocusLost", TF.Safe(function(self)
        skin:Set("rail", "line")
        if lost then lost(self) end
    end))
    return box
end

-- Window shared by the settings and the dictionary: movable, remembers its place, closes with Esc.
function style.Window(name, width, height, placeKey)
    local frame = CreateFrame("Frame", name, UIParent)
    table.insert(UISpecialFrames, name)
    frame:SetSize(width, height)
    frame:SetFrameStrata("HIGH")
    frame:SetToplevel(true)
    frame:SetClampedToScreen(true)
    frame:SetMovable(true)
    frame:EnableMouse(true)
    frame:RegisterForDrag("LeftButton")
    frame:SetScript("OnDragStart", frame.StartMoving)
    frame:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local point, _, relativePoint, x, y = self:GetPoint(1)
        TF.SetSetting(placeKey, { point, relativePoint, x, y })
    end)
    frame:SetScale(TF.GetSetting("scale") or 1)
    local saved = TF.GetSetting(placeKey)
    if type(saved) == "table" and saved[1] then
        frame:SetPoint(saved[1], UIParent, saved[2], saved[3], saved[4])
    else
        frame:SetPoint("CENTER")
    end
    frame.skin = style.Box(frame, 10, "win", "edge")
    local close = CreateFrame("Button", nil, frame)
    close:SetSize(28, 28)
    close:SetPoint("TOPRIGHT", -12, -12)
    local cross = style.Shape(close, "Cross", 16, "dim")
    cross:SetPoint("CENTER")
    close:SetScript("OnEnter", function() cross:SetRole("text") end)
    close:SetScript("OnLeave", function() cross:SetRole("dim") end)
    close:SetScript("OnClick", function() frame:Hide() end)
    frame.close = close
    return frame
end
