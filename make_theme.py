#!/usr/bin/env python3
"""Write the Everforest Aurorae window decoration into a theme folder.

Usage: make_theme.py <folder>

Aurorae reads a theme as SVG frames: decoration.svg holds the window frame
(title bar, borders and the shadow around them) as nine-piece frames, and one
SVG per title bar button holds that button's states. The "mask" frame marks the
part of the frame that KWin blurs.
"""

import sys
from pathlib import Path

NAME = "Everforest"

# Everforest Dark Hard.
BG = (39, 46, 51)  # bg0 #272e33
BG_DIM = (30, 35, 38)  # bg_dim #1e2326
FG = (211, 198, 170)  # fg #d3c6aa
GREY0 = "#7a8478"
GREY1 = "#859289"
GREY2 = "#9da9a0"
RED = "#e67e80"
ON_RED = "#2d353b"

PAD = 24  # room for the shadow around the window
TITLE = 36  # title bar height: 5 + 26px buttons + 5
SIDE = 12  # frame margin at the sides and bottom, wide enough for the corners
BORDER = 4  # side and bottom borders: Aurorae's narrowest at the Normal border size
RADIUS = 10  # top corners
BUTTON = 26
TILE = 8  # length of the stretched edge pieces

# (tint, tint alpha, rim alpha, shadow alpha) per frame.
FRAMES = {
    "decoration": (BG, 0.72, 0.14, 0.34),
    "decoration-inactive": (BG_DIM, 0.66, 0.08, 0.22),
    "decoration-maximized": (BG, 0.80, 0.0, 0.0),
    "decoration-maximized-inactive": (BG_DIM, 0.72, 0.0, 0.0),
}


def rgba(c, a):
    return f'fill="rgb({c[0]},{c[1]},{c[2]})" fill-opacity="{a:g}"'


def box(w, h):
    """An invisible rect that fixes the element's size."""
    return f'<rect width="{w}" height="{h}" fill="#000" fill-opacity="0"/>'


