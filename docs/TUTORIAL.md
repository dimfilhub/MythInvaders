# Making MYTH INVADERS: a Space Invaders clone in STOS BASIC

This tutorial follows `main.stos` from top to bottom. Everything in it was run in Hatari, and the traps listed at
the end are real ones: each one broke the game once.

You need [STOS Studio](https://github.com/dimfilhub/STOS-Studio) (it turns `main.stos` into a STOS program and
starts Hatari) and the [STOS-Toolkit](https://github.com/dimfilhub/STOS-Toolkit) (it makes the sprite bank).

![sprites](sprites.png)

## 1. The idea

Space Invaders needs: a cannon that moves and shoots, a block of enemies that march sideways and step down, enemy
bombs, shelters that crumble, a bonus ship, lives and waves. Here the cannon is a hoplite with a spear, the
enemies are Harpies, Minotaurs and Medusas, the bombs are Greek fire, the shelters are temples and the
bonus ship is Pegasus.

## 2. The graphics pipeline (Toolkit)

STOS draws sprites from memory bank 1, so all sprites live in one file, `assets/SPRITES.MBK`.
The Toolkit builds it from pictures:

```
art/sprites/01_hoplite.png ... 15_burst_3.png   ->   assets/SPRITES.MBK
```

`stos-toolkit.json` lists the pictures **in order**: the position in the list is the sprite number in STOS
(`sprite 1,x,y,1` draws the hoplite, image 3 is the first Harpy, and so on).

```json
{ "name": "sprites", "type": "sprites",
  "source": ["art/sprites/01_hoplite.png", "art/sprites/02_spear.png", "..."],
  "output": "assets/SPRITES.MBK",
  "settings": { "palette_file": "art/PALETTE.MBK" } }
```

- A sprite is 16, 32, ... pixels wide (multiples of 16). The hoplite, monsters and explosions are 16 x 16, Pegasus is 32 x 16.
- Transparent pixels in the PNG stay transparent in STOS.
- The **hot spot** of every sprite is its top left corner (the Toolkit default), so `sprite 1,x,y,1` puts that
  corner at x,y. This makes all positions easy to calculate.
- STOS Studio runs the Toolkit before every Run, and copies `assets/` to `C:\CODE\`. That is why the program says
  `load "C:\CODE\SPRITES.MBK"`.

### The palette

An ST screen has 16 colours of 9 bits (0..7 per red, green and blue). STOS does **not** read the palette from the
bank, so `main.stos` sets it itself:

```
palette $000,$777,$455,$222,$750,$530,$700,$036,$247,$362,$571,$753,$420,$525,$770,$676
```

The same 16 colours are in `art/PALETTE.MBK`, and `palette_file` makes the Toolkit give *every* picture exactly
those colours in exactly that order, so the numbers in the program and the pixels in the bank agree.
Colour 0 is the screen background (black). Colour 15 is kept free for the temples (chapter 8).

### The title picture

The title is a whole screen, not a sprite. `art/title.png` (320 x 200, only palette colours) is a second item in
`stos-toolkit.json`:

```json
{ "name": "title", "type": "screen", "source": "art/title.png", "output": "assets/TITLE.PI1",
  "settings": { "palette_file": "art/PALETTE.MBK", "dither": "none" } }
```

`.PI1` is the Degas format, which STOS loads straight onto the screen: `load "C:\CODE\TITLE.PI1"`. The text is
printed on top of it with `locate` / `centre`. `tools/make_title.py` draws the picture (columns, Greek key border,
the cast at double size); any paint program does as well. `dither: none` keeps the colours exactly as drawn.

### Drawing the sprites (optional)

`tools/make_art.py` draws the sprites from text grids, one letter per colour (`R` red, `G` gold, `.` transparent).
Most monsters are symmetric, so only the left half is typed and the script mirrors it. Edit a few letters, run
`python3 tools/make_art.py`, Run in STOS Studio. If you prefer, draw the PNGs in any program, or use the
Toolkit's sprite editor.

## 3. Setting up the screen

```
mode 0 : key off : flash off : curs off : hide on : cls
key speed 2,6
load "C:\CODE\SPRITES.MBK"
palette $000,...
```

`mode 0` is the 320 x 200, 16 colour screen. `key off` removes the function key bar, `hide on` the mouse pointer.
`key speed 2,6` makes a held key repeat quickly (chapter 4).

### Variable names

STOS recognises keywords **inside** variable names, so a variable called `score` (it contains `or`) breaks the line.
All variables are short: `sc`, `lv`, `px`. The program also avoids names with `to`, `on`, `if`, `at`, `mod`...

## 4. The hoplite and the keyboard

STOS has no "is this key held down" test, only `inkey$`. A held key repeats (that is what `key speed` sets), and
every key event moves the hoplite for 3 frames (`mt`), so holding a key gives smooth movement:

```
k$=inkey$ : clear key : sn=0
if k$=chr$(0) then sn=scancode          ' arrow keys give chr$(0) + a scan code
if k$="A" or sn=75 then md=-1 : mt=3    ' 75 = left arrow
if k$="D" or sn=77 then md=1 : mt=3     ' 77 = right arrow
if mt>0 then px=px+md*5 : mt=mt-1
```

`clear key` throws away repeats that piled up while the frame was busy, otherwise the hoplite would keep moving
after you let go. The joystick (`jleft`, `jright`, `fire`) is read in the same place.

## 5. The game loop, and `UPDATE OFF`

```
@game
   wait vbl : update
   gosub @input  : gosub @spear  : gosub @bombs
   gosub @pegasus : gosub @march : gosub @blasts
   goto @game
```

Everything moves a little each frame. `wait vbl` waits for the screen refresh (50 times a second).

Normally STOS redraws sprites by itself in the background. We switch that off (`update off`) and call `update`
**once per frame, right after `wait vbl`**: the picture is steady, and the stamping of chapter 6 is reliable.

## 6. The invaders: beating the 15 sprite limit

STOS has 15 sprites, and the army is 32 monsters. The manual's trick: **stamp** a sprite onto the screen with
`put sprite`; after that it is just part of the picture. So the hoplite, spear, bombs, Pegasus and explosions are
real sprites (1 to 5-8), and the army is drawn by one helper sprite, number 15, which stamps copies of itself.

```
sprite 15,nx,ny,3+tp*2+af : update      ' show the helper sprite at the new place
ink 0 : bar ix(kc),iy(kc) to ix(kc)+15,iy(kc)+15      ' wipe the old picture
put sprite 15                                         ' stamp the new one
```

- **`update` before `put sprite` is essential.** Without it the stamp often lands nowhere (only about 5 stamps in 20
  landed in a test). With it 20 stamps took 8/50 s.
- The order matters too: show first, then wipe and stamp straight after each other, otherwise each invader is
  missing for a frame and the army flickers.
- The army is a pair of arrays: `ia(k)` alive, `ix(k)`, `iy(k)` position, `k = row * 8 + column`.
- Pictures: rows are Harpies, Minotaurs, Medusas, Medusas; `3 + type*2 + af` picks the image and `af` (0/1) flips
  between the two animation frames.

### One invader per frame

In the arcade original only one invader moves per frame. That is cheap, and it gives the famous speed-up for
free: with 32 invaders a round takes about a second, with one left it takes one frame.

```
@march     ' find the next living invader, move it, advance the counter
@cycle     ' once per round: find the army's left and right edge, choose the next step
```

`@cycle` decides: step 4 pixels sideways, or, when the army touches an edge, step 8 down and reverse.

## 7. The spear and the bombs

The spear (sprite 2) flies up 8 pixels a frame. Hit tests are plain rectangles, only the tip counts:

```
tx=sx+12                       ' the tip is in column 12 of the sprite
if ia(k)=1 and tx>=ix(k) and tx<ix(k)+16 and sy<iy(k)+16 and sy>iy(k)-8 then gosub @killed
```

The loop is skipped when the spear is below the army (`sy>yb`, the bottom edge found in `@cycle`).

Bombs (sprites 5 to 7) start under the lowest living invader of a random column. At most three at a time.
A bomb that reaches the hoplite calls `@hit`: lose a life, explosion (sprite 4, images 13 to 15), respawn.

> **STOS evaluates both sides of `AND`.** `while j<3 and fa(j)=1` reads `fa(3)` when j is 3 and stops with
> *Subscript out of range*. The arrays therefore have an extra element, always 1, that ends the loop.

## 8. The temples

A sprite paints on top of the screen, so reading pixels back with `point` to ask "did the spear hit a temple?"
is unreliable. Instead the program keeps the temples in an array: 4 temples, each 6 x 4 blocks of 4 x 4 pixels,
`bk(kb)` = 2 (whole), 1 (damaged), 0 (gone).

```
@hitblock    ' hx,hy -> which block is under this point? damage it, set hk=1
@block       ' draw one block: ink 15 (whole), ink 2 (damaged), ink 0 (gone)
```

A fresh temple is drawn with four `bar`s (the roof, the wall, two pillars); only damaged blocks are drawn one by
one. When the army gets down to the temples, `@raze` removes them all.

## 9. Pegasus

Every now and then (a random number of frames, `qt`) Pegasus (sprites 11 and 12, two wing positions) flies across
the top. A spear that hits it scores 50 to 300 points, printed where it was hit.

## 10. Waves, lives, score

`wv` is the wave: later waves start lower (`sl`), drop bombs more often (`bc`) and faster (`bv`).
`lv` lives, `sc` score, `hi` high score. A cleared wave shows *WAVE CLEARED* and builds the next one.
Lives at 0, or an invader that reaches the ground, ends the game.

## 11. Traps that cost time (so you do not repeat them)

1. **A comment at the end of a line can break it.** STOS Studio turns `' note` into `rem note`, and
   `bar 0,194 to 319,195 rem note` is a *Syntax error in STOS*. Put every comment on its own line.
2. **`put sprite` needs `update` first** (chapter 6), and `update off` makes it steady (chapter 5).
3. **`AND` does not short-circuit** (chapter 7).
4. **Keywords inside variable names** (chapter 3).
5. **A sprite paints over the screen**, so `point` under a sprite returns the sprite's colour (chapter 8).
6. **No key-held test**: use `inkey$`, scan codes and key repeat (chapter 4).
7. **Loading an `.ASC` takes a while**: STOS types the program line by line. Wait for `Ok` before `run`, or the
   word `run` is typed into your listing.

## 12. Ideas to take it further

- Music and sound effects (the Toolkit's sample and music tools, when they exist).
- Two player alternation, more monster types (the army's rows are just `3 + type*2` in `@march`).
- A second spear (arrays for the spears, like the bombs) or a power-up dropped by Pegasus.
