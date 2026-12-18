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
    theme.apply(win)
    win.configure(bg=theme.BORDER)
    body = ttk.Frame(win, padding=18, style="TF.TFrame")
    body.grid(padx=1, pady=1)

    ttk.Label(body, text=tr("Welcome to Polyglot Chat Translator"), style="TF.TLabel",
              font=("Segoe UI", 13, "bold")).grid(row=0, column=0, sticky="w")
    for row, step in enumerate(STEPS, start=1):
        ttk.Label(body, text=tr(step), wraplength=440, justify="left", style="TF.TLabel").grid(
            row=row, column=0, sticky="w", pady=(8 if row == 1 else 3, 0))

    ttk.Separator(body, style="TF.TSeparator").grid(row=5, column=0, sticky="we", pady=12)
    ttk.Label(body, text=tr("How do you want to translate?"), style="TF.TLabel",
              font=("Segoe UI", 11, "bold")).grid(row=6, column=0, sticky="w")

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
    ttk.Button(body, text=tr("Start right away (Google Translate, free)"), command=online,
               style="TF.Accent.TButton").grid(row=7, column=0, sticky="we", pady=(10, 0))
    ttk.Label(body, text=tr("Nothing to set up. Needs internet."), wraplength=440, justify="left",
              style="TF.Hint.TLabel").grid(row=8, column=0, sticky="w")
    ttk.Button(body, text=tr("Without internet (built-in AI, downloads about {} GB once)").format(gigabytes),
               command=local, style="TF.TButton").grid(row=9, column=0, sticky="we", pady=(10, 0))
    ttk.Label(body, text=tr("Better translations, nothing leaves your computer. Until the download is done, "
                            "Google Translate is used. Needs about 6 GB of free memory."),
              wraplength=440, justify="left", style="TF.Hint.TLabel").grid(row=10, column=0, sticky="w")
    ttk.Label(body, text=tr("You can change this at any time: right-click this program, then Settings."),
              wraplength=440, justify="left", style="TF.Hint.TLabel").grid(row=11, column=0, sticky="w", pady=(12, 0))

    win.update_idletasks()
    x = max(0, (win.winfo_screenwidth() - win.winfo_width()) // 2)
    y = max(0, (win.winfo_screenheight() - win.winfo_height()) // 3)
    win.geometry(f"+{x}+{y}")
    theme.paint_title_bar(win)
    win.focus_force()
