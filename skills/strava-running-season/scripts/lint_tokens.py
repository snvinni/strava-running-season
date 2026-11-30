#!/usr/bin/env python3
"""Token lint: fail if a built page drifts from the design system.

Usage:
    python scripts/lint_tokens.py out.html

Checks (each hit must be fixed, never waived):
  1. hex colours outside the :root token block
  2. cubic-bezier outside the :root token block
  3. literal durations in transition/animation
  4. naked z-index numbers
  5. a <style> block other than the template's single one
  6. the :root token block differs from the template (someone edited tokens)
  7. external scripts (the page must be self-contained)
"""
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"


def root_block(css):
    m = re.search(r":root\{.*?\}", css, re.S)
    return m.group(0) if m else ""


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    html = Path(sys.argv[1]).read_text(encoding="utf-8")
    styles = re.findall(r"<style>(.*?)</style>", html, re.S)
    errs = []
    if len(styles) != 1:
        errs.append(f"expected exactly one <style> block, found {len(styles)}")
    css = styles[0] if styles else ""
    root = root_block(css)
    rest = css.replace(root, "")
    for m in re.finditer(r"#[0-9A-Fa-f]{3,8}\b", rest):
        errs.append(f"hex colour outside :root: {m.group(0)}")
    if "cubic-bezier" in rest:
        errs.append("cubic-bezier outside :root (use --ease-*)")
    for m in re.finditer(r"(transition|animation)\s*:[^;}]*\b\d*\.?\d+m?s\b", rest):
        errs.append(f"literal duration: {m.group(0)[:60]} (use --dur-*)")
    for m in re.finditer(r"z-index\s*:\s*\d", rest):
        errs.append("naked z-index (use --z-*)")
    tpl_css = re.findall(r"<style>(.*?)</style>", TEMPLATE.read_text(encoding="utf-8"), re.S)[0]
    if root != root_block(tpl_css):
        errs.append(":root token block differs from assets/template.html — tokens are not editable per user")
    if css != tpl_css:
        errs.append("stylesheet differs from assets/template.html — personalise data.json, not CSS")
    body = re.sub(r"<style>.*?</style>", "", html, flags=re.S)
    for m in re.finditer(r"<script[^>]+src=", body):
        errs.append("external <script src> found; the page must be self-contained")
    script = re.search(r'<script id="season-data"[^>]*>(.*?)</script>', html, re.S)
    if not script or script.group(1).strip() in ("", "/*__SEASON_DATA__*/null"):
        errs.append("season data not injected; build with scripts/build_page.py")
    if errs:
        print("lint failed:")
        for x in errs:
            print("  -", x)
        sys.exit(1)
    print("lint ok")


if __name__ == "__main__":
    main()
