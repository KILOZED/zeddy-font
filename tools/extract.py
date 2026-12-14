#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Print the 64 glyphs of a ZX81 ROM's character set as text.

    python3 tools/extract.py zx81.rom > glyphs/zx81.txt

You do not need this to build the fonts. It documents where glyphs/zx81.txt
came from, and lets you check it against a ROM of your own:

    python3 tools/extract.py zx81.rom | diff - glyphs/zx81.txt
"""
import sys

CHARSET = 0x1E00
NAMES = (
    "space,upper left,upper right,upper half,lower left,left half,"
    "upper right and lower left,all but lower right,shade,lower half shade,"
    "upper half shade"
).split(",") + list('"£$:?()><=+-*/;,.0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')

if len(sys.argv) != 2:
    sys.exit(__doc__)
with open(sys.argv[1], "rb") as f:
    rom = f.read()
if len(rom) < CHARSET + 512:
    sys.exit("not an 8K ZX81 ROM")

sys.stdout.reconfigure(encoding="utf-8")
for code, name in enumerate(NAMES):
    print(f"${code:02X} {name}")
    for byte in rom[CHARSET + code * 8 : CHARSET + code * 8 + 8]:
        print(f"{byte:08b}".replace("0", ".").replace("1", "#"))
    print()
