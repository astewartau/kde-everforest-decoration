#!/usr/bin/env python3
"""Write Papirus-Everforest: Papirus-Dark with Everforest folders.

Usage: make_icons.py <folder>

The theme inherits Papirus-Dark and only overrides the icons it recolours:
every folder and user-place icon (in Papirus's green set, which papirus-folders
picks between) and the file manager's icon, which is Papirus blue.
"""

import re
import sys
from pathlib import Path

PAPIRUS = Path("/usr/share/icons/Papirus")
NAME = "Papirus-Everforest"

# Papirus green and blue to Everforest.
COLOURS = {
    "#87b158": "#a7c080",  # folder body: green
    "#60924b": "#83a067",  # folder back: darker green
    "#2f3e1f": "#2d353b",  # emblem on the folder: bg1
    "#e4e4e4": "#d3c6aa",  # paper: fg
    "#ffffff": "#fdf6e3",  # highlights: light bg0
    "#127bdc": "#a7c080",
    "#1f6394": "#83a067",
}
FOLDER = re.compile(r"(folder|user)-green")
APPS = ["org.kde.dolphin", "system-file-manager"]


def recolour(text):
    return re.sub("#[0-9a-fA-F]{6}", lambda m: COLOURS.get(m.group().lower(), m.group()), text)


def icons():
    """(size dir, context, name, source) for each icon to recolour."""
    for size in sorted(p for p in PAPIRUS.iterdir() if p.is_dir()):
        places = size / "places"
        if places.is_dir():
            for icon in sorted(places.iterdir()):
                real = icon.resolve()
                # Every name papirus-folders points at a green icon, plus the
                # green icons themselves under their own names.
                if FOLDER.search(real.name) and real.suffix == ".svg":
                    yield size.name, "places", icon.name, real
        for app in APPS:
            icon = size / "apps" / f"{app}.svg"
            if icon.exists():
                yield size.name, "apps", icon.name, icon.resolve()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.split("\n\n")[1])
    out = Path(sys.argv[1])
    dirs = set()
    for size, context, name, source in icons():
        target = out / size / context / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(recolour(source.read_text()))
        dirs.add(f"{size}/{context}")

    # Each directory needs the same size and scale as in Papirus's index.
    index = (PAPIRUS / "index.theme").read_text()
    sections = {m.group(1): m.group(0).strip()
                for m in re.finditer(r"^\[([^\]]+)\]\n(?:(?!\[).*\n?)*", index, re.M)}
    keep = sorted(d for d in dirs if d in sections)
    head = (f"[Icon Theme]\nName={NAME}\nComment=Papirus-Dark with Everforest folders\n"
            f"Inherits=Papirus-Dark,breeze-dark,hicolor\nDirectories={','.join(keep)}\n")
    (out / "index.theme").write_text(head + "\n" + "\n\n".join(sections[d] for d in keep) + "\n")


if __name__ == "__main__":
    main()
