"""Fork: the program's own look: two color themes to choose from, fonts, and the ttk styles built from them.

Rewritten for Polyglot; only paint_title_bar goes back to the original. The roles and values are the same as
in the addon (addon/PolyglotChatTranslator/Style.lua). use() switches the theme while the program runs: ttk
widgets follow by themselves, everything else registers how it is painted with paint().

Rule of the look: the gold bubble (mine) is always the player's own language, the blue one (foreign) any other.
"""
from __future__ import annotations

import ctypes
import os
import sys
import tkinter as tk
from tkinter import ttk

import shapes

THEMES = {
    "night": dict(win="#18213a", rail="#111829", raised="#222d4c", line="#33416a", edge="#4a5c8f",
                  text="#e9edf7", dim="#a3b0cf", on="#4d9be6"),
    "graphite": dict(win="#26282d", rail="#1c1e22", raised="#33363d", line="#454952", edge="#5d626e",
                     text="#eeeeec", dim="#adb1ba", on="#c9973a"),
}
ORDER = ("night", "graphite")
LABELS = {"night": "Night blue", "graphite": "Dark gray with gold"}
DEFAULT = "night"
SHARED = dict(mine_top="#efdfb8", mine_bottom="#d9c28c", mine_ink="#3a2a12",
              foreign_top="#dcebfb", foreign_bottom="#9fc4ea", foreign_ink="#14305c",
              gold="#e3b24f", gold_ink="#2c1f06", good="#6fd08c", bad="#ee7b6e", knob="#ffffff", knob_off="#c4cbdc")

NAME = DEFAULT
HEAD_FONT, BODY_FONT = "Palatino Linotype", "Segoe UI"      # HEAD_FONT becomes Alegreya when it can be loaded
SCALE = 1.0                                          # pixels per design pixel (Windows display scaling)

# DwmSetWindowAttribute: dark title bar (Windows 10 20H1+); round corners and colors (Windows 11)
DWMWA_USE_IMMERSIVE_DARK_MODE, DWMWA_WINDOW_CORNER_PREFERENCE, DWMWCP_ROUND = 20, 33, 2
DWMWA_BORDER_COLOR, DWMWA_CAPTION_COLOR, DWMWA_TEXT_COLOR = 34, 35, 36
GA_ROOT, FR_PRIVATE = 2, 0x10

_painters: list = []                                 # (widget, function): run again when the theme changes
_images: dict = {}                                   # pictures by (tk, name); Tk needs them kept alive
_built: set = set()                                  # (tk, theme) whose ttk styles exist
_font_loaded = False


def color(role: str, theme: str = "") -> str:
    return THEMES[theme or NAME].get(role) or SHARED[role]


def known(name) -> str:
    return name if name in THEMES else DEFAULT


def px(value: float) -> int:
    """Design pixels to screen pixels."""
    return round(value * SCALE)


def asset(name: str) -> str:
    """Path of a file the program shows: next to the frozen program, else in the repository."""
    if getattr(sys, "frozen", False):
        return os.path.join(getattr(sys, "_MEIPASS", ""), "assets", name)
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "assets", name)
    return path if os.path.exists(path) else os.path.join(
        os.path.dirname(here), "addon", "PolyglotChatTranslator", "Fonts", name)


def load_font() -> None:
    """Makes the heading font known to this program only; nothing is installed on the computer."""
    global HEAD_FONT, _font_loaded
    if _font_loaded:
        return
    _font_loaded = True
    try:
        if ctypes.windll.gdi32.AddFontResourceExW(asset("Alegreya.ttf"), FR_PRIVATE, None):
            HEAD_FONT = "Alegreya"
    except (AttributeError, OSError):
        pass


# ---- pictures ------------------------------------------------------------------------------
def picture(widget: tk.Misc, key: str, make) -> tk.PhotoImage:
    """The picture with this name, drawn on first use. make returns PNG data."""
    full = (widget.tk, key)
    if full not in _images:
        _images[full] = tk.PhotoImage(master=widget, data=make(), format="png")
    return _images[full]


