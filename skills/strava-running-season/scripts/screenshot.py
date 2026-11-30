#!/usr/bin/env python3
"""Visual QA: render a built page at desktop and phone width, light and dark.

Usage:
    python scripts/screenshot.py out.html shots/

Needs Playwright (pip install playwright && playwright install chromium).
If it is not installed, the script says so and exits 0: visual QA is skipped,
never blocking. Prints JS errors and horizontal overflow for each capture.
Use the PNGs only to fix defects (overflow, overlap, clipping, unreadable
contrast, empty chart). Never to restyle.
"""
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("visual QA skipped: playwright not installed")
        sys.exit(0)
    page_path = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    html = page_path.read_text(encoding="utf-8")
    problems = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, theme in [(1280, "light"), (1280, "dark"), (390, "light"), (390, "dark")]:
            pg = b.new_page(viewport={"width": w, "height": 900})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.set_content(html.replace("<html ", f'<html data-theme="{theme}" ', 1))
            pg.wait_for_timeout(1200)
            sw = pg.evaluate("document.documentElement.scrollWidth")
            name = f"{'desktop' if w > 600 else 'phone'}-{theme}.png"
            pg.screenshot(path=str(out / name), full_page=True)
            flag = []
            if errs:
                flag.append(f"JS errors: {errs}")
            if sw > w + 1:
                flag.append(f"horizontal overflow: {sw}px > {w}px")
            problems += len(flag)
            print(name, "ok" if not flag else "; ".join(flag))
        b.close()
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
