# Everforest window decoration for KDE Plasma

An [Everforest](https://github.com/sainnhe/everforest) window decoration (title bars and borders) for KDE Plasma 6, with frosted glass on Wayland. It gives every window the title bar that [signal-desktop-everforest](https://github.com/astewartau/signal-desktop-everforest) and [claude-desktop-everforest](https://github.com/astewartau/claude-desktop-everforest) draw for themselves.

- **Glass title bar**: Everforest Dark Hard (`#272e33`), translucent, with KWin's blur behind it. Inactive windows take the dimmer `#1e2326`.
- **Round buttons**: 26px circles with thin line icons; they brighten on hover, and close turns Everforest red (`#e67e80`) with a dark cross.
- **Rounded top corners**, a 4px glass border with a hairline rim, and a soft shadow. Maximised windows lose the corners, rim and shadow.

It is an Aurorae theme, so it needs nothing compiled and installs for your user only.

## Requirements

- KDE Plasma 6 with the `aurorae` package (part of Plasma on Arch).
- `python3`.
- For the blur: a blur effect in KWin, either KWin's own Blur or the AUR package `kwin-effects-better-blur-dx`.

## Install

```bash
git clone https://github.com/astewartau/kde-everforest-decoration.git
cd kde-everforest-decoration
./everforest-decoration install
```

This builds the theme into `~/.local/share/aurorae/themes/Everforest`, switches KWin to it and reloads KWin; open windows change straight away. The decoration you had before is saved in `~/.local/state/kde-everforest-decoration/previous`. It also shows up as "Everforest Glass" in System Settings → Colours & Themes → Window Decorations.

## Uninstall

```bash
./everforest-decoration uninstall
```

This puts the previous decoration back and removes the theme.

## Customising

Everything is in `make_theme.py`: the colours, how see-through each frame is (`FRAMES`: tint, tint opacity, rim, shadow), the sizes (`TITLE`, `BUTTON`, `RADIUS`, `PAD` for the shadow), the button icons (`ICONS`) and their states (`STATES`, `CLOSE`). Edit it, then run `./everforest-decoration install` again.

Which buttons appear, and on which side, is KDE's setting (System Settings → Window Decorations → Configure Titlebar Buttons). The theme draws close, minimise, maximise/restore, on all desktops, keep above/below, shade and help; the window menu button shows the app's icon.

## How it works

Aurorae draws a decoration from SVG frames: `decoration.svg` holds the window frame, shadow included, as nine pieces that stretch to the window's size, in active, inactive and maximised versions, and each button has an SVG with one piece per state. `make_theme.py` writes these, with the layout in `Everforestrc`.

The frame's `mask` pieces cover the title bar and the 4px border. Aurorae hands that region to KWin as the area to blur behind the decoration, and both KWin's Blur and Better Blur DX honour it, so the decoration needs no window-class rules; the mask leaves out the window's contents, so translucent apps such as terminals are not blurred by it.

## Licence

MIT. The Everforest palette is by [sainnhe](https://github.com/sainnhe/everforest), also MIT.
