# ubton-desktop

The Ubton OS desktop: IceWM session, tint2 panel, rofi launcher, PCManFM file
manager, LightDM greeter, Plymouth boot theme, GRUB theme, wallpapers and
first-run experience.

Ubton targets machines with **1 GB of RAM and a spinning disk**. Every choice
here is made to keep idle memory low and the first paint fast:

| Component | Choice | Why |
| --- | --- | --- |
| Window manager | IceWM | ~10 MB RSS, keyboard-first, no compositor |
| Panel | tint2 | ~12 MB RSS, taskbar, tray, clock |
| Launcher | rofi | Instant keyboard launcher |
| File manager | PCManFM | GTK3, light, handles removable media |
| Session | LightDM + GTK greeter | Reliable, themeable, no GNOME stack |
| Boot | Plymouth `two-step` | Simple, no animation frames to decode |
| Wallpaper | static JPEG | No slideshow daemon |

The package also installs the Ubton identity: logo, wallpapers, Plymouth
theme, GRUB theme, the browser start page and the first-run welcome window.

## Layout

```
debian/                  Debian packaging (debhelper 13)
files/                   Files installed into the root filesystem
  etc/skel/              Default user configuration
  etc/lightdm/           Greeter configuration
  usr/bin/               Session and helper commands
  usr/lib/ubton/         Internal session scripts
  usr/share/icewm/       Window manager defaults and theme
  usr/share/ubton/       Branding, start page, shared assets
  usr/share/plymouth/    Boot splash theme
  boot/grub/themes/      GRUB theme
assets/                  Source artwork used by the build
tools/generate-assets.py Reproducible asset generator (Pillow)
```

## Build the package

```sh
sudo apt install debhelper devscripts
dpkg-buildpackage -b -us -uc
```

The build is also driven by `ubton-packages/scripts/build-debs.sh` from the
ISO pipeline, which pins the version and copies the result into the local
package repository.

## Preview the artwork

```sh
python3 tools/generate-assets.py
xdg-open assets/wallpapers/ubton-wallpaper-1920x1080.jpg
```

The full session is tested in QEMU by `ubton-build/scripts/test-iso.sh`, which
boots the ISO with 1 GB of RAM and captures a screenshot.

## Keyboard shortcuts

| Shortcut | Action |
| --- | --- |
| `Super+Space` | Application launcher (rofi) |
| `Super+Return` | Terminal |
| `Super+E` | File manager |
| `Super+B` | Firefox |
| `Super+I` | Install Ubton |
| `Super+L` | Lock screen |
| `Print` | Screenshot to `~/Pictures/Screenshots` |
| `Super+Q` | Close window |
| `Super+F` | Maximize / restore |
| `Alt+Tab` | Switch windows |

## Design

- Ink `#10231F`, teal `#0F8B78`, sand `#F4EFE6`, amber `#E8A33D`.
- Inter for UI, DejaVu Sans Mono for the terminal.
- Arc-Dark controls, Papirus-Dark icons.
- Wallpapers are generated from the same source as the logo, so the identity
  stays consistent from GRUB to the login screen to the desktop.

## Regenerating artwork

```sh
python3 tools/generate-assets.py
```

Requires Pillow. The generator is deterministic: running it twice produces
byte-identical files apart from JPEG encoder timestamps.

## Licence

Code is MIT. Artwork and the Ubton name/logo are CC BY-SA 4.0; see
`LICENSE` and `TRADEMARK.md`.
