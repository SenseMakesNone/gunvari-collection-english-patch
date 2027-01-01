# Technical notes

## Approach
- Files are replaced in place and never grow, so no disc position or directory record changes. 191 of the disc's 708 files differ.
- `tools/make_all.py` runs every step, `tools/build.py` writes the ISO, and `tools/mkpatch.py` makes the patch (plain VCDIFF, readable by xdelta3).
- The tools expect files extracted from the Japanese disc in `work/jp` and from the US PS1 discs in `work/pb1`, `work/pb2`, `work/pb3` and `work/tc`.

## Programs
- `SLPS_251.65` is the main program and the collection menu. Each game is a separate program in `PROGBIN/GAME01-04.BIN`, loaded at `0x450200`.

## Formats
| What | Where | Tool |
|---|---|---|
| Collection menu containers (`Wpbb`, `WpNO`, `Wp16`) | `DATA/TITLE` | `wplz.py`, `wpack.py` |
| Menu textures (P2IG, some with scrambled pixel order) | `DATA/TITLE`, `DATA/STAGE` | `ptex.py`, `swiz.py` |
| Point Blank archives (LZ-packed TIM pictures) | `G1DATA`, `G2DATA`, `G3DATA` | `gunlz.py` |
| Second packed format (big-endian size minus 1, then flag bytes) | `GAME01`, `GAME02` | `mcfmt.py`, `mctab.py` |
| PS1 Time Crisis pictures (ULZ) | US disc | `ulz.py` |
| Time Crisis pictures (plain TIM) | `G4DATA` | `tcart.py` |

## Text
- **System messages:** Shift-JIS, drawn by a routine at `0x107610` in the main program. It was rewritten to draw two 8-pixel letters in each 16-pixel cell. Lines hold 28 letters.
- **Quest (Point Blank):** 1,128 entries of 16-bit codes, paired with the US disc. Codes from `0x4000` hold two letters.
- **Theme Park (Point Blank 2):** 15 tables. The hints decide the final guess, so lines were paired by meaning, not by position.
- **Mission banners:** 747 ready-made 256x16 pictures inside the programs.
- **Most other text** is pictures, redrawn or taken from the US discs at build time.

## Startup splash
It fills the 46 white frames before Namco's logo in `MOVIE/GUN_OPNS.PSS` (`splash.py`).

## Video
The game runs in NTSC. The main program sets the video mode in five places, all asking for NTSC. One of them, at `0x138618`, belongs to the movie player, which stops on a black screen if switched to PAL.

## Not tested
Saves made on the unpatched Japanese disc.
