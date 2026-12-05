#!/usr/bin/env python3
"""Puts the pictures that screen_preview writes onto one sheet, for the documentation.

    python firmware/tools/screen_sheet.py <folder with the .bmp files> [output.png]

Each screen is shown twice: enlarged three times, and beside it at one picture pixel per screen
pixel. The panel has 130 pixels per inch, so on a monitor of about 100 the small one is about
1.3 times the panel's real size (48.6 x 23.7 mm). The default output is
docs/images/firmware/display-screens.png. Needs Pillow.
"""

import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

ORDER = ["values", "values-widest", "values-starting", "values-none", "start", "setup", "update"]
SCALE = 3
GAP = 16
BACKGROUND = (128, 128, 128)


def main():
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    folder = pathlib.Path(sys.argv[1])
    default = pathlib.Path(__file__).resolve().parents[2] / "docs" / "images" / "firmware" / "display-screens.png"
    out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else default
    screens = [(name, Image.open(folder / (name + ".bmp")).convert("RGB")) for name in ORDER]
    width, height = screens[0][1].size
    label = ImageFont.load_default(14)
    row = height * SCALE + GAP + 18
    sheet = Image.new("RGB", (GAP + width * SCALE + GAP + width + GAP, GAP + row * len(screens)), BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    for index, (name, picture) in enumerate(screens):
        y = GAP + index * row
        draw.text((GAP, y), name, font=label, fill=(255, 255, 255))
        sheet.paste(picture.resize((width * SCALE, height * SCALE), Image.NEAREST), (GAP, y + 18))
        sheet.paste(picture, (GAP + width * SCALE + GAP, y + 18))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print("wrote %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
