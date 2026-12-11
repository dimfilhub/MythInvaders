#!/usr/bin/env python3
"""make_title.py - draws the title picture art/title.png (320 x 200) with the game's 16 colours.

The Toolkit turns it into assets/TITLE.PI1 (see stos-toolkit.json) and main.stos loads it with
    load "C:\\CODE\\TITLE.PI1"
Only palette colours are used and the text is drawn without anti-aliasing, so the conversion is exact.
Like make_art.py this script is optional: you can draw art/title.png in any program instead (320 x 200,
16 colours of the palette).

    ~/VSCodeProjects/STOS-Toolkit/.venv/bin/python tools/make_title.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

from make_art import RGB                      # the palette colours by letter, see make_art.py

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"     # any bold serif font will do


def text_mask(text, size):
    """The text as a pure black/white mask (no soft edges): 255 where a letter is."""
    font = ImageFont.truetype(FONT, size)
    box = font.getbbox(text)
    mask = Image.new("L", (box[2] + 4, box[3] + 4), 0)
    ImageDraw.Draw(mask).text((0, 0), text, font=font, fill=255)
    return mask.point(lambda v: 255 if v > 110 else 0).crop(mask.getbbox())


def put_text(img, text, size, centre_x, y, colour, shadow=None):
    mask = text_mask(text, size)
    x = centre_x - mask.width // 2
    if shadow:
        img.paste(RGB[shadow], (x + 2, y + 2), mask)
    img.paste(RGB[colour], (x, y), mask)
    return mask.height


def sprite(name, scale=2):
    im = Image.open(os.path.join(ROOT, "art", "sprites", name)).convert("RGBA")
    return im.resize((im.width * scale, im.height * scale), Image.NEAREST)


def meander(draw, y, colour):
    """A Greek key band, 8 pixels high: the classic running pattern."""
    for x0 in range(0, 320, 16):
        draw.rectangle([x0, y, x0 + 15, y + 1], fill=RGB[colour])           # top line of the key
        draw.rectangle([x0, y, x0 + 1, y + 7], fill=RGB[colour])            # left stem
        draw.rectangle([x0, y + 6, x0 + 13, y + 7], fill=RGB[colour])       # bottom line
        draw.rectangle([x0 + 12, y + 2, x0 + 13, y + 7], fill=RGB[colour])  # right stem
        draw.rectangle([x0 + 4, y + 2, x0 + 13, y + 3], fill=RGB[colour])   # inner turn
        draw.rectangle([x0 + 4, y + 2, x0 + 5, y + 5], fill=RGB[colour])


def column(draw, x, top, bottom):
    """A Doric column: capital, fluted shaft, base."""
    w, s = RGB["W"], RGB["w"]
    draw.rectangle([x, top, x + 23, top + 5], fill=w)                 # capital
    draw.rectangle([x + 2, top + 6, x + 21, top + 8], fill=s)
    for i in range(4):                                                # four flutes on the shaft
        draw.rectangle([x + 3 + i * 5, top + 9, x + 5 + i * 5, bottom - 7], fill=w)
        draw.rectangle([x + 6 + i * 5, top + 9, x + 7 + i * 5, bottom - 7], fill=s)
    draw.rectangle([x, bottom - 6, x + 23, bottom], fill=w)           # base
    draw.rectangle([x, bottom - 1, x + 23, bottom], fill=s)


def main():
    img = Image.new("RGB", (320, 200), RGB["k"])
    d = ImageDraw.Draw(img)

    meander(d, 4, "G")
    d.rectangle([0, 14, 319, 14], fill=RGB["B"])
    column(d, 4, 22, 146)
    column(d, 292, 22, 146)

    put_text(img, "MYTH INVADERS", 26, 160, 29, "G", shadow="B")
    put_text(img, "THE MONSTERS OF TARTARUS RISE", 11, 160, 66, "c")
    d.rectangle([60, 82, 259, 82], fill=RGB["b"])

    # the cast, drawn twice as big, with what each one is worth
    cast = [("03_harpy_a.png", "30"), ("05_minotaur_a.png", "20"), ("07_medusa_a.png", "10"), ("11_pegasus_a.png", "BONUS")]
    gap = 22
    widths = [sprite(f).width for f, _ in cast]
    x = 160 - (sum(widths) + gap * (len(cast) - 1)) // 2
    for (f, label), w in zip(cast, widths):
        s = sprite(f)
        img.paste(s, (x, 92), s)
        put_text(img, label, 14, x + w // 2, 128, "Y")
        x += w + gap

    d.rectangle([60, 148, 259, 148], fill=RGB["B"])

    out = os.path.join(ROOT, "art", "title.png")
    img.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
