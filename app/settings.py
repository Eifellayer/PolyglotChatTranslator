"""Köprünün ayar penceresi: arayüz dili, çeviri dilleri, çeviri servisi, model ve kişinin kendi
API anahtarı.

Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar girilmezse çeviriyi
Google Translate yapar.

Fork: the settings are spread over pages (PAGES) with a rail on the left, in the program's own look (theme.py).
"""
from __future__ import annotations

import os
import threading
import tkinter as tk
import webbrowser
from tkinter import ttk

import hardware
import hotkey
import localai
import i18n
import shapes
import theme
import translator
import updates
import welcome
from i18n import tr

SAMPLES = {"tr": "bana uyar, tekrar yaparız", "en": "sounds good, let's run it again"}


def current_service(config: dict) -> str:
    """Kayıtlı ayarların hangi servis seçimine denk geldiği."""
    if config.get("provider") != "openai":
        return "google"
    if config.get("service") in translator.SERVICE_BY_ID and config.get("service") != "google":
        return config["service"]
    base_url = ((config.get("openai") or {}).get("base_url") or "").rstrip("/")
    for service in translator.SERVICES:
        if service["base_url"] and service["base_url"].rstrip("/") == base_url:
            return service["id"]
    return "custom"


PAGES = (("translator", "Translator", "Who should translate?"), ("languages", "Languages", "Languages"),
         ("own", "Own messages", "Own messages"), ("look", "Look", "Look"),
         ("program", "Program", "Program"), ("help", "Help", "Help"))
PAGE_WIDTH, PAGE_HEIGHT = 580, 616                   # the area right of the rail, in design pixels
# The three ways to translate; "online" stands for every service that is not one of the other two.
WAYS = (("builtin", "AI on this PC", "No internet needed. What you write stays on your PC."),
        ("google", "Google Translate", "Free and ready at once. Needs internet."),
        ("online", "Online AI with your own key", "For example ChatGPT, Gemini, Claude or Groq. Needs internet."))


class Pages:
    """The window's frame: rail on the left, one page at a time on the right, buttons below it."""

    def __init__(self, win: tk.Toplevel, version: str):
        px = theme.px
        self.win, self.pages, self.current = win, {}, tk.StringVar(value="")
        rail = ttk.Frame(win, style="TF.Rail.TFrame", padding=(0, px(18), 0, px(14)))
        rail.pack(side="left", fill="y")
        brand = ttk.Frame(rail, style="TF.Rail.TFrame", padding=(px(16), 0, px(16), px(18)))
        brand.pack(fill="x")
        ttk.Label(brand, image=theme.emblem(win, px(46)), style="TF.Rail.TLabel").pack(side="left", padx=(0, px(10)))
        names = ttk.Frame(brand, style="TF.Rail.TFrame")
        names.pack(side="left")
        ttk.Label(names, text="Polyglot", style="TF.Rail.Brand.TLabel").pack(anchor="w")
        ttk.Label(names, text=tr("for Windows"), style="TF.Rail.Hint.TLabel").pack(anchor="w")
        for key, label, _title in PAGES:
            ttk.Radiobutton(rail, text=tr(label), value=key, variable=self.current, style="TF.Nav.TRadiobutton",
                            command=lambda k=key: self.show(k)).pack(fill="x")
        ttk.Label(rail, text=version, style="TF.Rail.Hint.TLabel", padding=(px(18), 0)).pack(side="bottom", anchor="w")

        right = ttk.Frame(win, style="TF.TFrame", padding=(px(24), px(18), px(12), px(18)))
        right.pack(side="left", fill="both", expand=True)
        self.title = ttk.Label(right, style="TF.Title.TLabel")
        self.title.pack(anchor="w", pady=(0, px(12)))
        self.footer = ttk.Frame(right, style="TF.TFrame", padding=(0, px(12), px(12), 0))
        self.footer.pack(side="bottom", fill="x")
        height = min(px(PAGE_HEIGHT), win.winfo_screenheight() - px(230))    # small screens: the page scrolls
        self.view = tk.Canvas(right, width=px(PAGE_WIDTH), height=height, bd=0, highlightthickness=0,
                              yscrollincrement=px(12))
        theme.paint(self.view, lambda: self.view.configure(bg=theme.color("win")))
        self.bar = ttk.Scrollbar(win, orient="vertical", command=self.view.yview, style="TF.Vertical.TScrollbar")
        self.view.configure(yscrollcommand=self.bar.set)
        self.view.pack(side="left", fill="both", expand=True)
        self.rim = ttk.Frame(right, style="TF.TFrame", width=px(12))        # keeps the bar's place
        self.rim.pack(side="left", fill="y")
        self.item = self.view.create_window(0, 0, anchor="nw", width=px(PAGE_WIDTH))
        for key, _label, _title in PAGES:
            page = self.pages[key] = ttk.Frame(self.view, style="TF.TFrame")
            page.columnconfigure(0, weight=1)
            page.bind("<Configure>", lambda _e: self.fit())
        for event, direction in (("<MouseWheel>", 0), ("<Button-4>", -1), ("<Button-5>", 1)):
            win.bind(event, lambda e, d=direction: self.wheel(d or (-1 if e.delta > 0 else 1)))

    def show(self, key: str) -> None:
        self.current.set(key)
        self.title.configure(text=tr(next(title for k, _label, title in PAGES if k == key)))
        self.view.itemconfigure(self.item, window=self.pages[key])
        self.view.yview_moveto(0)
        self.win.update_idletasks()
        self.fit()

    def fit(self) -> None:
        height = self.pages[self.current.get() or "translator"].winfo_reqheight()
        self.view.configure(scrollregion=(0, 0, theme.px(PAGE_WIDTH), max(height, self.view.winfo_height())))
        self.scrolls = height > self.view.winfo_height() > 1
        if self.scrolls:
            self.bar.place(in_=self.rim, relx=1.0, rely=0, relheight=1.0, anchor="ne")
        else:
            self.bar.place_forget()

    def wheel(self, direction: int) -> None:
        if getattr(self, "scrolls", False):
            self.view.yview_scroll(direction * 3, "units")


