#!/usr/bin/env python3
"""make_art.py - draws every sprite of the game as a PNG (and the shared 16 colour palette).

Why a script?  So the tutorial can show how each sprite is built, and so anybody can change a
sprite by editing a few characters.  If you prefer to draw by hand, skip this script: put your own
PNGs in art/sprites/ (same names) or use the Toolkit's sprite editor.

Each sprite is a grid of letters.  Every letter is a colour of the palette below, '.' is transparent.
Most monsters are symmetric, so only the LEFT half is typed and the script mirrors it.

Run it with any Python that has Pillow, for example the Toolkit's own:
    <Toolkit folder>/.venv/bin/python tools/make_art.py
It writes:  art/sprites/*.png   art/PALETTE.MBK   docs/sprites.png
Then build the bank with the Toolkit:   stos-toolkit build
"""
import os
import random
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ----------------------------------------------------------------------------------------------
# 1. THE PALETTE: 16 Atari ST colours.  A colour word is $0RGB, each of R, G, B is 0..7.
#    Colour 0 is the screen background, colour 15 is kept free for the temple ruins (they are
#    drawn with INK 15 and found again with POINT, so no sprite may use it).
# ----------------------------------------------------------------------------------------------
PALETTE = [
    ("k", 0x000),   #  0 black  (background, also the dark outline)
    ("W", 0x777),   #  1 marble white
    ("w", 0x455),   #  2 marble shadow
    ("d", 0x222),   #  3 dark grey
    ("G", 0x750),   #  4 gold / orange
    ("B", 0x530),   #  5 bronze
    ("R", 0x700),   #  6 red
    ("b", 0x036),   #  7 Aegean blue
    ("c", 0x247),   #  8 light blue
    ("g", 0x362),   #  9 snake green
    ("l", 0x571),   # 10 light green
    ("s", 0x753),   # 11 skin
    ("n", 0x420),   # 12 brown fur
    ("p", 0x525),   # 13 purple
    ("Y", 0x770),   # 14 yellow (fire)
    (None, 0x676),  # 15 temple ruins (reserved)
]
LETTER = {ch: i for i, (ch, _) in enumerate(PALETTE) if ch}


def st_rgb(word):
    """ST colour word -> (r, g, b) 0..255, the same scaling the Toolkit uses."""
    return tuple(round(((word >> s) & 7) * 255 / 7) for s in (8, 4, 0))


RGB = {ch: st_rgb(w) for ch, w in PALETTE if ch}


# ----------------------------------------------------------------------------------------------
# 2. THE SPRITES
# ----------------------------------------------------------------------------------------------
def mirror(rows):
    """Left halves -> full rows (each row followed by itself reversed)."""
    return [r + r[::-1] for r in rows]


# --- the hoplite (player), 16 x 16: helmet with a red crest, round shield, spear on the right ---
HOPLITE = [
    "....RRRR....WW..",
    "...RRRRRR...WW..",
    "...GGGGGG...WW..",
    "..GGGGGGGG..nB..",
    "..GkGGGGkG..nB..",
    "..GGsssGGG..nB..",
    "..GGsssGGG..nB..",
    "...BBBBBB...nB..",
    "..BGGGGGGB..nB..",
    ".BGGBBBBGGB.nB..",
    ".BGBGGGGBGB.nB..",
    ".BGBGYYGBGB.nB..",
    ".BGGBBBBGGB.nB..",
    "..BGGGGGGB..nB..",
    "...RR..RR...nB..",
    "..ss....ss..nB..",
]

# --- the spear the hoplite throws: same x as the hoplite's spear (columns 12-13), 14 rows high ---
SPEAR = [
    "............W...",
    "...........WWW..",
    "...........WWw..",
    "............Ww..",
    "............nB..",
    "............nB..",
    "............nB..",
    "............nB..",
    "............nB..",
    "............nB..",
    "............nB..",
    "............nB..",
    "............nB..",
    "............nB..",
]

# --- Harpy (top row, 30 points): purple wings, a woman's face, yellow claws ---
HARPY_A = mirror([       # wings up
    "p......p",
    "pp....pp",
    "ppp..ppp",
    "pppp.ppp",
    "ppppppps",
    "ppppppss",
    ".pppssks",
    "..pppsss",
    "...pppsY",
    "....ppps",
    ".....ppp",
    ".....ppp",
    "......pp",
    "......Y.",
    ".....Y..",
    "........",
])
HARPY_B = mirror([       # wings down
    "........",
    "........",
    "......pp",
    ".....ppp",
    ".....pps",
    "...pppss",
    "...ppsks",
    "..pppsss",
    ".ppppssY",
    "ppppppps",
    "pppp.ppp",
    "ppp..ppp",
    "pp...ppp",
    "p....pp.",
    "......Y.",
    ".....Y..",
])

