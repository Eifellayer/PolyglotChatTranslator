"""Builds addon/PolyglotChatTranslator/Fonts/PolyglotSansJP-Regular.ttf, the chat font that can show Japanese.

Sources, both under the SIL Open Font License 1.1, from the google/fonts repository:
  ofl/notosans/NotoSans[wdth,wght].ttf   every Latin, Greek and Cyrillic letter
  ofl/notosansjp/NotoSansJP[wght].ttf    hiragana, katakana, kanji
Each is cut to its regular weight and reduced to the basic tables, then both are merged; where both
have a character, Noto Sans wins. The result carries a new name because the JP family's Latin letters
derive from Source Sans, whose name is reserved.

    pip install fonttools
    python tools/build_cjk_font.py <NotoSans variable ttf> <NotoSansJP variable ttf>
"""
import os
import sys
import tempfile

from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

KEEP = {"head", "hhea", "maxp", "OS/2", "hmtx", "cmap", "loca", "glyf", "name", "post", "gasp"}
NAME = "Polyglot Sans JP"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "addon", "PolyglotChatTranslator", "Fonts", "PolyglotSansJP-Regular.ttf")


def regular(path: str, axes: dict, out: str) -> None:
    font = instancer.instantiateVariableFont(TTFont(path), axes)
    for tag in [t for t in font.keys() if t not in KEEP and t != "GlyphOrder"]:
        del font[tag]
    font.save(out)


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        a, b = os.path.join(tmp, "a.ttf"), os.path.join(tmp, "b.ttf")
        regular(sys.argv[1], {"wght": 400, "wdth": 100}, a)
        regular(sys.argv[2], {"wght": 400}, b)
        font = Merger().merge([a, b])
    for record in font["name"].names:
        if record.nameID in (1, 4, 16):
            record.string = NAME if record.nameID != 4 else NAME + " Regular"
        elif record.nameID == 6:
            record.string = "PolyglotSansJP-Regular"
        elif record.nameID == 3:
            record.string = "PolyglotSansJP-Regular;merged from Noto Sans and Noto Sans JP"
    font.save(OUT)
    cmap = font.getBestCmap()
    missing = [c for c in "äöüßÄÖÜğışİłżčřåøæあアー漢字бжя" if ord(c) not in cmap]
    print(OUT, os.path.getsize(OUT), "bytes,", len(cmap), "characters, missing:", missing or "none")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