def label(parent, text: str = "", style: str = "TF.TLabel", width: int = PAGE_WIDTH, **options) -> ttk.Label:
    """A text that wraps at width (design pixels)."""
    return ttk.Label(parent, text=text, style=style, wraplength=theme.px(width), justify="left", **options)


def stack(parent, widget: tk.Widget, above: int = 0, sticky: str = "we") -> tk.Widget:
    """Puts a widget below the ones already in a page."""
    row = getattr(parent, "next_row", 0)
    parent.next_row = row + 1
    widget.grid(row=row, column=0, sticky=sticky, pady=(theme.px(above), 0))
    return widget


def heading(page, text: str) -> None:
    line = ttk.Frame(page, height=1, style="TF.Line.TFrame")
    if getattr(page, "next_row", 0):
        stack(page, line, 18)
    stack(page, label(page, text, "TF.Heading.TLabel"), 12 if getattr(page, "next_row", 0) else 0)


def switch(page, text: str, hint: str, variable: tk.BooleanVar, above: int = 12) -> ttk.Frame:
    """A choice with its explanation on the left and the switch on the right; the text switches, too."""
    frame = ttk.Frame(page, style="TF.TFrame")
    frame.columnconfigure(0, weight=1)
    box = ttk.Checkbutton(frame, variable=variable, style="TF.Switch.TCheckbutton")
    box.grid(row=0, column=1, rowspan=2, padx=(theme.px(16), 0))
    texts = [label(frame, text, "TF.TLabel", PAGE_WIDTH - 70)] + (
        [label(frame, hint, "TF.Hint.TLabel", PAGE_WIDTH - 70)] if hint else [])
    for row, part in enumerate(texts):
        part.grid(row=row, column=0, sticky="w")
        part.bind("<Button-1>", lambda _event: box.invoke())
    stack(page, frame, above)
    return frame


