"""Fork: builds the first-start window once on a real Windows desktop (GitHub Actions) and closes it.

The tests run without tkinter, so a typo in a widget option would only show on a user's first start.
Exit code 1 and the traceback when the window cannot be built.
"""
import os
import sys
import time
import tkinter as tk

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))

import hardware  # noqa: E402
import i18n  # noqa: E402
import localai  # noqa: E402
import welcome  # noqa: E402


class App:
    """What the setup needs of the program: the choice is noted, a "download" is done at once."""
    def __init__(self, root):
        self.root, self.picked, self.config = root, [], {"service": "google", "provider": "google"}

    def choose_online(self):
        self.picked.append("online")

    def choose_local(self, model):
        self.picked.append(model)
        localai.select(model)
        localai.SETUP.update(running=True, step="model", pct=40, error="")

    def test_models(self, keys, on_progress, on_done):
        on_progress(0, "model")
        on_done([{"key": key, "title": key, "seconds": 1.2, "per_second": 20.0, "error": ""} for key in keys])


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


def picture(window, name: str) -> None:
    """Saves a picture of a window when UI_SHOTS names a folder. A failure here never stops the build."""
    folder = os.environ.get("UI_SHOTS")
    if not folder:
        return
    try:
        from PIL import ImageGrab
        os.makedirs(folder, exist_ok=True)
        window.lift()
        for _ in range(5):
            window.update()
            time.sleep(0.05)
        x, y = window.winfo_rootx(), window.winfo_rooty()
        ImageGrab.grab((x, y, x + window.winfo_width(), y + window.winfo_height())).save(
            os.path.join(folder, name + ".png"))
    except Exception as exc:  # noqa: BLE001
        print("no picture:", name, exc)


def taskbar(app) -> None:
    """Shrink: the window is gone, a button is in the taskbar, and restoring that button (what Windows does
    after a click) brings the window back."""
    def settle():
        for _ in range(12):
            app.root.update()
            time.sleep(0.05)
    app.collapse_button.invoke()
    settle()
    assert app.hidden and app.taskbar is not None and not app.collapsed, "shrink must use the taskbar"
    if os.environ.get("GITHUB_ACTIONS"):                  # needs the real Windows
        import ctypes
        user32 = ctypes.WinDLL("user32")
        user32.GetAncestor.restype = user32.GetWindow.restype = ctypes.c_void_p
        user32.GetWindow.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        assert not user32.IsWindowVisible(ctypes.c_void_p(app.hwnd)), "the window is still on the screen"
        button = ctypes.c_void_p(user32.GetAncestor(ctypes.c_void_p(app.taskbar.winfo_id()), 2))
        assert user32.IsWindowVisible(button) and user32.IsIconic(button), "no minimized window for the taskbar"
        style = user32.GetWindowLongW(button, -20)
        assert not user32.GetWindow(button, 4) and not style & 0x80, "Windows shows no button for such a window"
        folder = os.environ.get("UI_SHOTS")
        if folder:
            from PIL import ImageGrab
            screen = ImageGrab.grab()
            screen.crop((0, screen.height - 60, screen.width, screen.height)).save(os.path.join(folder, "taskbar.png"))
        user32.ShowWindow(button, 9)                      # SW_RESTORE
        settle()
        assert user32.IsWindowVisible(ctypes.c_void_p(app.hwnd)), "a click must bring the window back"
    else:
        app.taskbar.deiconify()
        settle()
    assert not app.hidden and app.taskbar is None, "a click must bring the window back"
    print("taskbar ok")


