#!/usr/bin/env python3
"""
Export an HTML document to PDF via WeasyPrint and optionally render page previews as JPEGs.

Usage:
    python3 export_pdf.py <html_path> <output_pdf> [--preview <preview_dir>] [--dpi 120]

Examples:
    # Export only
    python3 export_pdf.py document.html output.pdf

    # Export and generate JPEG previews
    python3 export_pdf.py document.html output.pdf --preview /tmp/pages

    # With custom DPI for previews
    python3 export_pdf.py document.html output.pdf --preview /tmp/pages --dpi 150
"""

import argparse
import os
import shutil
import subprocess
import sys


def find_weasyprint():
    """Locate the WeasyPrint binary."""
    # Common locations
    candidates = [
        shutil.which("weasyprint"),
        "/opt/homebrew/bin/weasyprint",
        "/usr/local/bin/weasyprint",
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def export_pdf(html_path, output_path, weasyprint_bin):
    """Export HTML to PDF via WeasyPrint."""
    # Convert to file:// URL if it's a local path
    if not html_path.startswith(("http://", "https://", "file://")):
        html_path = f"file://{os.path.abspath(html_path)}"

    result = subprocess.run(
        [weasyprint_bin, html_path, output_path],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        print(f"WeasyPrint error:\n{result.stderr}", file=sys.stderr)
        sys.exit(result.returncode)

    print(f"Exported to {output_path}")
    return output_path


def render_previews(pdf_path, preview_dir, dpi=120):
    """Render PDF pages as JPEG files using pdftoppm."""
    if not shutil.which("pdftoppm"):
        print("pdftoppm not found. Install poppler: brew install poppler", file=sys.stderr)
        return []

    os.makedirs(preview_dir, exist_ok=True)
    prefix = os.path.join(preview_dir, "page")

    subprocess.run(
        ["pdftoppm", "-r", str(dpi), "-jpeg", pdf_path, prefix],
        capture_output=True,
    )

    # Collect generated files
    pages = sorted(
        f for f in os.listdir(preview_dir)
        if f.startswith("page-") and f.endswith(".jpg")
    )

    print(f"Rendered {len(pages)} page(s) to {preview_dir}/")
    return [os.path.join(preview_dir, p) for p in pages]


def main():
    parser = argparse.ArgumentParser(description="Export HTML to PDF via WeasyPrint")
    parser.add_argument("html_path", help="Path to the HTML file")
    parser.add_argument("output_pdf", help="Output PDF path")
    parser.add_argument("--preview", help="Directory to render JPEG page previews")
    parser.add_argument("--dpi", type=int, default=120, help="Preview DPI (default: 120)")
    args = parser.parse_args()

    weasyprint_bin = find_weasyprint()
    if not weasyprint_bin:
        print("WeasyPrint not found. Install: pip install weasyprint", file=sys.stderr)
        sys.exit(1)

    export_pdf(args.html_path, args.output_pdf, weasyprint_bin)

    if args.preview:
        render_previews(args.output_pdf, args.preview, args.dpi)


if __name__ == "__main__":
    main()