class Frame:
    """One nine-piece frame, drawn as its top-left, top, left, centre,
    bottom-left and bottom pieces; the right side mirrors the left."""

    def __init__(self, prefix, tint, tint_a, rim_a, shadow_a, radius, mask=False):
        self.p = prefix
        self.tint = tint
        self.tint_a = tint_a
        self.rim_a = rim_a
        self.sh = shadow_a
        self.r = radius
        self.mask = mask
        self.n = 0

    def gid(self):
        self.n += 1
        return f"{self.p}-g{self.n}"

    def fade(self, x1, y1, x2, y2):
        """Linear shadow fading from (x1, y1) to (x2, y2)."""
        i = self.gid()
        stops = self.stops(0)
        return (f'<defs><linearGradient id="{i}" gradientUnits="userSpaceOnUse" '
                f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stops}</linearGradient></defs>', i)

    def stops(self, start):
        """Fade from the window edge at `start`; nothing inside it, which a
        radial shadow leaves to the window's rounded corner."""
        a = self.sh
        rest = 1 - start
        pts = [(0, a), (0.25, a * 0.5), (0.6, a * 0.14), (1, 0)]
        inside = (f'<stop offset="0" stop-color="#000" stop-opacity="0"/>'
                  f'<stop offset="{max(start - 0.001, 0):.4f}" stop-color="#000" stop-opacity="0"/>'
                  if start else "")
        return inside + "".join(f'<stop offset="{start + rest * o:.4f}" stop-color="#000" stop-opacity="{v:.4f}"/>'
                       for o, v in pts)

    def radial(self, cx, cy, inner):
        i = self.gid()
        r = inner + PAD
        return (f'<defs><radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" '
                f'r="{r}" fx="{cx}" fy="{cy}">{self.stops(inner / r)}</radialGradient></defs>', i)

    def shadow_rect(self, x, y, w, h, grad):
        if self.mask or not self.sh:
            return ""
        defs, i = grad
        return f'{defs}<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#{i})"/>'

    def fill(self):
        return 'fill="#000"' if self.mask else rgba(self.tint, self.tint_a)

    def rim(self):
        return "" if self.mask or not self.rim_a else rgba(FG, self.rim_a)

    # Pieces, in their own coordinates.
    def topleft(self):
        w, h, r = PAD + SIDE, PAD + TITLE, self.r
        out = [box(w, h)]
        if r:
            out.append(self.shadow_rect(0, 0, PAD + r, PAD + r, self.radial(PAD + r, PAD + r, r)))
        else:
            out.append(self.shadow_rect(0, 0, PAD, PAD, self.radial(PAD, PAD, 0)))
        out.append(self.shadow_rect(0, PAD + r, PAD, h - PAD - r, self.fade(PAD, 0, 0, 0)))
        out.append(self.shadow_rect(PAD + r, 0, w - PAD - r, PAD, self.fade(0, PAD, 0, 0)))
        shape = (f"M{PAD},{h} V{PAD + r} A{r},{r} 0 0 1 {PAD + r},{PAD} H{w} V{h} Z" if r
                 else f"M{PAD},{PAD} H{w} V{h} H{PAD} Z")
        out.append(f'<path d="{shape}" {self.fill()}/>')
        # The rim is filled, not stroked: a stroke's caps would grow the
        # piece's bounds past its edges, and KSvg would shrink it to fit.
        if self.rim():
            out.append(f'<path d="M{PAD},{h} V{PAD + r} A{r},{r} 0 0 1 {PAD + r},{PAD} H{w} V{PAD + 1} '
                       f'H{PAD + r} A{r - 1},{r - 1} 0 0 0 {PAD + 1},{PAD + r} V{h} Z" {self.rim()}/>')
        return w, h, out

    def top(self):
        w, h = TILE, PAD + TITLE
        out = [box(w, h), self.shadow_rect(0, 0, w, PAD, self.fade(0, PAD, 0, 0)),
               f'<rect x="0" y="{PAD}" width="{w}" height="{TITLE}" {self.fill()}/>']
        if self.rim():
            out.append(f'<rect x="0" y="{PAD}" width="{w}" height="1" {self.rim()}/>')
        return w, h, out

    def left(self):
        w, h = PAD + SIDE, TILE
        out = [box(w, h), self.shadow_rect(0, 0, PAD, h, self.fade(PAD, 0, 0, 0)),
               f'<rect x="{PAD}" y="0" width="{BORDER}" height="{h}" {self.fill()}/>']
        if self.rim():
            out.append(f'<rect x="{PAD}" y="0" width="1" height="{h}" {self.rim()}/>')
        return w, h, out

    def center(self):
        return TILE, TILE, [box(TILE, TILE)]

    def bottomleft(self):
        w, h = PAD + SIDE, SIDE + PAD
        out = [box(w, h),
               self.shadow_rect(0, SIDE, PAD, PAD, self.radial(PAD, SIDE, 0)),
               self.shadow_rect(0, 0, PAD, SIDE, self.fade(PAD, 0, 0, 0)),
               self.shadow_rect(PAD, SIDE, SIDE, PAD, self.fade(0, SIDE, 0, SIDE + PAD)),
               f'<path d="M{PAD},0 H{PAD + BORDER} V{SIDE - BORDER} H{w} V{SIDE} H{PAD} Z" {self.fill()}/>']
        if self.rim():
            out.append(f'<path d="M{PAD},0 H{PAD + 1} V{SIDE - 1} H{w} V{SIDE} H{PAD} Z" {self.rim()}/>')
        return w, h, out

    def bottom(self):
        w, h = TILE, SIDE + PAD
        out = [box(w, h), self.shadow_rect(0, SIDE, w, PAD, self.fade(0, SIDE, 0, SIDE + PAD)),
               f'<rect x="0" y="{SIDE - BORDER}" width="{w}" height="{BORDER}" {self.fill()}/>']
        if self.rim():
            out.append(f'<rect x="0" y="{SIDE - 1}" width="{w}" height="1" {self.rim()}/>')
        return w, h, out

    def svg(self, y0):
        """All nine pieces, laid out in a row starting at height y0."""
        pieces = [("topleft", self.topleft, False), ("top", self.top, False),
                  ("topright", self.topleft, True), ("left", self.left, False),
                  ("center", self.center, False), ("right", self.left, True),
                  ("bottomleft", self.bottomleft, False), ("bottom", self.bottom, False),
                  ("bottomright", self.bottomleft, True)]
        x, out, tallest = 0, [], 0
        for name, draw, mirror in pieces:
            w, h, body = draw()
            inner = "".join(body)
            if mirror:
                inner = f'<g transform="translate({w},0) scale(-1,1)">{inner}</g>'
            out.append(f'<g id="{self.p}-{name}" transform="translate({x},{y0})">{inner}</g>')
            x += w + 10
            tallest = max(tallest, h)
        return "\n".join(out), x, tallest + 10


def decoration_svg():
    frames = [Frame(p, *v, radius=0 if "maximized" in p else RADIUS) for p, v in FRAMES.items()]
    frames.append(Frame("mask", BG, 1, 0, 0, RADIUS, mask=True))
    y, width, parts = 0, 0, []
    for f in frames:
        body, w, h = f.svg(y)
        parts.append(body)
        width = max(width, w)
        y += h
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{y}">\n'
            + "\n".join(parts) + "\n</svg>\n")


