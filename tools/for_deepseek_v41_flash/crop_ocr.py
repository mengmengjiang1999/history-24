#!/usr/bin/env python3
"""High-resolution crop OCR for uncertain glyphs, note markers and fine print.

The box is given as fractions of the already-rotated page:
``x0,y0,x1,y1`` in the range 0..1.  A full page crop (``0,0,1,1``) at 600 or
900 dpi gives a high-resolution copy for inspecting small characters.

Example:
    # left/top quarter of Wei Shu volume 10066 PDF page 50 at 900 dpi
    python crop_ocr.py 10066 50 --box 0.0,0.25,0.5,0.5 --dpi 900 --label note
    python crop_ocr.py 10066 50 --box 0,0,1,1 --dpi 600 --label full

Outputs go to ``<out>/<vol>/hi/`` (PNG + JSON + TXT for each engine).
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
    render_page,
    sort_lines,
    write_lines_json,
)


def parse_box(value: str) -> tuple[float, float, float, float]:
    parts = [float(part) for part in value.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("box 格式为 x0,y0,x1,y1")
    x0, y0, x1, y1 = parts
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        raise argparse.ArgumentTypeError(
            "box 需满足 0 <= x0 < x1 <= 1 且 0 <= y0 < y1 <= 1"
        )
    return x0, y0, x1, y1


def _fmt_box(box: tuple[float, float, float, float]) -> str:
    return "-".join(f"{value:g}" for value in box)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="高分辨率裁剪 OCR（PP-OCRv6 / PP-OCRv4）"
    )
    parser.add_argument("vol", help="册号/文件号，如 10066")
    parser.add_argument("pages", help="PDF 页，如 50 或 50-51")
    parser.add_argument(
        "--box", required=True, type=parse_box,
        help="旋转后页面的归一化裁剪框 x0,y0,x1,y1",
    )
    parser.add_argument("--dpi", type=int, default=600, help="渲染分辨率，默认 600")
    parser.add_argument(
        "--rotate", type=int, default=90, choices=[0, 90, 180, 270],
        help="渲染后旋转角度（默认 90）",
    )
    parser.add_argument("--pdf-root", default=None)
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--label", default="", help="输出文件名附加标签")
    parser.add_argument(
        "--engines", default="v6,v4",
        help="逗号分隔的引擎，可用 v6,v4；默认都跑",
    )
    args = parser.parse_args()

    engines = {item.strip() for item in args.engines.split(",") if item.strip()}
    unknown = engines - {"v6", "v4"}
    if unknown:
        parser.error(f"未知引擎: {', '.join(sorted(unknown))}")

    rotate = parse_rotate(args.rotate)
    pdf_path = find_pdf(args.vol, args.pdf_root)
    out_root = (
        Path(args.out_dir).expanduser() if args.out_dir else default_out_root()
    )
    outdir = out_root / str(args.vol) / "hi"
    outdir.mkdir(parents=True, exist_ok=True)

    v6 = v4 = None
    if "v6" in engines:
        from rapidocr import LangRec, RapidOCR

        v6 = RapidOCR(
            params={
                "Rec.lang_type": LangRec.CHINESE_CHT,
                "Global.log_level": "error",
            }
        )
    if "v4" in engines:
        from rapidocr_onnxruntime import RapidOCR as RapidOCR4

        v4 = RapidOCR4()

    x0, y0, x1, y1 = args.box
    for page_no in parse_pages(args.pages):
        img = render_page(pdf_path, page_no, args.dpi, rotate)
        width, height = img.size
        crop_box = (
            int(x0 * width),
            int(y0 * height),
            int(x1 * width),
            int(y1 * height),
        )
        crop = img.crop(crop_box)

        stem = f"p{page_no:03d}_{args.dpi}_{_fmt_box(args.box)}"
        if args.label:
            stem += f"_{args.label}"
        crop_path = outdir / f"{stem}.png"
        crop.save(crop_path)
        print(
            f"===== {args.vol} PDF {page_no} box "
            f"{_fmt_box(args.box)} {crop.size} -> {crop_path} ====="
        )

        if v6 is not None:
            result6 = v6(str(crop_path))
            lines6 = (
                sort_lines(zip(result6.boxes, result6.txts, result6.scores))
                if getattr(result6, "txts", None)
                else []
            )
            write_lines_json(outdir / f"{stem}_v6.json", lines6)
            (outdir / f"{stem}_v6.txt").write_text(
                lines_to_text(lines6), encoding="utf-8"
            )
            print(f"-- v6 ({len(lines6)} lines) --")
            for line in lines6:
                print(f"{int(line['y']):5d} {int(line['x']):5d} {line['text']}")

        if v4 is not None:
            result4, _ = v4(str(crop_path))
            lines4 = sort_lines(result4) if result4 else []
            write_lines_json(outdir / f"{stem}_v4.json", lines4)
            (outdir / f"{stem}_v4.txt").write_text(
                lines_to_text(lines4), encoding="utf-8"
            )
            print(f"-- v4 ({len(lines4)} lines) --")
            for line in lines4:
                print(f"{int(line['y']):5d} {int(line['x']):5d} {line['text']}")


if __name__ == "__main__":
    main()
