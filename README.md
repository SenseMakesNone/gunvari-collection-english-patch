# Gunvari Collection + Time Crisis: English patch (PS2)

![Banner](images/banner.png)

Source code for an unofficial English translation of *Gunvari Collection + Time Crisis* (SLPS-25165), the Japan-only PlayStation 2 disc with Point Blank 1, 2 and 3 and Time Crisis.

**To play it, download the patcher from [itch.io](https://sensemakesnone.itch.io/gunvari-collection-time-crisis-english-patch-ps2).** You need your own copy of the disc. Please don't ask for the ISO.

## What's here

| Folder | Contents |
|---|---|
| `tools/patcher/` | The Windows patcher, written in C# |
| `tools/` | Python tools that unpack, edit and rebuild the game's files, and make the patch |
| `patch/` | Newly translated text: collection menus, gallery, Time Crisis, and a few Quest lines |
| `release/` | `apply_patch.py`, which applies the patch without the Windows program, and the font licence |
| `TECHNICAL.md` | How the game stores its text and pictures, and how the patch works |

## What's left out, and why

There are no game files here. These are also missing because they contain Namco's text or artwork:

- `patch/messages_data.py`, `patch/gametext_data.py` and `patch/story2_data.py`: mostly Namco's own English lines from the US PlayStation discs
- The Point Blank logos used in the menus
- Tables of extracted game text
- The finished `.xdelta` patch, which is in the itch.io download

So this source is for reading, checking and reusing. **It can't rebuild the whole patch by itself.** The patcher can be built, as below.

## Building the Windows patcher

You need Windows 10 or 11 and Python with Pillow and NumPy. The C# compiler comes with Windows.

1. Download the zip from itch.io.
2. Copy `Point Blank Collection + Time Crisis (English).xdelta` from its `Other ways to patch` folder into `release/`.
3. Run `python tools/patcher/build.py`.

The program appears in `release/`. It opens your ISO read-only, checks its MD5, writes a new ISO and checks that too. It doesn't use the internet.

| File | MD5 |
|---|---|
| Original ISO | `c8477afb80b0780e11b229167b3c3bf2` |
| English ISO | `873b69785370607e66c847c65fcdf528` |

## How it was made

Directed and tested by Sense Makes None. AI (Claude) was used for the new translations, artwork edits and programming, including the code here. Namco's own English wording was used where it existed on the US PlayStation discs.

Corrections are welcome, especially from Japanese speakers. Please open an issue.

## Licence

The code is under the [MIT licence](LICENSE), so you're free to reuse it. That doesn't cover the Sense Makes None logo and banner, the font (see `release/OFL.txt`), or anything belonging to Namco.

## Credits and legal

The small in-game letters were redrawn from a typeface by IBM Corp. under the SIL Open Font License 1.1 (`release/OFL.txt`); they are not an official version of it. Menu pictures were drawn with Lato, Archivo Narrow, Montserrat, Almendra and Tahoma.

This is a free fan project with no connection to Namco, Bandai Namco or Sony. The games, artwork and names belong to their owners. The Sense Makes None logo belongs to Sense Makes None.
