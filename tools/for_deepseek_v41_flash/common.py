#!/usr/bin/env python3
"""Shared helpers for the 点校本 OCR toolchain.

The scans in the 点校本二十四史精装版 PDFs are laid out vertically and stored
rotated 90 degrees clockwise.  Rendering helpers rotate them counter-clockwise
by default so the text lines run horizontally again.
"""
from __future__ import annotations

import os
import re
from pathlib import Path


DEFAULT_PDF_SUBDIR = "点校本二十四史精装版"


def default_pdf_root() -> Path:
    """Locate 点校本二十四史精装版 without relying on the current directory."""
    env = os.environ.get("HISTORY24_PDF_ROOT")
    if env:
        return Path(env).expanduser()

    here = Path(__file__).resolve()
    for parent in (here.parent, *here.parents):
        for candidate in (
            parent / "lean-cn-history" / DEFAULT_PDF_SUBDIR,
            parent / DEFAULT_PDF_SUBDIR,
        ):
            if candidate.is_dir():
                return candidate
    return Path(
        "/Users/mmj/Projects/github/lean-cn-history", DEFAULT_PDF_SUBDIR
    )


def default_out_root() -> Path:
    """Where OCR caches are written. Override with HISTORY24_OCR_OUT."""
    env = os.environ.get("HISTORY24_OCR_OUT")
    if env:
        return Path(env).expanduser()
    return Path("/tmp/history24-ocr")


def find_pdf(
    vol: str,
    pdf_root: str | os.PathLike | None = None,
    text_layer: bool = False,
) -> Path:
    """Find ``<vol>.*.pdf`` below *pdf_root*.

    ``text_layer=False`` selects the plain scan PDF (the normal transcription
    source); ``text_layer=True`` selects the companion ``*_text.pdf`` which
    carries the embedded but often inaccurate OCR text layer.
    """
    root = Path(pdf_root).expanduser() if pdf_root else default_pdf_root()
    pattern = f"{vol}.*.pdf"
    matches = sorted(root.rglob(pattern))
    wanted = [
        path
        for path in matches
        if path.name.endswith("_text.pdf") == bool(text_layer)
    ]
    if not wanted:
        kind = "文字层 PDF" if text_layer else "书影 PDF"
        raise FileNotFoundError(
            f"找不到 {vol} 的{kind}（在 {root} 下搜索 {pattern}）"
        )
    return wanted[0]


def parse_pages(spec: str) -> list[int]:
    """Parse ``1,3-5`` into [1, 3, 4, 5]."""
    pages: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            pages.extend(range(int(start), int(end) + 1))
        else:
            pages.append(int(part))
    return pages


def parse_rotate(value: int | str) -> int:
    degrees = int(value) % 360
    if degrees % 90 != 0:
        raise ValueError("rotate must be a multiple of 90")
    return degrees


def render_page(
    pdf_path: str | os.PathLike,
    pageno: int,
    dpi: int = 300,
    rotate: int = 90,
):
    """Render a 1-based PDF page to a PIL image, rotated back to horizontal."""
    import fitz
    from PIL import Image

    doc = fitz.open(str(pdf_path))
    try:
        if not (1 <= pageno <= doc.page_count):
            raise IndexError(
                f"PDF {pdf_path} 只有 {doc.page_count} 页，请求第 {pageno} 页"
            )
        page = doc[pageno - 1]
        pix = page.get_pixmap(dpi=dpi)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    finally:
        doc.close()

    degrees = parse_rotate(rotate)
    if degrees:
        img = img.rotate(degrees, expand=True)
    return img


def read_text_layer(pdf_path: str | os.PathLike, pageno: int) -> str:
    """Return the embedded text layer for a 1-based page, or '' if absent."""
    import fitz

    doc = fitz.open(str(pdf_path))
    try:
        if not (1 <= pageno <= doc.page_count):
            return ""
        return doc[pageno - 1].get_text()
    finally:
        doc.close()


def sort_lines(raw_lines) -> list[dict]:
    """Convert RapidOCR boxes to dicts and sort top-to-bottom, left-to-right."""
    out: list[dict] = []
    for item in raw_lines:
        box, text, score = item
        ys = [float(point[1]) for point in box]
        xs = [float(point[0]) for point in box]
        out.append(
            {
                "y": min(ys),
                "x": min(xs),
                "h": max(ys) - min(ys),
                "w": max(xs) - min(xs),
                "text": str(text),
                "score": float(score),
            }
        )
    out.sort(key=lambda line: (line["y"], line["x"]))
    return out


def lines_to_text(lines: list[dict]) -> str:
    return "\n".join(str(line["text"]) for line in lines)


def write_lines_json(path: str | os.PathLike, lines: list[dict]) -> None:
    import json

    Path(path).write_text(
        json.dumps(lines, ensure_ascii=False, indent=1), encoding="utf-8"
    )


def clean_cjk(text: str) -> str:
    """Keep CJK ideographs only; used for comparing OCR with an old text."""
    return re.sub(r"[^\u3400-\u9fff\uf900-\ufaff]", "", text)
