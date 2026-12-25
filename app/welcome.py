"""The setup of the fork: a few steps for people who read nothing else. It opens by itself at the very
first start only, can be left at any time and opened again from the menu and from Settings > Help.

Welcome -> who translates (with a look at this PC and a suggestion) -> download and speed test -> done.
The languages are not asked here: the game addon asks for them and sends them to the program.
Nothing is downloaded before the button that names the size is pressed.
"""
from __future__ import annotations

import logging
import tkinter as tk
from tkinter import ttk

import hardware
import i18n
import localai
import theme
from i18n import tr

log = logging.getLogger(__name__)
WIDTH = 580                                          # of the text area, in design pixels

STEPS = ("1. Leave this program running while you play. It may stay in the background.",
         "2. Start World of Warcraft and switch on the addon \"Polyglot Chat Translator\".",
         "3. That is all: chat in other languages is translated by itself. Test in game: /pct test")
PAGES = ("Welcome", "Translator", "Test", "Done")
VERDICTS = {"fast": "Fits on your graphics card: fast, also while you play.",
            "fine": "Should be quick enough on this PC, a little slower than on a large graphics card.",
            "slow": "Runs on this PC, but chat lines will probably take long.",
            "big": "This PC probably has too little memory for it."}


def number(value: float, digits: int = 1) -> str:
    text = f"{value:.{digits}f}"
    return text.replace(".", ",") if i18n.language() in ("de", "tr") else text


def gigabytes(key: str) -> str:
    return number(localai.MODELS[key]["download_mb"] / 1000)


def describe(pc: dict) -> str:
    """This PC in one line."""
    card = (tr("{} with {} GB").format(pc["card"], number(pc["gpu_gb"], 0)) if pc["card"] and (pc["gpu_gb"] or 0) >= 1
            else pc["card"] or tr("graphics card not recognized"))
    parts = [card]
    if pc["ram_gb"]:
        parts.append(tr("{} GB memory").format(number(pc["ram_gb"], 0)))
    parts.append(tr("{} processor threads").format(pc["threads"]))
    if pc["disk_gb"] is not None:
        parts.append(tr("{} GB free on the disk").format(number(pc["disk_gb"], 0)))
    return tr("Your PC: {}").format(" · ".join(parts))


def bench_line(result: dict) -> str:
    """One model's result of the speed test."""
    if result["seconds"] is None:
        return tr("{name}: did not run ({error})").format(name=result["title"], error=tr(result["error"]))
    return tr("{name}: {seconds} s per line, {speed} words per second").format(
        name=result["title"], seconds=str(result["seconds"]).replace(".", tr(".")),
        speed=str(result["per_second"]).replace(".", tr(".")))


def open_welcome(app, first: bool = False) -> None:
    """Opens the window (or brings it to the front). app: main.App. first: the very first start."""
    existing = getattr(app, "welcome_window", None)
    if existing is not None and existing.winfo_exists():
        existing.lift()
        existing.focus_force()
        return
    win = app.welcome_window = tk.Toplevel(app.root)
    win.withdraw()
    win.setup = Setup(app, win, first)
    theme.center(win)
    theme.paint_title_bar(win)
    win.deiconify()
    win.focus_force()