# --- Minotaur (middle rows, 20 points): bull head, white horns, a golden nose ring ---
MINO_A = mirror([
    "W.......",
    "W......n",
    "WW....nn",
    ".Wn..nnn",
    ".nnnnnnn",
    "nnnnnnnn",
    "nnRnnnnR",
    "nnnnnnnn",
    ".nnnnnnn",
    "..nnssss",
    "..nnssss",
    "...nsksk",
    "....ssss",
    "....sGGs",
    ".....GGs",
    "........",
])
MINO_B = mirror([        # ears and eyes move a little
    "W.......",
    "WW.....n",
    "WW....nn",
    ".Wn..nnn",
    "..nnnnnn",
    ".nnnnnnn",
    ".nRRnnnR",
    "nnnnnnnn",
    ".nnnnnnn",
    "..nnssss",
    "..nnssss",
    "...nsksk",
    "....ssss",
    "....sGGs",
    "....sGGG",
    "........",
])

# --- Medusa (bottom rows, 10 points): hair made of green snakes, glowing yellow eyes ---
MEDU_A = mirror([
    "g..l..g.",
    "gl.g.lg.",
    ".glgglgg",
    ".ggllggl",
    "gggggggg",
    "lgggssss",
    ".ggssssY",
    ".gssYsss",
    "..sssssY",
    "..sssRRR",
    "..ssRRRR",
    "...sssss",
    "....ssss",
    ".....ggg",
    "......gl",
    ".......g",
])
MEDU_B = mirror([        # snakes wiggle the other way
    ".g..l..g",
    ".gl.g.lg",
    "ggglggll",
    "lggllggg",
    "gggggggg",
    ".lggssss",
    ".ggssssY",
    ".gssYsss",
    "..sssssY",
    "..sssRRR",
    "..ssRRRR",
    "...sssss",
    "....ssss",
    ".....ggg",
    "......lg",
    ".......g",
])

# --- Greek fire the monsters drop, 16 x 12 (hot spot = bottom centre, columns 7-8) ---
FIRE_A = [
    "................",
    ".......R........",
    ".......R........",
    "......RR........",
    "......RG.R......",
    ".....RGGRR......",
    ".....RGYGR......",
    ".....GYYYG......",
    ".....GYYYG......",
    "......GYG.......",
    ".......G........",
    "................",
]
FIRE_B = [
    "................",
    "........R.......",
    "........R.......",
    "........RR......",
    "......R.GR......",
    "......RRGGR.....",
    "......RGYGR.....",
    ".....GYYYG......",
    ".....GYYYG......",
    "......GYG.......",
    ".......G........",
    "................",
]


# --- Pegasus (bonus), 32 x 16, flying to the right ---
def pegasus(wings_up):
    g = [["."] * 32 for _ in range(16)]

    def px(x, y, c):
        g[y][x] = c

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px(x, y, c)

    # the wing is drawn first, so the body covers its root.  Each tuple is (row, first column, last column);
    # the last row of a wing is shaded light blue so the feathers stand out from the white body.
    if wings_up:
        wing = [(0, 6, 9), (1, 6, 12), (2, 7, 14), (3, 8, 16), (4, 10, 18), (5, 12, 19)]
        shade = 5
    else:
        wing = [(10, 12, 19), (11, 9, 18), (12, 6, 16), (13, 4, 13), (14, 3, 10), (15, 3, 7)]
        shade = 15
    for row, x0, x1 in wing:
        rect(x0, row, x1, row, "c" if row == shade else "W")
    if wings_up:
        rect(6, 1, 7, 1, "c")                    # feather tips
        rect(7, 2, 8, 2, "c")
    else:
        rect(3, 14, 4, 14, "c")
        rect(4, 13, 5, 13, "c")

    rect(8, 7, 21, 10, "W")                 # body
    rect(9, 11, 20, 11, "w")                # belly shadow
    rect(21, 5, 24, 8, "W")                 # neck
    rect(23, 3, 28, 6, "W")                 # head
    rect(27, 5, 30, 7, "W")                 # muzzle
    px(30, 7, "w")
    px(26, 4, "k")                          # eye
    px(24, 2, "W"); px(25, 2, "W")          # ears
    rect(20, 3, 22, 8, "G")                 # golden mane
    rect(3, 7, 7, 9, "G")                   # tail
    rect(2, 9, 4, 12, "G")
    rect(9, 12, 10, 15, "W"); rect(11, 12, 12, 14, "w")      # back legs
    rect(18, 12, 19, 15, "W"); rect(20, 12, 21, 14, "w")     # front legs
    px(10, 15, "d"); px(19, 15, "d")                         # hooves
    return ["".join(r) for r in g]