# Icons on a 16px grid, drawn at 14px in the middle of the 26px button,
# the same as the title bars of signal-desktop-themes and claude-desktop-themes.
ICONS = {
    "close": "<path d='M4 4l8 8M12 4l-8 8'/>",
    "minimize": "<path d='M3 8h10'/>",
    "maximize": "<rect x='3.5' y='3.5' width='9' height='9' rx='1.5'/>",
    "restore": "<path d='M6 3.5h5a1.5 1.5 0 0 1 1.5 1.5v5'/><rect x='3.5' y='6' width='6.5' height='6.5' rx='1.5'/>",
    "alldesktops": "<circle cx='8' cy='8' r='2.5'/>",
    "keepabove": "<path d='M4.5 9.5L8 6l3.5 3.5'/>",
    "keepbelow": "<path d='M4.5 6.5L8 10l3.5-3.5'/>",
    "shade": "<path d='M3 4.5h10M4.5 10L8 6.5l3.5 3.5'/>",
    "help": "<path d='M6 6.2a2 2 0 1 1 2.8 1.8c-.5.3-.8.7-.8 1.3v.4M8 12.2v.1'/>",
}

# state: (fill, fill alpha, icon colour, icon alpha)
STATES = {
    "active": (FG, 0.10, GREY2, 1),
    "hover": (FG, 0.20, "#d3c6aa", 1),
    "pressed": (FG, 0.28, "#d3c6aa", 1),
    "deactivated": (FG, 0.05, GREY0, 0.6),
    "inactive": (FG, 0.06, GREY1, 0.8),
    "hover-inactive": (FG, 0.16, "#d3c6aa", 1),
    "pressed-inactive": (FG, 0.24, "#d3c6aa", 1),
    "deactivated-inactive": (FG, 0.04, GREY0, 0.5),
}
CLOSE = {
    "hover": (RED, 1, ON_RED, 1),
    "pressed": ("#d36c6e", 1, ON_RED, 1),
    "hover-inactive": (RED, 1, ON_RED, 1),
    "pressed-inactive": ("#d36c6e", 1, ON_RED, 1),
}


def paint(c):
    return f"rgb({c[0]},{c[1]},{c[2]})" if isinstance(c, tuple) else c


def button_svg(name):
    out, x = [], 0
    for state, look in STATES.items():
        if name == "close":
            look = CLOSE.get(state, look)
        fill, fa, ink, ia = look
        s = BUTTON / 2
        out.append(
            f'<g id="{state}-center" transform="translate({x},0)">{box(BUTTON, BUTTON)}'
            f'<circle cx="{s}" cy="{s}" r="{s}" fill="{paint(fill)}" fill-opacity="{fa}"/>'
            f'<g transform="translate(6,6) scale(0.875)" fill="none" stroke="{ink}" stroke-opacity="{ia}" '
            f'stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g></g>')
        x += BUTTON + 4
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x}" height="{BUTTON}">\n'
            + "\n".join(out) + "\n</svg>\n")


METADATA = f"""[Desktop Entry]
Name=Everforest Glass
Comment=Everforest Dark Hard, frosted glass, round buttons
X-KDE-PluginInfo-Name={NAME}
X-KDE-PluginInfo-Author=Ashley Stewart
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-License=MIT
X-KDE-PluginInfo-Category=
X-KDE-PluginInfo-Depends=
X-KDE-PluginInfo-EnabledByDefault=true
"""

RC = f"""[General]
ActiveTextColor={FG[0]},{FG[1]},{FG[2]}
InactiveTextColor=133,146,137
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=150
UseTextShadow=false
Shadow=true

[Layout]
BorderLeft={BORDER}
BorderRight={BORDER}
BorderBottom={BORDER}
BorderLeftMaximized=0
BorderRightMaximized=0
BorderBottomMaximized=0
TitleEdgeTop=5
TitleEdgeBottom=5
TitleEdgeLeft=10
TitleEdgeRight=10
TitleEdgeTopMaximized=5
TitleEdgeBottomMaximized=5
TitleEdgeLeftMaximized=10
TitleEdgeRightMaximized=10
TitleBorderLeft=10
TitleBorderRight=10
TitleHeight={BUTTON}
ButtonWidth={BUTTON}
ButtonHeight={BUTTON}
ButtonSpacing=6
ButtonMarginTop=0
ButtonMarginTopMaximized=0
ExplicitButtonSpacer=10
PaddingTop={PAD}
PaddingBottom={PAD}
PaddingLeft={PAD}
PaddingRight={PAD}
"""


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__.split("\n\n")[1])
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    (out / "metadata.desktop").write_text(METADATA)
    (out / f"{NAME}rc").write_text(RC)
    (out / "decoration.svg").write_text(decoration_svg())
    for name in ICONS:
        (out / f"{name}.svg").write_text(button_svg(name))


if __name__ == "__main__":
    main()
