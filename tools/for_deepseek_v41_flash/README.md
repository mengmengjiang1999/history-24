# for_deepseek_v41_flash OCR 工具链

这套工具是从 session `459370cd-60d4-4489-b00b-be4f5d208339` 已经跑通的点校本 PDF OCR 流程中抽取的可复用脚本。原会话的脚本在 `/tmp/h24/`，依赖 `/tmp` 绝对路径和 `lean-cn-history` 工作目录；这里改为可配置路径，放进 `history-24` 仓库的 `tools/for_deepseek_v41_flash/`，随仓库复用。

> OCR 只用于定位和参照。正文以中华书局点校本 PDF 书影为准；`layer.txt` 和 OCR 结果都不能直接当作转录正文，未辨清的字记入未决，不猜补。

## 文件

| 文件 | 用途 |
| --- | --- |
| `ocr_page.py` | 核心：渲染 PDF 页 → 旋转复原 → PP-OCRv6、PP-OCRv4、PDF 文字层三路输出 |
| `crop_ocr.py` | 疑字/小字/注号复核：按比例裁剪并以 600、900 等高 dpi 重渲染后 OCR |
| `compare_text.py` | 将新 OCR 与旧四库/旧转录按锚文对齐，列出异文，辅助定位 OCR 错误 |
| `glyph_ascii.py` | 把局部字形裁图转成 ASCII，便于在没有图像输入时查看字形 |
| `common.py` | 共用 PDF 查找、页面渲染、行排序等函数 |
| `requirements.txt` | 已验证可用的 Python 依赖版本 |

## 环境

已验证的环境是 `/tmp/ocrenv/bin/python`（Python 3.9.6，rapidocr 3.10.1 + rapidocr_onnxruntime 1.4.4）。如果它会话结束后仍在，可以直接：

```bash
PY=/tmp/ocrenv/bin/python
```

需要重建环境时：

```bash
cd "$(git rev-parse --show-toplevel)/tools/for_deepseek_v41_flash"
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
PY=.venv/bin/python
```

## PDF 位置与输出目录

脚本默认从 `tools/` 向上查找 `lean-cn-history/点校本二十四史精装版`（也兼容 `点校本二十四史精装版`），找不到时使用 `/Users/mmj/Projects/github/lean-cn-history/点校本二十四史精装版`。也可显式指定或设置环境变量：

```bash
export HISTORY24_PDF_ROOT=/Users/mmj/Projects/github/lean-cn-history/点校本二十四史精装版
export HISTORY24_OCR_OUT=/tmp/history24-ocr   # 默认输出位置
```

魏书各册文件号（`10.魏书.八册PDF/`）：

| 文件号 | 册 | 卷 |
| --- | --- | --- |
| `10066` | 一 | 卷一至一二 |
| `10067` | 二 | 卷一三至二九 |
| `10068` | 三 | 卷三〇至五〇 |
| `10069` | 四 | 卷五一至六八 |
| `10070` | 五 | 卷六九至八八 |
| `10071` | 六 | 卷八九至一〇四 |
| `10072` | 七 | 卷一〇五至一〇七 |
| `10073` | 八 | 卷一〇八至一一四 |

## 常用命令

```bash
cd "$(git rev-parse --show-toplevel)/tools/for_deepseek_v41_flash"
PY=/tmp/ocrenv/bin/python

# 1) 两页书影 + 双 OCR + 文字层，输出到 /tmp/history24-ocr/10066/p050/ 等
$PY ocr_page.py 10066 50-51

# 2) 900 dpi 局部复核（框为旋转后页面的 x0,y0,x1,y1 比例，0..1）
$PY crop_ocr.py 10066 50 --box 0.12,0.655,0.97,0.73 --dpi 900 --label line

# 2b) 整页高分辨率（只在需要时用，输出在 <out>/<vol>/hi/）
$PY crop_ocr.py 10066 50 --box 0,0,1,1 --dpi 600 --label full

# 3) 与旧本对齐定位异文
$PY compare_text.py old.txt '舊本文句的起點' /tmp/history24-ocr/10066/p050/v6.json

# 4) 查看局部字形
$PY glyph_ascii.py /tmp/history24-ocr/10066/hi/p050_900_...png \
  --crop 120,300,190,390 --cols 120
```

`ocr_page.py` 输出目录结构：

```text
<HISTORY24_OCR_OUT>/<vol>/p<三位 PDF 页>/
  page.png   旋转复原后的 300 dpi 页图
  v6.json    PP-OCRv6（繁体/chi_tra）识别结果，含 y/x/h/w/text/score
  v6.txt     按阅读顺序拼接的 v6 文本
  v4.json    PP-OCRv4 识别结果，标点通常更好
  v4.txt
  layer.txt  扫描件自带 _text.pdf 文字层（辅助定位，不可直接录入）
```

`crop_ocr.py` 输出在 `<HISTORY24_OCR_OUT>/<vol>/hi/`，文件名包含 PDF 页、dpi、裁剪框和 `--label`，并额外写出 `_v6.json`、`_v6.txt` 等。

## 原会话的 OCR 流程要点

1. **先定页码**：先确定每册「印刷第 1 页」对应哪个 PDF 页；之后按偏移换算印刷页。每批同时记录 PDF 页序和印刷页码。
2. **页面 OCR**：扫描页在原 PDF 中顺时针横放 90°，脚本默认逆时针旋转 90° 复原。300 dpi 出 `v6`、`v4`、`layer` 三路。
3. **读法**：以 `v6` 定繁体字形，以 `v4` 和 `layer` 定标点、定位；再对照旧四库本和上下文。
4. **疑字放大**：人名、地名、纪年、干支、数字、小字校勘记、注号，用 600–900 dpi 或局部裁剪重跑，多引擎、多分辨率、文字层、旧本互相对照。仍不能定的写「未决」，不凭通顺补改。
5. **原书字形照录**：异体字、避讳字、形似讹字、删字/补字照书影；不据他书或通行本改字。
6. **记录可追溯**：每批记录册号、PDF 页、印刷页、卷篇、依据和未决项；改动既有正文时记录改前改后。

原会话还说，`_text.pdf` 的文字层本身误识较多，只能配校；不能把 OCR 或文字层直接当正文。

## 备注

- 这套工具只负责取字/复核，不负责 evidence 登记、README 进度或提交 PR；这些仍按当前仓库 `agent.md` 执行。
- 输出默认写 `/tmp`，不会进入仓库。需要保留某批输出时设置 `HISTORY24_OCR_OUT` 到工作区外的持久目录。
- 本文件夹随 `history-24` 仓库版本管理；workspace 根目录 `tools/` 下其他 agent 的 tesseract 等临时脚本不在本仓库中，两者不要互相覆盖。工具链合入 `main` 后，其他 worktree 合并 `main` 即可获得。
