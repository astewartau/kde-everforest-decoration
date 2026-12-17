# Everforest window decoration for KDE Plasma

An [Everforest](https://github.com/sainnhe/everforest) window decoration (title bars and borders), app colours and icons for KDE Plasma 6, with frosted glass on Wayland. It gives every window the title bar that [signal-desktop-everforest](https://github.com/astewartau/signal-desktop-everforest) and [claude-desktop-everforest](https://github.com/astewartau/claude-desktop-everforest) draw for themselves.

- **Glass title bar**: Everforest Dark Hard (`#272e33`), translucent, with KWin's blur behind it. Inactive windows take the dimmer `#1e2326`.
- **Round buttons**: 26px circles with thin line icons; they brighten on hover, and close turns Everforest red (`#e67e80`) with a dark cross.
- **Rounded top corners**, a 4px glass border with a hairline rim, and a soft shadow. Maximised windows lose the corners, rim and shadow.
- **Glass inside apps**: an "Everforest Glass" colour scheme for all KDE and Qt apps, and settings for the Darkly app style that make toolbars, menus, tab bars and Dolphin's sidebar and file view see-through and blurred. Toolbars take the title bar's tint, so the two read as one pane.
- **Everforest icons**: Papirus-Everforest, the whole of Papirus-Dark recoloured. Each colour keeps its lightness and takes an Everforest accent's hue at Everforest's softer saturation, so app, file and tray icons stay recognisable but sit in the palette. Folders are Everforest green with cream paper.

The decoration is an Aurorae theme, so it needs nothing compiled; everything installs for your user only.

## Requirements

- KDE Plasma 6 with the `aurorae` package (part of Plasma on Arch).
- For glass inside apps: the [Darkly](https://github.com/Bali10050/Darkly) app style (AUR `darkly-bin`), chosen in System Settings → Colours & Themes → Application Style. Without it you still get the colours.
- For the icons: the `papirus-icon-theme` package.
- `python3`.
- For the blur: a blur effect in KWin, either KWin's own Blur or the AUR package `kwin-effects-better-blur-dx`.

## Install

```bash
git clone https://github.com/astewartau/kde-everforest-decoration.git
cd kde-everforest-decoration
./everforest-decoration install
```

This builds the decoration into `~/.local/share/aurorae/themes/Everforest` and switches KWin to it, applies the Everforest Glass colour scheme, and sets Darkly's transparency (in `~/.config/darklyrc`), and builds and applies the icon theme in `~/.local/share/icons/Papirus-Everforest`. The decoration and colours change straight away; restart apps to see the transparency and icons. Your previous decoration, colour scheme, Darkly values and icon theme are saved in `~/.local/state/kde-everforest-decoration/previous`. Both also show up as "Everforest Glass" in System Settings (Window Decorations, Colours).

## Uninstall

```bash
./everforest-decoration uninstall
```

This puts the previous decoration, colour scheme, Darkly settings and icon theme back and removes what it installed.

## Customising

The decoration is in `make_theme.py`: the colours, how see-through each frame is (`FRAMES`: tint, tint opacity, rim, shadow), the sizes (`TITLE`, `BUTTON`, `RADIUS`, `PAD` for the shadow), the button icons (`ICONS`) and their states (`STATES`, `CLOSE`). The icons are in `make_icons.py`: `BANDS` says which hues go to which Everforest accent, `GREY_TINT` how warm greys turn, and `FOLDER` sets the folder colours. Rerun install after a Papirus update to pick up its new icons. The app colours are in `EverforestGlass.colors`, and how see-through Darkly makes each part is `DARKLY` at the top of `everforest-decoration` (percent opacity). Edit them, then run `./everforest-decoration install` again.

Which buttons appear, and on which side, is KDE's setting (System Settings → Window Decorations → Configure Titlebar Buttons). The theme draws close, minimise, maximise/restore, on all desktops, keep above/below, shade and help; the window menu button shows the app's icon.

## How it works

Aurorae draws a decoration from SVG frames: `decoration.svg` holds the window frame, shadow included, as nine pieces that stretch to the window's size, in active, inactive and maximised versions, and each button has an SVG with one piece per state. `make_theme.py` writes these, with the layout in `Everforestrc`.

The frame's `mask` pieces cover the title bar and the 4px border. Aurorae hands that region to KWin as the area to blur behind the decoration, and both KWin's Blur and Better Blur DX honour it, so the decoration needs no window-class rules; the mask leaves out the window's contents, so translucent apps such as terminals are not blurred by it.

Inside apps, the colour scheme sets every colour KDE and Qt apps draw with. Darkly paints the parts named in `DARKLY` with partial opacity and asks KWin to blur behind them. The scheme's alternate-row, button and selection colours are partly transparent too (the fourth number), so row stripes, column headers and highlighted items stay glass instead of solid bars; the button and selection colours are picked to look as before on solid windows. Dolphin's status chip uses the window colour, which has to stay solid. Apps paint their main content themselves, so only Dolphin's file view goes see-through; elsewhere the content stays solid. GTK apps follow their own theme, and Electron apps need patches such as signal-desktop-everforest.

## Licence

MIT. The Everforest palette is by [sainnhe](https://github.com/sainnhe/everforest), also MIT.
