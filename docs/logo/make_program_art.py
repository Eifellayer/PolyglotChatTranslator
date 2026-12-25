"""Cuts the round emblem of the Windows program out of the project's own logo: app/assets/emblem.png

The program reduces it to the size it needs (app/shapes.py). Run: python docs/logo/make_program_art.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "app")]

import make_menu_art  # noqa: E402
import shapes  # noqa: E402

SIZE = 184


def main():
    image = make_menu_art.emblem(SIZE)
    data, line = image.tobytes(), SIZE * 4
    os.makedirs(os.path.join(ROOT, "app", "assets"), exist_ok=True)
    with open(os.path.join(ROOT, "app", "assets", "emblem.png"), "wb") as f:
        f.write(shapes.png(SIZE, SIZE, [data[y * line:(y + 1) * line] for y in range(SIZE)]))


if __name__ == "__main__":
    main()
