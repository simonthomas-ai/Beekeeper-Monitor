#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Beekeeper3000-Mitwirkende
"""Erzeugt alle Symbole für PWA, Android, Windows, macOS und Linux aus der einen Vorlage icon.svg.

Aufruf:  python3 apps/tools/make_icons.py            (schreibt nach apps/assets/ und icons/)
Benötigt rsvg-convert (librsvg2-bin) und Pillow (für .ico/.icns).
Die Vorlage wird nicht verändert; die „maskable“-Fassung (Android, volle Fläche, Inhalt in der Sicherheitszone) und die
Fassung für iOS (volle Fläche ohne Rundung) werden aus ihr abgeleitet.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SVG = (ROOT / "icon.svg").read_text(encoding="utf-8")
GREEN = "#20563a"


def inner_svg():
    """Inhalt des <svg>-Elements ohne den Hintergrund (<rect …/>)."""
    match = re.search(r"<svg[^>]*>(.*)</svg>", SVG, re.S)
    if not match:
        raise SystemExit("icon.svg: kein <svg>-Element gefunden")
    body = match.group(1)
    body, count = re.subn(r"<rect [^>]*/>", "", body, count=1)
    if count != 1:
        raise SystemExit("icon.svg: Hintergrund-<rect> nicht gefunden (Vorlage geändert?)")
    return body


def full_bleed(scale):
    """Quadrat in voller Fläche (keine Rundung) mit zentriertem Inhalt in der gegebenen Skalierung."""
    offset = 96 * (1 - scale)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192"><rect width="192" height="192" fill="{GREEN}"/>'
            f'<g transform="translate({offset:.3f} {offset:.3f}) scale({scale})">{inner_svg()}</g></svg>')


STATUS_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 192"><defs><mask id="m"><rect width="192" height="192" fill="white"/>'
              '<path d="M67 72h58M67 96h58M67 120h58" stroke="black" stroke-width="13"/></mask></defs>'
              '<circle cx="96" cy="96" r="58" fill="white" mask="url(#m)"/>'
              '<path d="M60 52Q35 12 82 37M132 52Q157 12 110 37" fill="none" stroke="white" stroke-width="10"/></svg>')


def render(svg_text, size, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(target)],
                   input=svg_text.encode("utf-8"), check=True, timeout=60)


def main():
    if not shutil.which("rsvg-convert"):
        raise SystemExit("rsvg-convert fehlt (Paket librsvg2-bin)")
    assets = ROOT / "apps" / "assets"
    icons = ROOT / "icons"
    maskable = full_bleed(0.72)      # Android schneidet bis zu 20 % ab: Inhalt liegt in der inneren 72-%-Zone
    ios = full_bleed(0.92)           # iOS rundet selbst; kein transparenter Rand erlaubt
    # PWA
    render(SVG, 192, icons / "icon-192.png")
    render(SVG, 512, icons / "icon-512.png")
    render(maskable, 512, icons / "icon-maskable-512.png")
    render(ios, 180, icons / "apple-touch-icon.png")
    # Android-Starter (mdpi 48 … xxxhdpi 192), die runde Fassung für „Round icon“ entfällt bewusst
    for name, size in (("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)):
        render(SVG, size, assets / "android" / f"drawable-{name}" / "ic_launcher.png")
    render(maskable, 432, assets / "android" / "ic_launcher_foreground_432.png")
    # Kleines weißes Benachrichtigungssymbol (Android verlangt eine einfarbige Silhouette; 24 dp)
    for name, size in (("mdpi", 24), ("hdpi", 36), ("xhdpi", 48), ("xxhdpi", 72), ("xxxhdpi", 96)):
        render(STATUS_SVG, size, assets / "android" / f"drawable-{name}" / "ic_stat.png")
    # Desktop
    for size in (16, 24, 32, 48, 64, 128, 256, 512, 1024):
        render(SVG, size, assets / "desktop" / f"icon-{size}.png")
    from PIL import Image
    base = Image.open(assets / "desktop" / "icon-1024.png").convert("RGBA")
    base.save(assets / "desktop" / "icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    base.save(assets / "desktop" / "icon.icns")
    print("Symbole geschrieben:", sum(1 for _ in assets.rglob("*.*")), "Dateien in apps/assets,",
          sum(1 for _ in icons.glob("*.png")), "in icons/")


if __name__ == "__main__":
    sys.exit(main())
