#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 11-北齐书 的 50 卷 Markdown 打包为 EPUB（繁体 / 简体各一）。

用法（在 workspace 根目录）：
    python3 tools/build_epub.py

输出：
    11-北齐书/北齊書_點校本_繁体.epub
    11-北齐书/北齊書_點校本_简体.epub

EPUB 结构（EPUB3 + EPUB2 ncx 兼容）：
    mimetype（stored）
    META-INF/container.xml
    OEBPS/style.css
    OEBPS/nav.xhtml          目录（EPUB3）
    OEBPS/toc.ncx            目录（EPUB2 兼容）
    OEBPS/content.opf        清单与元数据
    OEBPS/chap_NNN.xhtml     每卷一章
"""
import glob
import html
import os
import re
import zipfile

TITLE = '北齊書（中華書局點校本）'
CREATOR = '[唐]李百藥 撰；中華書局點校本'
LANG = {'繁体': 'zh-Hant', '简体': 'zh-Hans'}
OUTNAME = {'繁体': '北齊書_點校本_繁体.epub', '简体': '北齊書_點校本_简体.epub'}

CONTAINER = '''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
'''

STYLE = '''body { font-family: serif; line-height: 1.75; margin: 0 5%; }
h1 { font-size: 1.3em; text-align: center; margin: 1em 0; }
h2 { font-size: 1.05em; margin: 1.4em 0 .5em; }
p { margin: .45em 0; text-indent: 2em; }
h1 + p { text-indent: 0; }
h2 + p { text-indent: 0; }
'''

COMMENT_RE = re.compile(r'<!--.*?-->', re.S)


def esc(s: str) -> str:
    return html.escape(s, quote=False)


def read_chapter(path):
    """返回 (标题, 正文HTML, 校勘记HTML)。"""
    raw = open(path, encoding='utf-8').read()
    raw = COMMENT_RE.sub('', raw)
    raw = '\n'.join(l for l in raw.split('\n') if '<!--' not in l)  # 丢弃残余未闭合注释行
    raw = raw.strip()
    lines = [l.rstrip() for l in raw.split('\n')]
    title = lines[0].lstrip('#').strip() if lines and lines[0].startswith('#') else os.path.basename(path)
    # 找到「校勘記」独立成行的位置
    cut = None
    for i, l in enumerate(lines):
        if l.strip() in ('校勘記', '校勘记'):
            cut = i
            break
    body_lines = lines[1:cut] if cut else lines[1:]
    note_lines = lines[cut + 1:] if cut else []

    def to_html(ls):
        out = []
        buf = []
        for l in ls:
            if not l.strip():
                if buf:
                    out.append('<p>' + esc(''.join(buf).strip()) + '</p>')
                    buf = []
                continue
            if l.startswith('〔') and buf:
                out.append('<p>' + esc(''.join(buf).strip()) + '</p>')
                buf = []
            buf.append(l.strip())
        if buf:
            out.append('<p>' + esc(''.join(buf).strip()) + '</p>')
        return '\n'.join(out)

    body_html = to_html(body_lines)
    note_html = ('<h2>校勘記</h2>\n' + to_html(note_lines)) if note_lines else ''
    return title, body_html, note_html


def chapter_xhtml(title, body_html, note_html):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="zh">
<head>
<meta charset="UTF-8"/>
<title>{esc(title)}</title>
<link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
<h1>{esc(title)}</h1>
{body_html}
{note_html}
</body>
</html>
'''


def build(kind, md_dir, out_path):
    files = sorted(glob.glob(os.path.join(md_dir, '*.md')),
                   key=lambda p: int(re.match(r'(\d+)', os.path.basename(p)).group(1)))
    assert len(files) == 50, f'{kind}: 找到 {len(files)} 卷，应为 50'
    chapters = [read_chapter(p) for p in files]
    lang = LANG[kind]

    manifest_items, spine_items, nav_lis, ncx_points = [], [], [], []
    for i, (title, _, _) in enumerate(chapters, 1):
        name = f'chap_{i:03d}.xhtml'
        manifest_items.append(f'<item id="c{i:03d}" href="{name}" media-type="application/xhtml+xml"/>')
        spine_items.append(f'<itemref idref="c{i:03d}"/>')
        nav_lis.append(f'<li><a href="{name}">{esc(title)}</a></li>')
        ncx_points.append(
            f'<navPoint id="n{i:03d}" playOrder="{i}"><navLabel><text>{esc(title)}</text>'
            f'</navLabel><content src="{name}"/></navPoint>')

    opf = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="{lang}">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:title id="uid">{esc(TITLE)}</dc:title>
<dc:creator>{esc(CREATOR)}</dc:creator>
<dc:language>{lang}</dc:language>
<dc:publisher>中華書局（點校本）；本 EPUB 由點校本 Markdown 轉製</dc:publisher>
<meta property="dcterms:modified">2026-01-01T00:00:00Z</meta>
</metadata>
<manifest>
<item id="css" href="style.css" media-type="text/css"/>
<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
{''.join(manifest_items)}
</manifest>
<spine toc="ncx">
{''.join(spine_items)}
</spine>
</package>
'''

    nav = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{lang}">
<head><meta charset="UTF-8"/><title>目錄</title></head>
<body><nav epub:type="toc" id="toc"><h1>目錄</h1><ol>
{''.join(nav_lis)}
</ol></nav></body>
</html>
'''

    ncx = f'''<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
<head><meta name="dtb:uid" content="uid"/></head>
<docTitle><text>{esc(TITLE)}</text></docTitle>
<navMap>
{''.join(ncx_points)}
</navMap>
</ncx>
'''

    if os.path.exists(out_path):
        os.remove(out_path)
    with zipfile.ZipFile(out_path, 'w') as z:
        z.writestr(zipfile.ZipInfo('mimetype'), 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
        z.writestr('META-INF/container.xml', CONTAINER, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('OEBPS/style.css', STYLE, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('OEBPS/content.opf', opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('OEBPS/nav.xhtml', nav, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr('OEBPS/toc.ncx', ncx, compress_type=zipfile.ZIP_DEFLATED)
        for i, (title, body_html, note_html) in enumerate(chapters, 1):
            z.writestr(f'OEBPS/chap_{i:03d}.xhtml', chapter_xhtml(title, body_html, note_html),
                       compress_type=zipfile.ZIP_DEFLATED)
    size = os.path.getsize(out_path)
    print(f'{kind}: {out_path}  ({size/1024/1024:.2f} MB, {len(chapters)} chapters)')


def main():
    base = sorted(glob.glob('history-24-north-qi/11-*'))[0]
    for kind in ('繁体', '简体'):
        md_dir = os.path.join(base, kind)
        out = os.path.join(base, OUTNAME[kind])
        build(kind, md_dir, out)


if __name__ == '__main__':
    main()
