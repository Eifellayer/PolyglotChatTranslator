"""The pictures the quest pack cards are built from, cut out of the user's own screenshots: src/quests/*.

    python tools/gallery/quest_art.py        (only after a change here: the results are kept in the repo)

The game's quest windows are used with their writing taken off, so quest_cards.py can write a pack's own text on the
parchment. Needs Pillow and numpy.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "src", "quests")
SHOTS = r"D:\World of Warcraft\_forever_\Screenshots\WoWScrnShot_%s.jpg"
BEFORE_AFTER = os.path.join(ROOT, "docs", "screenshots", "12-quest-before-after.png")
ZOOM = 3
SIDE = 16  # px of shadow at each side of the map's quest page


def erase(im, box, drop=24, clean=None):
    """Takes dark writing off a parchment: the pixels darker than their surroundings are filled in from their edges.
    In the shadows along the two sides "darker" is measured against the rows `clean` (y0, y1), which have no writing."""
    x0, y0, x1, y1 = box
    part = im.crop(box)
    grey = part.convert("L")
    paper = grey.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    dark = np.asarray(paper, float) - np.asarray(grey, float) > drop
    if clean:
        usual = np.median(np.asarray(im.convert("L"), float)[clean[0]:clean[1], x0:x1], axis=0)
        sides = np.r_[0:SIDE, x1 - x0 - SIDE:x1 - x0]
        dark[:, sides] = (usual - np.asarray(grey, float) > drop)[:, sides]
    mask = Image.fromarray((dark * 255).astype("uint8")).filter(ImageFilter.MaxFilter(5))
    hole = np.asarray(mask) > 0
    hole[:, hole.mean(axis=0) > 0.98] = False  # a column dark from top to bottom is the edge of the paper, not writing
    a = np.asarray(part, float).copy()
    a[hole] = a[~hole].mean(axis=0)
    for _ in range(600):
        p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
        mean = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
        a[hole] = mean[hole]
    a[hole] += np.random.default_rng(1).normal(0, 2.2, (hole.sum(), 1))  # the grain of the paper
    im.paste(Image.fromarray(a.clip(0, 255).astype("uint8")), (x0, y0))


def zoom(im):
    big = im.resize((im.width * ZOOM, im.height * ZOOM), Image.LANCZOS)
    if big.mode == "RGB":
        return big.filter(ImageFilter.UnsharpMask(3, 70, 2))
    rgb = big.convert("RGB").filter(ImageFilter.UnsharpMask(3, 70, 2))
    rgb.putalpha(big.getchannel("A"))
    return rgb


def scene(stamp, box, name):
    Image.open(SHOTS % stamp).convert("RGB").crop(box).save(os.path.join(OUT, name + ".jpg"), quality=90, optimize=True)


def npc_window():
    """The window of an NPC's quest page, without its text: x 20-404, y 158-732 of the screenshot."""
    im = Image.open(SHOTS % "120926_220802").convert("RGB")
    erase(im, (40, 252, 347, 372))
    left, top = 16, 158
    win = im.crop((left, top, 404, 732)).convert("RGBA")
    mask = Image.new("L", (win.width * 4, win.height * 4), 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((6 * 4, 10 * 4, 386 * 4 + 2, 571 * 4), 14, fill=255)
    cx, cy, r = 50 - left, 195 - top, 34
    d.ellipse(((cx - r) * 4, (cy - r) * 4, (cx + r) * 4, (cy + r) * 4), fill=255)
    win.putalpha(mask.resize(win.size, Image.LANCZOS))
    zoom(win).save(os.path.join(OUT, "npc.png"))
    sheet = im.crop((30, 242, 367, 699))  # the parchment alone, torn edges and all
    zoom(sheet).save(os.path.join(OUT, "sheet.png"))


def map_window():
    """The quest details beside the world map: the real English and Turkish pages, the English page without the [TR]
    button, the page without any writing, and the game's own "Description" heading as a cut-out."""
    im = Image.open(BEFORE_AFTER).convert("RGB")
    for x, name in ((0, "page_en_tr"), (398, "page_tr")):
        zoom(im.crop((x + 4, 42, x + 353, 458))).save(os.path.join(OUT, name + ".png"))
    im.paste(im.crop((255, 52, 291, 74)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (300, 52))
    zoom(im.crop((4, 42, 353, 458))).save(os.path.join(OUT, "page_en.png"))
    blank = im.copy()
    erase(blank, (13, 94, 341, 360), clean=(365, 430))
    zoom(blank.crop((4, 42, 353, 458))).save(os.path.join(OUT, "page_blank.png"))
    box = (15, 176, 127, 199)
    paper = np.asarray(blank.crop(box).convert("L"), float)
    ink = np.asarray(im.crop(box).convert("L"), float)
    alpha = ((paper - ink - 6) / 70).clip(0, 1) * 255
    head = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (26, 14, 6, 255))
    head.putalpha(Image.fromarray(alpha.astype("uint8")))
    zoom(head).save(os.path.join(OUT, "description.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if not os.path.exists(SHOTS % "120926_220802"):
        sys.exit("the screenshots are gone; src/quests is the copy to use")
    npc_window()
    map_window()
    scene("121526_144923", (0, 24, 820, 485), "coast")
    scene("121326_112359", (560, 26, 1370, 482), "durotar")
    scene("121326_112502", (630, 26, 1470, 498), "barrens")
    scene("120626_091251", (600, 20, 1220, 369), "fire")
    scene("121526_134310", (480, 60, 1560, 667), "forest")
    scene("120826_195319", (90, 40, 1180, 653), "beach")
    scene("120626_120453", (300, 60, 1480, 723), "path")
    for n in sorted(os.listdir(OUT)):
        print("%-16s %d KB" % (n, os.path.getsize(os.path.join(OUT, n)) // 1024))