class Setup:
    def __init__(self, app, win: tk.Toplevel, first: bool):
        self.app, self.win, self.page = app, win, 0
        self.pc = hardware.look()
        self.suggested = hardware.suggest(self.pc)
        self.phase = ""                                  # "", load, wait, test, end: what the test page does
        self.results: list[dict] = []
        self.timer = ""
        log.warning("setup: opened (%s), suggestion: %s", "first start" if first else "by hand",
                    self.suggested or "online")
        win.title(tr("Setup"))
        win.attributes("-topmost", True)
        win.resizable(False, False)
        theme.dress(win)
        px = theme.px

        head = ttk.Frame(win, style="TF.Rail.TFrame", padding=(px(22), px(14), px(22), px(12)))
        head.pack(fill="x")
        ttk.Label(head, image=theme.emblem(win, px(46)), style="TF.Rail.TLabel").pack(side="left", padx=(0, px(12)))
        names = ttk.Frame(head, style="TF.Rail.TFrame")
        names.pack(side="left", fill="x", expand=True)
        ttk.Label(names, text=tr("Welcome to Polyglot"), style="TF.Rail.Brand.TLabel").pack(anchor="w")
        line = ttk.Frame(names, style="TF.Rail.TFrame")
        line.pack(anchor="w", pady=(px(4), 0))
        self.marks = []
        for text in PAGES:
            mark = ttk.Label(line, style="TF.Rail.Hint.TLabel")
            mark.pack(side="left", padx=(0, px(18)))
            theme.paint(mark, self._mark)                # the current step is gold, in either theme
            self.marks.append((mark, tr(text)))

        footer = ttk.Frame(win, style="TF.TFrame", padding=(px(22), px(8), px(22), px(18)))
        footer.pack(side="bottom", fill="x")
        self.next = ttk.Button(footer, style="TF.Accent.TButton", command=self.forward)
        self.next.pack(side="right")
        self.back = ttk.Button(footer, style="TF.TButton", text=tr("Back"), command=lambda: self.show(self.page - 1))
        self.skip = ttk.Button(footer, style="TF.TButton", command=self.close)
        self.skip.pack(side="left")

        body = ttk.Frame(win, style="TF.TFrame", padding=(px(22), px(16), px(22), px(8)))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, minsize=px(WIDTH))
        self.pages = [ttk.Frame(body, style="TF.TFrame") for _ in PAGES]
        for frame, build in zip(self.pages, (self._welcome, self._choice, self._test, self._done)):
            frame.grid(row=0, column=0, sticky="nwe")
            build(frame)
        win.update_idletasks()
        body.rowconfigure(0, minsize=max(frame.winfo_reqheight() for frame in self.pages))   # no jumping between steps
        for frame in self.pages:
            frame.grid_remove()

        win.protocol("WM_DELETE_WINDOW", self.close)
        win.bind("<Escape>", lambda _event: self.close())
        if not first:                                    # opened again: what is used now is chosen
            if app.config.get("service") == "builtin" or app.config.get("local_pending"):
                self.model.set(self.labels.get(app.config.get("local_model"), self.model.get()))
                self.way.set("builtin")
            else:
                self.way.set("google" if app.config.get("provider") != "openai" else "online")
        self.show(0)
        if localai.setup_running():                      # a download from before: straight to it
            self.watch()

    # ---- helpers ----
    def text(self, parent, text: str = "", style: str = "TF.TLabel", above: int = 0, width: int = WIDTH) -> ttk.Label:
        label = ttk.Label(parent, text=text, style=style, wraplength=theme.px(width), justify="left")
        label.pack(anchor="w", pady=(theme.px(above), 0))
        return label

    def _mark(self) -> None:
        for index, (mark, text) in enumerate(self.marks):
            mark.configure(text=("✓ " if index < self.page else f"{index + 1}  ") + text,
                           foreground=theme.color("gold" if index == self.page else "dim"))

    def close(self) -> None:
        log.warning("setup: closed at step %s", PAGES[self.page])
        self.win.destroy()

    def show(self, page: int) -> None:
        self.pages[self.page].grid_remove()
        self.page = page
        self.pages[page].grid()
        if page == 3:
            self.summary.configure(text=self._who())
        self._mark()
        self.buttons()

    def buttons(self) -> None:
        """What the three buttons say and do on this page."""
        texts = (tr("Next"), self.choice_text(), tr("Next"), tr("Finish"))
        self.next.configure(text=texts[self.page])
        ready = self.page != 1 or self.way.get() != "builtin" or self.on_disk() or hardware.room(self.key(), self.pc)
        busy = self.page == 2 and self.phase != "end"
        self.next.configure(state="disabled" if busy or not ready else "normal")
        if self.page in (1, 2) and self.phase in ("", "end"):
            self.back.pack(side="right", padx=theme.px(10))
        else:
            self.back.pack_forget()
        if self.page == 3 or self.page == 2 and self.phase == "end":
            self.skip.pack_forget()
        else:
            self.skip.pack(side="left")
            self.skip.configure(text=tr("Continue in the background") if busy else tr("Skip"))

    def forward(self) -> None:
        (lambda: self.show(1), self.choose, self.finish, self.close)[self.page]()

    # ---- step 1 ----
    def _welcome(self, page) -> None:
        px = theme.px
        for row, step in enumerate(STEPS):
            digit, text = tr(step).split(" ", 1)
            line = ttk.Frame(page, style="TF.TFrame")
            line.pack(fill="x", pady=(px(12) if row else 0, 0))
            badge = ttk.Label(line, text=digit.rstrip("."), compound="center", style="TF.TLabel")
            badge.pack(side="left", anchor="n", padx=(0, px(10)))
            theme.paint(badge, lambda b=badge: b.configure(image=theme.dot(self.win, "gold", 24),
                                                           foreground=theme.color("gold_ink")))
            ttk.Label(line, text=text, wraplength=px(WIDTH - 40), justify="left", style="TF.TLabel").pack(side="left")
        ttk.Frame(page, height=1, style="TF.Line.TFrame").pack(fill="x", pady=(px(18), 0))
        self.text(page, tr("Your languages are chosen in the game: the addon asks for them at its first start."), above=14)
        self.text(page, tr("Next, you choose who translates. The program looks at your PC and suggests something. "
                           "If you skip this, Google Translate is used."), above=8)
        self.text(page, tr("You can open this setup again at any time: Settings > Help."), "TF.Hint.TLabel", 14)

    # ---- step 2 ----
    def _choice(self, page) -> None:
        px = theme.px
        self.way = tk.StringVar(self.win, "builtin" if self.suggested else "google")
        self.labels = {key: self._label(key) for key in sorted(
            (k for k in localai.MODELS if k.startswith("g4-") or k in localai.bench_keys()
             or k == self.app.config.get("local_model") and self.app.config.get("service") == "builtin"),
            key=lambda k: localai.MODELS[k]["download_mb"])}
        self.keys = {label: key for key, label in self.labels.items()}
        self.model = tk.StringVar(self.win, self.labels[self.suggested or "g4-e4b"])
        self.text(page, tr("Who should translate?"), "TF.Heading.TLabel")
        self.text(page, describe(self.pc), "TF.Hint.TLabel", 4)
        self.cards = {}
        for way, title, hint in (
                ("builtin", "AI on this PC", "One download, then without internet. What you write stays on your PC."),
                ("google", "Google Translate", "Free and ready at once. Needs internet."),
                ("online", "Online AI with your own key",
                 "For example ChatGPT, Gemini, Claude or Groq. Needs internet.")):
            card = ttk.Frame(page, padding=(px(14), px(10), px(14), px(11)))
            card.pack(fill="x", pady=(px(10), 0))
            card.columnconfigure(1, weight=1)
            radio = ttk.Radiobutton(card, value=way, variable=self.way)
            radio.grid(row=0, column=0, rowspan=2, sticky="n", padx=(0, px(12)), pady=(px(2), 0))
            texts = [ttk.Label(card, text=tr(title)), ttk.Label(card, text=tr(hint), wraplength=px(480), justify="left")]
            if way == ("builtin" if self.suggested else "google"):
                texts.append(ttk.Label(card, text=tr("Suggested for your PC")))
                texts[2].grid(row=0, column=2, sticky="e")
            for row, part in enumerate(texts[:2]):
                part.grid(row=row, column=1, columnspan=1 if not row else 2, sticky="w")
            for part in (card, *texts):
                part.bind("<Button-1>", lambda _event, button=radio: button.invoke())
            self.cards[way] = (card, radio, texts)
        card = self.cards["builtin"][0]
        self.inner = ttk.Frame(card, style="TF.Card.TFrame")
        self.inner.grid(row=2, column=1, columnspan=2, sticky="we", pady=(px(8), 0))
        self.inner.columnconfigure(0, weight=1)
        theme.combo(self.inner, self.model, self.labels.values()).grid(row=0, column=0, sticky="we")
        self.judged = ttk.Label(self.inner, wraplength=px(490), justify="left", style="TF.Card.TLabel",
                                text="\n" * 2)               # room for the longest text
        self.judged.grid(row=1, column=0, sticky="w", pady=(px(6), 0))
        self.win.update_idletasks()
        self.inner.rowconfigure(1, minsize=self.judged.winfo_reqheight())
        self.way.trace_add("write", self.chosen)
        self.model.trace_add("write", self.chosen)
        self._paint_cards()

    def _label(self, key: str) -> str:
        text = (tr("{} (already downloaded)") if key in localai.bench_keys() else tr("{} (download {} GB)")).format(
            localai.MODELS[key]["title"], gigabytes(key))
        return text + (" – " + tr("suggested") if key == self.suggested else "")

    def key(self) -> str:
        return self.keys[self.model.get()]

    def on_disk(self) -> bool:
        return self.key() in localai.bench_keys()

    def choice_text(self) -> str:
        if self.way.get() == "online":
            return tr("Enter the key")
        if self.way.get() == "builtin" and not self.on_disk():
            return tr("Download ({} GB)").format(gigabytes(self.key()))
        return tr("Next")

    def _paint_cards(self) -> None:
        for way, (card, radio, texts) in self.cards.items():
            on = way == self.way.get()
            ground = "Card." if on else ""
            card.configure(style="TF.On.TFrame" if on else "TF.Off.TFrame")
            radio.configure(style=f"TF.{ground}TRadiobutton")
            for part, kind in zip(texts, ("Option", "Hint", "Good")):
                part.configure(style=f"TF.{ground}{kind}.TLabel")
        self.inner.grid() if self.way.get() == "builtin" else self.inner.grid_remove()
        text = tr(VERDICTS[hardware.verdict(self.key(), self.pc)])
        if not self.on_disk():
            text += "\n" + (tr("Until the download is done, Google Translate is used. Afterwards the speed is tested.")
                            if hardware.room(self.key(), self.pc)
                            else tr("There is not enough space on the disk for this download."))
        self.judged.configure(text=text)

    def chosen(self, *_args) -> None:
        self._paint_cards()
        if hasattr(self, "back") and self.page == 1:
            self.buttons()

    def choose(self) -> None:
        way = self.way.get()
        log.warning("setup: chosen: %s %s", way, self.key() if way == "builtin" else "")
        if way == "online":
            self.win.destroy()
            self.app.open_settings(way="online")
        elif way == "google":
            self.app.choose_online()
            self.finish()
        else:
            self.app.choose_local(self.key())
            self.watch()

    # ---- step 3 ----
    def _test(self, page) -> None:
        px = theme.px
        self.heading = self.text(page, "", "TF.Heading.TLabel")
        trough = ttk.Frame(page, style="TF.Line.TFrame", height=px(8), width=px(WIDTH))
        trough.pack(anchor="w", pady=(px(14), 0))
        self.bar = ttk.Frame(trough, style="TF.Gold.TFrame")
        self.state = self.text(page, "", above=10)
        self.note = self.text(page, "", "TF.Hint.TLabel", 6)
        self.extra = ttk.Frame(page, style="TF.TFrame")
        self.extra.pack(anchor="w", pady=(px(16), 0))

    def _bar(self, share: float) -> None:
        self.bar.place(x=0, y=0, relheight=1, relwidth=min(1.0, max(0.0, share)))

    def _offers(self, *offers) -> None:
        for child in self.extra.winfo_children():
            child.destroy()
        for text, command in offers:
            ttk.Button(self.extra, text=text, command=command, style="TF.TButton").pack(
                anchor="w", pady=(0, theme.px(8)))

    def watch(self) -> None:
        """Shows the download that runs in the program, then tests the model."""
        self.phase = "load"
        self.heading.configure(text=tr("Downloading {}").format(localai.MODELS[localai.MODEL_KEY]["title"]))
        self.note.configure(text=tr("You can close this window and play meanwhile. The download goes on, and the AI "
                                    "starts by itself."))
        self._offers()
        self.show(2)
        self.tick()

    def tick(self) -> None:
        if self.timer:                                   # one clock only, also when a second download follows
            self.win.after_cancel(self.timer)
            self.timer = ""
        if not self.win.winfo_exists() or self.phase not in ("load", "wait"):
            return
        if localai.setup_running():
            pct = localai.SETUP["pct"]
            model = localai.SETUP["step"] == "model"
            self._bar(pct / 100 if model else 0.0)
            self.state.configure(text=tr("Language model: {} %").format(pct) if model
                                 else tr("Preparing: {} %").format(pct))
        elif localai.SETUP["error"] and not localai.installed():
            self.failed(localai.SETUP["error"])
            return
        elif localai.installed() and self.app.config.get("service") == "builtin":
            if self.phase == "wait":                     # the program has switched to it: now it can be measured
                self.measure([localai.MODEL_KEY])
                return
            self.phase = "wait"
            self._bar(1.0)
        self.timer = self.win.after(700, self.tick)

    def failed(self, error: str) -> None:
        self.phase = "end"
        self.heading.configure(text=tr("The download did not work"))
        self.state.configure(text=tr(error))
        self.note.configure(text=tr("What is already there is kept: the next try continues from it. Until then "
                                    "Google Translate is used."))
        self._offers((tr("Try again"), lambda: (self.app.choose_local(localai.MODEL_KEY), self.watch())))
        self.buttons()

    def measure(self, keys: list[str]) -> None:
        self.phase = "test"
        self.heading.configure(text=tr("Testing the speed"))
        self.state.configure(text=tr("Two chat lines are translated. This takes up to a few minutes."))
        self.note.configure(text=tr("Translations pause meanwhile. With the game open the result is the most honest."))
        self._offers()
        self._bar(0.05)
        self.buttons()

        def progress(index: int, title: str) -> None:
            if self.win.winfo_exists():
                self._bar((index + 0.3) / len(keys))
                self.state.configure(text=tr("Trying {} ({} of {})…").format(title, index + 1, len(keys)))
        self.app.test_models(keys, progress, lambda results: self.win.winfo_exists() and self.tested(results))

    def tested(self, results: list[dict]) -> None:
        self.phase, self.results = "end", results
        used = localai.MODEL_KEY
        chat, _own = localai.bench_choice(results)
        fine = {r["key"] for r in results if r["seconds"] is not None and r["seconds"] <= localai.BENCH_CHAT_SECONDS}
        log.warning("setup: test: %s, suggestion %s", [(r["key"], r["seconds"], r["error"]) for r in results], chat)
        self._bar(1.0)
        self.heading.configure(text=tr("{} is fast enough").format(localai.MODELS[used]["title"]) if used in fine
                               else tr("{} is too slow here").format(localai.MODELS[used]["title"]))
        self.state.configure(text="\n".join(bench_line(r) for r in results))
        limit = number(localai.BENCH_CHAT_SECONDS, 0)
        self.note.configure(text=tr("A chat line should take at most {} seconds. That is the case.").format(limit)
                            if used in fine else tr("A chat line should take at most {} seconds. Better choose "
                                                    "something else; you can also keep it.").format(limit))
        offers = []
        if chat and chat != used:
            offers.append((tr("Use {}").format(localai.MODELS[chat]["title"]), lambda: self.switch(chat)))
        elif used not in fine:
            less = hardware.smaller(used)
            if less and less not in {r["key"] for r in results} and hardware.room(less, self.pc):
                offers.append((tr("Try {} ({} GB)").format(localai.MODELS[less]["title"], gigabytes(less)),
                               lambda: self.switch(less)))
        if used not in fine:
            offers.append((tr("Use Google Translate"), lambda: (self.app.choose_online(), self.finish())))
        there = localai.bench_keys()
        if len(there) > len(results):
            offers.append((tr("Compare all {} downloaded models").format(len(there)), lambda: self.measure(there)))
        self._offers(*offers)
        self.buttons()

    def switch(self, key: str) -> None:
        self.model.set(self.labels[key])
        self.way.set("builtin")
        self.app.choose_local(key)
        if any(r["key"] == key and r["seconds"] is not None for r in self.results):
            self.finish()                                # just measured
        else:
            self.watch()

    # ---- step 4 ----
    def _done(self, page) -> None:
        self.text(page, tr("All set"), "TF.Heading.TLabel")
        self.summary = self.text(page, "", above=10)
        self.text(page, tr("Start World of Warcraft and type /pct test in the chat. It says whether the game and the "
                        "program are connected."), above=10)
        self.text(page, tr("Changes: Settings > Translator. What you write can have a translator of its own: "
                           "Settings > Own messages."), "TF.Hint.TLabel", 14)

    def finish(self) -> None:
        self.phase = ""
        self.show(3)

    def _who(self) -> str:
        if self.app.config.get("service") == "builtin":
            return tr("{} on this PC translates.").format(localai.MODELS[localai.MODEL_KEY]["title"])
        return tr("Google Translate translates.")
