#!/usr/bin/env python3
"""Generate Ubton OS visual assets reproducibly.

Requires Pillow. Run from the repository root:
    python3 tools/generate-assets.py
"""
from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FILES = ROOT / "files"
ASSETS = ROOT / "assets"

INK = (16, 35, 31)
INK_2 = (11, 27, 24)
TEAL = (15, 139, 120)
TEAL_LIGHT = (20, 160, 133)
TEAL_DARK = (11, 95, 83)
SAND = (244, 239, 230)
MUTED = (168, 181, 175)
AMBER = (232, 163, 61)
WHITE = (255, 255, 255)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    path = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def ensure(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def vertical_gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", size)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    return img


def radial_glow(size: tuple[int, int], center: tuple[int, int], radius: int, color: tuple[int, int, int], alpha: int) -> Image.Image:
    w, h = size
    glow = Image.new("L", size, 0)
    d = ImageDraw.Draw(glow)
    steps = 28
    for i in range(steps, 0, -1):
        r = int(radius * i / steps)
        a = int(alpha * (1 - i / steps) ** 1.7)
        d.ellipse((center[0] - r, center[1] - r, center[0] + r, center[1] + r), fill=a)
    glow = glow.filter(ImageFilter.GaussianBlur(radius // 8))
    layer = Image.new("RGB", size, color)
    return Image.composite(layer, Image.new("RGB", size, (0, 0, 0)), glow)


def add_glow(base: Image.Image, center: tuple[int, int], radius: int, color: tuple[int, int, int], alpha: int) -> Image.Image:
    glow = radial_glow(base.size, center, radius, color, alpha)
    return Image.blend(base, Image.blend(base, glow, 0.55), 0.55)


def overlay(base: Image.Image, layer: Image.Image, pos: tuple[int, int]) -> Image.Image:
    out = base.convert("RGBA").copy()
    out.alpha_composite(layer.convert("RGBA"), pos)
    return out.convert("RGB")


def feather(size: int, color: tuple[int, int, int, int] = (255, 255, 255, 235)) -> Image.Image:
    """A leaf/feather mark drawn from two bezier-ish curves."""
    s = 1024
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Leaf outline, angled up-right.
    left = [(210, 800), (245, 620), (360, 430), (540, 280), (760, 190), (690, 360), (580, 560), (430, 720)]
    right = [(760, 190), (760, 360), (690, 560), (560, 730), (430, 800), (400, 660), (330, 520)]
    pts = left + right
    d.polygon(pts, fill=color)
    # Spine
    d.line([(245, 790), (735, 220)], fill=(16, 35, 31, 190), width=26)
    # Barbs
    for i in range(1, 6):
        t = i / 7
        x = int(245 + (735 - 245) * t)
        y = int(790 + (220 - 790) * t)
        d.line([(x, y), (x - 120 + i * 8, y - 35)], fill=(16, 35, 31, 120), width=10)
    img = img.resize((size, size), Image.LANCZOS)
    return img


def logo(size: int) -> Image.Image:
    s = 1024
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    # Gradient rounded square
    grad = Image.new("RGB", (s, s))
    px = grad.load()
    for y in range(s):
        for x in range(s):
            t = (x + y) / (2 * s)
            r = int(TEAL_LIGHT[0] * (1 - t) + TEAL_DARK[0] * t)
            g = int(TEAL_LIGHT[1] * (1 - t) + TEAL_DARK[1] * t)
            b = int(TEAL_LIGHT[2] * (1 - t) + TEAL_DARK[2] * t)
            px[x, y] = (r, g, b)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.23), fill=255)
    img.paste(grad, (0, 0), mask)
    # Inner highlight
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((int(s * 0.045), int(s * 0.045), int(s * 0.955), int(s * 0.955)),
                        radius=int(s * 0.19), outline=(255, 255, 255, 36), width=max(2, s // 256))
    mark = feather(int(s * 0.72), (255, 255, 255, 240))
    img.alpha_composite(mark, (int(s * 0.14), int(s * 0.13)))
    return img.resize((size, size), Image.LANCZOS)


def app_icon(kind: str, size: int) -> Image.Image:
    s = 256
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, s - 1, s - 1), radius=int(s * 0.22), fill=INK)
    d.rounded_rectangle((8, 8, s - 9, s - 9), radius=int(s * 0.19), outline=(255, 255, 255, 30), width=2)
    c = SAND
    cx, cy = s // 2, s // 2
    if kind == "browser":
        d.ellipse((52, 52, 204, 204), outline=c, width=12)
        d.ellipse((96, 52, 160, 204), outline=c, width=8)
        d.line((52, cy, 204, cy), fill=c, width=10)
    elif kind == "files":
        d.rounded_rectangle((44, 82, 212, 196), radius=12, fill=c)
        d.polygon([(44, 82), (96, 82), (116, 104), (44, 104)], fill=c)
        d.rounded_rectangle((58, 100, 198, 182), radius=8, fill=INK)
        d.rectangle((58, 116, 198, 122), fill=TEAL)
    elif kind == "terminal":
        d.rounded_rectangle((40, 58, 216, 198), radius=14, outline=c, width=10)
        d.line((70, 100, 112, 128, 70, 156), fill=c, width=12, joint="curve")
        d.line((130, 156, 186, 156), fill=c, width=12)
    elif kind == "settings":
        import math as _m
        for i in range(8):
            a = i * _m.pi / 4
            x1 = cx + _m.cos(a) * 56
            y1 = cy + _m.sin(a) * 56
            x2 = cx + _m.cos(a) * 84
            y2 = cy + _m.sin(a) * 84
            d.line((x1, y1, x2, y2), fill=c, width=20)
        d.ellipse((cx - 62, cy - 62, cx + 62, cy + 62), outline=c, width=14)
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=TEAL)
    elif kind == "install":
        d.line((cx, 52, cx, 148), fill=c, width=18)
        d.polygon([(cx - 34, 120), (cx + 34, 120), (cx, 164)], fill=c)
        d.line((56, 196, 200, 196), fill=c, width=16)
        d.line((56, 176, 56, 196), fill=c, width=16)
        d.line((200, 176, 200, 196), fill=c, width=16)
    elif kind == "menu":
        for y in (78, 122, 166):
            d.rounded_rectangle((56, y, 200, y + 14), radius=7, fill=c)
    elif kind == "help":
        d.text((cx, cy - 6), "?", font=font(150, True), fill=c, anchor="mm")
    elif kind == "update":
        d.arc((56, 56, 200, 200), 30, 330, fill=c, width=18)
        d.polygon([(196, 52), (220, 96), (172, 92)], fill=c)
    elif kind == "apps":
        for x in (58, 138):
            for y in (58, 138):
                d.rounded_rectangle((x, y, x + 58, y + 58), radius=10, fill=c if (x == 58) ^ (y == 138) else TEAL)
    elif kind == "about":
        d.ellipse((52, 52, 204, 204), outline=c, width=12)
        d.text((cx, cy + 4), "i", font=font(140, True), fill=c, anchor="mm")
    else:
        d.ellipse((60, 60, 196, 196), fill=c)
    return img.resize((size, size), Image.LANCZOS)


