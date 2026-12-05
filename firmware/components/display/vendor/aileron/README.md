# Aileron Regular

The typeface of the display's bitmap fonts. `firmware/tools/gen_fonts.py` reads `Aileron-Regular.otf`
and writes `../../src/fonts.cpp` from it; the file itself is not part of the firmware image.

**Unchanged from the source: never edit it.** To update, replace it with the file of a newer release
and correct this page.

| | |
| --- | --- |
| Typeface | Aileron, by Sora Sagano (dot colon) |
| Page | <https://dotcolon.net/fonts/aileron> |
| Archive | <https://dotcolon.net/files/fonts/aileron_0102.zip>, fetched 2026-12-05 |
| Version | 0.102 as the page and the archive's name state it; the file's own name table says "Version 1.102" |
| Archive, SHA-256 | `a93a1327f44912a7b1410ad0056fec3e904074413b0bd9da550f6175587cf958` (351 185 bytes) |
| `Aileron-Regular.otf`, SHA-256 | `2762f4fc2ebad8323264aea52ffa2260b86c9677493d3ce2dc4f34e5851d2aa2` (27 644 bytes) |

Only the Regular weight is kept; the archive holds fifteen more.

## Licence

The archive has no licence file. The typeface's page states: "Aileron is No Rights Reserved.", with a
link to the CC0 1.0 Universal public domain dedication,
<https://creativecommons.org/publicdomain/zero/1.0/>, and the file's copyright field reads "No Rights
Reserved.". Nothing has to be shipped with the bitmaps made
from it, and no credit is required; the font script and `docs/firmware/architecture.md` name the
typeface all the same.

## What the script does with it

The file holds PostScript outlines (CFF). The script converts them to TrueType outlines in memory
(fontTools) before FreeType draws them, because FreeType's own hinter, which outlines without
instructions get, gives even strokes at one bit per pixel where the file's hints do not. The
reasons are in `gen_fonts.py` (`typeface()`). A letter with a mark (ä, é, ç) is put together from
the plain letter's bitmap and the mark (`composed()` there). The file here stays as it was downloaded.