def open_settings(app, page: str = "translator", wanted: str = "") -> None:
    """Ayar penceresini açar (açıksa öne getirir). app: main.App."""
    existing = getattr(app, "settings_window", None)
    if existing is not None and existing.winfo_exists():
        existing.lift()
        existing.focus_force()
        return

    px = theme.px
    config = app.config
    saved = config.get("openai") or {}
    win = app.settings_window = tk.Toplevel(app.root)
    win.withdraw()                                       # shown once it is complete
    win.title(tr("Polyglot Chat Translator ayarları"))
    win.attributes("-topmost", True)
    win.resizable(False, False)
    theme.dress(win)
    frame = Pages(win, tr("Version {}").format(updates.version_text(getattr(app, "version", ""))))
    body = frame.pages["translator"]

    # Çeviri dilleri, arayüz diline göre adlandırılır.
    languages = [(code, i18n.language_name(code, turkish, english)) for code, turkish, english in translator.LANGUAGES]
    language_names = [name for _code, name in languages]
    code_of = {name: code for code, name in languages}
    name_of = {code: name for code, name in languages}
    services = [(service, tr(service["label"])) for service in translator.SERVICES]
    service_of = {label: service for service, label in services}
    label_of = {service["id"]: label for service, label in services}
    ui_names = [name for _code, name in i18n.LANGUAGES]
    ui_code_of = {name: code for code, name in i18n.LANGUAGES}

    ui_language = tk.StringVar(value=dict(i18n.LANGUAGES)[i18n.language()])
    my_language = tk.StringVar(value=name_of.get(config.get("my_language"), name_of["tr"]))
    game_language = tk.StringVar(value=name_of.get(config.get("game_language"), name_of["en"]))
    service = tk.StringVar(value=label_of[current_service(config)])
    online_services = [label_of[s["id"]] for s in translator.SERVICES if s["id"] not in ("google", "builtin")]
    styles = [(code, tr(label)) for code, label, _prompt in translator.STYLES]
    style_labels = [label for _code, label in styles]
    style_code_of = {label: code for code, label in styles}
    style_label_of = {code: label for code, label in styles}
    style = tk.StringVar(value=style_label_of.get(config.get("style"), style_label_of[translator.DEFAULT_STYLE]))
    model = tk.StringVar(value=saved.get("model") or "")
    base_url = tk.StringVar(value=saved.get("base_url") or "")
    api_key = tk.StringVar(value=saved.get("api_key") or "")
    offline = tk.BooleanVar(value=bool(config.get("offline")))
    sample = tk.StringVar(value=SAMPLES.get(config.get("my_language"), SAMPLES["en"]))
    result = tk.StringVar(value="")
    hotkeys = [(code, tr(text)) for code, text in hotkey.CHOICES]
    hotkey_labels = [text for _code, text in hotkeys]
    hotkey_code_of = {text: code for code, text in hotkeys}
    hotkey_label_of = {code: text for code, text in hotkeys}
    hotkey_choice = tk.StringVar(value=hotkey_label_of.get(config.get("hotkey", hotkey.DEFAULT), hotkey_labels[0]))

    # Oyundaki eklenti dilleri kendisi seçip gönderdiyse (bu oturumda) diller orada değiştirilir: burada
    # değiştirilen dil, eklentinin bir sonraki gönderiminde geri alınırdı.
    from_game = getattr(app, "languages_from_game", False)

    def rows(parent, prefix: str = "", first: int = 170):
        """A function that adds "label, widget" lines to parent; returns the line's two widgets."""
        parent.columnconfigure(1, weight=1)

        def add(text: str, widget: tk.Widget):
            index = parent.grid_size()[1]
            name = label(parent, text, f"TF.{prefix}TLabel", first - 10)
            name.grid(row=index, column=0, sticky="w", pady=px(4))
            widget.grid(row=index, column=1, sticky="we", pady=px(4))
            return name, widget
        parent.columnconfigure(0, minsize=px(first))
        return add

    def key_line(parent, variable: tk.StringVar):
        """An entry for a key that shows dots until "show" is pressed."""
        line = ttk.Frame(parent, style="TF.Card.TFrame" if "Card" in str(parent.cget("style")) else "TF.TFrame")
        entry = ttk.Entry(line, textvariable=variable, show="•", style=str(line.cget("style")).replace("TFrame", "TEntry"), font=(theme.BODY_FONT, 10))
        entry.pack(side="left", fill="x", expand=True)

        def toggle() -> None:
            hidden = bool(entry.cget("show"))
            entry.configure(show="" if hidden else "•")
            eye.configure(text=tr("hide") if hidden else tr("göster"))
        eye = ttk.Button(line, text=tr("göster"), command=toggle,
                         style="TF.Card.TButton" if "Card" in str(line.cget("style")) else "TF.TButton")
        eye.pack(side="left", padx=(px(8), 0))
        return line, entry

    # ---- page: who translates ----
    first_way = {"google": "google", "builtin": "builtin"}.get(current_service(config), "online")
    way = tk.StringVar(value=first_way)
    last_online = {"label": service.get() if first_way == "online" else online_services[0]}
    cards = {}
    for number, (key, name, text) in enumerate(WAYS):
        card = stack(body, ttk.Frame(body, padding=(px(14), px(11), px(14), px(12))), 10 if number else 0)
        card.columnconfigure(1, weight=1)
        radio = ttk.Radiobutton(card, value=key, variable=way)
        radio.grid(row=0, column=0, rowspan=2, sticky="n", padx=(0, px(12)), pady=(px(2), 0))
        texts = (label(card, tr(name), width=480), label(card, tr(text), width=480))
        for row, part in enumerate(texts):
            part.grid(row=row, column=1, sticky="w")
        inner = ttk.Frame(card, style="TF.Card.TFrame")
        cards[key] = {"card": card, "radio": radio, "texts": texts, "inner": inner}
        for part in (card, *texts):
            part.bind("<Button-1>", lambda _event, button=radio: button.invoke())

    # online service
    box = cards["online"]["inner"]
    add = rows(box, "Card.", 110)
    service_choice = tk.StringVar(value=last_online["label"])
    service_box = theme.combo(box, service_choice, online_services)
    add(tr("Servis"), service_box)
    model_entry = ttk.Entry(box, textvariable=model, style="TF.Card.TEntry", font=(theme.BODY_FONT, 10))
    add(tr("Model"), model_entry)
    url_entry = ttk.Entry(box, textvariable=base_url, style="TF.Card.TEntry", font=(theme.BODY_FONT, 10))
    add(tr("Adres"), url_entry)
    key_frame, _key_entry = key_line(box, api_key)
    add(tr("Key"), key_frame)
    key_link = label(box, "", "TF.Card.Link.TLabel", 460, cursor="hand2")
    key_link.grid(row=5, column=0, columnspan=2, sticky="w", pady=(px(4), 0))
    hint = label(box, "", "TF.Card.Hint.TLabel", 480)
    hint.grid(row=6, column=0, columnspan=2, sticky="w", pady=(px(4), 0))

    def offline_line(parent, text: str) -> ttk.Label:
        # Fork: "local only" applies to a model on this computer; with an online service it switches off Google
        line = ttk.Frame(parent, style="TF.Card.TFrame")
        line.columnconfigure(0, weight=1)
        line.grid(row=7, column=0, columnspan=2, sticky="we", pady=(px(8), 0))
        words = label(line, text, "TF.Card.TLabel", 420)
        words.grid(row=0, column=0, sticky="w")
        toggle = ttk.Checkbutton(line, variable=offline, style="TF.Card.Switch.TCheckbutton")
        toggle.grid(row=0, column=1)
        words.bind("<Button-1>", lambda _event: toggle.invoke())
        return words
    offline_text = offline_line(box, "")

    # built-in local AI
    box = cards["builtin"]["inner"]
    add = rows(box, "Card.", 110)
    localai.select(config.get("local_model"), config.get("local_gpu_gb"), config.get("local_model_out"))
    # Fork: all models to choose from, smallest first; memory in use and download size in the label.
    size_labels = {key: tr("{name} (about {ram} GB memory, download {size} GB)").format(
                       name=m["title"], ram=m["ram_gb"], size=("%.1f" % (m["download_mb"] / 1000)).replace(".", tr(".")))
                   for key, m in sorted(localai.MODELS.items(), key=lambda item: item[1]["download_mb"])}
    size_of = {label: key for key, label in size_labels.items()}
    local_size = tk.StringVar(value=size_labels[localai.MODEL_KEY])
    size_box = theme.combo(box, local_size, size_labels.values())
    add(tr("AI model"), size_box)
    gpu_labels = {gb: (tr("Processor only (no graphics memory)") if gb == 0
                       else tr("Graphics memory: as much as is free (automatic)") if gb == localai.GPU_AUTO
                       else tr("up to {} GB graphics memory").format(gb))
                  for gb in localai.GPU_CHOICES}
    gpu_of = {label: gb for gb, label in gpu_labels.items()}
    local_gpu = tk.StringVar(value=gpu_labels.get(localai.GPU_GB, gpu_labels[0]))
    gpu_box = theme.combo(box, local_gpu, gpu_labels.values())
    # Fork: with more than one card, the one for the AI, so the game keeps the other for itself. A saved
    # card that is not there at the moment (no driver, taken out) stays in the list and stays chosen.
    found = hardware.cards()
    card_names = localai.numbered(name for name, _gb in found)
    card_of = {tr("Automatic (the card with the most free memory)"): ""}
    for name, (_plain_name, gb) in zip(card_names, found):
        card_of[f"{name} ({welcome.number(gb, 0)} GB)" if gb >= 1 else name] = name
    saved_card = str(config.get("local_gpu_card") or "")
    if saved_card and saved_card not in card_names:
        card_of[tr("{} (not found)").format(saved_card)] = saved_card
    local_card = tk.StringVar(value=next(text for text, name in card_of.items() if name == saved_card))
    card_box = theme.combo(box, local_card, card_of)
    if len(card_of) > 2 or saved_card:
        add(tr("Graphics card"), card_box)
        add(tr("Graphics memory"), gpu_box)
    else:
        add(tr("Graphics card"), gpu_box)
    # Fork: which runtime drives the card. Vulkan works on every card; NVIDIA's CUDA is usually faster there.
    kind_labels = {"auto": tr("Any graphics card (Vulkan)"),
                   "nvidia": tr("NVIDIA card: CUDA, usually faster (one download of about {} MB)").format(localai.CUDA_MB)}
    kind_of = {label: kind for kind, label in kind_labels.items()}
    local_kind = tk.StringVar(value=kind_labels.get(config.get("local_gpu_kind"), kind_labels["auto"]))
    kind_box = theme.combo(box, local_kind, kind_labels.values())
    add(tr("Runs with"), kind_box)
    # Fork: how much of the processor the local AI may use (everyone's computer is different)
    cpu_labels = {"low": tr("Low ({} threads): the game stays smooth, translations take longer"),
                  "medium": tr("Medium ({} threads)"),
                  "high": tr("High ({} threads): faster translations, the game may stutter")}
    cpu_labels = {level: text.format(localai.threads(level)) for level, text in cpu_labels.items()}
    cpu_of = {label: level for level, label in cpu_labels.items()}
    saved_cpu = config.get("local_cpu") if config.get("local_cpu") in cpu_labels else "medium"
    local_cpu = tk.StringVar(value=cpu_labels[saved_cpu])
    add(tr("Processor"), theme.combo(box, local_cpu, cpu_labels.values()))
    state_line = ttk.Frame(box, style="TF.Card.TFrame")
    state_line.grid(row=5, column=0, columnspan=2, sticky="we", pady=(px(6), 0))
    local_state = tk.StringVar(value="")
    state_dot = ttk.Label(state_line, style="TF.Card.TLabel")
    state_dot.pack(side="left", anchor="n", pady=(px(4), 0), padx=(0, px(8)))
    label(state_line, "", "TF.Card.TLabel", 470, textvariable=local_state).pack(side="left")
    local_buttons = ttk.Frame(box, style="TF.Card.TFrame")
    local_buttons.grid(row=6, column=0, columnspan=2, sticky="w", pady=(px(8), 0))
    local_button = ttk.Button(local_buttons, style="TF.Card.TButton")
    local_button.pack(side="left")
    # Fork: which downloaded model is fast enough on this computer (best run with the game open)
    bench_button = ttk.Button(local_buttons, text=tr("Compare models"), style="TF.Card.TButton")
    bench_button.pack(side="left", padx=(px(8), 0))
    offline_line(box, tr("Translate locally only (no internet, no Google fallback)"))

    # Fork: beside the sentence that says who translates own messages, the way to that choice
    own_button = ttk.Button(cards["builtin"]["card"], text=tr("Own messages") + " …", style="TF.Card.TButton",
                            command=lambda: frame.show("own"))

    # for every AI: the tone; then a test with what is chosen above
    lines = stack(body, ttk.Frame(body, style="TF.TFrame"), 12)
    add = rows(lines, first=136)
    style_box = theme.combo(lines, style, style_labels)
    style_row = add(tr("Konuşma tarzı"), style_box)
    test_frame = ttk.Frame(lines, style="TF.TFrame")
    ttk.Entry(test_frame, textvariable=sample, style="TF.TEntry", font=(theme.BODY_FONT, 10)).pack(
        side="left", fill="x", expand=True)
    test_button = ttk.Button(test_frame, text=tr("Test the translation"), style="TF.TButton")
    test_button.pack(side="left", padx=(px(8), 0))
    add(tr("Deneme cümlesi"), test_frame)
    stack(body, label(body, "", "TF.Result.TLabel", textvariable=result), 2)

    # ---- page: languages ----
    page_frame = frame.pages["languages"]
    lines = stack(page_frame, ttk.Frame(page_frame, style="TF.TFrame"))
    add = rows(lines, first=250)
    my_box, game_box = (theme.combo(lines, variable, language_names) for variable in (my_language, game_language))
    add(tr("My language (incoming messages)"), my_box)
    add(tr("I write in (outgoing messages)"), game_box)
    if from_game:                                        # the addon would set them back at once
        for field in (my_box, game_box):
            field.configure(state="disabled")
        stack(page_frame, label(page_frame, tr("The game addon sets these two: type /pct in the game."),
                                "TF.Hint.TLabel"), 4)
    heading(page_frame, tr("This program"))
    lines = stack(page_frame, ttk.Frame(page_frame, style="TF.TFrame"), 6)
    add = rows(lines, first=250)
    add(tr("Arayüz dili") + ("" if i18n.language() == "en" else " / Interface language"),
        theme.combo(lines, ui_language, ui_names))

    # ---- fork: translation database ----
    heading(page_frame, tr("Remembered translations"))
    remember = tk.BooleanVar(value=bool(config.get("translation_db", True)))
    switch(page_frame, tr("Remember translations"), tr("Repeated lines come at once, without the AI."), remember, 8)
    db_frame = stack(page_frame, ttk.Frame(page_frame, style="TF.TFrame"), 10)
    db_state = label(db_frame, "", "TF.Hint.TLabel")

    def db_text() -> None:
        db = getattr(app.translator, "db", None)
        db_state.configure(text=tr("{} saved, {} corrected by you").format(db.count(), db.fixed_count())
                           if db else tr("not available"))

    def db_clear() -> None:
        db = getattr(app.translator, "db", None)
        if db:
            db.clear()
        db_text()

    ttk.Button(db_frame, text=tr("Clear"), style="TF.TButton", command=db_clear).pack(side="left")
    db_state.pack(side="left", padx=(px(10), 0))
    db_text()

    # ---- page: own messages. Fork: a second model for them (translation, spelling, roleplay) ----
    page_frame = frame.pages["own"]
    heading(page_frame, tr("Who translates what I write?"))
    same_label = tr("Same model as for incoming messages")
    out_of = {same_label: "", **size_of}
    # Fork: or an online AI service for own messages, while incoming text stays on this computer
    online_labels = {sid: tr("Online: {} (needs your own key, sends only what you write)").format(
                         translator.SERVICE_BY_ID[sid]["label"]) for sid in translator.OUT_ONLINE}
    online_of = {label: sid for sid, label in online_labels.items()}
    saved_online = config.get("out_service") if config.get("out_service") in online_labels else ""
    local_out = tk.StringVar(value=online_labels[saved_online] if saved_online
                             else size_labels.get(localai.OUT_KEY, same_label))
    out_page = stack(page_frame, ttk.Frame(page_frame, style="TF.TFrame"), 6)
    out_page.columnconfigure(0, weight=1)
    out_box = stack(out_page, theme.combo(out_page, local_out,
                                          [same_label] + list(size_labels.values()) + list(online_labels.values())))
    out_hint = stack(out_page, label(out_page, "", "TF.Hint.TLabel"), 5)
    out_key = tk.StringVar(value=config.get("out_api_key") or "")
    out_key_frame = stack(out_page, ttk.Frame(out_page, style="TF.TFrame"), 6)
    out_line, _out_entry = key_line(out_key_frame, out_key)
    rows(out_key_frame, first=190)(tr("Key for own messages:"), out_line)
    out_key_link = label(out_key_frame, "", "TF.Link.TLabel", cursor="hand2")
    out_key_link.grid(row=1, column=0, columnspan=2, sticky="w")
    out_key_link.bind("<Button-1>", lambda _event: online_of.get(local_out.get()) and webbrowser.open(
        translator.SERVICE_BY_ID[online_of[local_out.get()]]["key_url"]))
    out_demand = tk.BooleanVar(value=bool(config.get("local_out_on_demand", True)))
    demand_box = switch(out_page, tr("Load this model only while I write"),
                        tr("Frees its memory after 5 minutes."), out_demand, 10)
    out_exclusive = tk.BooleanVar(value=bool(config.get("local_out_exclusive", False)))
    exclusive_box = switch(out_page, tr("Only one model at a time"),
                           tr("While the model for own messages is loaded, it translates everything and the chat "
                              "model is unloaded. Saves memory."), out_exclusive, 10)
    out_other = stack(page_frame, label(page_frame, tr(
        "The same service as for incoming messages. A model of its own for them is only possible with the AI on "
        "this PC (page Translator)."), "TF.Hint.TLabel"), 0)
    to_translator = stack(page_frame, ttk.Button(page_frame, text=tr("Choose the translator") + " …", style="TF.TButton",
                                                 command=lambda: frame.show("translator")), 8, "w")

    def select_local() -> None:
        localai.CPU_LEVEL = cpu_of[local_cpu.get()]
        localai.GPU_KIND = kind_of[local_kind.get()]
        localai.CARD = card_of[local_card.get()]
        localai.select(size_of[local_size.get()], gpu_of[local_gpu.get()], out_of.get(local_out.get(), ""))

    def out_rows() -> None:
        """Fork: the key for an online service, or the loading options for a local second model."""
        online = online_of.get(local_out.get())
        builtin = chosen()["id"] == "builtin"
        for part, shown in ((out_page, builtin), (out_other, not builtin), (to_translator, not builtin),
                            (out_key_frame, online),
                            (demand_box, not online and out_of.get(local_out.get())),
                            (exclusive_box, not online and out_of.get(local_out.get()))):
            part.grid() if shown else part.grid_remove()
        if online:
            out_hint.configure(text=tr("What you write goes to this service. Incoming messages stay on this PC."))
            out_key_link.configure(text=tr("Anahtar al: ") + translator.SERVICE_BY_ID[online]["key_url"])
        else:
            out_hint.configure(text=tr("A larger model writes better, but needs memory of its own."))
        cards["builtin"]["texts"][1].configure(text=tr("Incoming messages stay on this PC. What you write goes to {}.")
                                               .format(translator.SERVICE_BY_ID[online]["label"]) if online
                                               else tr(WAYS[0][2]))

    def size_changed(_event=None) -> None:
        select_local()
        out_rows()
        local_refresh()
    for field in (size_box, out_box, gpu_box, kind_box, card_box):
        field.bind("<<ComboboxSelected>>", size_changed, add="+")

    def say(text: str, role: str) -> None:
        local_state.set(text)
        state_dot.role = role
        state_dot.configure(image=theme.dot(win, role))
    state_dot.role = "dim"
    theme.paint(state_dot, lambda: state_dot.configure(image=theme.dot(win, state_dot.role)))

    def local_refresh() -> None:
        if localai.setup_running():
            # Fork: the download belongs to the program, not to this window
            step, pct = localai.SETUP["step"], localai.SETUP["pct"]
            local_button.configure(state="disabled")
            say(tr("Downloading llama.cpp… {} %" if step == "llama" else "Downloading the language model… {} %").format(pct)
                + " " + tr("You can close this window; the download goes on."), "gold")
            return
        if localai.installed_all():
            local_button.configure(text=tr("Remove local AI"), state="normal")
            memory = localai.memory_gb()
            tight = memory is not None and localai.ram_gb() > memory[1] - 10
            say(tr("Local AI is set up.") + " " + tr("Memory in use: about {} GB.").format(localai.ram_gb())
                + (" " + tr("That is too much next to the game on this computer. Choose smaller models.")
                   if tight else ""), "bad" if tight else "good")
            return
        local_button.configure(text=tr("Set up local AI (downloads about {} MB once)").format(localai.missing_mb()), state="normal")
        if localai.SETUP["error"]:
            say(tr("Setup failed: {}").format(tr(localai.SETUP["error"])), "bad")
        else:
            say(tr("Not set up yet. Downloads llama.cpp and the language model once; after that everything runs on this computer."), "dim")

    def local_click() -> None:
        if localai.installed_all():
            localai.remove()
            local_refresh()
            return
        app.local_setup()
        local_refresh()

    local_button.configure(command=local_click)

    def bench_text(results: list, chat: str, own: str) -> str:
        rows = [welcome.bench_line(r) for r in results]
        if chat:
            rows.append(tr("Suggestion for incoming messages: {}").format(localai.MODELS[chat]["title"]))
        else:
            rows.append(tr("None is fast enough for incoming messages here. An online service is better."))
        if own and not online_of.get(local_out.get()):
            rows.append(tr("Suggestion for own messages: {}").format(localai.MODELS[own]["title"]))
        if chat or own:
            rows.append(tr("Entered above; press Save to keep it."))
        return "\n".join(rows)

    def bench_click() -> None:
        keys = localai.bench_keys()
        if not keys:
            say(tr("No model is downloaded yet."), "bad")
            return
        bench_button.configure(state="disabled")
        local_button.configure(state="disabled")
        say(tr("Comparing {} models. This takes a few minutes; translations pause meanwhile.").format(len(keys)), "gold")

        def progress(number, title):
            if win.winfo_exists():
                local_state.set(tr("Trying {} ({} of {})…").format(title, number + 1, len(keys)))

        def show(results):
            if not win.winfo_exists():
                return
            chat, own = localai.bench_choice(results)
            if chat:
                local_size.set(size_labels[chat])
            if own and not online_of.get(local_out.get()):
                local_out.set(same_label if own == chat else size_labels[own])
            if chat or own:
                size_changed()
            say(bench_text(results, chat, own), "good" if chat else "bad")
            bench_button.configure(state="normal")
            local_button.configure(state="normal")
        app.test_models(keys, progress, show)

    bench_button.configure(command=bench_click)

    def local_tick() -> None:
        # Shows the progress of a download that runs in the program, also one started earlier
        if not win.winfo_exists():
            return
        if localai.setup_running() or local_tick.was:
            local_refresh()
        local_tick.was = localai.setup_running()
        win.after(500, local_tick)
    local_tick.was = False
    win.after(500, local_tick)

    def chosen() -> dict:
        return service_of[service.get()]

    def refresh(fill: bool) -> None:
        """Seçilen servise göre alanları açar/kapatır; fill doğruysa hazır değerleri yazar."""
        preset = chosen()
        on_this_pc = preset["id"] in ("local", "custom")
        if fill and preset["id"] not in ("google", "custom", "builtin"):
            model.set(preset["model"])
            base_url.set(preset["base_url"])
        if fill and preset["id"] != "google":            # what fits the choice; it can be changed below
            offline.set(preset["id"] == "builtin")
        for key, card in cards.items():
            on = key == way.get()
            card["card"].configure(style="TF.On.TFrame" if on else "TF.Off.TFrame")
            ground = "Card." if on else ""
            card["radio"].configure(style=f"TF.{ground}TRadiobutton")
            card["texts"][0].configure(style=f"TF.{ground}Option.TLabel")
            card["texts"][1].configure(style=f"TF.{ground}Hint.TLabel")
            if on and key != "google":
                card["inner"].grid(row=2, column=1, columnspan=2, sticky="we", pady=(px(8), 0))
            else:
                card["inner"].grid_remove()
        on = way.get() == "builtin"                      # only then own messages have a choice of their own
        for part in cards["builtin"]["texts"]:
            part.configure(wraplength=px(320 if on else 480))
        own_button.grid(row=0, column=2, rowspan=2, padx=(px(12), 0)) if on else own_button.grid_remove()
        for part in style_row:                           # Google has no tone to choose
            part.grid_remove() if preset["id"] == "google" else part.grid()
        out_rows()
        if preset["id"] == "builtin":
            select_local()
            local_refresh()
        offline_text.configure(text=tr("Translate locally only (no internet, no Google fallback)") if on_this_pc
                               else tr("Never use Google when this service does not answer"))
        key_link.configure(text=tr("Anahtar al: ") + preset["key_url"] if preset["key_url"] else "")
        if preset["id"] == "local":
            hint.configure(text=tr("Bilgisayarınızda çalışan bir model (Ollama gibi). Anahtar gerekmez; model adını siz yazın."))
        else:
            hint.configure(text=tr("Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar boşsa ya da "
                                   "servis yanıt vermezse çeviriyi Google Translate yapar."))

    def way_chosen(*_args) -> None:
        service.set(last_online["label"] if way.get() == "online" else label_of[way.get()])
        refresh(True)

    def service_chosen(_event) -> None:
        last_online["label"] = service_choice.get()
        way_chosen()
    way.trace_add("write", way_chosen)
    service_box.bind("<<ComboboxSelected>>", service_chosen, add="+")
    key_link.bind("<Button-1>", lambda _event: chosen()["key_url"] and webbrowser.open(chosen()["key_url"]))

    def llm_settings() -> dict:
        preset = chosen()
        if preset["id"] == "builtin":
            select_local()
            return localai.settings()
        extra = preset["extra"] if preset["id"] != "custom" else (saved.get("extra") or {})
        return {"base_url": base_url.get().strip(), "model": model.get().strip(),
                "api_key": api_key.get().strip(), "extra": extra}

    # ---- fork: RP mode, who the character is ----
    page_frame = frame.pages["own"]
    heading(page_frame, tr("Roleplay (/pct rp in the game)"))
    rp_labels = {code: tr(text) for code, text, _prompt in translator.RP_CHARACTERS}
    rp_of = {text: code for code, text in rp_labels.items()}
    rp_character = tk.StringVar(value=rp_labels.get(config.get("rp_character"), rp_labels[translator.RP_DEFAULT]))
    rp_custom = tk.StringVar(value=config.get("rp_custom") or "")
    rp_trp3 = tk.BooleanVar(value=bool(config.get("rp_from_trp3", True)))
    lines = stack(page_frame, ttk.Frame(page_frame, style="TF.TFrame"), 6)
    add = rows(lines, first=190)
    add(tr("Manner of my character"), theme.combo(lines, rp_character, rp_labels.values()))
    switch(page_frame, tr("Take my character from Total RP 3 (automatic)"),
           tr("Your active profile is the role: name, race, class, personality."), rp_trp3, 8)
    lines = stack(page_frame, ttk.Frame(page_frame, style="TF.TFrame"), 8)
    rows(lines, first=190)(tr("Role or background"), ttk.Entry(lines, textvariable=rp_custom, style="TF.TEntry",
                                                               font=(theme.BODY_FONT, 10)))
    rp_hint = stack(page_frame, label(page_frame, "", "TF.Hint.TLabel"), 2)

    def rp_source(*_args) -> None:
        # With Total RP 3 the profile is the role; the own text is only used when no profile arrives.
        rp_hint.configure(text=tr("Only used if Total RP 3 is not installed.") if rp_trp3.get() else
                          tr("For example: an old blacksmith who loves his axe. Race, class and gender "
                             "come from the game by themselves."))
    rp_trp3.trace_add("write", rp_source)
    rp_source()

    # ---- fork: page: look. A click shows it at once, Save keeps it ----
    page_frame = frame.pages["look"]
    stack(page_frame, label(page_frame, tr("A click shows the color at once in every window of the program. "
                                           "The menu in the game has the same choice."), "TF.Hint.TLabel"))
    look = tk.StringVar(value=theme.NAME)
    look_cards = {}

    def look_shown() -> None:
        for name, (card, *parts) in look_cards.items():
            ground = "Card." if name == theme.NAME else ""
            card.configure(style="TF.On.TFrame" if ground else "TF.Off.TFrame")
            for part, kind in zip(parts, ("TRadiobutton", "Option.TLabel", "TLabel")):
                part.configure(style=f"TF.{ground}{kind}")

    def look_chosen() -> None:
        theme.use(look.get(), app.root)
        look_shown()
    for name in theme.ORDER:
        card = stack(page_frame, ttk.Frame(page_frame, padding=(px(14), px(12), px(14), px(14))), 12)
        card.columnconfigure(1, weight=1)
        radio = ttk.Radiobutton(card, value=name, variable=look, command=look_chosen)
        radio.grid(row=0, column=0, padx=(0, px(12)))
        text = label(card, tr(theme.LABELS[name]))
        text.grid(row=0, column=1, sticky="w")
        sample_view = ttk.Label(card)
        sample_view.preview = preview(sample_view, name)
        sample_view.configure(image=sample_view.preview)
        sample_view.grid(row=1, column=0, columnspan=2, sticky="w", pady=(px(10), 0))
        look_cards[name] = (card, radio, text, sample_view)
        for part in (card, text, sample_view):
            part.bind("<Button-1>", lambda _event, button=radio: button.invoke())
    look_shown()

    # ---- page: the program itself ----
    page_frame = frame.pages["program"]
    startup = tk.BooleanVar(value=bool(app.startup_var.get()))
    news = tk.BooleanVar(value=bool(app.update_var.get()))
    switch(page_frame, tr("Start with Windows"), tr("Waits in the background and appears when the game starts."),
           startup, 0)
    switch(page_frame, tr("Yeni sürüm çıkınca haber ver"), tr("Nothing is installed without your click."), news)
    mini = tk.BooleanVar(value=bool(config.get("mini_button")))
    switch(page_frame, tr("Shrink to a small button on the screen"),
           tr("Only during the game. Switched off, the window goes to the taskbar."), mini)
    heading(page_frame, tr("Translate in other programs"))
    lines = stack(page_frame, ttk.Frame(page_frame, style="TF.TFrame"), 6)
    rows(lines, first=190)(tr("Keyboard shortcut"), theme.combo(lines, hotkey_choice, hotkey_labels))
    stack(page_frame, label(page_frame, tr("Mark a text in any program and press these keys."), "TF.Hint.TLabel"), 2)

    def action(page, text: str, explained: str, name: str, command, above: int = 12) -> None:
        line = stack(page, ttk.Frame(page, style="TF.TFrame"), above)
        line.columnconfigure(0, weight=1)
        label(line, text, "TF.TLabel", PAGE_WIDTH - 190).grid(row=0, column=0, sticky="w")
        label(line, explained, "TF.Hint.TLabel", PAGE_WIDTH - 190).grid(row=1, column=0, sticky="w")
        ttk.Button(line, text=name, command=command, style="TF.TButton", width=16).grid(row=0, column=1, rowspan=2)

    heading(page_frame, tr("Install and update"))
    action(page_frame, tr("New version"), tr("The answer appears in the main window."), tr("Look now"), app.check_now, 8)
    action(page_frame, tr("Game addon"), tr("Installs or updates the addon in your game folder."), tr("Install"),
           app.install_addon)
    action(page_frame, tr("Shortcuts"), tr("On the desktop and in the Start menu."), tr("Create"),
           app._create_shortcuts)

    # ---- page: help ----
    page_frame = frame.pages["help"]
    action(page_frame, tr("Setup"), tr("Looks at your PC, suggests a translator and tests it."), tr("Open"),
           app.open_welcome, 0)
    action(page_frame, tr("Translate text"), tr("A window for any text, also without the game."), tr("Open"),
           app.open_translate)
    action(page_frame, tr("Something does not work"), tr("Opens a form on GitHub. Nothing is sent by itself."),
           tr("Report a bug"), lambda: webbrowser.open(updates.report_url("bug", getattr(app, "version", ""))))
    action(page_frame, tr("An idea"), tr("Opens a form on GitHub, too."), tr("Suggest"),
           lambda: webbrowser.open(updates.report_url("idea")))
    action(page_frame, tr("Diagnostic image"), tr("Shows what the program sees of the game. It stays on this PC."),
           tr("Kaydet"), app._save_diagnostic)
    action(page_frame, tr("Files of the program"), tr("Settings and logs. The settings file contains your keys: do not pass it on."),
           tr("Open"), lambda: os.startfile(app.data_dir))

    def test() -> None:
        text, target = sample.get().strip(), code_of[game_language.get()]
        preset, preset_label, settings = chosen(), service.get(), llm_settings()
        style_code = style_code_of[style.get()]
        if not text:
            return
        result.set(tr("deneniyor..."))
        test_button.configure(state="disabled")

        def work() -> None:
            try:
                if preset["id"] != "google" and translator.llm_ready(settings):
                    message = preset_label + ": " + translator.openai_compatible(text, target, settings, style_code)
                else:
                    note = "" if preset["id"] == "google" else tr(" (anahtar girilmedi)")
                    message = "Google Translate" + note + ": " + translator.google(text, target)
            except translator.TranslationError as exc:
                message = tr("Hata: ") + str(exc)

            def done() -> None:
                if win.winfo_exists():
                    result.set(message)
                    test_button.configure(state="normal")
            app.events.put(("done", done))               # arayüze ana iş parçacığından dokun

        threading.Thread(target=work, daemon=True).start()

    test_button.configure(command=test)

    # ---- kaydet / vazgeç ----
    def save() -> None:
        preset = chosen()
        config["ui_language"] = ui_code_of[ui_language.get()]
        if not getattr(app, "languages_from_game", False):   # oyundan seçiliyorsa eklentinin gönderdiği kalır
            config["my_language"] = code_of[my_language.get()]
            config["game_language"] = code_of[game_language.get()]
        config["service"] = preset["id"]
        config["style"] = style_code_of[style.get()]
        config["hotkey"] = hotkey_code_of[hotkey_choice.get()]
        config["offline"] = bool(offline.get()) and preset["id"] != "google"
        config["local_model"] = size_of[local_size.get()]
        config["local_gpu_gb"] = gpu_of[local_gpu.get()]
        config["local_gpu_kind"] = kind_of[local_kind.get()]
        config["local_gpu_card"] = card_of[local_card.get()]
        config["local_cpu"] = cpu_of[local_cpu.get()]
        if preset["id"] == "google":
            config["provider"] = "google"
        else:
            config["provider"] = "openai"
            config["openai"] = llm_settings()
        # Fork: the second model for own messages exists only for the built-in local AI
        online = online_of.get(local_out.get(), "") if preset["id"] == "builtin" else ""
        config["local_model_out"] = out_of.get(local_out.get(), "") if preset["id"] == "builtin" else ""
        config["local_out_on_demand"] = bool(out_demand.get())
        config["local_out_exclusive"] = bool(out_exclusive.get())
        config["translation_db"] = bool(remember.get())
        config["rp_character"] = rp_of.get(rp_character.get(), translator.RP_DEFAULT)
        config["rp_custom"] = rp_custom.get().strip()[:420]
        config["rp_from_trp3"] = bool(rp_trp3.get())
        config["out_service"] = online
        config["out_api_key"] = out_key.get().strip()
        if online:
            config["openai_out"] = translator.online_out_settings(online, out_key.get())
        elif preset["id"] == "builtin" and localai.OUT_KEY:
            config["openai_out"] = localai.settings(True)
        else:
            config["openai_out"] = None
        config["theme"] = theme.NAME
        config["mini_button"] = bool(mini.get())
        for variable, shown, toggle in ((startup, app.startup_var, app._toggle_startup),
                                        (news, app.update_var, app._toggle_updates)):
            if bool(variable.get()) != bool(shown.get()):
                shown.set(variable.get())
                toggle()
        try:
            app.config_saved()
        finally:
            win.destroy()                                # fork: Save always closes the window

    def cancel(_event=None) -> None:
        win.destroy()
        if theme.known(config.get("theme")) != theme.NAME:
            theme.use(config.get("theme"), app.root)     # only looked at, not saved

    ttk.Button(frame.footer, text=tr("Kaydet"), command=save, style="TF.Accent.TButton").pack(side="right")
    ttk.Button(frame.footer, text=tr("Vazgeç"), command=cancel, style="TF.TButton").pack(side="right", padx=px(10))
    win.protocol("WM_DELETE_WINDOW", cancel)
    win.bind("<Escape>", cancel)

    refresh(False)
    if wanted in cards:
        cards[wanted]["radio"].invoke()                     # from the setup: the key is entered here
    win.settings_pages = frame                           # for the build's own check (tools/ui_smoke.py)
    frame.show(page)
    theme.center(win)
    theme.paint_title_bar(win)
    win.deiconify()
    win.focus_force()


