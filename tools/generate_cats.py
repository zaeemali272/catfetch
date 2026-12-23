#!/usr/bin/env python3
"""Generate the extra catfetch breeds by recolouring the original template.

The ginger frames are the hand-drawn original. Every generated breed uses
those exact frames -- same shape, outline, eyes and animation -- with only
the coat colours (and a subtle coat pattern) swapped. No new geometry is
drawn, so the generated cats match the original six perfectly.

Run from the repo root:  python3 tools/generate_cats.py
Only the breeds listed below are (re)written; hand-drawn frames are untouched.
"""
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TEMPLATE = "ginger"
WIDTH = 32
ORIG_BASE = (246, 171, 83)
ORIG_LIGHT = (250, 215, 167)
ORIG_SHADE = {(198, 169, 129), (184, 128, 67)}

# slug, display name, (base, light, dark/pattern), pattern
BREEDS = [
    ("british-shorthair", "British Shorthair", ((125,140,160),(190,200,214),(92,108,132)), "solid"),
    ("scottish-fold", "Scottish Fold", ((170,174,182),(232,234,238),(116,120,130)), "tabby"),
    ("bengal", "Bengal", ((222,164,84),(250,222,178),(96,58,26)), "spots"),
    ("ragdoll", "Ragdoll", ((240,228,208),(253,250,244),(104,79,64)), "point"),
    ("sphynx", "Sphynx", ((224,172,158),(242,206,192),(184,132,122)), "solid"),
    ("russian-blue", "Russian Blue", ((112,132,158),(176,194,212),(80,100,126)), "solid"),
    ("norwegian-forest", "Norwegian Forest", ((162,124,88),(240,224,198),(96,68,40)), "tabby"),
    ("abyssinian", "Abyssinian", ((196,118,66),(238,192,142),(130,72,38)), "ticked"),
    ("burmese", "Burmese", ((122,84,58),(168,128,96),(80,54,36)), "point"),
    ("devon-rex", "Devon Rex", ((178,162,180),(226,214,230),(134,118,140)), "solid"),
    ("manx", "Manx", ((166,152,140),(244,240,234),(108,94,82)), "tabby"),
    ("turkish-van", "Turkish Van", ((248,243,236),(253,251,248),(196,112,64)), "van"),
    ("savannah", "Savannah", ((218,188,134),(246,230,198),(82,60,36)), "spots"),
    ("himalayan", "Himalayan", ((244,236,224),(253,250,244),(88,62,46)), "point"),
    ("tonkinese", "Tonkinese", ((186,146,108),(234,208,178),(104,72,50)), "point"),
    ("balinese", "Balinese", ((242,232,212),(253,250,244),(92,64,46)), "point"),
    ("cornish-rex", "Cornish Rex", ((210,210,216),(242,242,246),(156,156,168)), "solid"),
    ("birman", "Birman", ((242,232,216),(253,251,248),(86,60,44)), "point"),
    ("ocicat", "Ocicat", ((208,168,116),(244,224,192),(104,70,40)), "spots"),
]

TOKEN = re.compile(r"\x1b\[0m|\x1b\[([0-9;]*)m(.)|(\s+)|([^\x1b\s])", re.S)
COLOUR = re.compile(r"(38|48);2;(\d+);(\d+);(\d+)")


def pattern_hit(pattern, row, col):
    if pattern == "spots":
        return (row, col) in {(1,12),(2,19),(3,11),(9,10),(9,21),(10,8),(10,14),(10,23),(11,11),(11,20),(11,25)}
    if pattern == "tabby":
        return col % 5 == 0 and row >= 8
    if pattern == "ticked":
        return (row + col) % 4 == 0 and row >= 8
    if pattern == "point":
        return row <= 2 or row >= 10
    if pattern == "van":
        return row <= 2 or col >= 26
    return False


def recolour_line(line, row, palette, pattern):
    base, light, dark = palette
    out, col = [], 0
    for match in TOKEN.finditer(line):
        if match.group(0) == "\x1b[0m":
            out.append(match.group(0)); continue
        code, char, spaces, plain = match.groups()
        if spaces or plain:
            text = spaces or plain
            out.append(text); col += len(text); continue
        if code in ("", "0"):
            out.append(match.group(0)); col += 1; continue
        def swap(m):
            rgb = tuple(int(m.group(i)) for i in (2, 3, 4))
            if rgb == ORIG_BASE:
                rgb = dark if pattern_hit(pattern, row, col) else base
            elif rgb == ORIG_LIGHT:
                rgb = light
            elif rgb in ORIG_SHADE:
                rgb = dark
            return f"{m.group(1)};2;{rgb[0]};{rgb[1]};{rgb[2]}"
        out.append(f"\x1b[{COLOUR.sub(swap, code)}m{char}"); col += 1
    return "".join(out)


def visible_width(line):
    return len(re.sub(r"\x1b\[[0-9;]*m", "", line))


def generate(slug, name, palette, pattern):
    dest = os.path.join(ROOT, "cats", slug)
    os.makedirs(dest, exist_ok=True)
    for frame in range(4):
        src = os.path.join(ROOT, "cats", TEMPLATE, f"frame_{frame}.ansi")
        with open(src, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        art = [recolour_line(line, row, palette, pattern) for row, line in enumerate(lines[:13])]
        art = [line + " " * (WIDTH - visible_width(line)) for line in art]
        content = "\n".join(art + ["", f"\x1b[38;2;128;213;212m{name.center(WIDTH)}\x1b[0m"]) + "\n"
        with open(os.path.join(dest, f"frame_{frame}.ansi"), "w", encoding="utf-8") as fh:
            fh.write(content)


def main():
    for breed in BREEDS:
        generate(*breed)
    print(f"Generated {len(BREEDS)} breeds from the {TEMPLATE} template")


if __name__ == "__main__":
    main()