def emblem(widget: tk.Misc, size: int) -> tk.PhotoImage:
    def make():
        with open(asset("emblem.png"), "rb") as f:
            return shapes.shrink(f.read(), size)
    return picture(widget, f"emblem{size}", make)


def dot(widget: tk.Misc, role: str, size: int = 9) -> tk.PhotoImage:
    size = px(size)
    return picture(widget, f"dot-{color(role)}-{size}",
                   lambda: shapes.layers(size, size, [(shapes.disc(size / 2, size / 2, size / 2 - 0.5), color(role))]))


def bubble(widget: tk.Misc, width: int, height: int, kind: str, theme: str = "") -> tk.PhotoImage:
    """A speech bubble of exactly this size; kind: mine, foreign or plain. Not kept: the caller holds it."""
    if kind == "plain":
        top = bottom = color("raised", theme)
    else:
        top, bottom = color(kind + "_top"), color(kind + "_bottom")
    return tk.PhotoImage(master=widget, format="png", data=shapes.rounded(
        width, height, px(12), top, bottom, ring=color("win", theme), ring_width=px(2)))


def bubble_ink(kind: str, theme: str = "") -> str:
    return color("text", theme) if kind == "plain" else color(kind + "_ink")


# ---- repainting ----------------------------------------------------------------------------
def paint(widget: tk.Misc, fn) -> None:
    """Runs fn now and again after every change of the theme, as long as the widget exists."""
    _painters.append((widget, fn))
    fn()


def _alive(widget: tk.Misc) -> bool:
    try:
        return bool(widget.winfo_exists())
    except tk.TclError:
        return False


def use(name, root: tk.Misc | None = None) -> None:
    """Switches the theme; root: any window of the program (none before the first one exists)."""
    global NAME
    NAME = known(name)
    if root is None:
        return
    apply(root)
    _painters[:] = [(widget, fn) for widget, fn in _painters if _alive(widget)]
    for _widget, fn in list(_painters):
        fn()


def paint_menu(menu: tk.Menu) -> tk.Menu:
    paint(menu, lambda: menu.configure(
        background=color("raised"), foreground=color("text"), activebackground=color("edge"),
        activeforeground=color("text"), disabledforeground=color("dim"), selectcolor=color("gold"),
        relief="flat", borderwidth=1, activeborderwidth=0, font=(BODY_FONT, 10)))
    return menu


def paint_text(text: tk.Text, role: str = "text") -> tk.Text:
    paint(text, lambda: text.configure(
        background=color("rail"), foreground=color(role), insertbackground=color("gold"), relief="flat",
        selectbackground=color("edge"), selectforeground=color("text"), highlightthickness=1,
        highlightbackground=color("line"), highlightcolor=color("gold"), font=(BODY_FONT, 10),
        padx=px(8), pady=px(6)))
    return text


def _colorref(value: str) -> int:
    """'#rrggbb' -> Windows COLORREF (0x00bbggrr)."""
    red, green, blue = shapes.rgb(value)
    return red | (green << 8) | (blue << 16)


def paint_title_bar(win: tk.Misc, corners: bool = False) -> None:
    """Colors the window's Windows title bar and edge like the theme, now and when the theme changes.
    corners: round corners for a window without a title bar. Windows that cannot do it stay as they are."""
    def run():
        try:
            win.update_idletasks()
            hwnd = ctypes.windll.user32.GetAncestor(win.winfo_id(), GA_ROOT)
            values = [(DWMWA_USE_IMMERSIVE_DARK_MODE, 1), (DWMWA_CAPTION_COLOR, _colorref(color("rail"))),
                      (DWMWA_TEXT_COLOR, _colorref(color("dim"))), (DWMWA_BORDER_COLOR, _colorref(color("edge")))]
            if corners:
                values.append((DWMWA_WINDOW_CORNER_PREFERENCE, DWMWCP_ROUND))
            for attribute, value in values:
                data = ctypes.c_int(value)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(data), ctypes.sizeof(data))
        except (AttributeError, OSError):
            pass
    paint(win, run)


