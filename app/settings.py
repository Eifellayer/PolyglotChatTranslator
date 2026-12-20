"""Köprünün ayar penceresi: arayüz dili, çeviri dilleri, çeviri servisi, model ve kişinin kendi
API anahtarı.

Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar girilmezse çeviriyi
Google Translate yapar.
"""
from __future__ import annotations

import threading
import tkinter as tk
import webbrowser
from tkinter import ttk

import hotkey
import localai
import i18n
import theme
import translator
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


def open_settings(app) -> None:
    """Ayar penceresini açar (açıksa öne getirir). app: main.App."""
    existing = getattr(app, "settings_window", None)
    if existing is not None and existing.winfo_exists():
        existing.lift()
        existing.focus_force()
        return

    config = app.config
    saved = config.get("openai") or {}
    win = app.settings_window = tk.Toplevel(app.root)
    win.title(f'{tr("Polyglot Chat Translator ayarları")} {getattr(app, "version", "")}'.strip())
    win.attributes("-topmost", True)
    win.resizable(False, False)
    theme.apply(win)
    win.configure(bg=theme.BORDER)                   # 1 piksellik bronz kenar
    body = ttk.Frame(win, padding=16, style="TF.TFrame")
    body.grid(padx=1, pady=1)

    # Çeviri dilleri, arayüz diline göre adlandırılır.
    languages = [(code, i18n.language_name(code, turkish, english)) for code, turkish, english in translator.LANGUAGES]
    language_names = [name for _code, name in languages]
    code_of = {name: code for code, name in languages}
    name_of = {code: name for code, name in languages}
    services = [(service, tr(service["label"])) for service in translator.SERVICES]
    service_labels = [label for _service, label in services]
    service_of = {label: service for service, label in services}
    label_of = {service["id"]: label for service, label in services}
    ui_names = [name for _code, name in i18n.LANGUAGES]
    ui_code_of = {name: code for code, name in i18n.LANGUAGES}

    ui_language = tk.StringVar(value=dict(i18n.LANGUAGES)[i18n.language()])
    my_language = tk.StringVar(value=name_of.get(config.get("my_language"), name_of["tr"]))
    game_language = tk.StringVar(value=name_of.get(config.get("game_language"), name_of["en"]))
    service = tk.StringVar(value=label_of[current_service(config)])
    styles = [(code, tr(label)) for code, label, _prompt in translator.STYLES]
    style_labels = [label for _code, label in styles]
    style_code_of = {label: code for code, label in styles}
    style_label_of = {code: label for code, label in styles}
    style = tk.StringVar(value=style_label_of.get(config.get("style"), style_label_of[translator.DEFAULT_STYLE]))
    model = tk.StringVar(value=saved.get("model") or "")
    base_url = tk.StringVar(value=saved.get("base_url") or "")
    api_key = tk.StringVar(value=saved.get("api_key") or "")
    show_key = tk.BooleanVar(value=False)
    offline = tk.BooleanVar(value=bool(config.get("offline")))
    sample = tk.StringVar(value=SAMPLES.get(config.get("my_language"), SAMPLES["en"]))
    result = tk.StringVar(value="")
    hotkeys = [(code, tr(text)) for code, text in hotkey.CHOICES]
    hotkey_labels = [text for _code, text in hotkeys]
    hotkey_code_of = {text: code for code, text in hotkeys}
    hotkey_label_of = {code: text for code, text in hotkeys}
    hotkey_choice = tk.StringVar(value=hotkey_label_of.get(config.get("hotkey", hotkey.DEFAULT), hotkey_labels[0]))

    def row(index: int, label: str, widget: tk.Widget) -> None:
        ttk.Label(body, text=label, style="TF.TLabel").grid(row=index, column=0, sticky="w", pady=4, padx=(0, 10))
        widget.grid(row=index, column=1, sticky="we", pady=4)

    def heading(index: int, text: str) -> None:
        ttk.Label(body, text=text, style="TF.Heading.TLabel").grid(row=index, column=0, columnspan=2, sticky="w",
                                                                   pady=(0, 2))

    row(0, tr("Arayüz dili") + " / Interface language",
        ttk.Combobox(body, textvariable=ui_language, values=ui_names, state="readonly", width=34, style="TF.TCombobox"))
    ttk.Separator(body, style="TF.TSeparator").grid(row=1, column=0, columnspan=2, sticky="we", pady=10)

    # Oyundaki eklenti dilleri kendisi seçip gönderdiyse (bu oturumda) diller orada değiştirilir: burada
    # değiştirilen dil, eklentinin bir sonraki gönderiminde geri alınırdı.
    from_game = getattr(app, "languages_from_game", False)
    language_state = "disabled" if from_game else "readonly"
    heading(2, tr("Diller (oyunda seçilir: Polyglot Chat Translator penceresi > Ayarlar)") if from_game else tr("Diller"))
    row(3, tr("Benim dilim (gelen mesajlar buna çevrilir)"),
        ttk.Combobox(body, textvariable=my_language, values=language_names, state=language_state, width=34,
                     style="TF.TCombobox"))
    row(4, tr("Oyunda yazılan dil (yazdıklarım buna çevrilir)"),
        ttk.Combobox(body, textvariable=game_language, values=language_names, state=language_state, width=34,
                     style="TF.TCombobox"))
    hotkey_box = ttk.Combobox(body, textvariable=hotkey_choice, values=hotkey_labels, state="readonly", width=34,
                              style="TF.TCombobox")
    row(5, tr("Her yerde çeviri kısayolu"), hotkey_box)

    ttk.Separator(body, style="TF.TSeparator").grid(row=6, column=0, columnspan=2, sticky="we", pady=10)
    heading(7, tr("Çeviri servisi"))
    service_box = ttk.Combobox(body, textvariable=service, values=service_labels, state="readonly", width=34, style="TF.TCombobox")
    row(8, tr("Servis"), service_box)
    style_box = ttk.Combobox(body, textvariable=style, values=style_labels, state="readonly", width=34, style="TF.TCombobox")
    row(9, tr("Konuşma tarzı"), style_box)
    model_entry = ttk.Entry(body, textvariable=model, width=37, style="TF.TEntry")
    row(10, tr("Model"), model_entry)
    url_entry = ttk.Entry(body, textvariable=base_url, width=37, style="TF.TEntry")
    row(11, tr("Adres"), url_entry)
    key_frame = ttk.Frame(body, style="TF.TFrame")
    key_entry = ttk.Entry(key_frame, textvariable=api_key, width=27, show="•", style="TF.TEntry")
    key_entry.pack(side="left")
    ttk.Checkbutton(key_frame, text=tr("göster"), variable=show_key, style="TF.TCheckbutton",
                    command=lambda: key_entry.configure(show="" if show_key.get() else "•")).pack(side="left", padx=6)
    row(12, tr("API anahtarı (kendi anahtarınız)"), key_frame)
    key_link = ttk.Label(body, text="", style="TF.Link.TLabel", cursor="hand2")
    key_link.grid(row=13, column=1, sticky="w")
    hint = ttk.Label(body, text="", wraplength=470, style="TF.Hint.TLabel")
    # Fork: "local only" applies to a model on this computer; disabled for Google.
    offline_box = ttk.Checkbutton(body, text=tr("Translate locally only (no internet, no Google fallback)"), variable=offline, style="TF.TCheckbutton")
    offline_box.grid(row=14, column=0, columnspan=2, sticky="w", pady=(6, 0))
    hint.grid(row=15, column=0, columnspan=2, sticky="w", pady=(6, 0))
    # Fork: setup of the built-in local AI (shown only for that service).
    local_frame = ttk.Frame(body, style="TF.TFrame")
    local_button = ttk.Button(local_frame, style="TF.TButton")
    local_button.pack(side="left")
    local_state = tk.StringVar(value="")
    ttk.Label(local_frame, textvariable=local_state, wraplength=300, style="TF.Hint.TLabel").pack(side="left", padx=8)
    localai.select(config.get("local_model"), config.get("local_gpu_gb"), config.get("local_model_out"))
    # Fork: all models to choose from, smallest first; memory in use and download size in the label.
    size_labels = {key: tr("{name} (about {ram} GB memory, download {size} GB)").format(
                       name=m["title"], ram=m["ram_gb"], size=("%.1f" % (m["download_mb"] / 1000)).replace(".", tr(".")))
                   for key, m in sorted(localai.MODELS.items(), key=lambda item: item[1]["download_mb"])}
    size_of = {label: key for key, label in size_labels.items()}
    gpu_labels = {gb: (tr("Processor only (no graphics memory)") if gb == 0
                       else tr("Graphics memory: as much as is free (automatic)") if gb == localai.GPU_AUTO
                       else tr("up to {} GB graphics memory").format(gb))
                  for gb in localai.GPU_CHOICES}
    gpu_of = {label: gb for gb, label in gpu_labels.items()}
    local_gpu = tk.StringVar(value=gpu_labels.get(localai.GPU_GB, gpu_labels[0]))
    gpu_frame = ttk.Frame(body, style="TF.TFrame")
    gpu_top = ttk.Frame(gpu_frame, style="TF.TFrame")
    gpu_top.pack(side="top", anchor="w")
    ttk.Label(gpu_top, text=tr("Graphics card:"), style="TF.TLabel").pack(side="left", padx=(0, 10))
    gpu_box = ttk.Combobox(gpu_top, textvariable=local_gpu, values=list(gpu_labels.values()), state="readonly",
                           width=34, style="TF.TCombobox")
    gpu_box.pack(side="left")
    ttk.Label(gpu_top, text=tr("Faster with a graphics card; what does not fit stays on the processor."),
              wraplength=260, style="TF.Hint.TLabel").pack(side="left", padx=8)
    # Fork: which runtime drives the card. Vulkan works on every card; NVIDIA's CUDA is usually faster there.
    kind_labels = {"auto": tr("Any graphics card (Vulkan)"),
                   "nvidia": tr("NVIDIA card: CUDA, usually faster (one download of about {} MB)").format(localai.CUDA_MB)}
    kind_of = {label: kind for kind, label in kind_labels.items()}
    local_kind = tk.StringVar(value=kind_labels.get(config.get("local_gpu_kind"), kind_labels["auto"]))
    kind_line = ttk.Frame(gpu_frame, style="TF.TFrame")
    kind_line.pack(side="top", anchor="w", pady=(4, 0))
    ttk.Label(kind_line, text=tr("Runs with:"), style="TF.TLabel").pack(side="left", padx=(0, 10))
    kind_box = ttk.Combobox(kind_line, textvariable=local_kind, values=list(kind_labels.values()), state="readonly",
                            width=56, style="TF.TCombobox")
    kind_box.pack(side="left")
    # Fork: how much of the processor the local AI may use (everyone's computer is different)
    cpu_labels = {"low": tr("Low ({} threads): the game stays smooth, translations take longer"),
                  "medium": tr("Medium ({} threads)"),
                  "high": tr("High ({} threads): faster translations, the game may stutter")}
    cpu_labels = {level: text.format(localai.threads(level)) for level, text in cpu_labels.items()}
    cpu_of = {label: level for level, label in cpu_labels.items()}
    saved_cpu = config.get("local_cpu") if config.get("local_cpu") in cpu_labels else "medium"
    local_cpu = tk.StringVar(value=cpu_labels[saved_cpu])
    cpu_frame = ttk.Frame(body, style="TF.TFrame")
    ttk.Label(cpu_frame, text=tr("Processor:"), style="TF.TLabel").pack(side="left", padx=(0, 10))
    ttk.Combobox(cpu_frame, textvariable=local_cpu, values=list(cpu_labels.values()), state="readonly",
                 width=60, style="TF.TCombobox").pack(side="left")
    # Fork: a second model for the player's own messages (translation, spelling, roleplay)
    same_label = tr("Same model as for incoming messages")
    out_of = {same_label: "", **size_of}
    # Fork: or an online AI service for own messages, while incoming text stays on this computer
    online_labels = {sid: tr("Online: {} (needs your own key, sends only what you write)").format(
                         translator.SERVICE_BY_ID[sid]["label"]) for sid in translator.OUT_ONLINE}
    online_of = {label: sid for sid, label in online_labels.items()}
    saved_online = config.get("out_service") if config.get("out_service") in online_labels else ""
    local_out = tk.StringVar(value=online_labels[saved_online] if saved_online
                             else size_labels.get(localai.OUT_KEY, same_label))
    out_frame = ttk.Frame(body, style="TF.TFrame")
    ttk.Label(out_frame, text=tr("Own messages:"), style="TF.TLabel").pack(side="left", padx=(0, 10))
    out_box = ttk.Combobox(out_frame, textvariable=local_out,
                           values=[same_label] + list(size_labels.values()) + list(online_labels.values()),
                           state="readonly", width=46, style="TF.TCombobox")
    out_box.pack(side="left")
    ttk.Label(out_frame, text=tr("A second model for what you write. Both are kept in memory then."),
              wraplength=200, style="TF.Hint.TLabel").pack(side="left", padx=8)
    out_demand = tk.BooleanVar(value=bool(config.get("local_out_on_demand", True)))
    demand_box = ttk.Checkbutton(body, variable=out_demand, style="TF.TCheckbutton",
                                 text=tr("Load the model for own messages only while you write (frees its memory after 5 minutes)"))
    out_key = tk.StringVar(value=config.get("out_api_key") or "")
    out_key_show = tk.BooleanVar(value=False)
    out_key_frame = ttk.Frame(body, style="TF.TFrame")
    ttk.Label(out_key_frame, text=tr("Key for own messages:"), style="TF.TLabel").pack(side="left", padx=(0, 10))
    out_key_entry = ttk.Entry(out_key_frame, textvariable=out_key, width=27, show="•", style="TF.TEntry")
    out_key_entry.pack(side="left")
    ttk.Checkbutton(out_key_frame, text=tr("göster"), variable=out_key_show, style="TF.TCheckbutton",
                    command=lambda: out_key_entry.configure(show="" if out_key_show.get() else "•")).pack(side="left", padx=6)
    out_key_link = ttk.Label(out_key_frame, text="", style="TF.Hint.TLabel")
    out_key_link.pack(side="left", padx=6)
    out_exclusive = tk.BooleanVar(value=bool(config.get("local_out_exclusive", False)))
    exclusive_box = ttk.Checkbutton(body, variable=out_exclusive, style="TF.TCheckbutton",
                                    text=tr("While the model for own messages is loaded, it translates everything and the chat model is unloaded (saves memory)"))
    local_size = tk.StringVar(value=size_labels[localai.MODEL_KEY])
    size_box = ttk.Combobox(body, textvariable=local_size, values=list(size_labels.values()), state="readonly",
                            width=46, style="TF.TCombobox")

    def select_local() -> None:
        localai.CPU_LEVEL = cpu_of[local_cpu.get()]
        localai.GPU_KIND = kind_of[local_kind.get()]
        localai.select(size_of[local_size.get()], gpu_of[local_gpu.get()], out_of.get(local_out.get(), ""))

    def out_rows() -> None:
        """Fork: the key row for an online service, or the loading options for a local second model."""
        online = online_of.get(local_out.get())
        if online:
            demand_box.grid_remove()
            exclusive_box.grid_remove()
            out_key_link.configure(text=tr("Anahtar al: ") + translator.SERVICE_BY_ID[online]["key_url"])
            out_key_frame.grid(row=19, column=0, columnspan=2, sticky="w", pady=(4, 0))
        else:
            out_key_frame.grid_remove()
            demand_box.grid(row=19, column=0, columnspan=2, sticky="w", pady=(4, 0))
            exclusive_box.grid(row=20, column=0, columnspan=2, sticky="w", pady=(2, 0))

    def size_changed(_event=None) -> None:
        select_local()
        out_rows()
        local_refresh()
    size_box.bind("<<ComboboxSelected>>", size_changed)
    out_box.bind("<<ComboboxSelected>>", size_changed)
    gpu_box.bind("<<ComboboxSelected>>", size_changed)
    kind_box.bind("<<ComboboxSelected>>", size_changed)

    def local_refresh() -> None:
        if localai.setup_running():
            # Fork: the download belongs to the program, not to this window
            step, pct = localai.SETUP["step"], localai.SETUP["pct"]
            local_button.configure(state="disabled")
            local_state.set(tr("Downloading llama.cpp… {} %" if step == "llama" else "Downloading the language model… {} %").format(pct)
                            + " " + tr("You can close this window; the download goes on."))
            return
        if localai.SETUP["error"] and not localai.installed_all():
            local_button.configure(text=tr("Set up local AI (downloads about {} MB once)").format(localai.missing_mb()), state="normal")
            local_state.set(tr("Setup failed: {}").format(tr(localai.SETUP["error"])))
            return
        if localai.installed_all():
            local_button.configure(text=tr("Remove local AI"), state="normal")
            memory = localai.memory_gb()
            tight = memory is not None and localai.ram_gb() > memory[1] - 10
            local_state.set(tr("Local AI is set up.") + " " + tr("Memory in use: about {} GB.").format(localai.ram_gb())
                            + (" " + tr("That is too much next to the game on this computer. Choose smaller models.")
                               if tight else ""))
        else:
            local_button.configure(text=tr("Set up local AI (downloads about {} MB once)").format(localai.missing_mb()), state="normal")
            local_state.set(tr("Not set up yet. Downloads llama.cpp and the language model once; after that everything runs on this computer."))

    def local_click() -> None:
        if localai.installed_all():
            localai.remove()
            local_refresh()
            return
        app.local_setup()
        local_refresh()

    local_button.configure(command=local_click)

    # Fork: which downloaded model is fast enough on this computer (best run with the game open)
    bench_button = ttk.Button(local_frame, text=tr("Compare models"), style="TF.TButton")
    bench_button.pack(side="left", padx=(8, 0))

    def bench_text(results: list, chat: str, own: str) -> str:
        rows = []
        for r in results:
            if r["seconds"] is None:
                rows.append(tr("{name}: did not run ({error})").format(name=r["title"], error=tr(r["error"])))
            else:
                rows.append(tr("{name}: {seconds} s per line, {speed} words per second").format(
                    name=r["title"], seconds=str(r["seconds"]).replace(".", tr(".")),
                    speed=str(r["per_second"]).replace(".", tr("."))))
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
            local_state.set(tr("No model is downloaded yet."))
            return
        bench_button.configure(state="disabled")
        local_button.configure(state="disabled")
        local_state.set(tr("Comparing {} models. This takes a few minutes; translations pause meanwhile.").format(len(keys)))
        system = translator.system_prompt("en")

        def progress(number, title):
            app.events.put(("done", lambda: win.winfo_exists() and local_state.set(
                tr("Trying {} ({} of {})…").format(title, number + 1, len(keys)))))

        def work():
            try:
                results = localai.benchmark(system, progress=progress, keys=keys)
            finally:
                app.events.put(("done", app._start_local_ai))       # the chosen models come back

            def show():
                if not win.winfo_exists():
                    return
                chat, own = localai.bench_choice(results)
                if chat:
                    local_size.set(size_labels[chat])
                if own and not online_of.get(local_out.get()):
                    local_out.set(same_label if own == chat else size_labels[own])
                if chat or own:
                    size_changed()
                local_state.set(bench_text(results, chat, own))
                bench_button.configure(state="normal")
                local_button.configure(state="normal")
            app.events.put(("done", show))
        threading.Thread(target=work, daemon=True, name="local-ai-bench").start()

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
        if fill and preset["id"] not in ("google", "custom"):
            model.set(preset["model"])
            base_url.set(preset["base_url"])
        is_google = preset["id"] == "google"
        builtin = preset["id"] == "builtin"
        for entry in (model_entry, url_entry, key_entry):
            entry.configure(state="disabled" if is_google or builtin else "normal")
        if builtin:                                      # fork: built-in local AI
            if fill:
                offline.set(True)
            key_link.grid_remove()
            local_frame.grid(row=13, column=0, columnspan=2, sticky="w", pady=(4, 0))
            model_entry.grid_remove()
            size_box.grid(row=10, column=1, sticky="w", pady=3)
            gpu_frame.grid(row=16, column=0, columnspan=2, sticky="w", pady=(6, 0))
            cpu_frame.grid(row=17, column=0, columnspan=2, sticky="w", pady=(6, 0))
            out_frame.grid(row=18, column=0, columnspan=2, sticky="w", pady=(6, 0))
            out_rows()
            local_refresh()
        else:
            local_frame.grid_remove()
            gpu_frame.grid_remove()
            cpu_frame.grid_remove()
            out_frame.grid_remove()
            out_key_frame.grid_remove()
            demand_box.grid_remove()
            exclusive_box.grid_remove()
            size_box.grid_remove()
            model_entry.grid()
            key_link.grid()
        style_box.configure(state="disabled" if is_google else "readonly")
        offline_box.configure(state="disabled" if is_google else "normal")
        key_link.configure(text=tr("Anahtar al: ") + preset["key_url"] if preset["key_url"] else "")
        if is_google:
            hint.configure(text=tr("Google Translate anahtar istemez. Kelime kelime çevirir; günlük konuşma dili için "
                                   "bir yapay zekâ servisi seçin.") + " "
                           + tr("Konuşma tarzı yalnızca yapay zekâ servislerinde geçerlidir."))
        elif builtin:
            hint.configure(text=tr("Runs on this computer with no internet, on the processor and normal RAM only, while the program runs. Slower than an online service: a chat line takes a few seconds."))
        elif preset["id"] == "local":
            hint.configure(text=tr("Bilgisayarınızda çalışan bir model (Ollama gibi). Anahtar gerekmez; model adını siz yazın."))
        else:
            hint.configure(text=tr("Anahtar yalnızca bu bilgisayardaki config.json dosyasına yazılır. Anahtar boşsa ya da "
                                   "servis yanıt vermezse çeviriyi Google Translate yapar."))

    service_box.bind("<<ComboboxSelected>>", lambda _event: refresh(True))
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
    ttk.Separator(body, style="TF.TSeparator").grid(row=21, column=0, columnspan=2, sticky="we", pady=10)
    rp_labels = {code: tr(label) for code, label, _text in translator.RP_CHARACTERS}
    rp_of = {label: code for code, label in rp_labels.items()}
    rp_character = tk.StringVar(value=rp_labels.get(config.get("rp_character"), rp_labels[translator.RP_DEFAULT]))
    rp_custom = tk.StringVar(value=config.get("rp_custom") or "")
    rp_box = ttk.Combobox(body, textvariable=rp_character, values=list(rp_labels.values()), state="readonly",
                          width=34, style="TF.TCombobox")
    row(22, tr("RP character (/pct rp in the game)"), rp_box)
    rp_trp3 = tk.BooleanVar(value=bool(config.get("rp_from_trp3", True)))
    role_frame = ttk.Frame(body, style="TF.TFrame")
    ttk.Checkbutton(role_frame, text=tr("Take my character from Total RP 3 (automatic)"), variable=rp_trp3,
                    style="TF.TCheckbutton").pack(anchor="w")
    rp_entry = ttk.Entry(role_frame, textvariable=rp_custom, width=37, style="TF.TEntry")
    rp_entry.pack(anchor="w", fill="x", pady=(4, 0))
    row(23, tr("Role or background"), role_frame)
    rp_hint = ttk.Label(body, wraplength=470, style="TF.Hint.TLabel")
    rp_hint.grid(row=24, column=0, columnspan=2, sticky="w")

    def rp_source(*_args) -> None:
        # With Total RP 3 the profile is the role; the own text is only used when no profile arrives.
        if rp_trp3.get():
            rp_hint.configure(text=tr("Your active Total RP 3 profile is the role (name, race, class, personality). "
                                      "The text field is only used if Total RP 3 is not installed."))
        else:
            rp_hint.configure(text=tr("For example: an old blacksmith who loves his axe. Race, class and gender "
                                      "come from the game by themselves."))
    rp_trp3.trace_add("write", rp_source)
    rp_source()

    # ---- fork: translation database ----
    remember = tk.BooleanVar(value=bool(config.get("translation_db", True)))
    db_frame = ttk.Frame(body, style="TF.TFrame")
    ttk.Checkbutton(db_frame, variable=remember, style="TF.TCheckbutton",
                    text=tr("Remember translations (repeated lines come at once, without the AI)")).pack(side="left")
    db_state = ttk.Label(db_frame, text="", style="TF.Hint.TLabel")
    db_state.pack(side="left", padx=(10, 6))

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
    db_frame.grid(row=29, column=0, columnspan=2, sticky="w", pady=(10, 0))
    db_text()

    # ---- deneme ----
    ttk.Separator(body, style="TF.TSeparator").grid(row=25, column=0, columnspan=2, sticky="we", pady=10)
    test_frame = ttk.Frame(body, style="TF.TFrame")
    ttk.Entry(test_frame, textvariable=sample, width=40, style="TF.TEntry").pack(side="left")
    test_button = ttk.Button(test_frame, text=tr("Dene"), style="TF.TButton")
    test_button.pack(side="left", padx=6)
    row(26, tr("Deneme cümlesi"), test_frame)
    ttk.Label(body, textvariable=result, wraplength=470, style="TF.Result.TLabel").grid(
        row=27, column=0, columnspan=2, sticky="w", pady=(2, 0))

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
        try:
            app.config_saved()
        finally:
            win.destroy()                                # fork: Save always closes the window

    buttons = ttk.Frame(body, style="TF.TFrame")
    buttons.grid(row=30, column=0, columnspan=2, sticky="e", pady=(14, 0))
    ttk.Button(buttons, text=tr("Vazgeç"), command=win.destroy, style="TF.TButton").pack(side="right")
    ttk.Button(buttons, text=tr("Kaydet"), command=save, style="TF.Accent.TButton").pack(side="right", padx=6)

    refresh(False)
    win.update_idletasks()
    x = max(0, (win.winfo_screenwidth() - win.winfo_width()) // 2)
    y = max(0, (win.winfo_screenheight() - win.winfo_height()) // 3)
    win.geometry(f"+{x}+{y}")
    theme.paint_title_bar(win)
    win.focus_force()
