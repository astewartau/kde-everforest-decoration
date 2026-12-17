#!/usr/bin/env python3
"""Write Papirus-Everforest: Papirus-Dark recoloured to Everforest.

Usage: make_icons.py <folder>

Every colour in every icon is mapped, the way signal-desktop-everforest's
recolour.py maps Signal's stylesheets:

- Colours keep their lightness and take the hue of an Everforest accent,
  picked by hue band (`BANDS`), with their chroma capped at that accent's, so
  Papirus's bright colours come out in Everforest's muted ones.
- Greys keep their lightness and take a faint warm tint from Everforest's fg.
- Papirus's green folders (the set papirus-folders picks) get fixed colours,
  Everforest green with cream paper, and the file manager's blue icon takes
  the same greens.

Symbolic icons that follow the colour scheme (currentColor) are left alone.
"""

import math
import os
import re
import sys
from pathlib import Path

SOURCE = Path("/usr/share/icons/Papirus-Dark")
NAME = "Papirus-Everforest"

# Fixed colours for Papirus's green folders.
FOLDER = {
    "#87b158": "#a7c080",  # folder body: green
    "#60924b": "#83a067",  # folder back: darker green
    "#2f3e1f": "#2d353b",  # emblem on the folder: bg1
    "#e4e4e4": "#d3c6aa",  # paper: fg
    "#ffffff": "#fdf6e3",  # highlights: light bg0
}
FOLDER_ICON = re.compile(r"(folder|user)-green")
FILE_MANAGER = {"org.kde.dolphin.svg", "system-file-manager.svg"}
FILE_MANAGER_COLOURS = {"#127bdc": "#a7c080", "#1f6394": "#83a067", "#ffffff": "#d3c6aa"}

# Everforest Dark accents, and the OKLab hues (degrees, from the band's start)
# that go to each. Bands, not nearest hue: Everforest's green and aqua sit close
# together, and every UI green (Material's #4caf50 is at 144) should be green.
BANDS = [
    (335, "#e67e80"),  # red
    (33, "#e69875"),  # orange
    (65, "#dbbc7f"),  # yellow
    (112, "#a7c080"),  # green
    (165, "#83c092"),  # aqua: teals
    (200, "#7fbbb3"),  # blue
    (300, "#d699b6"),  # purple
]
GREY_CHROMA = 0.025  # below this a colour counts as grey
GREY_TINT = 0.012  # chroma given to greys, at fg's hue
FG = "#d3c6aa"

HEX = re.compile(r"(?<!url\()(?<![\w-])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])")


# --- colour maths (sRGB <-> OKLab) ------------------------------------------

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    c = max(0.0, c)
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgb_to_oklab(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def _linear_rgb(lab):
    L, a, b = lab
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def fits(lab):
    return all(-1e-4 <= v <= 1 + 1e-4 for v in _linear_rgb(lab))


def to_hex(lab):
    return "#" + "".join(f"{round(min(1.0, _gam(v)) * 255):02x}" for v in _linear_rgb(lab))


def lab_of(h):
    h = h.lstrip("#")
    return rgb_to_oklab([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def hue(lab):
    return math.atan2(lab[2], lab[1])


# --- the mapping ------------------------------------------------------------

BAND_LAB = sorted((start, lab_of(colour)) for start, colour in BANDS)
FG_HUE = hue(lab_of(FG))


def shift(L, chroma, h):
    """A colour at this lightness and hue, its chroma reduced to fit sRGB."""
    while True:
        out = (L, chroma * math.cos(h), chroma * math.sin(h))
        if fits(out) or chroma < 1e-3:
            return out
        chroma *= 0.95


def map_colour(h):
    lab = lab_of(h)
    chroma = math.hypot(lab[1], lab[2])
    if chroma < GREY_CHROMA:
        return to_hex(shift(lab[0], GREY_TINT * min(1, lab[0] / 0.3), FG_HUE))
    own = math.degrees(hue(lab)) % 360
    target = BAND_LAB[-1][1]  # below the first band's start: wraps to the last
    for start, accent in BAND_LAB:
        if own >= start:
            target = accent
    return to_hex(shift(lab[0], min(chroma, math.hypot(target[1], target[2])), hue(target)))


_cache = {}


def recolour(text, fixed):
    """Map every colour in an SVG; `fixed` holds colours set by hand."""
    def sub(m):
        h = m.group(1).lower()
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        h = "#" + h
        if h in fixed:
            return fixed[h]
        if h not in _cache:
            _cache[h] = map_colour(h)
        return _cache[h]
    return HEX.sub(sub, text)


# --- the theme --------------------------------------------------------------

def copy_tree(src, out):
    """Copy src to out with every SVG recoloured. Symlinks within a folder
    stay symlinks; ones that lead elsewhere (into Papirus) are followed."""
    out.mkdir(parents=True, exist_ok=True)
    count = 0
    for entry in sorted(os.scandir(src), key=lambda e: e.name):
        target = out / entry.name
        if entry.is_symlink():
            link = os.readlink(entry.path)
            if "/" not in link:
                target.symlink_to(link)
                continue
        path = Path(entry.path).resolve()
        if path.is_dir():
            count += copy_tree(path, target)
        elif path.suffix == ".svg":
            fixed = (FOLDER if FOLDER_ICON.search(path.name)
                     else FILE_MANAGER_COLOURS if path.name in FILE_MANAGER else {})
            target.write_text(recolour(path.read_text(errors="replace"), fixed))
            count += 1
    return count


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.split("\n\n")[1])
    out = Path(sys.argv[1])
    count = 0
    for entry in sorted(os.scandir(SOURCE), key=lambda e: e.name):
        if entry.is_dir():
            if entry.is_symlink() and "/" not in os.readlink(entry.path):
                (out / entry.name).parent.mkdir(parents=True, exist_ok=True)
                (out / entry.name).symlink_to(os.readlink(entry.path))
            else:
                count += copy_tree(Path(entry.path).resolve(), out / entry.name)
    index = (SOURCE / "index.theme").read_text()
    index = re.sub(r"^Name=.*$", f"Name={NAME}", index, count=1, flags=re.M)
    index = re.sub(r"^Comment=.*$", "Comment=Papirus-Dark in Everforest colours", index, count=1, flags=re.M)
    (out / "index.theme").write_text(index)
    print(f"{count} icons recoloured into {out}")


if __name__ == "__main__":
    main()