# --- explosions: a ring of random sparks that grows ---
def burst(radius, seed):
    rnd = random.Random(seed)
    g = [["."] * 16 for _ in range(16)]
    cx = cy = 7.5
    for y in range(16):
        for x in range(16):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d <= radius and rnd.random() < 0.80 - 0.12 * (d / radius):
                g[y][x] = "Y" if d < radius * 0.45 else ("G" if d < radius * 0.75 else "R")
    return ["".join(r) for r in g]


# The order of this list IS the sprite number in STOS (first = sprite 1).
SPRITES = [
    ("hoplite", HOPLITE),     #  1
    ("spear", SPEAR),         #  2
    ("harpy_a", HARPY_A),     #  3
    ("harpy_b", HARPY_B),     #  4
    ("minotaur_a", MINO_A),   #  5
    ("minotaur_b", MINO_B),   #  6
    ("medusa_a", MEDU_A),     #  7
    ("medusa_b", MEDU_B),     #  8
    ("fire_a", FIRE_A),       #  9
    ("fire_b", FIRE_B),       # 10
    ("pegasus_a", pegasus(True)),    # 11
    ("pegasus_b", pegasus(False)),   # 12
    ("burst_1", burst(5, 1)),        # 13
    ("burst_2", burst(7.8, 2)),      # 14
    ("burst_3", burst(5.5, 3)),      # 15
]


# ----------------------------------------------------------------------------------------------
# 3. WRITING THE FILES
# ----------------------------------------------------------------------------------------------
def to_image(rows):
    widths = {len(r) for r in rows}
    if len(widths) != 1:
        raise SystemExit("rows of different length: %s" % sorted(widths))
    img = Image.new("RGBA", (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), RGB[ch] + (255,))
    return img


def main():
    out = os.path.join(ROOT, "art", "sprites")
    os.makedirs(out, exist_ok=True)
    images = []
    for number, (name, rows) in enumerate(SPRITES, 1):
        img = to_image(rows)
        images.append(img)
        img.save(os.path.join(out, "%02d_%s.png" % (number, name)))
        print("%2d  %-12s %dx%d" % (number, name, img.width, img.height))

    # contact sheet for the tutorial: every sprite 6 times bigger on a dark background
    scale, pad = 6, 8
    sheet_w = sum(i.width * scale + pad for i in images[:8]) + pad
    cols = [images[:8], images[8:]]
    sheet_h = sum(max(i.height for i in row) * scale + pad for row in cols) + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (16, 16, 32))
    y = pad
    for row in cols:
        x = pad
        for i in row:
            sheet.paste(i.resize((i.width * scale, i.height * scale), Image.NEAREST), (x, y), i.resize((i.width * scale, i.height * scale), Image.NEAREST))
            x += i.width * scale + pad
        y += max(i.height for i in row) * scale + pad
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    sheet.save(os.path.join(ROOT, "docs", "sprites.png"))

    # the palette as a tiny sprite bank: the Toolkit builds every bank with exactly these colours
    try:
        import stos_toolkit  # noqa: F401  (found when run with the Toolkit's own Python)
    except ImportError:
        if "STOS_TOOLKIT" not in os.environ:
            sys.exit("Cannot find the STOS-Toolkit. Run this script with the Toolkit's Python "
                     "(<Toolkit folder>/.venv/bin/python), or set STOS_TOOLKIT to the Toolkit folder.")
        sys.path.insert(0, os.path.join(os.environ["STOS_TOOLKIT"], "src"))
    from stos_toolkit.png_sprites import build_sprite_bank
    from stos_toolkit.mbk import write_bank
    words = [w for _, w in PALETTE]
    dot = Image.new("RGBA", (16, 1), RGB["W"] + (255,))
    bank = build_sprite_bank([dot], palette=words)
    write_bank(bank, os.path.join(ROOT, "art", "PALETTE.MBK"))
    print("\nart/PALETTE.MBK written.  Paste this line into main.stos:")
    print("palette " + ",".join("$%03X" % w for w in words))


if __name__ == "__main__":
    main()
