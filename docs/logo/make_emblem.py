"""Draws the round emblem used by the settings window, the Windows program and its icon.

Same idea and colors as the project logo (projektlogo.png), drawn anew for small sizes: larger speech
bubbles, heavier letters, no thin lines. Gold is the reader's own language, blue the other one.
Used by make_menu_art.py, make_program_art.py and tools/build_bridge.py.
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONTS = os.path.join(ROOT, "addon", "PolyglotChatTranslator", "Fonts")
S = 1024                                             # drawn at this size, then reduced
INK = (12, 20, 44)


def fade(top, bottom):
    """A vertical run from one color to the other."""
    strip = Image.new("RGB", (1, S))
    for y in range(S):
        t = y / (S - 1)
        strip.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return strip.resize((S, S))


def bubble(image, box, tail, top, bottom, glow):
    mask = Image.new("L", (S, S), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse(box, fill=255)
    draw.polygon(tail, fill=255)
    halo = mask.filter(ImageFilter.GaussianBlur(26)).point(lambda v: v * 6 // 10)
    image.paste(Image.new("RGB", (S, S), glow), (0, 0), halo)
    # A dark seam keeps the two bubbles apart when the emblem is only a few pixels wide
    seam = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 12 else 0)
    image.paste(Image.new("RGB", (S, S), INK), (0, 0), seam)
    image.paste(fade(top, bottom), (0, 0), mask)


def letter(image, text, font, size, center, weight):
    face = ImageFont.truetype(os.path.join(FONTS, font), size)
    ImageDraw.Draw(image).text(center, text, font=face, fill=INK, anchor="mm", stroke_width=weight, stroke_fill=INK)


def emblem(size):
    image = fade((26, 48, 104), (7, 14, 38))
    bubble(image, (120, 165, 690, 610), [(215, 500), (400, 590), (190, 735)],
           (255, 214, 120), (232, 160, 48), (240, 170, 60))
    bubble(image, (420, 440, 910, 810), [(620, 770), (790, 720), (765, 895)],
           (222, 240, 255), (134, 192, 246), (90, 160, 240))
    if size >= 20:                                   # below that, letters are only smudges
        letter(image, "A", "Alegreya.ttf", 350, (370, 368), 8)
        letter(image, "文", "PolyglotSansJP-Regular.ttf", 270, (665, 612), 7)
    disc = Image.new("L", (S, S), 0)
    ImageDraw.Draw(disc).ellipse((6, 6, S - 7, S - 7), fill=255)
    ImageDraw.Draw(image).ellipse((6, 6, S - 7, S - 7), outline=(236, 182, 78), width=48)
    # Reduced with the color under the edge kept, so no dark fringe appears around the ring
    small = image.resize((size, size), Image.LANCZOS).convert("RGBA")
    small.putalpha(disc.resize((size, size), Image.LANCZOS))
    return small
