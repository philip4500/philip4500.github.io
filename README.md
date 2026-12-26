# Portfolio – Philip Tängerstad

Live: https://philip4500.github.io/ (Swedish) and https://philip4500.github.io/en/ (English)

Plain HTML, CSS and JavaScript, no framework. All text lives in `build.py`, which writes every page in both languages.

| File | What it does |
|---|---|
| `build.py` | Content and templates. Run `uv run --with pillow build.py` after a change |
| `tools_pdf.py` | Makes the CV and portfolio PDFs and the link-preview images from the built pages |
| `assets/style.css` | Design, light and dark |
| `assets/deck.css` | Layout of the portfolio PDF |

Images go in `assets/img` as `name-<width>.webp`; `build.py` picks up every width. Bump `VER` in `build.py` when CSS or JS changes.

Built with help from Claude Code.
