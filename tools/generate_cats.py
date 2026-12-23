#!/usr/bin/env python3
"""Generate catfetch pixel-cat frames (half-block ANSI, 32 cols x 15 lines).

Each breed is drawn on a 32x26 pixel grid (13 terminal rows of upper/lower
half blocks), followed by a blank line and the breed name centred in 32
columns -- exactly the geometry the existing cats/ frames use, except every
art row is padded to the full 32 columns so the right-hand panel and the
background-animation clear width never depend on the breed.

Frames: 0 idle, 1 ear twitch + tail lift, 2 blink, 3 yawn.
Run from the repo root:  python3 tools/generate_cats.py
Only the breeds listed below are (re)written; hand-drawn frames are untouched.
"""
import math
import os
import sys

W, H = 32, 26  # pixels; 13 terminal rows
NAME_COLOUR = (128, 213, 212)

# slug, display name, palette, pattern, ears, tail, build, fluffy
# palette: base, light (chest/muzzle), dark (pattern), point, eye, nose, outline
BREEDS = [
    ("british-shorthair", "British Shorthair",
     ((125, 140, 160), (178, 190, 206), (92, 108, 132), (92, 108, 132),
      (217, 140, 40), (150, 90, 100), (52, 62, 80)),
     "solid", "rounded", "thick", "chunky", False),
    ("scottish-fold", "Scottish Fold",
     ((170, 174, 182), (228, 230, 234), (104, 108, 118), (104, 108, 118),
      (214, 164, 52), (190, 110, 120), (66, 70, 82)),
     "tabby", "folded", "long", "chunky", False),
    ("bengal", "Bengal",
     ((205, 150, 80), (242, 216, 172), (88, 54, 24), (88, 54, 24),
      (74, 168, 92), (160, 84, 70), (58, 36, 16)),
     "rosette", "point", "ringed", "normal", False),
    ("ragdoll", "Ragdoll",
     ((238, 226, 205), (252, 248, 240), (150, 118, 92), (104, 79, 64),
      (84, 142, 222), (205, 130, 140), (96, 74, 58)),
     "mitted", "point", "plume", "normal", True),
    ("sphynx", "Sphynx",
     ((206, 164, 148), (228, 192, 176), (158, 118, 108), (158, 118, 108),
      (168, 196, 84), (190, 110, 110), (118, 84, 78)),
     "wrinkle", "large", "thin", "slender", False),
    ("russian-blue", "Russian Blue",
     ((104, 124, 150), (162, 182, 202), (74, 94, 120), (74, 94, 120),
      (58, 192, 112), (140, 96, 104), (46, 60, 82)),
     "solid", "point", "long", "slender", False),
    ("norwegian-forest", "Norwegian Forest",
     ((150, 114, 79), (236, 218, 190), (84, 59, 34), (84, 59, 34),
      (120, 178, 92), (176, 104, 96), (56, 40, 24)),
     "tabby", "tuft", "plume", "chunky", True),
    ("abyssinian", "Abyssinian",
     ((182, 106, 60), (232, 182, 132), (118, 64, 34), (118, 64, 34),
      (222, 166, 52), (150, 80, 66), (84, 46, 26)),
     "ticked", "point", "long", "slender", False),
    ("burmese", "Burmese",
     ((108, 72, 50), (152, 112, 82), (68, 44, 30), (68, 44, 30),
      (232, 178, 56), (120, 70, 62), (44, 28, 20)),
     "sepia", "rounded", "long", "normal", False),
    ("devon-rex", "Devon Rex",
     ((166, 150, 168), (218, 206, 222), (122, 106, 128), (122, 106, 128),
      (92, 190, 140), (196, 126, 138), (84, 70, 94)),
     "rex", "large", "thin", "slender", False),
    ("manx", "Manx",
     ((154, 140, 128), (240, 236, 230), (96, 82, 70), (96, 82, 70),
      (222, 164, 52), (196, 118, 124), (64, 54, 46)),
     "tabby", "rounded", "bob", "chunky", False),
    ("turkish-van", "Turkish Van",
     ((246, 241, 233), (252, 250, 246), (176, 95, 54), (176, 95, 54),
      (84, 142, 222), (222, 150, 158), (120, 84, 66)),
     "van", "point", "plume", "normal", True),
    ("savannah", "Savannah",
     ((206, 176, 122), (240, 222, 186), (70, 50, 30), (70, 50, 30),
      (196, 150, 62), (150, 92, 78), (52, 38, 24)),
     "spots", "large", "ringed", "slender", False),
    ("himalayan", "Himalayan",
     ((242, 234, 220), (252, 248, 240), (140, 108, 84), (80, 55, 40),
      (84, 142, 222), (205, 130, 140), (72, 50, 38)),
     "point", "small", "plume", "chunky", True),
    ("tonkinese", "Tonkinese",
     ((172, 132, 96), (226, 198, 166), (120, 88, 60), (94, 64, 44),
      (92, 202, 192), (166, 96, 84), (70, 48, 32)),
     "point", "point", "long", "slender", False),
    ("balinese", "Balinese",
     ((240, 228, 206), (252, 248, 240), (150, 118, 92), (84, 58, 42),
      (84, 142, 222), (205, 130, 140), (72, 50, 38)),
     "point", "point", "plume", "slender", True),
    ("cornish-rex", "Cornish Rex",
     ((202, 202, 208), (238, 238, 242), (146, 146, 158), (146, 146, 158),
      (222, 176, 64), (216, 140, 150), (96, 96, 110)),
     "rex", "large", "thin", "slender", False),
    ("birman", "Birman",
     ((240, 230, 212), (252, 250, 246), (148, 116, 90), (78, 54, 40),
      (84, 142, 222), (205, 130, 140), (70, 48, 36)),
     "mitted", "point", "plume", "normal", True),
    ("ocicat", "Ocicat",
     ((196, 156, 106), (238, 216, 182), (92, 62, 36), (92, 62, 36),
      (140, 186, 84), (166, 96, 84), (64, 42, 26)),
     "spots", "point", "ringed", "normal", False),
]


