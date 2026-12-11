# MYTH INVADERS

A Space Invaders clone from Greek mythology, written in STOS BASIC for the Atari ST.
A hoplite defends Olympus against the monsters of Tartarus: Harpies, Minotaurs and Medusas march down the
screen and drop Greek fire, the temples shelter you (until they crumble), and Pegasus flies past for bonus points.

![title screen](docs/img/title.png) ![gameplay](docs/img/gameplay.png)

It is also a tutorial: the code in `main.stos` is written to be read, and
[docs/TUTORIAL.md](docs/TUTORIAL.md) walks through it step by step (sprites, palettes, input, the 15-sprite
limit, collision tricks, and the STOS traps found on the way).

Made with [STOS Studio](https://github.com/dimfilhub/STOS-Studio) (VS Code) and the
[STOS-Toolkit](https://github.com/dimfilhub/STOS-Toolkit) (graphics). Tested in Hatari (STE, TOS 1.62, STOS 2.8).

## Play

| Key | |
|---|---|
| Left / right arrows, or A / D | move the hoplite |
| Space | throw a spear (one at a time) |
| Q | quit to STOS |

The program also reads a joystick in port 1 (not tested yet). Points: Harpy 30, Minotaur 20, Medusa 10, Pegasus 50 to 300.

## What you need

- [VS Code](https://code.visualstudio.com) 1.74 or newer (or VSCodium) with
  [STOS Studio](https://github.com/dimfilhub/STOS-Studio) 0.2.3 or newer. Its README shows how to install it and
  point it at Hatari, your TOS image and your STOS folder (done once for all projects).
- The [STOS-Toolkit](https://github.com/dimfilhub/STOS-Toolkit) 0.1.0 or newer, which needs Python 3.10 or newer.
  It builds the sprite bank and the title screen from the pictures in `art/`.
- [Hatari](https://hatari-emu.org), the Atari ST emulator. Tested with Hatari 2.6 as an STE.
- A TOS ROM image (tested with TOS 1.62) and **your own copy of STOS BASIC** (tested with 2.8). Neither is
  included here.
- Only to redraw the art from the text grids: [Pillow](https://pypi.org/project/pillow/) (`pip install pillow`).

Tested on macOS. Windows and Linux should work but have not been tried.

## Run it

1. In VS Code open this folder. Press **Run** in STOS Studio. It builds `main.stos`, builds the graphics with the
   Toolkit (`assets/SPRITES.MBK`), copies everything to the emulated drive and starts Hatari.
2. In STOS type `load "C:\CODE\MAIN.ASC"` and press Return. **Wait for the `Ok` prompt**: STOS types the program
   in line by line, which takes about 40 seconds.
3. Type `run`.

## What is where

| File | What it is |
|---|---|
| `main.stos` | the whole game |
| `art/sprites/*.png` | the 15 sprites, one picture each (the file name starts with the sprite number) |
| `art/title.png` | the title picture (320 x 200), drawn by `tools/make_title.py` |
| `assets/TITLE.PI1` | the title picture as an ST screen, made by the Toolkit, loaded with `load` |
| `art/PALETTE.MBK` | the 16 colours, as a tiny bank the Toolkit uses for every picture |
| `stos-toolkit.json` | the Toolkit manifest: which pictures make which bank |
| `assets/SPRITES.MBK` | the sprite bank STOS loads (made by the Toolkit, copied to `C:\CODE\` on Run) |
| `tools/make_art.py`, `tools/make_title.py` | draw the sprite PNGs, the palette and the title picture (optional, see the tutorial) |
| `docs/` | the tutorial and its pictures |
| `LICENSE` | MIT: use the code and art in your own games |

## Change a sprite

Edit the picture in `art/sprites/` (or the text grid in `tools/make_art.py`), then Run again: STOS Studio asks the
Toolkit to rebuild what changed. By hand: `stos-toolkit build .`

To redraw everything from the text grids:

    <Toolkit folder>/.venv/bin/python tools/make_art.py    # the Toolkit's Python has Pillow and the Toolkit
    stos-toolkit build .

With another Python, install Pillow and set `STOS_TOOLKIT` to the Toolkit folder first.
