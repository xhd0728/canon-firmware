"""Append the Simplified Chinese glyphs used by Film OS to a stock FOSFONT.BIN."""

import argparse
import re
import struct
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

from catalog_zh import DESCRIPTIONS
from mkfont import FONTS, rle


UI_SOURCES = ("dark", "film", "hud", "nodark", "pages", "shelf", "ui")
FONT_SIZES = (13, 16, 20, 27)
STRING_TOKEN = re.compile(r'/\*[\s\S]*?\*/|//[^\n]*|"((?:\\.|[^"\\])*)"')


def ui_codepoints():
    codepoints = {ord(char) for text in DESCRIPTIONS.values() for char in text if ord(char) > 255}
    for name in UI_SOURCES:
        source = (FONTS.parent / f"fos_{name}.c").read_text(encoding="utf-8")
        for token in STRING_TOKEN.finditer(source):
            if token[1] is not None:
                codepoints.update(ord(char) for char in token[1] if ord(char) > 255)
    return sorted(codepoints)


def font_bank(font_path, size, codepoints):
    font = ImageFont.truetype(font_path, size, layout_engine=ImageFont.Layout.BASIC)
    font.set_variation_by_axes([500])
    glyphs = bytearray()
    data = bytearray()
    for code in codepoints:
        char = chr(code)
        left, top, right, bottom = font.getbbox(char, anchor="ls")
        width, height = right - left, bottom - top
        advance = round(font.getlength(char) * 16)
        image = Image.new("L", (width, height))
        ImageDraw.Draw(image).text((-left, -top), char, fill=255, font=font, anchor="ls")
        offset = len(data)
        glyphs.extend(struct.pack("<HHHBBbbH", code, offset >> 16, offset & 0xFFFF,
                                  width, height, left, top, advance))
        data.extend(rle([round(value * 15 / 255) for value in image.tobytes()]))
    return struct.pack("<II", len(codepoints), len(data)) + glyphs + data + bytes(-len(data) % 4)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stock_blob", type=Path)
    parser.add_argument("noto_sans_sc", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    stock = args.stock_blob.read_bytes()
    if stock[:12] != struct.pack("<4sII", b"FOSF", 1, 10):
        parser.error("expected a stock FOSF v1 font file")
    if args.stock_blob.resolve() == args.output.resolve():
        parser.error("give the Chinese font a different output path")
    codepoints = ui_codepoints()
    with TTFont(args.noto_sans_sc, lazy=True) as font:
        cmap = font.getBestCmap()
        missing = [chr(code) for code in codepoints if code > 0xFFFF or code not in cmap]
    if not codepoints or missing:
        parser.error(f"missing supported UI characters: {''.join(missing)}")

    chinese = struct.pack("<4sII", b"FOSC", 1, len(FONT_SIZES))
    chinese += b"".join(font_bank(args.noto_sans_sc, size, codepoints) for size in FONT_SIZES)
    args.output.write_bytes(stock + chinese)
    print(f"{len(codepoints)} glyphs in {len(FONT_SIZES)} sizes, {len(chinese)} added bytes")


if __name__ == "__main__":
    main()
