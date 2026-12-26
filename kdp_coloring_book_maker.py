#!/usr/bin/env python3
"""Turn a folder of coloring-page images into a print-ready interior PDF.

Built for Amazon KDP paperback coloring books:
- exact trim size at 300 DPI (8.5x11 in by default)
- safe margins on every page
- single-sided layout: a blank page behind every coloring page,
  so markers do not bleed through onto the next design
- optional title page and "This book belongs to" page

Only dependency: Pillow.

Example:
    python kdp_coloring_book_maker.py ./pages -o interior.pdf \
        --title "Cute Baby Animals" --author "Stickman Color Studio"
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

TRIM_SIZES_INCHES = {
    "8.5x11": (8.5, 11.0),
    "8.5x8.5": (8.5, 8.5),
    "8x10": (8.0, 10.0),
    "a4": (8.27, 11.69),
}

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]


def natural_sort_key(path: Path) -> list:
    """Sort page2.png before page10.png."""
    return [
        int(part) if part.isdigit() else part.lower()
        for part in re.split(r"(\d+)", path.name)
    ]


def collect_images(inputs: list[str]) -> list[Path]:
    images: list[Path] = []
    for item in inputs:
        path = Path(item)
        if path.is_dir():
            images.extend(
                p for p in path.iterdir() if p.suffix.lower() in IMAGE_EXTENSIONS
            )
        elif path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
            images.append(path)
        else:
            print(f"warning: skipping {item} (not an image or folder)", file=sys.stderr)
    images.sort(key=natural_sort_key)
    return images


def load_font(size_px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size_px)
    try:
        return ImageFont.load_default(size=size_px)
    except TypeError:  # very old Pillow
        return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    lines, current = [], ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_centered_text(page: Image.Image, lines: list[tuple[str, int]], dpi: int) -> None:
    """Draw (text, point-size) lines centered, stacked from 30% page height."""
    draw = ImageDraw.Draw(page)
    y = int(page.height * 0.30)
    for text, size_pt in lines:
        if not text:
            y += int(dpi * 0.4)
            continue
        font = load_font(int(size_pt * dpi / 72))
        for line in wrap_text(draw, text, font, int(page.width * 0.8)):
            width = draw.textlength(line, font=font)
            draw.text(((page.width - width) / 2, y), line, fill="black", font=font)
            y += int(size_pt * dpi / 72 * 1.3)
        y += int(dpi * 0.15)


def make_page(width_px: int, height_px: int) -> Image.Image:
    return Image.new("RGB", (width_px, height_px), "white")


def place_image(page: Image.Image, image_path: Path, margin_px: int) -> None:
    with Image.open(image_path) as source:
        art = source.convert("RGBA")
    # Flatten transparency onto white so lines print cleanly.
    background = Image.new("RGBA", art.size, "white")
    art = Image.alpha_composite(background, art).convert("RGB")

    max_w = page.width - 2 * margin_px
    max_h = page.height - 2 * margin_px
    art.thumbnail((max_w, max_h), Image.LANCZOS)
    x = (page.width - art.width) // 2
    y = (page.height - art.height) // 2
    page.paste(art, (x, y))


def build_book(
    image_paths: list[Path],
    output: Path,
    trim: str = "8.5x11",
    dpi: int = 300,
    margin_inches: float = 0.5,
    title: str = "",
    author: str = "",
    single_sided: bool = True,
    belongs_to_page: bool = True,
) -> int:
    """Build the interior PDF. Returns the total page count."""
    width_in, height_in = TRIM_SIZES_INCHES[trim]
    width_px, height_px = round(width_in * dpi), round(height_in * dpi)
    margin_px = round(margin_inches * dpi)

    pages: list[Image.Image] = []

    if title:
        title_page = make_page(width_px, height_px)
        draw_centered_text(
            title_page,
            [(title, 36), ("", 12), (author, 20) if author else ("", 12)],
            dpi,
        )
        pages.append(title_page)
        if single_sided:
            pages.append(make_page(width_px, height_px))

    if belongs_to_page:
        page = make_page(width_px, height_px)
        draw_centered_text(page, [("This book belongs to", 24), ("", 12), ("____________________", 24)], dpi)
        pages.append(page)
        if single_sided:
            pages.append(make_page(width_px, height_px))

    for image_path in image_paths:
        page = make_page(width_px, height_px)
        place_image(page, image_path, margin_px)
        pages.append(page)
        if single_sided:
            pages.append(make_page(width_px, height_px))

    if not pages:
        raise ValueError("No pages to write. Check the input images.")

    output.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(
        output,
        "PDF",
        save_all=True,
        append_images=pages[1:],
        resolution=float(dpi),
    )
    return len(pages)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Make a KDP-ready single-sided coloring book interior PDF "
        "from a folder of page images."
    )
    parser.add_argument("inputs", nargs="+", help="Image files and/or folders of images")
    parser.add_argument("-o", "--output", default="interior.pdf", help="Output PDF path")
    parser.add_argument("--trim", choices=sorted(TRIM_SIZES_INCHES), default="8.5x11")
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--margin", type=float, default=0.5, help="Margin in inches")
    parser.add_argument("--title", default="", help="Adds a title page")
    parser.add_argument("--author", default="", help="Author name on the title page")
    parser.add_argument(
        "--double-sided",
        action="store_true",
        help="Do not add blank pages behind coloring pages",
    )
    parser.add_argument(
        "--no-belongs-to",
        action="store_true",
        help="Skip the 'This book belongs to' page",
    )
    args = parser.parse_args(argv)

    images = collect_images(args.inputs)
    if not images:
        parser.error("No images found in the given inputs.")

    total = build_book(
        images,
        Path(args.output),
        trim=args.trim,
        dpi=args.dpi,
        margin_inches=args.margin,
        title=args.title,
        author=args.author,
        single_sided=not args.double_sided,
        belongs_to_page=not args.no_belongs_to,
    )
    print(f"Done: {args.output} — {len(images)} coloring pages, {total} total pages, "
          f"{args.trim} in at {args.dpi} DPI.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
