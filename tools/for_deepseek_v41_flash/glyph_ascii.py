#!/usr/bin/env python3
"""Render an image crop as ASCII art for checking an uncertain glyph.

Useful when the model cannot inspect images directly.  Crop coordinates are in
pixels of the given image; if omitted, the whole image is used.

Example:
    python ascii_view.py /tmp/history24-ocr/10066/hi/p050_900_....png \
        --crop 120,300,190,390 --cols 120
"""
from __future__ import annotations

import argparse

import numpy as np
from PIL import Image


def main() -> None:
    parser = argparse.ArgumentParser(description="把图片区域转成 ASCII 字形图")
    parser.add_argument("image", help="PNG/JPEG 图片路径")
    parser.add_argument(
        "--crop", default=None,
        help="可选，像素坐标 x0,y0,x1,y1；缺省用整图",
    )
    parser.add_argument("--cols", type=int, default=120, help="输出列数，默认 120")
    parser.add_argument("--thresh", type=int, default=140, help="墨迹阈值，默认 140")
    parser.add_argument("--invert", action="store_true", help="反色图片")
    args = parser.parse_args()

    im = Image.open(args.image).convert("L")
    if args.crop:
        x0, y0, x1, y1 = [
            int(float(part)) for part in args.crop.split(",")
        ]
        im = im.crop((x0, y0, x1, y1))

    arr = np.array(im)
    if args.invert:
        arr = 255 - arr
    ink = arr < args.thresh

    ys = np.where(ink.any(axis=1))[0]
    xs = np.where(ink.any(axis=0))[0]
    if len(ys) == 0:
        print("empty")
        return
    ink = ink[ys[0] : ys[-1] + 1, xs[0] : xs[-1] + 1]

    height, width = ink.shape
    cols = args.cols
    rows = max(1, int(round(cols * height / width * 0.5)))
    for row in range(rows):
        y0 = int(row * height / rows)
        y1 = max(y0 + 1, int((row + 1) * height / rows))
        line = []
        for col in range(cols):
            x0 = int(col * width / cols)
            x1 = max(x0 + 1, int((col + 1) * width / cols))
            fraction = ink[y0:y1, x0:x1].mean()
            line.append("#" if fraction > 0.25 else ("+" if fraction > 0.08 else " "))
        print("".join(line))


if __name__ == "__main__":
    main()
