# Zeddy

A pixel-exact font based on the ZX81 character set.

**[Download the fonts as a zip file](https://github.com/KILOZED/zeddy-font/releases/latest/download/zeddy-font.zip)**.
You do not need Git. Unzip the file, then open `Zeddy.ttf` and `ZeddyInverse.ttf`
to install them. If an app is already open, restart it to see the new fonts.

![Zeddy and Zeddy Inverse](preview.png)

The ZX81 fonts that I have encountered online (probably not all of them) push
each character against the left edge of its 8 × 8 cell. On the real machine,
nearly every letter has a blank column on both sides, which is why the inverse
**K** cursor looks centered. Zeddy keeps every pixel in its original column.
`T` and `Y` really are off-center: they are 7 pixels wide and touch the left edge.

## Fonts

| Font          | `a`–`z` shows    | Use it for                  |
| ------------- | ---------------- | --------------------------- |
| Zeddy         | normal capitals  | general text                |
| Zeddy Inverse | inverse capitals | typing ZX81 screens by hand |

The ZX81 had no lowercase. The two fonts are otherwise identical.

Each comes as TTF, WOFF2 and BDF in [fonts/](fonts/).

For sharp pixels, use a size that is a multiple of 8 pixels, with a line height
of exactly 1:

```css
@font-face {
  font-family: "Zeddy";
  src: url("Zeddy.woff2") format("woff2");
}
.zx81 {
  font:
    16px/1 "Zeddy",
    monospace;
  white-space: pre;
  -webkit-font-smoothing: antialiased; /* sharp edges on macOS */
}
```

## Characters

- **Text:** space, `A`–`Z`, `0`–`9` and `" £ $ : ? ( ) > < = + - * / ; , .`
- **Block graphics:** all of them, normal and inverse, at their standard Unicode
  code points.
- **Every ZX81 character by code:** U+E000 plus the character code, for codes
  $00–$3F and $80–$BF. For example, `K` ($30) is U+E030 and the inverse `K`
  cursor ($B0) is U+E0B0.

Curly double quotes (`“` and `”`) also show the ZX81 `"`, because many word
processors insert them as you type. They are still curly in the text itself, so
turn off smart quotes when you type a BASIC listing that you want to copy into an
emulator.

Characters that the ZX81 did not have, such as `!`, `'`, `%` and `@`, are left
out. Most software will show them in a fallback font.

To convert display file bytes to text in Python:

```python
text = "".join("\n" if b == 0x76 else chr(0xE000 + b) for b in display_file)
```

## Building

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python build.py
```

The glyphs are plain text in [glyphs/zx81.txt](glyphs/zx81.txt). You do not need
a ROM to build the fonts. If you have one, you can check the glyphs against it:

```sh
python3 tools/extract.py zx81.rom | diff - glyphs/zx81.txt
```

## License

- Font files and glyph data: [SIL Open Font License 1.1](LICENSE.txt)
- Scripts: [MIT](LICENSE-MIT.txt)

I made this repository with Claude Code, using the ZX81 ROM in the public
[Toysoft/ZX-81-ROMS](https://github.com/Toysoft/ZX-81-ROMS) repository as the
source of the glyph shapes. I hope it will be a free, open source resource for
other retro-computing enthusiasts. If you see any licensing or legal issue with
its contents, please let me know immediately by opening an issue or emailing
<kilozed@codesurfer.dev>. This repository contains no ROM code and is not
affiliated with Sinclair or its successors.
