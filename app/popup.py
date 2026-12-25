"""Oyun dışı çevirinin küçük penceresi: seçilen metin, çevirisi ve Kopyala / Yerine yaz / Kapat.

Fare imlecinin yanında açılır, programın renklerindedir. Esc, ✕ ya da başka bir
pencereye tıklamak kapatır. Çeviri metni seçilip bir kısmı da kopyalanabilir.
"""
from __future__ import annotations

import ctypes
import tkinter as tk
import tkinter.font as tkfont
from ctypes import wintypes
from tkinter import ttk

import theme
from i18n import tr

WIDTH = 440
ORIGINAL_PREVIEW = 160                               # seçilen metnin gösterilen kısmı (karakter)


def _cursor() -> tuple[int, int]:
    point = wintypes.POINT()
    ctypes.windll.user32.GetCursorPos(ctypes.byref(point))
    return point.x, point.y


def _text_height(text: str, font: tkfont.Font, width: int, most: int = 14) -> int:
    """Metnin width piksele sözcük sözcük sarıldığında kaç satır tuttuğu (en çok most)."""
    space = font.measure(" ")
    lines = 0
    for paragraph in text.split("\n"):
        lines += 1
        used = 0
        for word in paragraph.split(" "):
            size = font.measure(word)
            if used and used + space + size > width:
                lines += 1
                used = size
            else:
                used += (space if used else 0) + size
            while used > width:                      # tek başına satıra sığmayan uzun sözcük
                lines += 1
                used -= width
    return max(1, min(most, lines))


def show(root: tk.Tk, original: str, result: str, error: str, on_copy, on_replace) -> tk.Toplevel:
    """on_copy(result) ve on_replace(result) düğmelere basılınca çağrılır; on_replace None ise
    Yerine yaz düğmesi gösterilmez."""
    win = tk.Toplevel(root)
    win.withdraw()
    win.overrideredirect(True)                       # kenarlıksız, ana pencerenin görünümünde
    win.attributes("-topmost", True)
    theme.dress(win)
    win.configure(bg=theme.color("edge"))
    px = theme.px
    wide = px(WIDTH)
    body = ttk.Frame(win, style="TF.TFrame")
    body.pack(fill="both", expand=True, padx=1, pady=1)

    header = ttk.Frame(body, style="TF.Rail.TFrame", padding=(px(12), px(5), px(6), px(5)))
    header.pack(fill="x")
    ttk.Label(header, image=theme.emblem(win, px(24)), style="TF.Rail.TLabel").pack(side="left", padx=(0, px(8)))
    ttk.Label(header, text="Polyglot", style="TF.Rail.Brand.TLabel").pack(side="left")
    close = ttk.Button(header, style="TF.Close.TButton", takefocus=False)
    close.pack(side="right")

    preview = " ".join(original.split())
    if len(preview) > ORIGINAL_PREVIEW:
        preview = preview[:ORIGINAL_PREVIEW] + "…"
    ttk.Label(body, text=preview, style="TF.Hint.TLabel", wraplength=wide - px(28), justify="left").pack(
        fill="x", padx=px(14), pady=(px(10), px(2)))

    shown = result if not error else tr("Çeviri yapılamadı: ") + error
    font = tkfont.Font(root=win, family=theme.BODY_FONT, size=11)
    text = tk.Text(body, bg=theme.color("win"), fg=theme.color("bad" if error else "text"), bd=0, wrap="word",
                   font=font, height=_text_height(shown, font, wide - 2 - px(28) - 6), width=1,
                   highlightthickness=0, padx=0, pady=0, selectbackground=theme.color("edge"),
                   selectforeground=theme.color("text"))
    text.insert("1.0", shown)
    text.configure(state="disabled")                 # okunur; fareyle seçilip kopyalanabilir
    text.pack(fill="both", expand=True, padx=px(14), pady=(px(2), px(6)))

    note = ttk.Label(body, text="", style="TF.Result.TLabel")
    note.pack(fill="x", padx=px(14))

    def close_popup(_event=None):
        if win.winfo_exists():
            win.destroy()

    buttons = ttk.Frame(body, style="TF.TFrame")
    buttons.pack(fill="x", padx=px(14), pady=(px(4), px(12)))
    ttk.Button(buttons, text=tr("Kapat"), command=close_popup, style="TF.TButton").pack(side="right")
    if not error:
        def replace():
            close_popup()
            on_replace(result)

        def copy():
            on_copy(result)
            note.configure(text=tr("✔ panoya kopyalandı (Ctrl+V ile yapıştırın)"))
            win.after(900, close_popup)

        if on_replace is not None:
            ttk.Button(buttons, text=tr("Yerine yaz"), command=replace, style="TF.TButton").pack(side="right", padx=px(8))
        copy_button = ttk.Button(buttons, text=tr("Kopyala"), command=copy, style="TF.Accent.TButton")
        copy_button.pack(side="right", padx=(0, px(8)) if on_replace is None else 0)
        win.bind("<Return>", lambda _e: copy())

    close.configure(command=close_popup)
    win.bind("<Escape>", close_popup)

    def focus_left(_event=None):
        # Odak bu uygulamanın dışına çıktıysa (başka bir pencereye tıklandı) kapanır.
        win.after(150, lambda: win.winfo_exists() and win.focus_get() is None and close_popup())

    win.bind("<FocusOut>", focus_left)

    # İmlecin sağ altında aç; ekrandan taşmasın.
    win.update_idletasks()
    width, height = wide, win.winfo_reqheight()
    x, y = _cursor()
    screen_w, screen_h = win.winfo_screenwidth(), win.winfo_screenheight()
    x = min(max(0, x + 12), screen_w - width - 8)
    y = y + 18 if y + 18 + height < screen_h - 40 else max(0, y - height - 12)
    win.geometry(f"{width}x{height}+{x}+{y}")
    theme.paint_title_bar(win, corners=True)
    win.deiconify()
    win.lift()
    win.focus_force()
    return win


def ask(root: tk.Tk, title: str, question: str, value: str) -> str:
    """Fork: asks for one line of text in the program's own look; "" when the window is closed without OK."""
    win = tk.Toplevel(root)
    win.withdraw()
    win.title(title)
    win.attributes("-topmost", True)
    win.resizable(False, False)
    theme.dress(win)
    px, answer = theme.px, {"text": ""}
    body = ttk.Frame(win, style="TF.TFrame", padding=px(18))
    body.pack(fill="both", expand=True)
    ttk.Label(body, text=question, style="TF.TLabel", wraplength=px(WIDTH), justify="left").pack(anchor="w")
    entry = ttk.Entry(body, style="TF.TEntry", width=60, font=(theme.BODY_FONT, 10))
    entry.insert(0, value)
    entry.pack(fill="x", pady=(px(8), px(14)))

    def done(_event=None) -> None:
        answer["text"] = entry.get().strip()
        win.destroy()
    ttk.Button(body, text=tr("Kaydet"), command=done, style="TF.Accent.TButton").pack(side="right")
    ttk.Button(body, text=tr("Vazgeç"), command=win.destroy, style="TF.TButton").pack(side="right", padx=px(8))
    win.bind("<Return>", done)
    win.bind("<Escape>", lambda _event: win.destroy())
    theme.center(win)
    theme.paint_title_bar(win)
    win.deiconify()
    win.grab_set()
    entry.focus_force()
    entry.selection_range(0, "end")
    root.wait_window(win)
    return answer["text"]
