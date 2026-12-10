#!/usr/bin/env python3
"""Draw every Frame9 icon from the brand mark, with no external assets.

The geometry copies replica/brand/mark.svg: a 3 x 3 window grid with the centre
pane filled. Run: python3 scripts/icons.py   (needs Pillow)

Outputs:
  app/icon.svg                        favicon, from the same geometry
  app/apple-icon.png                  180 x 180, iOS home screen
  public/icons/icon-192.png           PWA
  public/icons/icon-512.png           PWA
  public/icons/maskable-512.png       PWA, art inside the 80% safe circle
  ios/App/App/Assets.xcassets/...     app icon 1024, splash 2732
"""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
BG = (11, 14, 20)  # #0b0e14, the design token --color-bg
ACCENT = (165, 180, 252)  # #a5b4fc, --color-accent
S = 4  # supersample factor


def mark(canvas_px: int, grid_ratio: float) -> Image.Image:
    """Transparent square with the mark centred. grid_ratio = grid width / canvas."""
    size = canvas_px * S
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = size * grid_ratio / 18.0  # 18 units = the grid box in the 32-unit viewBox
    ox = (size - 18 * u) / 2.0 - 7 * u  # origin of the 32-unit coordinate system

    def p(x: float, y: float) -> tuple[float, float]:
        return (ox + x * u, ox + y * u)

    w = max(1, round(1.6 * u))
    d.rounded_rectangle([p(7, 7), p(25, 25)], radius=3.5 * u, outline=ACCENT, width=w)
    for x in (13, 19):
        d.line([p(x, 7), p(x, 25)], fill=ACCENT, width=w)
    for y in (13, 19):
        d.line([p(7, y), p(25, y)], fill=ACCENT, width=w)
    d.rectangle([p(13, 13), p(19, 19)], fill=ACCENT)
    return img.resize((canvas_px, canvas_px), Image.LANCZOS)


def tile(px: int, grid_ratio: float) -> Image.Image:
    """Opaque square: background plus the mark. No alpha, as iOS requires."""
    canvas = Image.new("RGB", (px * S, px * S), BG)
    m = mark(px, grid_ratio).resize((px * S, px * S), Image.LANCZOS)
    canvas.paste(m, (0, 0), m)
    return canvas.resize((px, px), Image.LANCZOS)


def main() -> None:
    (ROOT / "app").mkdir(parents=True, exist_ok=True)
    (ROOT / "public/icons").mkdir(parents=True, exist_ok=True)
    ios_icons = ROOT / "ios/App/App/Assets.xcassets/AppIcon.appiconset"
    ios_splash = ROOT / "ios/App/App/Assets.xcassets/Splash.imageset"

    tile(180, 0.68).save(ROOT / "app/apple-icon.png")
    tile(192, 0.68).save(ROOT / "public/icons/icon-192.png")
    tile(512, 0.68).save(ROOT / "public/icons/icon-512.png")
    # Maskable: keep the art inside the 80% safe circle, so a round or squircle
    # mask never cuts the grid.
    tile(512, 0.56).save(ROOT / "public/icons/maskable-512.png")
    tile(1024, 0.68).save(ios_icons / "AppIcon-512@2x.png")

    for name in ("splash-2732x2732.png", "splash-2732x2732-1.png", "splash-2732x2732-2.png"):
        splash = Image.new("RGB", (2732, 2732), BG)
        m = mark(600, 0.68)
        splash.paste(m, ((2732 - 600) // 2, (2732 - 600) // 2), m)
        splash.save(ios_splash / name)

    (ROOT / "app/icon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">\n'
        '  <rect width="32" height="32" rx="7" fill="#0b0e14"/>\n'
        '  <g fill="none" stroke="#a5b4fc" stroke-width="1.6" stroke-linejoin="round">\n'
        '    <rect x="7" y="7" width="18" height="18" rx="3.5"/>\n'
        '    <path d="M13 7v18M19 7v18M7 13h18M7 19h18"/>\n'
        '  </g>\n'
        '  <rect x="13" y="13" width="6" height="6" fill="#a5b4fc"/>\n'
        '</svg>\n',
        encoding="utf-8",
    )
    print("icons written")


if __name__ == "__main__":
    main()