def center(win: tk.Misc) -> None:
    """Puts a finished window into the middle of the screen, a little higher."""
    win.update_idletasks()
    x = max(0, (win.winfo_screenwidth() - win.winfo_reqwidth()) // 2)
    y = max(0, (win.winfo_screenheight() - win.winfo_reqheight()) // 3)
    win.geometry(f"+{x}+{y}")


def dress(win: tk.Misc) -> None:
    """The first call for every window: styles, background, program icon."""
    apply(win)
    paint(win, lambda: win.configure(bg=color("win")))
    try:
        win.iconphoto(False, emblem(win, 32), emblem(win, 16))
    except tk.TclError:
        pass


# ---- ttk styles ----------------------------------------------------------------------------
def apply(win: tk.Misc) -> None:
    """Builds the ttk styles of the current theme (names that start with "TF.") and switches to them."""
    global SCALE
    load_font()
    SCALE = max(0.75, win.winfo_fpixels("1i") / 96)
    style, name = ttk.Style(win), "polyglot-" + NAME
    if (win.tk, name) not in _built or name not in style.theme_names():
        if name not in style.theme_names():
            style.theme_create(name, parent="clam")
        style.theme_use(name)
        _build(win, style)
        _built.add((win.tk, name))
    elif style.theme_use() != name:
        style.theme_use(name)
    # The list of a combobox is a window of its own: colors for new ones here, for existing ones in combo().
    for option, value in _list_colors().items():
        win.option_add("*TCombobox*Listbox." + option, value)


def _list_colors() -> dict:
    return {"background": color("rail"), "foreground": color("text"), "selectBackground": color("edge"),
            "selectForeground": color("text"), "font": f"{{{BODY_FONT}}} 10", "borderWidth": 0,
            "highlightThickness": 0}


def combo(parent: tk.Misc, variable: tk.StringVar, values, width: int = 30, **options) -> ttk.Combobox:
    """A list to choose from. The mouse wheel does not change the choice: it scrolls the page."""
    ground = "Card." if "Card" in str(parent.cget("style")) else ""         # what shows behind the round corners
    box = ttk.Combobox(parent, textvariable=variable, values=list(values), state="readonly", width=width,
                       style=f"TF.{ground}TCombobox", font=(BODY_FONT, 10), **options)

    def colors():
        listbox = box.tk.eval(f"ttk::combobox::PopdownWindow {box}") + ".f.l"
        for option, value in _list_colors().items():
            box.tk.call(listbox, "configure", "-" + option.lower(), value)
    box.configure(postcommand=colors)
    box.bind("<<ComboboxSelected>>", lambda _event: box.selection_clear(), add="+")
    return box


def _build(win: tk.Misc, style: ttk.Style) -> None:
    c, radius = color, px(6)
    hover = shapes.mix(c("raised"), c("edge"), 0.45)
    body, small = (BODY_FONT, 10), (BODY_FONT, 9)
    here = NAME

    def image(name: str, make) -> tk.PhotoImage:
        return picture(win, f"{here}-{name}-{SCALE:.2f}", make)

    def area(name: str, fill: str, border: str, line: int = 1, r: int = 0, ground: str = "",
             tile: tuple = (240, 36)) -> tk.PhotoImage:
        # The middle is repeated to any size. A tiny one means hundreds of drawing steps for one card, which
        # is slow on Windows; so it is about as large as what it is used for.
        r = r or radius
        return image(name, lambda: shapes.rounded(2 * r + px(tile[0]), 2 * r + px(tile[1]), r, fill, border=border,
                                                  line=max(1, px(line)), ground=ground or c("win")))

    def element(name: str, normal: tk.PhotoImage, *states, r: int = 0, **options) -> None:
        small = 2 * (r or radius) + 12               # how small it may get; else the picture's size counts
        style.element_create(name, "image", normal, *states, border=(r or radius), padding=0, sticky="nswe",
                             width=small, height=small, **options)

    # plain areas and text; the background role is part of the style's name
    style.configure(".", background=c("win"), foreground=c("text"), font=body, troughcolor=c("win"))
    grounds = {"": "win", "Rail.": "rail", "Card.": "raised"}
    for prefix, ground in grounds.items():
        bg = c(ground)
        style.configure(f"TF.{prefix}TFrame", background=bg)
        style.configure(f"TF.{prefix}TLabel", background=bg, foreground=c("text"), font=body)
        style.configure(f"TF.{prefix}Option.TLabel", background=bg, foreground=c("text"), font=(BODY_FONT, 11))
        style.configure(f"TF.{prefix}Hint.TLabel", background=bg, foreground=c("dim"), font=small)
        style.configure(f"TF.{prefix}Link.TLabel", background=bg, foreground=c("gold"), font=(BODY_FONT, 9, "underline"))
        style.configure(f"TF.{prefix}Brand.TLabel", background=bg, foreground=c("gold"), font=(HEAD_FONT, 17))
        style.configure(f"TF.{prefix}Good.TLabel", background=bg, foreground=c("good"), font=small)
        style.configure(f"TF.{prefix}Result.TLabel", background=bg, foreground=c("good"), font=body)
    style.configure("TF.Title.TLabel", background=c("win"), foreground=c("text"), font=(HEAD_FONT, 20))
    style.configure("TF.Heading.TLabel", background=c("win"), foreground=c("text"), font=(HEAD_FONT, 14))
    style.configure("TF.Grip.TLabel", background=c("rail"), foreground=c("edge"), font=(BODY_FONT, 8))
    style.configure("TF.Line.TFrame", background=c("line"))
    style.configure("TF.Gold.TFrame", background=c("gold"))

    # cards: an outlined area; the chosen one is raised with a gold outline
    card = px(8)
    element("TF.Card.area", area("card", c("win"), c("line"), r=card, tile=(580, 120)), r=card)
    element("TF.CardOn.area", area("card-on", c("raised"), c("gold"), r=card, tile=(580, 400)), r=card)
    for name, inner in (("TF.Off.TFrame", "TF.Card.area"), ("TF.On.TFrame", "TF.CardOn.area")):
        style.layout(name, [(inner, {"sticky": "nswe"})])
        style.configure(name, background=c("win"))

    # buttons
    def button(name: str, fill: str, border: str, over: str, ink: str, ground: str, off_ink: str) -> None:
        prefix, back = name.replace(".", "-"), dict(ground=c(ground), tile=(140, 36))
        element(name + ".area", area(prefix, fill, border, **back),
                ("disabled", area(prefix + "-off", c(ground), c("line"), **back)),
                ("pressed", area(prefix + "-down", border, border, **back)),
                ("focus", area(prefix + "-focus", fill, c("text") if fill == c("gold") else c("gold"), **back)),
                ("active", area(prefix + "-over", over, border, **back)))
        style.layout(name, [(name + ".area", {"sticky": "nswe", "children": [
            ("Button.padding", {"sticky": "nswe", "children": [("Button.label", {"sticky": "nswe"})]})]})])
        style.configure(name, background=c(ground), foreground=ink, font=body, padding=(px(14), px(5)),
                        anchor="center")
        style.map(name, foreground=[("disabled", off_ink)], background=[])

    light = shapes.mix(c("gold"), "#ffffff", 0.18)
    button("TF.TButton", c("raised"), c("edge"), hover, c("text"), "win", c("dim"))
    button("TF.Rail.TButton", c("raised"), c("edge"), hover, c("text"), "rail", c("dim"))
    button("TF.Card.TButton", c("win"), c("edge"), hover, c("text"), "raised", c("dim"))
    button("TF.Accent.TButton", c("gold"), c("gold"), light, c("gold_ink"), "win", c("dim"))
    button("TF.RailOff.TButton", c("rail"), c("line"), c("raised"), c("dim"), "rail", c("dim"))
    style.configure("TF.Rail.TButton", padding=(px(12), px(4)))
    style.configure("TF.RailOff.TButton", padding=(px(12), px(4)))

    # small drawn signs in the head of the main window
    size, width = px(26), 1.6 * SCALE

    def sign(name: str, ink: str, fill: str) -> tk.PhotoImage:
        a, b, middle = size * 0.31, size * 0.69, size / 2
        strokes = ([(shapes.stroke(a, a, b, b, width), ink), (shapes.stroke(b, a, a, b, width), ink)]
                   if name == "close" else [(shapes.stroke(a, middle, b, middle, width), ink)])
        ground = [(shapes.box(0.5, 0.5, size - 0.5, size - 0.5, radius), fill)] if fill else []
        return image(f"sign-{name}-{ink}-{fill}", lambda: shapes.layers(size, size, ground + strokes))
    for name in ("close", "shrink"):
        full = f"TF.{name.title()}.TButton"
        style.element_create(full + ".sign", "image", sign(name, c("dim"), ""),
                             ("active", sign(name, c("text"), c("raised"))), sticky="")
        style.layout(full, [(full + ".sign", {"sticky": ""})])
        style.configure(full, background=c("rail"), padding=0)
        style.map(full, background=[])

    # fields; one kind for every ground they stand on
    inside = dict(foreground=c("text"), insertcolor=c("gold"), selectbackground=c("edge"),
                  selectforeground=c("text"), padding=(px(9), px(5)))
    arrow_w, arrow_h = px(12) + px(18), px(7)

    def arrow(ink: str) -> tk.PhotoImage:
        return image("arrow-" + ink, lambda: shapes.layers(
            arrow_w, arrow_h, [(shapes.down(px(6) + 2, 0.5, px(6), arrow_h - 1), ink)]))
    style.element_create("TF.Combobox.downarrow", "image", arrow(c("text")), ("disabled", arrow(c("dim"))), sticky="e")
    for prefix, ground in grounds.items():
        name, back = f"TF.{prefix}Field.area", dict(ground=c(ground), tile=(420, 36))
        element(name, area(f"field-{ground}", c("rail"), c("line"), **back),
                ("disabled", area(f"field-{ground}-off", c("win"), c("line"), **back)),
                ("focus", area(f"field-{ground}-focus", c("rail"), c("gold"), **back)))
        entry, choice = f"TF.{prefix}TEntry", f"TF.{prefix}TCombobox"
        style.layout(entry, [(name, {"sticky": "nswe", "children": [
            ("Entry.padding", {"sticky": "nswe", "children": [("Entry.textarea", {"sticky": "nswe"})]})]})])
        style.layout(choice, [(name, {"sticky": "nswe", "children": [
            ("TF.Combobox.downarrow", {"side": "right", "sticky": "ns"}),
            ("Combobox.padding", {"sticky": "nswe", "children": [("Combobox.textarea", {"sticky": "nswe"})]})]})])
        for full in (entry, choice):
            style.configure(full, background=c(ground), fieldbackground=c("rail"), **inside)
        style.map(entry, foreground=[("disabled", c("dim"))], fieldbackground=[("disabled", c("win"))], background=[])
        style.map(choice, foreground=[("disabled", c("dim"))], background=[],
                  fieldbackground=[("disabled", c("win"))], selectbackground=[("readonly", c("rail"))],
                  selectforeground=[("disabled", c("dim")), ("readonly", c("text"))])

    # switches and choices
    w, h = px(42), px(24)

    def switch(name: str, on: bool, track: str, knob: str, outline: str = "") -> tk.PhotoImage:
        cx = w - h / 2 if on else h / 2
        parts = [(shapes.box(0.5, 0.5, w - 0.5, h - 0.5, h / 2 - 0.5), outline or track)]
        if outline:
            rim = 0.5 + max(1.5, 1.5 * SCALE)
            parts.append((shapes.box(rim, rim, w - rim, h - rim, h / 2 - rim), track))
        parts.append((shapes.disc(cx, h / 2, h / 2 - px(3) - 0.5), knob))
        return image(name, lambda: shapes.layers(w, h, parts))
    style.element_create(
        "TF.Switch.indicator", "image", switch("switch", False, c("line"), c("knob_off")),
        ("disabled", "selected", switch("switch-off-on", True, c("line"), c("dim"))),
        ("disabled", switch("switch-off", False, c("raised"), c("line"))),
        ("focus", "selected", switch("switch-focus-on", True, c("on"), c("knob"), c("text"))),
        ("focus", switch("switch-focus", False, c("line"), c("knob_off"), c("text"))),
        ("selected", switch("switch-on", True, c("on"), c("knob"))), sticky="")
    for prefix, ground in grounds.items():
        name = f"TF.{prefix}Switch.TCheckbutton"
        style.layout(name, [("TF.Switch.indicator", {"sticky": ""})])
        style.configure(name, background=c(ground), padding=0)
        style.map(name, background=[])

    r = px(20)

    def radio(name: str, on: bool, ink: str) -> tk.PhotoImage:
        line, middle = max(1.5, 2 * SCALE), r / 2

        def ring(x, y):
            return abs(shapes.math.hypot(x - middle, y - middle) - (middle - 0.5 - line / 2)) - line / 2
        parts = [(ring, ink)] + ([(shapes.disc(middle, middle, middle - 5 * SCALE), ink)] if on else [])
        return image(name, lambda: shapes.layers(r, r, parts))
    style.element_create("TF.Radio.indicator", "image", radio("radio", False, c("dim")),
                         ("selected", radio("radio-on", True, c("gold"))),
                         ("focus", radio("radio-focus", False, c("gold"))),
                         ("active", radio("radio-over", False, c("text"))), sticky="")
    for name, ground in (("TF.TRadiobutton", "win"), ("TF.Card.TRadiobutton", "raised")):
        style.layout(name, [("TF.Radio.indicator", {"sticky": ""})])
        style.configure(name, background=c(ground), padding=0)
        style.map(name, background=[])

    # entries of the left rail: the chosen one has the window's color and a gold bar
    bar, tall, wide = px(3), px(40), px(180)

    def nav(name: str, fill: str, mark: str) -> tk.PhotoImage:
        line = bytes((*shapes.rgb(mark), 255)) * bar + bytes((*shapes.rgb(fill), 255)) * wide
        return image(name, lambda: shapes.png(bar + wide, tall, [line] * tall))
    style.element_create("TF.Nav.area", "image", nav("nav", c("rail"), c("rail")),
                         ("selected", nav("nav-on", c("win"), c("gold"))),
                         ("focus", nav("nav-focus", c("rail"), c("dim"))),
                         ("active", nav("nav-over", shapes.mix(c("rail"), c("win"), 0.6), c("rail"))),
                         border=(bar, 0, 0, 0), padding=0, sticky="nswe", width=bar + 16, height=16)
    style.layout("TF.Nav.TRadiobutton", [("TF.Nav.area", {"sticky": "nswe", "children": [
        ("Radiobutton.padding", {"sticky": "nswe", "children": [("Radiobutton.label", {"sticky": "w"})]})]})])
    style.configure("TF.Nav.TRadiobutton", background=c("rail"), foreground=c("dim"), font=(BODY_FONT, 11),
                    padding=(px(15), px(8)))
    style.map("TF.Nav.TRadiobutton", background=[], foreground=[("selected", c("text")), ("active", c("text"))])

    # a slim bar to scroll with
    thumb = px(4)

    def handle(name: str, ink: str) -> tk.PhotoImage:
        return image(name, lambda: shapes.rounded(2 * thumb, 2 * thumb + 16, thumb, ink))
    style.element_create("TF.Scroll.thumb", "image", handle("thumb", c("line")),
                         ("active", handle("thumb-over", c("edge"))), border=(0, thumb), padding=0, sticky="nswe")
    style.layout("TF.Vertical.TScrollbar", [("Vertical.Scrollbar.trough", {"sticky": "ns", "children": [
        ("TF.Scroll.thumb", {"expand": True, "sticky": "nswe"})]})])
    style.configure("TF.Vertical.TScrollbar", troughcolor=c("win"), background=c("win"), bordercolor=c("win"),
                    lightcolor=c("win"), darkcolor=c("win"), width=2 * thumb, troughrelief="flat", borderwidth=0)
    style.map("TF.Vertical.TScrollbar", background=[])
