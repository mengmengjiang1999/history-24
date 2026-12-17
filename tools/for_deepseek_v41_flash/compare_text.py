#!/usr/bin/env python3
"""Compare an OCR stream with an older reference text to flag disagreements.

Typical use in session-459370cd: align freshly OCR'd text against an old
Siku/Wen-yuan-ge transcription to locate possible OCR errors.  The old text is
only a locating aid; the page image remains the authority.

Only CJK ideographs are compared; punctuation, spaces and page labels are
ignored.

Example:
    python compare_text.py old.txt "元皇帝諱俟立" ocr.txt
    python compare_text.py old.txt "元皇帝諱俟立" /tmp/history24-ocr/10066/p050/v6.json
"""
from __future__ import annotations

import argparse
import difflib
import json
from pathlib import Path

from common import clean_cjk


def load_ocr_text(path: str | Path) -> str:
    path = Path(path)
    if path.suffix.lower() == ".json":
        lines = json.loads(path.read_text(encoding="utf-8"))
        return "\n".join(str(line.get("text", "")) for line in lines)
    return path.read_text(encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="按旧本定位 OCR 异文（只比较汉字）"
    )
    parser.add_argument("old", help="旧本/参考文本文件")
    parser.add_argument("anchor", help="旧本中与本段 OCR 起点对应的锚文")
    parser.add_argument("ocr", help="OCR 文本文件；也支持 ocr_page.py 的 JSON")
    parser.add_argument(
        "--extra", type=int, default=40,
        help="旧本对齐片段比 OCR 多取的汉字数，默认 40",
    )
    args = parser.parse_args()

    old = clean_cjk(Path(args.old).read_text(encoding="utf-8"))
    ocr = clean_cjk(load_ocr_text(args.ocr))
    anchor = clean_cjk(args.anchor)

    if not anchor:
        parser.error("anchor 清洗后为空，请提供包含汉字的锚文")
    position = old.find(anchor)
    if position < 0:
        raise SystemExit(f"旧本中找不到锚文: {anchor}")

    segment = old[position : position + len(ocr) + args.extra]
    matcher = difflib.SequenceMatcher(None, segment, ocr, autojunk=False)
    print(
        f"anchor_pos={position} old_segment_len={len(segment)} "
        f"ocr_len={len(ocr)} similarity={matcher.ratio():.3f}"
    )
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        old_context = segment[max(0, i1 - 6) : i2 + 6]
        ocr_context = ocr[max(0, j1 - 6) : j2 + 6]
        print(
            f"[{tag}] old:{segment[i1:i2]!r} ocr:{ocr[j1:j2]!r} "
            f"| old…{old_context}… ocr…{ocr_context}…"
        )


if __name__ == "__main__":
    main()