def shade(colour, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in colour)


class Canvas:
    def __init__(self):
        self.px = {}

    def set(self, x, y, colour):
        if 0 <= x < W and 0 <= y < H:
            self.px[(x, y)] = colour

    def ellipse(self, cx, cy, rx, ry, colour):
        for y in range(H):
            for x in range(W):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.set(x, y, colour)

    def polygon(self, points, colour):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            for x in range(min(xs), max(xs) + 1):
                inside, j = False, len(points) - 1
                for i in range(len(points)):
                    xi, yi = points[i]
                    xj, yj = points[j]
                    if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                        inside = not inside
                    j = i
                if inside:
                    self.set(x, y, colour)

    def rect(self, x0, y0, x1, y1, colour):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, colour)

    def outline(self, colour):
        edge = [(x, y) for (x, y) in self.px
                if any((x + dx, y + dy) not in self.px
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in edge:
            self.px[(x, y)] = colour


def draw(breed, frame):
    slug, _name, pal, pattern, ears, tail, build, fluffy = breed
    base, light, dark, point, eye, nose, outline = pal
    c = Canvas()
    body_rx = {"chunky": 9.5, "normal": 8.5, "slender": 7.0}[build]
    head_rx = body_rx - 1.0 + (1.0 if fluffy else 0)
    cx = 15.5
    tail_lift = 1 if frame == 1 else 0
    tail_sway = -1 if frame == 3 else 0

    # --- tail (behind body, curling up the right side) ---
    tail_colour = point if pattern in ("point", "mitted", "van") else base
    if tail == "bob":  # Manx: a stub, no tail up the side
        c.ellipse(cx + body_rx + 0.5, 23, 1.6, 1.6, dark)
    elif tail == "plume":
        for t in range(15):
            y = 24 - t
            x = cx + body_rx + 1.5 + math.sin(t / 4.5) * 1.6 + tail_sway
            c.ellipse(x, y - tail_lift * (t // 8), 2.0, 2.0, tail_colour)
    elif tail == "thin":
        for t in range(16):
            y = 24 - t
            x = cx + body_rx + 2.2 + math.sin(t / 3.5) * 1.8 + tail_sway
            c.ellipse(x, y - tail_lift * (t // 8), 1.1, 1.4,
                      dark if t > 13 else tail_colour)
    else:  # long / thick / ringed
        width = 2.2 if tail == "thick" else 1.7
        for t in range(15):
            y = 24 - t
            x = cx + body_rx + 1.8 + math.sin(t / 4.0) * 1.5 + tail_sway
            colour = tail_colour
            if tail == "ringed" and (t // 2) % 2 == 0:
                colour = dark
            if pattern == "tabby" and t % 4 == 0:
                colour = dark
            c.ellipse(x, y - tail_lift * (t // 8), width, 1.8, colour)

    # --- ears ---
    ear_colour = point if pattern in ("point", "mitted", "van", "sepia") else base
    inner = shade(nose, 1.25)
    twitch = 1 if frame == 1 else 0  # right ear tip dips on frame 1
    for side in (-1, 1):
        ex = cx + side * (head_rx - 1.5)
        dip = twitch if side == 1 else 0
        if ears == "folded":  # Scottish Fold: caps folded forward/down
            c.polygon([(int(ex - 3), 5), (int(ex + 3), 5),
                       (int(ex + side * 2), 8), (int(ex - side * 2), 8)], dark)
            c.ellipse(ex, 6.5, 1.6, 1.0, inner)
        elif ears == "large":  # Sphynx / Savannah / Rex breeds
            c.polygon([(int(ex - 3), 6), (int(ex + 3), 6),
                       (int(ex + side * 2), 0 + dip)], ear_colour)
            c.polygon([(int(ex - 1), 5), (int(ex + 1), 5),
                       (int(ex + side * 1), 2 + dip)], inner)
        elif ears == "small":  # Himalayan
            c.polygon([(int(ex - 2), 6), (int(ex + 2), 6),
                       (int(ex + side * 1), 3 + dip)], ear_colour)
        elif ears == "rounded":  # British / Burmese / Manx
            c.ellipse(ex, 4.5 + dip * 0.5, 2.6, 2.4, ear_colour)
            c.ellipse(ex, 5, 1.3, 1.2, inner)
        else:  # point / tuft
            c.polygon([(int(ex - 3), 7), (int(ex + 3), 7),
                       (int(ex + side * 2), 1 + dip)], ear_colour)
            c.polygon([(int(ex - 1), 6), (int(ex + 1), 6),
                       (int(ex + side * 1), 3 + dip)], inner)
            if ears == "tuft":  # Norwegian Forest ear tufts
                c.set(int(ex + side * 2), 0 + dip, dark)
                c.set(int(ex + side * 3), 0 + dip, dark)

    # --- head and body ---
    c.ellipse(cx, 18, body_rx, 7.5, base)          # body
    c.ellipse(cx, 24, body_rx + 1.5, 2.2, base)    # sitting base / haunches
    if fluffy:  # cheek ruff
        c.ellipse(cx, 10, head_rx + 1.2, 5.6, base)
    c.ellipse(cx, 9, head_rx, 5.8, base)           # head
    c.ellipse(cx, 19, body_rx - 3.4, 5.6, light)   # chest / belly
    c.ellipse(cx, 12, 3.4, 2.2, light)             # muzzle

    # --- coat pattern ---
    if pattern in ("point", "mitted"):
        c.ellipse(cx, 10.5, 4.6, 3.8, point)       # face mask
        c.ellipse(cx, 12.4, 2.2, 1.4, shade(point, 1.25))
    elif pattern == "van":  # colour only on cap, ears and tail
        c.ellipse(cx, 5.5, head_rx - 1, 2.6, dark)
        c.ellipse(cx - body_rx + 2.5, 19, 2.0, 2.8, dark)  # flank spot
    elif pattern == "sepia":
        c.ellipse(cx, 10.5, 4.2, 3.4, shade(point, 1.35))
    elif pattern == "tabby":
        for dx in (-4, -2, 0, 2, 4):               # forehead stripes
            c.rect(int(cx + dx), 4, int(cx + dx), 6, dark)
        for side in (-1, 1):                       # body stripes
            for i, y in enumerate(range(15, 24, 3)):
                c.rect(int(cx + side * (body_rx - 2 - (i % 2))), y,
                       int(cx + side * (body_rx - 1)), y, dark)
    elif pattern in ("spots", "rosette"):
        spots = [(-6, 6), (6, 6), (-7, 16), (7, 15), (-5, 20), (5, 21), (-3, 18), (3, 22), (-2, 23),
                 (-8, 20), (8, 19), (-4, 14), (4, 13), (0, 5)]
        for dx, y in spots:
            if abs(dx) < body_rx:
                c.ellipse(cx + dx, y, 1.3, 1.1, dark)
                if pattern == "rosette":
                    c.set(int(cx + dx), y, light)
        for dx in (-2, 0, 2):
            c.set(int(cx + dx), 4, dark)
    elif pattern == "ticked":  # Abyssinian agouti speckle
        for y in range(4, 25):
            for x in range(W):
                if (x, y) in c.px and c.px[(x, y)] == base and (x * 7 + y * 13) % 5 == 0:
                    c.px[(x, y)] = dark
        c.rect(int(cx - 1), 23, int(cx + 1), 23, dark)
    elif pattern == "rex":  # wavy coat: alternating light/dark ripples
        for y in range(4, 25):
            for x in range(W):
                if (x, y) in c.px and c.px[(x, y)] == base and (x + y) % 4 == 0:
                    c.px[(x, y)] = shade(base, 0.82)
    elif pattern == "wrinkle":  # Sphynx forehead / neck wrinkles
        for y in (5, 7):
            c.rect(int(cx - 3), y, int(cx + 3), y, dark)
        c.rect(int(cx - 4), 15, int(cx + 4), 15, dark)
        c.rect(int(cx - 3), 17, int(cx + 3), 17, dark)

    # side shading for depth on plain coats
    if pattern in ("solid", "sepia"):
        for (x, y), colour in list(c.px.items()):
            if colour == base and x > cx + body_rx - 3:
                c.px[(x, y)] = shade(base, 0.88)

    # --- front legs and paws ---
    paw = light if pattern in ("mitted", "van") else (
        point if pattern == "point" else shade(base, 0.92))
    for side in (-1, 1):
        c.rect(int(cx + side * 3 - 1), 20, int(cx + side * 3 + 1), 24, paw)
        c.ellipse(cx + side * 3, 24.6, 2.0, 1.2, paw)
        for dx in (-1, 1):  # toe separations
            c.set(int(cx + side * 3 + dx), 25, outline)

    c.outline(outline)

    # --- face (after outline so it stays crisp) ---
    eye_y = 9
    for side in (-1, 1):
        ex = int(cx + side * 3.5)
        colour = eye
        if slug == "turkish-van" and side == 1:
            colour = (222, 164, 52)  # odd-eyed: blue + amber
        if frame == 2:  # blink
            c.rect(ex - 1, eye_y, ex + 1, eye_y, outline)
        else:
            c.rect(ex, eye_y - 1, ex, eye_y + 1, colour)
            c.set(ex, eye_y, outline)  # vertical pupil
            c.set(ex + (1 if side < 0 else -1), eye_y - 1, colour)
    c.set(int(cx), 12, nose)
    c.set(int(cx) - 1, 12, nose)
    if frame == 3:  # yawn
        c.ellipse(cx - 0.5, 14, 1.6, 1.3, (92, 40, 48))
        c.ellipse(cx - 0.5, 14.8, 1.0, 0.7, (222, 120, 138))
    else:
        c.set(int(cx) - 1, 13, shade(outline, 1.6))
    return c


def to_ansi(canvas, name):
    lines = []
    for row in range(13):
        parts = []
        for x in range(W):
            top = canvas.px.get((x, row * 2))
            bottom = canvas.px.get((x, row * 2 + 1))
            if top is None and bottom is None:
                parts.append(" ")
            elif bottom is None:
                parts.append(f"\x1b[38;2;{top[0]};{top[1]};{top[2]}m▀\x1b[0m")
            elif top is None:
                parts.append(f"\x1b[38;2;{bottom[0]};{bottom[1]};{bottom[2]}m▄\x1b[0m")
            elif top == bottom:
                parts.append(f"\x1b[38;2;{top[0]};{top[1]};{top[2]}m█\x1b[0m")
            else:
                parts.append(
                    f"\x1b[38;2;{top[0]};{top[1]};{top[2]}"
                    f";48;2;{bottom[0]};{bottom[1]};{bottom[2]}m▀\x1b[0m")
        lines.append("".join(parts).rstrip())
        # pad to exactly 32 visible columns
        visible = sum(1 for ch in lines[-1] if ch in " ▀▄█")
        lines[-1] += " " * (W - visible)
    left = (W - len(name)) // 2
    centred = " " * left + name + " " * (W - len(name) - left)
    r, g, b = NAME_COLOUR
    lines += ["", f"\x1b[38;2;{r};{g};{b}m{centred}\x1b[0m"]
    return "\n".join(lines) + "\n"


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    cats = os.path.normpath(os.path.join(root, "cats"))
    for breed in BREEDS:
        out = os.path.join(cats, breed[0])
        os.makedirs(out, exist_ok=True)
        for frame in range(4):
            path = os.path.join(out, f"frame_{frame}.ansi")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(to_ansi(draw(breed, frame), breed[1]))
        print(f"{breed[0]}: 4 frames")
    print(f"{len(BREEDS)} breeds written to {cats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
