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
    print("ui smoke ok")


if __name__ == "__main__":
    main()
