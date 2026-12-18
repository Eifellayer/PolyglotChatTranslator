"""Fork: builds the first-start window once on a real Windows desktop (GitHub Actions) and closes it.

The tests run without tkinter, so a typo in a widget option would only show on a user's first start.
Exit code 1 and the traceback when the window cannot be built.
"""
import os
import sys
import tkinter as tk

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))

import i18n  # noqa: E402
import welcome  # noqa: E402


class App:
    def __init__(self, root):
        self.root = root
        self.picked = []

    def choose_online(self):
        self.picked.append("online")

    def choose_local(self, model):
        self.picked.append(model)


def main() -> None:
    for language in ("de", "en", "tr"):
        i18n.set_language(language)
        root = tk.Tk()
        app = App(root)
        welcome.open_welcome(app)
        root.update()
        win = app.welcome_window
        buttons = [w for w in win.winfo_children()[0].winfo_children() if w.winfo_class() == "TButton"]
        assert len(buttons) == 2, buttons
        print(language, win.winfo_width(), "x", win.winfo_height(), [b.cget("text") for b in buttons])
        buttons[1].invoke()
        root.update()
        assert app.picked == [welcome.LOCAL_MODEL] and not win.winfo_exists(), app.picked
        root.destroy()
    real_program()
    print("ui smoke ok")
    sys.stdout.flush()
    os._exit(0)                                           # background threads of the program do not hold us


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
    import localai
    localai.setup_start = lambda *a, **k: False                             # nothing is downloaded or started
    localai.start = lambda *a, **k: None

    app = program.App(with_game=False)
    root = app.root
    errors = []
    root.report_callback_exception = lambda kind, value, trace: errors.append(repr(value))
    root.update()

    def descendants(widget):
        for child in widget.winfo_children():
            yield child
            yield from descendants(child)

    for language in ("de", "en", "tr", "de"):
        before = set(w for w in root.winfo_children() if isinstance(w, tk.Toplevel))
        i18n.set_language(language)                       # the window opens in it and Save keeps it
        app.open_settings()
        root.update()
        wins = [w for w in root.winfo_children() if isinstance(w, tk.Toplevel) and w not in before]
        assert len(wins) == 1, wins
        saves = [w for w in descendants(wins[0])
                 if w.winfo_class() == "TButton" and str(w.cget("style")) == "TF.Accent.TButton"]
        assert len(saves) == 1, saves
        saves[0].invoke()
        root.update()
        assert not errors, errors
        assert not wins[0].winfo_exists(), "Save must close the settings window"
        print("settings saved and closed:", language)
    app._apply_language()
    app.open_welcome()
    root.update()
    assert not errors, errors
    assert len(program.MENU_LABELS) == app.menu.index("end") + 1, "menu and its labels differ"


if __name__ == "__main__":
    main()