def wallpaper(w: int, h: int) -> Image.Image:
    base = vertical_gradient((w, h), (9, 23, 20), (18, 47, 40))
    base = add_glow(base, (int(w * 0.82), int(h * 0.18)), int(h * 0.55), TEAL_DARK, 180)
    base = add_glow(base, (int(w * 0.08), int(h * 0.9)), int(h * 0.5), (24, 58, 50), 130)

    # Topographic lines
    topo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(topo)
    for i in range(26):
        amp = 18 + (i % 6) * 7
        phase = i * 0.45
        y0 = int(h * 0.08 + i * h * 0.036)
        pts = []
        for x in range(0, w + 20, 20):
            y = y0 + int(amp * math.sin(x / 260.0 + phase) + amp * 0.45 * math.sin(x / 91.0 + phase * 1.7))
            pts.append((x, y))
        td.line(pts, fill=(84, 160, 143, 34), width=1 if i % 3 else 2)
    base = Image.alpha_composite(base.convert("RGBA"), topo).convert("RGB")

    # Large translucent feather on the right
    mark = feather(int(h * 0.78), (120, 210, 190, 42))
    base = overlay(base, mark, (int(w * 0.55), int(h * 0.10)))

    d = ImageDraw.Draw(base)
    margin = int(w * 0.055)
    d.text((margin, int(h * 0.735)), "Ubton", font=font(int(h * 0.105), True), fill=SAND)
    d.text((margin, int(h * 0.855)), "Lean by design. Ubuntu by nature.", font=font(int(h * 0.026)), fill=MUTED)
    d.line((margin, int(h * 0.82), margin + int(w * 0.055), int(h * 0.82)), fill=TEAL, width=max(2, h // 360))
    d.text((w - margin, int(h * 0.94)), "1.0  FEATHER", font=font(int(h * 0.017), True), fill=(126, 153, 144), anchor="rs")
    return base


def social_card(w: int = 1200, h: int = 630) -> Image.Image:
    img = wallpaper(w, h).convert("RGBA")
    # Darken for text contrast.
    img = Image.alpha_composite(img, Image.new("RGBA", (w, h), (8, 18, 16, 80)))
    logo_img = logo(150)
    img.alpha_composite(logo_img, (70, 70))
    d = ImageDraw.Draw(img)
    d.text((70, 255), "Ubton OS", font=font(92, True), fill=SAND)
    d.text((74, 365), "A lean Ubuntu 24.04 LTS desktop for 1 GB of RAM.", font=font(30), fill=MUTED)
    d.text((74, 470), "1 GB RAM   ·   Firefox tuned   ·   No snapd   ·   5-year base", font=font(22, True), fill=TEAL_LIGHT)
    return img.convert("RGB")


def throbber_frame(size: int, frame: int, frames: int) -> Image.Image:
    """A calm 30-frame ring of teal dots, drawn on transparency."""
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = s / 2
    dots = 12
    radius = s * 0.34
    dot = s * 0.045
    for i in range(dots):
        angle = (i / dots) * math.tau - math.pi / 2
        phase = (frame / frames) * math.tau
        # Brightness travels around the ring.
        delta = (angle + phase) % math.tau
        alpha = int(40 + 215 * (0.5 + 0.5 * math.cos(delta)) ** 2)
        x = cx + math.cos(angle) * radius
        y = cy + math.sin(angle) * radius
        d.ellipse((x - dot, y - dot, x + dot, y + dot), fill=(20, 160, 133, alpha))
    # Inner feather, very subtle.
    img.alpha_composite(feather(int(s * 0.34), (244, 239, 230, 210)), (int(s * 0.33), int(s * 0.33)))
    return img.resize((size, size), Image.LANCZOS)


def grub_slice(size: int, color: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (size, size), color)
    return img


def write_xpm(path: Path, pixels: list[list[tuple[int, int, int, int] | None]], name: str) -> None:
    """Write a small RGBA image as XPM. Fully transparent pixels use None."""
    height = len(pixels)
    width = len(pixels[0])
    palette: dict[tuple[int, int, int], str] = {}
    chars = ".#+@$%&*=-;:>,<123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    rows: list[str] = []
    for row in pixels:
        out = []
        for px in row:
            if px is None or px[3] == 0:
                out.append(" ")
                continue
            rgb = (px[0], px[1], px[2])
            if rgb not in palette:
                palette[rgb] = chars[len(palette)] if len(palette) < len(chars) else "?"
            out.append(palette[rgb])
        rows.append("".join(out))
    lines = ['/* XPM */', f'static char * {name}_xpm[] = {{', f'"{width} {height} {len(palette) + 1} 1",', '" \tc None",']
    for rgb, ch in palette.items():
        lines.append(f'"{ch}\tc #{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}",')
    lines.extend(f'"{r}",' for r in rows)
    lines[-1] = lines[-1].rstrip(",")
    lines.append("};")
    ensure(path).write_text("\n".join(lines) + "\n", encoding="ascii")


def title_button(kind: str, state: str) -> list[list[tuple[int, int, int, int] | None]]:
    w, h = 20, 40
    bg = None
    if state == "O":
        bg = (15, 139, 120, 255)
    fg = {
        "A": (244, 239, 230, 255),
        "I": (143, 163, 156, 255),
        "O": (255, 255, 255, 255),
    }[state]
    px = [[bg for _ in range(w)] for _ in range(h)]

    def put(x: int, y: int, c: tuple[int, int, int, int] = fg) -> None:
        for dy in range(2):
            for dx in range(2):
                if 0 <= x + dx < w and 0 <= y + dy < h:
                    px[y + dy][x + dx] = c

    # Draw in the top half, then mirror into the bottom half so both
    # pressed and normal states show the same glyph.
    def glyph(oy: int) -> None:
        if kind == "close":
            for i in range(7):
                put(6 + i, oy + 7 + i)
                put(12 - i, oy + 7 + i)
        elif kind == "maximize":
            for i in range(9):
                put(6 + i, oy + 6)
                put(6 + i, oy + 14)
                put(6, oy + 6 + i)
                put(14, oy + 6 + i)
        elif kind == "minimize":
            for i in range(9):
                put(6 + i, oy + 14)
        elif kind == "restore":
            for i in range(7):
                put(5 + i, oy + 6)
                put(5 + i, oy + 12)
                put(5, oy + 6 + i)
                put(11, oy + 6 + i)
            for i in range(5):
                put(9 + i, oy + 8)
                put(9 + i, oy + 14)
                put(9, oy + 8 + i)
                put(13, oy + 8 + i)
        elif kind == "menu":
            for i in range(10):
                put(5 + i, oy + 8)
                put(5 + i, oy + 11)
                put(5 + i, oy + 14)

    glyph(0)
    glyph(20)
    return px


def title_gradient(top: tuple[int, int, int], bottom: tuple[int, int, int]) -> list[list[tuple[int, int, int, int] | None]]:
    h = 24
    px: list[list[tuple[int, int, int, int] | None]] = []
    for y in range(h):
        t = y / (h - 1)
        rgb = (
            int(top[0] * (1 - t) + bottom[0] * t),
            int(top[1] * (1 - t) + bottom[1] * t),
            int(top[2] * (1 - t) + bottom[2] * t),
            255,
        )
        px.append([rgb])
    return px


def save(img: Image.Image, path: Path, **kwargs) -> None:
    ensure(path)
    img.save(path, **kwargs)


def main() -> None:
    logo_dir = ASSETS / "logo"
    for size in (16, 24, 32, 48, 64, 128, 256, 512):
        save(logo(size), logo_dir / f"ubton-logo-{size}.png")
        if size >= 48:
            save(logo(size), FILES / f"usr/share/icons/hicolor/{size}x{size}/apps/ubton-logo.png")
    save(logo(512), FILES / "usr/share/pixmaps/ubton-logo.png")
    save(logo(256), FILES / "usr/share/ubton/branding/ubton-logo.png")

    for kind in ("browser", "files", "terminal", "settings", "install", "menu", "help", "update", "apps", "about"):
        for size in (48, 64, 128, 256):
            save(app_icon(kind, size), FILES / f"usr/share/icons/hicolor/{size}x{size}/apps/ubton-{kind}.png")

    for w, h, name in ((1920, 1080, "ubton-wallpaper-1920x1080.jpg"), (2560, 1440, "ubton-wallpaper-2560x1440.jpg")):
        img = wallpaper(w, h)
        save(img, ASSETS / "wallpapers" / name, quality=92, optimize=True)
        save(img, FILES / "usr/share/backgrounds/ubton" / name, quality=92, optimize=True)

    grub = wallpaper(1920, 1080)
    save(grub, ASSETS / "grub/background.png", optimize=True)
    save(grub, FILES / "boot/grub/themes/ubton/background.png", optimize=True)

    # GRUB 9-slice selection pixmaps: solid teal, so the selected entry is a
    # clean bar without a bitmap font dependency.
    grub_theme = FILES / "boot/grub/themes/ubton"
    for name in ("c", "n", "s", "e", "w", "nw", "ne", "sw", "se"):
        save(grub_slice(8, TEAL_DARK), grub_theme / f"select_{name}.png", optimize=True)

    # IceWM theme: flat, dark and consistent with the wallpapers.
    theme = FILES / "usr/share/icewm/themes/Ubton"
    write_xpm(theme / "titleAT.xpm", title_gradient((22, 58, 50), (15, 40, 35)), "titleAT")
    write_xpm(theme / "titleAB.xpm", title_gradient((15, 40, 35), (11, 30, 26)), "titleAB")
    write_xpm(theme / "titleIT.xpm", title_gradient((27, 43, 39), (22, 36, 31)), "titleIT")
    write_xpm(theme / "titleIB.xpm", title_gradient((22, 36, 31), (17, 28, 24)), "titleIB")
    for kind, filename in (("close", "close"), ("maximize", "maximize"),
                           ("minimize", "minimize"), ("restore", "restore"),
                           ("menu", "menuButton")):
        for state in ("A", "I", "O"):
            write_xpm(theme / f"{filename}{state}.xpm", title_button(kind, state), f"{filename}{state}")

    save(social_card(), ASSETS / "social-card.png", optimize=True)

    # Plymouth: two-step uses these names when present.
    ply = FILES / "usr/share/plymouth/themes/ubton"
    bg = vertical_gradient((1920, 1080), (8, 20, 18), (12, 30, 26))
    bg = add_glow(bg, (960, 430), 620, TEAL_DARK, 150)
    bg = overlay(bg, feather(520, (120, 210, 190, 26)), (700, 250))
    save(bg, ply / "background.png", optimize=True)
    save(logo(160), ply / "logo.png")
    save(logo(160), ply / "watermark.png")
    for i in range(1, 31):
        save(throbber_frame(96, i - 1, 30), ply / f"throbber-{i:04d}.png")
    bar_bg = Image.new("RGBA", (420, 8), (27, 58, 51, 255))
    bar_fg = Image.new("RGBA", (420, 8), (15, 139, 120, 255))
    save(bar_bg, ply / "progress_box.png")
    save(bar_fg, ply / "progress_bar.png")

    # Start page logo
    save(logo(128), FILES / "usr/share/ubton/startpage/ubton-logo.png")

    svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="Ubton OS">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#14A085"/>
      <stop offset="1" stop-color="#0B5F53"/>
    </linearGradient>
  </defs>
  <rect width="512" height="512" rx="118" fill="url(#g)"/>
  <rect x="23" y="23" width="466" height="466" rx="98" fill="none" stroke="#ffffff" stroke-opacity=".14" stroke-width="4"/>
  <path d="M126 400c18-86 66-154 142-204 42-28 88-45 138-52-15 50-37 92-68 128-54 62-124 101-212 128Z" fill="#F4EFE6"/>
  <path d="M144 392 372 112" stroke="#10231F" stroke-opacity=".72" stroke-width="13" stroke-linecap="round"/>
  <path d="M232 318l-34-2M270 278l-34-2M308 238l-34-2M346 198l-34-2" stroke="#10231F" stroke-opacity=".38" stroke-width="7" stroke-linecap="round"/>
</svg>
'''
    save_text = lambda p, s: (ensure(p).write_text(s, encoding="utf-8"))
    save_text(ASSETS / "logo/ubton-logo.svg", svg)
    save_text(FILES / "usr/share/icons/hicolor/scalable/apps/ubton-logo.svg", svg)
    save_text(FILES / "usr/share/ubton/branding/ubton-logo.svg", svg)
    save_text(FILES / "usr/share/ubton/startpage/ubton-logo.svg", svg)

    print("assets generated")


if __name__ == "__main__":
    main()
