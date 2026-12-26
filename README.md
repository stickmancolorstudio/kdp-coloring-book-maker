# KDP Coloring Book Maker

Turn a folder of coloring-page images into a **print-ready interior PDF**
for an Amazon KDP paperback coloring book — in one command.

No more dragging 30 images into a document, fixing margins page by page,
or remembering to leave a blank page behind every design.

## What it does

- Exact KDP trim size at **300 DPI** (`8.5x11` in by default; also
  `8.5x8.5`, `8x10`, `a4`)
- **Single-sided layout** — a blank page behind every coloring page, so
  markers don't bleed through onto the next design
- Safe margins on every page, art centered and scaled to fit
- Optional **title page** and **"This book belongs to"** page
- Natural file ordering (`page2.png` before `page10.png`)
- One small dependency: [Pillow](https://python-pillow.org/)

## Quick start

```bash
pip install -r requirements.txt

python kdp_coloring_book_maker.py ./pages -o interior.pdf \
    --title "Cute Baby Animals" --author "Stickman Color Studio"
```

Put your page images (PNG/JPG/WebP) in `./pages`, run the command, and
upload `interior.pdf` to KDP as your manuscript. With 30 designs you get
a 64-page interior (title + belongs-to + 30 designs, each single-sided).

### Options

| Option | Default | Meaning |
|---|---|---|
| `--trim` | `8.5x11` | Trim size: `8.5x11`, `8.5x8.5`, `8x10`, `a4` |
| `--dpi` | `300` | Print resolution |
| `--margin` | `0.5` | Margin in inches |
| `--title` / `--author` | — | Adds a title page |
| `--double-sided` | off | Skip the blank back pages |
| `--no-belongs-to` | off | Skip the "This book belongs to" page |

## Tips for KDP

- Use **black ink, white paper**, **no bleed**, and the same trim size in
  KDP that you pass to `--trim`.
- KDP paperbacks need at least 24 pages — single-sided layout gets you
  there with as few as 10–12 designs.
- If your art is AI-generated, remember to answer KDP's AI-content
  question honestly at upload.
- Always check the KDP previewer before publishing.

## Roadmap

- [ ] Full-wrap cover builder (front + spine + back, spine width from page count)
- [ ] Batch mode: one command, many books
- [ ] Simple drag-and-drop window for non-coders
- [ ] Page-number and border options

## Support this project

This tool is free and open source. If it saved you an evening of layout
work, consider sponsoring — it directly funds new features like the
cover builder. 💛

## License

MIT — use it for your own books, commercial or otherwise.

*Not affiliated with Amazon or KDP. Always check KDP's current
guidelines before publishing.*
