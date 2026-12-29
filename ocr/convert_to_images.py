#!/usr/bin/env python3
"""Export every page of a scanned PDF as a lossless PNG.

Requires:  pip install pymupdf
Usage:     python convert_to_images.py "My Book.pdf"
"""
import argparse
import math
import sys
from pathlib import Path

import pymupdf

FALLBACK_DPI = 600   # used for pages that contain no images
MAX_PIXELS = 100_000_000  # guard against absurdly large renders


def native_zoom(page):
    """Zoom factor that matches the sharpest image on the page (1.0 = 72 DPI)."""
    zooms = []
    for info in page.get_image_info():
        a, b, c, d = info["transform"][:4]
        width_pt = math.hypot(a, b)    # size of the image on the page
        height_pt = math.hypot(c, d)
        if width_pt and height_pt:
            zooms.append(max(info["width"] / width_pt, info["height"] / height_pt))
    zoom = max(zooms, default=FALLBACK_DPI / 72)
    area = page.rect.width * page.rect.height
    return min(zoom, math.sqrt(MAX_PIXELS / area))


def main():
    parser = argparse.ArgumentParser(description="Export PDF pages as PNG images.")
    parser.add_argument("pdf", type=Path, help="path to the PDF file")
    parser.add_argument("--dpi", type=float, help="force a DPI instead of auto-detecting")
    args = parser.parse_args()

    if not args.pdf.is_file():
        sys.exit(f"File not found: {args.pdf}")

    out_dir = args.pdf.parent / args.pdf.stem.replace(" ", "_")
    out_dir.mkdir(exist_ok=True)

    with pymupdf.open(args.pdf) as doc:
        if doc.needs_pass:
            sys.exit("This PDF is password protected.")
        total = doc.page_count
        digits = max(3, len(str(total)))
        print(f"Exporting {total} pages to {out_dir}")

        for number, page in enumerate(doc, start=1):
            zoom = args.dpi / 72 if args.dpi else native_zoom(page)
            pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
            pix.save(out_dir / f"page_{number:0{digits}d}.png")
            print(f"[{number}/{total}] {number / total:4.0%}  "
                  f"{pix.width}x{pix.height} px ({zoom * 72:.0f} DPI)", flush=True)

    print("Done.")


if __name__ == "__main__":
    main()