#!/usr/bin/env python3
"""
Reorder PDF pages for 2-up duplex printing (short-edge flip) so that each
cut half has consecutive front/back pages. Pages per sheet is 2x1 with
horizontal page order.

Example:
  input pages: 1 2 3 4
  output order: 1 3 2 4
Printing 2-up duplex yields:
  front: 1|3
  back:  2|4
After cutting, each half is consecutive (1/2, 3/4).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Reorder pages for 2-up duplex printing so each cut half has "
            "consecutive front/back pages."
        )
    )
    parser.add_argument("input_pdf", type=Path, help="Path to the input PDF.")
    parser.add_argument(
        "--pages",
        type=str,
        default="",
        help="Page selection like '1,12-17'. Defaults to all pages.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Output directory (default: ./output).",
    )
    parser.add_argument(
        "--no-pad",
        action="store_true",
        help="Do not pad to a multiple of 4 pages with blanks.",
    )
    return parser.parse_args()


def reorder_indices(total_pages: int) -> list[int]:
    order: list[int] = []
    for i in range(0, total_pages, 4):
        order.extend([i, i + 2, i + 1, i + 3])
    return order


def format_page_tag(indices: list[int], total_pages: int) -> str:
    if len(indices) == total_pages and indices == list(range(total_pages)):
        return "all"

    parts: list[str] = []
    start = prev = indices[0]
    for idx in indices[1:]:
        if idx == prev + 1:
            prev = idx
            continue
        parts.append(f"{start + 1}" if start == prev else f"{start + 1}-{prev + 1}")
        start = prev = idx
    parts.append(f"{start + 1}" if start == prev else f"{start + 1}-{prev + 1}")
    return "p" + "_".join(parts)


def parse_page_spec(spec: str, total_pages: int) -> list[int]:
    if not spec:
        return list(range(total_pages))
    if spec.strip().lower() == "all":
        return list(range(total_pages))

    indices: list[int] = []
    for part in spec.split(","):
        part = "".join(part.split())
        if not part:
            continue
        if "-" in part:
            start_str, end_str = part.split("-", 1)
            if start_str and end_str:
                start = int(start_str)
                end = int(end_str)
            elif start_str:
                start = int(start_str)
                end = total_pages
            elif end_str:
                start = 1
                end = int(end_str)
            else:
                raise ValueError(f"Invalid range: '{part}'")
            if start < 1 or end < 1:
                raise ValueError(f"Invalid range: '{part}'")
            if start > end:
                raise ValueError(f"Invalid range: '{part}'")
            indices.extend(range(start - 1, end))
        else:
            page_num = int(part)
            if page_num < 1:
                raise ValueError(f"Invalid page: '{part}'")
            indices.append(page_num - 1)

    if not indices:
        raise ValueError("No pages selected.")
    for idx in indices:
        if idx >= total_pages:
            raise ValueError(f"Page out of range: {idx + 1}")
    return indices


def main() -> None:
    args = parse_args()
    reader = PdfReader(str(args.input_pdf))
    if not reader.pages:
        raise SystemExit("Input PDF has no pages.")

    total_pages = len(reader.pages)
    try:
        selected_indices = parse_page_spec(args.pages, total_pages)
    except ValueError as exc:
        raise SystemExit(str(exc))

    selected_pages = [reader.pages[i] for i in selected_indices]
    selected_total = len(selected_pages)
    pad = 0 if args.no_pad else (4 - (total_pages % 4)) % 4
    pad = 0 if args.no_pad else (4 - (selected_total % 4)) % 4
    padded_total = selected_total + pad

    first_box = selected_pages[0].mediabox
    blank_width = float(first_box.width)
    blank_height = float(first_box.height)

    writer = PdfWriter()
    order = reorder_indices(padded_total)
    for idx in order:
        if idx < selected_total:
            writer.add_page(selected_pages[idx])
        else:
            writer.add_blank_page(width=blank_width, height=blank_height)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    page_tag = format_page_tag(selected_indices, total_pages)
    output_path = args.output_dir / f"{args.input_pdf.stem}_{page_tag}.pdf"
    with output_path.open("wb") as f:
        writer.write(f)


if __name__ == "__main__":
    main()
