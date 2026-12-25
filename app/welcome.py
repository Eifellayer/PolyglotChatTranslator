"""First-start window of the fork: three steps and one question, for people who read nothing else.

It offers the two ways that need no account: Google Translate (works at once) and the built-in
local AI (one download, then offline). Everything else stays in the settings window.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

import i18n
import localai
import theme
from i18n import tr

LOCAL_MODEL = "g4-e4b"                               # the model suggested to newcomers: quick and good enough

STEPS = ("1. Leave this program running while you play. It may stay in the background.",
         "2. Start World of Warcraft and switch on the addon \"Polyglot Chat Translator\".",
         "3. That is all: chat in other languages is translated by itself. Test in game: /pct test")


def open_welcome(app) -> None:
    """Opens the window (or brings it to the front). app: main.App."""
    existing = getattr(app, "welcome_window", None)
    if existing is not None and existing.winfo_exists():
        existing.lift()
        existing.focus_force()
        return
    win = app.welcome_window = tk.Toplevel(app.root)
    win.title(tr("First steps"))
    win.attributes("-topmost", True)
    win.resizable(False, False)
    theme.dress(win)
    px, wide = theme.px, theme.px(470)
    head = ttk.Frame(win, style="TF.Rail.TFrame", padding=(px(20), px(14)))
    head.pack(fill="x")
    ttk.Label(head, image=theme.emblem(win, px(46)), style="TF.Rail.TLabel").pack(side="left", padx=(0, px(12)))
    ttk.Label(head, text=tr("Welcome to Polyglot"), style="TF.Rail.Brand.TLabel").pack(side="left")
    body = ttk.Frame(win, padding=(px(20), px(14), px(20), px(18)), style="TF.TFrame")
    body.pack(fill="both", expand=True)

    for row, step in enumerate(STEPS):
        number, text = tr(step).split(" ", 1)
        line = ttk.Frame(body, style="TF.TFrame")
        line.pack(fill="x", pady=(px(8) if row else 0, 0))
        badge = ttk.Label(line, text=number.rstrip("."), compound="center", style="TF.TLabel")
        badge.pack(side="left", anchor="n", padx=(0, px(10)))
        size = px(24)
        theme.paint(badge, lambda b=badge: b.configure(image=theme.dot(win, "gold", 24),
                                                       foreground=theme.color("gold_ink")))
        ttk.Label(line, text=text, wraplength=wide - size, justify="left", style="TF.TLabel").pack(side="left")

    ttk.Frame(body, height=1, style="TF.Line.TFrame").pack(fill="x", pady=px(16))
    ttk.Label(body, text=tr("How do you want to translate?"), style="TF.Heading.TLabel").pack(anchor="w")

    def online() -> None:
        win.destroy()
        app.choose_online()

    def local() -> None:
        win.destroy()
        app.choose_local(LOCAL_MODEL)

    megabytes = localai.MODELS[LOCAL_MODEL]["download_mb"]
    gigabytes = f"{megabytes / 1000:.1f}"
    if i18n.language() == "de":
        gigabytes = gigabytes.replace(".", ",")
    for text, hint, command, style in (
            (tr("Start right away (Google Translate, free)"), tr("Nothing to set up. Needs internet."), online,
             "TF.Accent.TButton"),
            (tr("Without internet (built-in AI, downloads about {} GB once)").format(gigabytes),
             tr("Better translations, nothing leaves your computer. Until the download is done, "
                "Google Translate is used. Needs about 6 GB of free memory."), local, "TF.TButton")):
        ttk.Button(body, text=text, command=command, style=style).pack(fill="x", pady=(px(12), px(4)))
        ttk.Label(body, text=hint, wraplength=wide, justify="left", style="TF.Hint.TLabel").pack(anchor="w")
    ttk.Label(body, text=tr("You can change this at any time in the settings."),
              wraplength=wide, justify="left", style="TF.Hint.TLabel").pack(anchor="w", pady=(px(16), 0))

    theme.center(win)
    theme.paint_title_bar(win)
    win.focus_force()