def main() -> None:
    pc = hardware.look()                                  # the real check, on whatever computer this is
    print(("::notice title=This PC::" if os.environ.get("GITHUB_ACTIONS") else "") + welcome.describe(pc),
          "| cards:", hardware.cards(), "| suggestion:", hardware.suggest(pc) or "online")
    hardware.look = lambda: {"card": "NVIDIA GeForce RTX 3060", "gpu_gb": 11.8, "ram_gb": 31.9, "threads": 16, "disk_gb": 200.0}
    real = localai.installed
    for language in ("de", "en", "tr"):
        i18n.set_language(language)
        root = tk.Tk()
        app = App(root)
        errors = []
        root.report_callback_exception = lambda kind, value, trace: errors.append(repr(value))
        welcome.open_welcome(app, True)
        win, setup = app.welcome_window, app.welcome_window.setup
        root.update()
        print(language, win.winfo_width(), "x", win.winfo_height())
        setup.next.invoke()
        for way in ("online", "google", "builtin"):
            setup.way.set(way)
            root.update()
        assert setup.suggested == "g4-12b" and "7" in setup.next.cget("text"), "the size stands on the button"
        assert not app.picked, "nothing is downloaded before the button is pressed"
        picture(win, f"setup-{language}")
        setup.next.invoke()
        assert app.picked == ["g4-12b"] and setup.page == 2 and setup.phase == "load"
        root.update()
        localai.installed = lambda *a, **k: True
        app.config["service"] = "builtin"
        localai.SETUP.update(running=False)
        setup.phase = "wait"
        setup.tick()
        root.update()
        assert setup.phase == "end" and str(setup.next.cget("state")) == "normal", setup.phase
        setup.next.invoke()
        assert setup.page == 3
        setup.next.invoke()
        root.update()
        assert not win.winfo_exists() and not errors, errors
        localai.installed = real
        root.destroy()
    real_program()
    print("ui smoke ok")
    sys.stdout.flush()
    os._exit(0)                                           # background threads of the program do not hold us


def speed(app) -> None:
    """How long the settings take to open, change pages and redraw. Shown as a note of the build."""
    root, found = app.root, []

    def took(name: str, action, times: int = 1) -> None:
        start = time.perf_counter()
        for _ in range(times):
            action()
            root.update()
        found.append(f"{name} {(time.perf_counter() - start) * 1000 / times:.0f}")
    took("open", app.open_settings)
    pages = app.settings_window.settings_pages
    for page in pages.pages:                              # the first time includes drawing the pictures
        took("first-" + page, lambda: pages.show(page))
    for page in pages.pages:
        took(page, lambda: pages.show(page))
    pages.show("translator")
    ways = [w for w in descendants(pages.pages["translator"]) if w.winfo_class() == "TRadiobutton"]
    for number in (2, 1, 0):
        took(f"way{number}", ways[number].invoke)
    took("scroll", lambda: pages.view.yview_scroll(1, "units"), 3)
    pages.show("look")
    colors = [w for w in descendants(pages.pages["look"]) if w.winfo_class() == "TRadiobutton"]
    took("first-color", colors[1].invoke)
    took("color", colors[0].invoke)
    app.settings_window.destroy()
    took("open-again", app.open_settings)
    app.settings_window.destroy()
    app.settings_window = None
    print(("::notice title=Milliseconds::" if os.environ.get("GITHUB_ACTIONS") else "ms: ") + ", ".join(found))


