"""Fork: a small window to translate any text by hand, outside the game.

Type or paste text, pick the target language, press Translate (or Ctrl+Enter). The result can be
copied with one click. By default it uses the built-in local AI (nothing leaves the computer); it
can be switched to the chat's translation service. The work runs in a thread so the window never
freezes.
"""
from __future__ import annotations

import logging
import threading
import tkinter as tk
from tkinter import ttk

import i18n
import localai
import theme
import translator
from i18n import tr


def languages() -> list[tuple[str, str]]:
    """(code, shown name) for every language the translator knows, in the program's language."""
    return [(code, i18n.language_name(code, turkish, english)) for code, turkish, english in translator.LANGUAGES]


LOCAL_TIMEOUT = 90.0
MODES = (("local", "Local AI (on this computer)"), ("service", "Same service as the chat"))


def run(app, text: str, target: str, mode: str = "local") -> tuple[str, str]:
    """Translates text into target; returns (translation, detected source code or '').
    mode "local": the built-in local AI, started here if the chat uses another service."""
    if mode != "local":
        return app.translator.translate_detect(text, target)
    if not localai.installed():
        raise translator.TranslationError(tr("The local AI is not downloaded yet (Settings, local AI)."))
    if app.translator.offline() and app.config.get("service") == "builtin":
        settings = dict(app.translator._chat_llm(wait=False))
    else:
        if not localai.running_model():
            localai.start(wait=LOCAL_TIMEOUT, second=False)
        settings = localai.settings()
    return translator.openai_compatible(text, target, settings, timeout=LOCAL_TIMEOUT), ""


def open_window(app) -> None:
    """Opens the window (or brings it to the front). app: main.App."""
    existing = getattr(app, "translate_window", None)
    if existing is not None and existing.winfo_exists():
        existing.deiconify()
        existing.lift()
        existing.focus_force()
        return
    win = app.translate_window = tk.Toplevel(app.root)
    win.title(tr("Translate text"))
    theme.apply(win)
    win.configure(bg=theme.BORDER)
    body = ttk.Frame(win, padding=14, style="TF.TFrame")
    body.pack(fill="both", expand=True, padx=1, pady=1)
    body.columnconfigure(0, weight=1)
    body.rowconfigure(1, weight=1)
    body.rowconfigure(4, weight=1)

    ttk.Label(body, text=tr("Text (any language):"), style="TF.TLabel").grid(row=0, column=0, sticky="w")
    source = tk.Text(body, height=6, width=60, wrap="word", undo=True)
    source.grid(row=1, column=0, sticky="nsew", pady=(4, 8))

    row = ttk.Frame(body, style="TF.TFrame")
    row.grid(row=2, column=0, sticky="ew")
    ttk.Label(row, text=tr("Into:"), style="TF.TLabel").pack(side="left")
    langs = languages()
    names = [name for _code, name in langs]
    code_of = {name: code for code, name in langs}
    name_of = {code: name for code, name in langs}
    start = app.config.get("translate_window_target") or app.config.get("my_language") or "de"
    target = tk.StringVar(value=name_of.get(start, names[0]))
    box = ttk.Combobox(row, textvariable=target, values=names, state="readonly", width=26)
    box.pack(side="left", padx=(6, 10))
    go = ttk.Button(row, text=tr("Translate"))
    go.pack(side="left")
    swap = ttk.Button(row, text=tr("Into my language"))
    swap.pack(side="left", padx=(6, 0))

    way = ttk.Frame(body, style="TF.TFrame")
    way.grid(row=6, column=0, sticky="w", pady=(10, 0))
    ttk.Label(way, text=tr("Translate with:"), style="TF.TLabel").pack(side="left")
    mode_names = [tr(label) for _key, label in MODES]
    mode_of = {tr(label): key for key, label in MODES}
    mode_name = {key: tr(label) for key, label in MODES}
    mode = tk.StringVar(value=mode_name.get(app.config.get("translate_window_mode") or "local", mode_names[0]))
    ttk.Combobox(way, textvariable=mode, values=mode_names, state="readonly", width=30).pack(side="left", padx=(6, 0))

    state = ttk.Label(body, text=tr("Ctrl+Enter translates."), style="TF.TLabel")
    state.grid(row=3, column=0, sticky="w", pady=(8, 4))
    result = tk.Text(body, height=6, width=60, wrap="word")
    result.grid(row=4, column=0, sticky="nsew")
    copy = ttk.Button(body, text=tr("Copy translation"))
    copy.grid(row=5, column=0, sticky="e", pady=(8, 0))

    busy = {"on": False}

    def show(text: str, note: str) -> None:
        if not win.winfo_exists():
            return
        busy["on"] = False
        go.state(["!disabled"])
        result.delete("1.0", "end")
        result.insert("1.0", text)
        state.configure(text=note)

    def translate(_event=None):
        text = source.get("1.0", "end").strip()
        if not text or busy["on"]:
            return "break"
        code = code_of.get(target.get(), "de")
        how = mode_of.get(mode.get(), "local")
        app.config["translate_window_mode"] = how
        if app.config.get("translate_window_target") != code:
            app.config["translate_window_target"] = code
        busy["on"] = True
        go.state(["disabled"])
        state.configure(text=tr("Translating…"))

        def work():
            try:
                out, found = run(app, text, code, how)
                name = name_of.get(found, found) if found else ""
                note = tr("Translated from {}.").format(name) if name else tr("Done.")
            except Exception as error:  # noqa: BLE001 - any service error is shown, never raised
                logging.warning("translate window: %s", error)
                out, note = "", tr("Translation failed: {}").format(str(error)[:160])
            app.events.put(("done", lambda: show(out, note)))

        threading.Thread(target=work, daemon=True).start()
        return "break"

    def to_mine():
        target.set(name_of.get(app.config.get("my_language") or "de", names[0]))
        translate()

    def copy_result():
        text = result.get("1.0", "end").strip()
        if text:
            win.clipboard_clear()
            win.clipboard_append(text)
            state.configure(text=tr("Copied."))

    go.configure(command=translate)
    swap.configure(command=to_mine)
    copy.configure(command=copy_result)
    source.bind("<Control-Return>", translate)
    win.bind("<Escape>", lambda _e: win.destroy())
    source.focus_set()
