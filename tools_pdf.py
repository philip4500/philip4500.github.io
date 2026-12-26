#!/usr/bin/env python3
"""Prints the CV and the portfolio to PDF and makes the link-preview images. Needs Chrome.

    python3 -m http.server 8123 &
    uv run --with playwright --with pymupdf tools_pdf.py
"""
import pathlib, pymupdf
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).parent; B = "http://localhost:8123/"
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for l in ("sv", "en"):
        for kind, path in (("cv", ("en/" if l == "en" else "") + "cv/"), ("portfolio", f"_pdf/{l}/")):
            g = b.new_page(); g.emulate_media(media="print", color_scheme="light"); g.goto(B + path, wait_until="networkidle")
            f = R / f"assets/philip-tangerstad-{kind}-{l}.pdf"
            g.pdf(path=str(f), prefer_css_page_size=True, tagged=True, print_background=kind == "portfolio")
            d = pymupdf.open(f); d.set_metadata({"title": f"{'CV' if kind == 'cv' else 'Portfolio'} – Philip Tängerstad", "author": "Philip Tängerstad"})
            if kind == "portfolio": d.rewrite_images(dpi_threshold=230, dpi_target=200, quality=82)
            data = d.tobytes(garbage=4, deflate=True); f.write_bytes(data); print(f.name, len(d), f.stat().st_size); d.close()
        g = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1); g.goto(B + ("en/" if l == "en" else ""))
        g.add_style_tag(content=".bar,.lead .acts,.hero figcaption{display:none!important}.hero{height:630px;padding:0!important}")
        g.wait_for_timeout(1500); g.screenshot(path=str(R / f"assets/img/og{'-en' if l=='en' else ''}.png"))