def preview(widget: tk.Misc, name: str) -> tk.PhotoImage:
    """A small picture of the main window in a theme: head, two bubbles, text field."""
    color, px, scale = (lambda role: theme.color(role, name)), theme.px, theme.SCALE
    width, height = px(330), px(112)

    def box(left, top, right, bottom, radius):
        return tuple(value * scale for value in (left, top, right, bottom, radius))
    parts = [(box(0.5, 0.5, 329.5, 111.5, 8), color("edge")), (box(1.5, 1.5, 328.5, 110.5, 7), color("rail")),
             (box(1.5, 28, 328.5, 84, 0), color("win")),
             (box(10, 8, 24, 22, 7), color("gold")), (box(30, 12, 78, 18, 3), color("gold")),
             (box(256, 7, 316, 23, 4), color("edge")), (box(257, 8, 315, 22, 3), color("raised")),
             (box(14, 36, 148, 56, 8), color("foreign_top")), (box(24, 44, 136, 48, 2), color("foreign_ink")),
             (box(138, 46, 304, 80, 10), color("win")), (box(140, 50, 302, 72, 8), color("mine_top")),
             (box(150, 59, 290, 63, 2), color("mine_ink")),
             (box(12, 91, 66, 105, 4), color("raised")), (box(74, 91, 316, 105, 4), color("line")),
             (box(75, 92, 315, 104, 3), color("rail"))]
    return theme.picture(widget, f"preview-{name}-{scale:.2f}", lambda: shapes.boxes(
        width, height, [(*where, ink) for where, ink in parts]))
