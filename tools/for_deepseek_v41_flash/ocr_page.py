#!/usr/bin/env python3
"""Render 点校本 scan pages and OCR them with two engines plus text layer.

This is the core step from session-459370cd-60d4-4489-b00b-be4f5d208339:

* PP-OCRv6 (rapidocr, ``chinese_cht``) is usually best for traditional glyphs.
* PP-OCRv4 (rapidocr_onnxruntime) is usually better for punctuation.
* The companion ``*_text.pdf`` text layer helps with locating/punctuation but
  is itself unreliable OCR and must not be copied into the transcription.

Example:
    python ocr_page.py 10066 50-51
    python ocr_page.py 10066 50 --dpi 600 --out-dir /tmp/ocr-hi
"""
from __future__ import annotations

import argparse
from pathlib import Path

from common import (
    default_out_root,
    find_pdf,
    lines_to_text,
    parse_pages,
    parse_rotate,
    read_text_layer,
    render_page,
    sort_lines,
    write_lines_json,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="渲染点校本 PDF 页面，导出 v6/v4 OCR 与文字层"
    )
    parser.add_argument("vol", help="册号/文件号，如 10066")
    parser.add_argument("pages", help="PDF 页，如 50-51 或 50,52")
    parser.add_argument("--dpi", type=int, default=300, help="渲染分辨率，默认 300")
    parser.add_argument(
        "--rotate", type=int, default=90, choices=[0, 90, 180, 270],
        help="渲染后旋转角度（默认 90，复原横放扫描）",
    )
    parser.add_argument(
        "--pdf-root", default=None,
        help="点校本 PDF 根目录；默认自动查找或使用 HISTORY24_PDF_ROOT",
    )
    parser.add_argument(
        "--out-dir", default=None,
        help="输出根目录；默认 /tmp/history24-ocr 或 HISTORY24_OCR_OUT",
    )
    args = parser.parse_args()

    rotate = parse_rotate(args.rotate)
    raw_pdf = find_pdf(args.vol, args.pdf_root)
    try:
        text_pdf = find_pdf(args.vol, args.pdf_root, text_layer=True)
    except FileNotFoundError:
        text_pdf = None

    out_root = (
        Path(args.out_dir).expanduser() if args.out_dir else default_out_root()
    )

    from rapidocr import LangRec, RapidOCR
    from rapidocr_onnxruntime import RapidOCR as RapidOCR4

    v6 = RapidOCR(
        params={
            "Rec.lang_type": LangRec.CHINESE_CHT,
            "Global.log_level": "error",
        }
    )
    v4 = RapidOCR4()

    for page_no in parse_pages(args.pages):
        outdir = out_root / str(args.vol) / f"p{page_no:03d}"
        outdir.mkdir(parents=True, exist_ok=True)

        img = render_page(raw_pdf, page_no, args.dpi, rotate)
        page_png = outdir / "page.png"
        img.save(page_png)

        result6 = v6(str(page_png))
        lines6 = (
            sort_lines(zip(result6.boxes, result6.txts, result6.scores))
            if getattr(result6, "txts", None)
            else []
        )
        write_lines_json(outdir / "v6.json", lines6)
        (outdir / "v6.txt").write_text(lines_to_text(lines6), encoding="utf-8")

        result4, _ = v4(str(page_png))
        lines4 = sort_lines(result4) if result4 else []
        write_lines_json(outdir / "v4.json", lines4)
        (outdir / "v4.txt").write_text(lines_to_text(lines4), encoding="utf-8")

        layer = read_text_layer(text_pdf, page_no) if text_pdf else ""
        (outdir / "layer.txt").write_text(layer, encoding="utf-8")

        print(
            f"== {args.vol} PDF {page_no} | v6 {len(lines6)} lines, "
            f"v4 {len(lines4)} lines, layer {len(layer)} chars -> {outdir}"
        )


if __name__ == "__main__":
    main()