def real_program() -> None:
    """The real program window: open the settings and press Save in every language, redraw the menu, open
    the first-steps window. Any error in a button or timer fails the build (a Save that raised once left
    the settings window open on users' computers)."""
    import importlib.machinery
    import importlib.util
    import tempfile

    os.environ["APPDATA"] = tempfile.mkdtemp(prefix="pct-smoke-")          # fresh settings, first start
    os.environ["LOCALAPPDATA"] = tempfile.mkdtemp(prefix="pct-smoke-local-")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "main.pyw")
    loader = importlib.machinery.SourceFileLoader("pct_main", path)
    spec = importlib.util.spec_from_loader("pct_main", loader)
    program = importlib.util.module_from_spec(spec)
    loader.exec_module(program)
    localai.setup_start = lambda *a, **k: False                             # nothing is downloaded or started
    localai.start = lambda *a, **k: None

    app = program.App(with_game=False)
    root = app.root
    errors = []
    root.report_callback_exception = lambda kind, value, trace: errors.append(repr(value))
    root.update()

    import theme
    assert theme.HEAD_FONT == "Alegreya", "the heading font could not be loaded"
    app.game_found = True
    app._show_status()
    app._clear()
    app._show("need one more healer for this run", "brauchen noch einen Heiler für den Run", None,
              "[Gruppe] Fremder Spieler", "incoming", None, "de")
    app._show("bin dabei, muss nur kurz reparieren", "i'm in, just need to repair real quick", None,
              "[Gruppe] du", "outgoing", "sent", "en")
    app._show("привет, ты ещё здесь?", "hallo, bist du noch da?", None, "[Flüstern] Fremder Spieler",
              "incoming", None, "de")

    speed(app)
    assert not errors, errors
    # two graphics cards: the AI can be sent to the second one, and Save keeps it by name
    hardware.cards = lambda: [("NVIDIA GeForce RTX 3060 Ti", 7.8), ("NVIDIA GeForce GTX 1080", 7.9)]
    app.open_settings()
    root.update()
    boxes = [w for w in descendants(app.settings_window) if w.winfo_class() == "TCombobox"
             and any("GTX 1080" in str(value) for value in w.cget("values"))]
    assert len(boxes) == 1, boxes
    boxes[0].current(2)
    boxes[0].event_generate("<<ComboboxSelected>>")
    root.update()
    assert localai.CARD == "NVIDIA GeForce GTX 1080", localai.CARD
    next(w for w in descendants(app.settings_window)
         if w.winfo_class() == "TButton" and str(w.cget("style")) == "TF.Accent.TButton").invoke()
    root.update()
    assert not errors, errors
    assert program.read_config()["local_gpu_card"] == "NVIDIA GeForce GTX 1080"
    for language in ("de", "en", "tr", "de"):
        i18n.set_language(language)                       # the window opens in it and Save keeps it
        app.open_settings()
        root.update()
        wins = [app.settings_window]                      # the first-steps window may be open as well
        pages = wins[0].settings_pages
        for page in pages.pages:                         # every page, and once more in the other theme
            pages.show(page)
            if language == "de":
                picture(wins[0], f"{theme.NAME}-{page}")
        for start, text, target in (("translator", "Own messages", "own"), ("own", "Choose the translator", "translator")):
            for widget in descendants(pages.pages[start]):   # the ways between the two pages about translating
                if widget.winfo_class() == "TButton" and str(widget.cget("text")) == i18n.tr(text) + " …":
                    pages.show(start)
                    widget.invoke()
                    assert pages.current.get() == target, (start, pages.current.get())
                    break
            else:
                raise AssertionError(f"no button from {start} to {target}")
        looks = [w for w in descendants(pages.pages["look"]) if w.winfo_class() == "TRadiobutton"]
        before_look = theme.NAME
        looks[1 - theme.ORDER.index(before_look)].invoke()
        root.update()
        assert theme.NAME != before_look, "a click on the other color must show it"
        saves = [w for w in descendants(wins[0])
                 if w.winfo_class() == "TButton" and str(w.cget("style")) == "TF.Accent.TButton"]
        assert len(saves) == 1, saves
        saves[0].invoke()
        root.update()
        assert not errors, errors
        assert not wins[0].winfo_exists(), "Save must close the settings window"
        assert program.read_config()["theme"] == theme.NAME, "the color must be saved"
        picture(root, f"{theme.NAME}-window")
        print("settings saved and closed:", language, theme.NAME)
    app.toggle_collapse()
    root.update()
    app.toggle_collapse()
    taskbar(app)
    assert not errors, errors
    app.open_translate()
    app._apply_language()
    app.open_welcome()
    root.update()
    assert not errors, errors
    assert len(program.MENU_LABELS) == app.menu.index("end") + 1, "menu and its labels differ"


if __name__ == "__main__":
    main()
