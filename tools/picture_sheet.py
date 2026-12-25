"""Fork: puts the window pictures of tools/ui_smoke.py side by side into one file, to look at after a build.

python tools/picture_sheet.py <folder with pictures> <target.png>
"""
import glob
import os
import sys

from PIL import Image

WIDTH, GAP = 2460, 12


def main() -> int:
    pictures = [Image.open(path).convert("RGB") for path in sorted(glob.glob(os.path.join(sys.argv[1], "*.png")))]
    places, x, y, tall = [], 0, 0, 0
    for picture in pictures:
        if x and x + picture.width > WIDTH:
            x, y, tall = 0, y + tall + GAP, 0
        places.append((x, y))
        x, tall = x + picture.width + GAP, max(tall, picture.height)
    sheet = Image.new("RGB", (WIDTH, max(1, y + tall)), "#777777")
    for picture, place in zip(pictures, places):
        sheet.paste(picture, place)
    sheet.save(sys.argv[2])
    print(len(pictures), "pictures")
    return 0


if __name__ == "__main__":
    sys.exit(main())
