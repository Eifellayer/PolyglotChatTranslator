"""Draws the small shapes of the settings window: addon/PolyglotChatTranslator/Media/*.tga

All of them are this project's own drawings. The shapes are white and get their color in the game (Style.lua);
only the emblem, cut out of the project's logo, has colors of its own. Run: python docs/logo/make_menu_art.py
"""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "addon", "PolyglotChatTranslator", "Media")
K = 8                                                # drawn larger, then reduced: soft edges


def shape(name, size, draw):
    mask = Image.new("L", (size * K, size * K), 0)
    draw(ImageDraw.Draw(mask), size * K)
    image = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    image.putalpha(mask.resize((size, size), Image.LANCZOS))
    image.save(os.path.join(OUT, name + ".tga"))


def line(draw, points, width):
    draw.line(points, fill=255, width=width, joint="curve")
    for x, y in (points[0], points[-1]):
        draw.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=255)


def emblem(size):
    logo = Image.open(os.path.join(HERE, "polyglot-logo-800.png")).convert("RGBA")
    cx, cy, r = 400, 412, 170
    disc = logo.crop((cx - r, cy - r, cx + r, cy + r)).resize((size * 4, size * 4), Image.LANCZOS)
    big = Image.new("RGBA", disc.size, (0, 0, 0, 0))
    mask = Image.new("L", disc.size, 0)
    ImageDraw.Draw(mask).ellipse((4, 4, size * 4 - 5, size * 4 - 5), fill=255)
    big.paste(disc, (0, 0), mask)
    ImageDraw.Draw(big).ellipse((4, 4, size * 4 - 5, size * 4 - 5), outline=(227, 178, 79, 255), width=size // 6)
    return big.resize((size, size), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    shape("Round", 32, lambda d, s: d.ellipse((0, 0, s - 1, s - 1), fill=255))
    shape("Tail", 32, lambda d, s: d.polygon([(0, 0), (s, 0), (0, s)], fill=255))
    shape("Caret", 32, lambda d, s: d.polygon([(s * .12, s * .28), (s * .88, s * .28), (s * .5, s * .74)], fill=255))
    shape("Check", 32, lambda d, s: line(d, [(s * .2, s * .54), (s * .42, s * .76), (s * .8, s * .26)], int(s * .14)))
    shape("Cross", 32, lambda d, s: (line(d, [(s * .2, s * .2), (s * .8, s * .8)], int(s * .09)),
                                     line(d, [(s * .8, s * .2), (s * .2, s * .8)], int(s * .09))))
    emblem(64).save(os.path.join(OUT, "Emblem.tga"))


if __name__ == "__main__":
    main()
