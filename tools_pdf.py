#!/usr/bin/env python3
"""Prints the CV pages to PDF and makes the link-preview images. Needs Chrome.

    python3 -m http.server 8123 &
    uv run --with playwright --with pymupdf tools_pdf.py
"""
import pathlib, pymupdf
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).parent; B = "http://localhost:8123/"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for l in ("sv", "en"):
        g = b.new_page(); g.goto(B + ("en/" if l == "en" else "") + "cv/"); g.emulate_media(media="print", color_scheme="light")
        g.pdf(path=str(R / f"assets/philip-tangerstad-cv-{l}.pdf"), prefer_css_page_size=True, tagged=True)
        f = R / f"assets/philip-tangerstad-cv-{l}.pdf"; d = pymupdf.open(f); d.set_metadata({"title": "CV – Philip Tängerstad", "author": "Philip Tängerstad"}); d.saveIncr(); d.close()
        g = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1); g.goto(B + ("en/" if l == "en" else ""))
        g.add_style_tag(content=".bar,.tunnel,.lead .acts{display:none!important}.hero{min-height:630px!important}.lead{padding-top:90px!important}")
        g.wait_for_timeout(1500); g.screenshot(path=str(R / f"assets/img/og{'-en' if l=='en' else ''}.png"))
