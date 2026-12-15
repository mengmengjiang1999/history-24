# 二十四史 · 原文目录

本仓库作为 Lean 项目的 `data/` 子模块。校订清单中的路径以主项目为起点，在本仓库内查阅时去掉 `data/` 前缀。

## 校对依据

正文、标点和表格以本地 `data/点校本二十四史精装版/` 中的中华书局《点校本二十四史》原页书影为准。全套按文件名清点为 24 部、241 册，总序号 001 至 241。每册配有同名 `_text.pdf`，仅用于检索定位。PDF 留在本地，不纳入 Git。具体版次以各册版权页为准。

校对时记录书名、卷篇、册号、印刷页码及从 1 起算的 PDF 页序，区分正文、注文与校勘记。例如核对《汉书》卷四十六，先查第七册（文件号 `02017`）。遇到异文保留原转录和出处，另记书影读法。尚未回查书影的既有引文仍按原来源引用。不同史书之间的记载分歧分别保留。

### 首轮校订范围

[逐条校订记录](evidence/collation.tsv)列出文件、行号、原读、校读、五位册号、PDF 页序和核对方式。简体 19 处、文渊阁纯文本 530 处。全文仍待逐页校对。

- **书影**共 19 处，逐处查看原版 PDF。例如《汉书》卷四十六第七册第 2200 页（02017，PDF 第 418 页）作「代大陵人也」。
- **月后干支双证**共 530 处，自动校订，抽查书影。初筛忽略标点并统一简繁，使用目标字前后各四字定位。仅在明确的月份后校正「己、已、巳」相混的非法干支，校后九字须同时见于同书另一份转录及对应页的 PDF 文字层。文字层存在误识，此批仍需逐页复核。
- 两版注释、断句与异文保留各自的读法。当前筛查无法证明缺表、缺卷、脱文或正文与注文混排已解决。

另有 14 份文渊阁文件在卷首混入重复片段。共去除 278,525 个重复字符，未计入字词校订。[重复片段清单](evidence/wyg-duplicates.tsv)记录每段在原文件和保留文件中的起点、长度及 SHA-256。位置从 1 起算，忽略换行，按本批字词校订前的文本计。删除的片段能从保留文本逐字还原。去重后部分末卷仅剩开头，不能据此认为原卷完整。

### 第二轮校订

本轮校订文渊阁本 231 处。限定为简体本标点独立断出的干支日，修订后干支前后各五个字须分别与同书简体本及点校本文字层相合，且匹配位置唯一。仅调整不合法的干支中混用的「己、已、巳」。[简体旁证](evidence/date-witnesses.tsv)与[校订记录](evidence/collation.tsv)按路径、行号及校后短语关联。

[逐册进度](evidence/volumes.tsv)按原 PDF 从 1 起计页。`reviewed_ranges` 仅登记两套转录均完成逐页核对的范围，连字符单独出现表示尚未登记。自动核对、抽检与仅核对正文的范围不计入整页完成数。缺卷、缺表、无对应注文或版本差异逐项记录，不将另一版本的内容当成文渊阁原文。

[核对笔记](evidence/review.md)记录具体页段及未决问题。

## 转录目录

每书一个目录，两个来源各自保存。点**简体**文件数浏览分卷文本，点**文渊阁**文件数打开该书的[纯文本目录](#文渊阁本纯文本)。原稿见最右列的上游固定版本。索引列出两种来源的文件路径、字节数、SHA-256 和待核标记。

| 序 | 书名 | 通行卷数 | 简体 | 文渊阁 | 省略 | 短篇 | 字形 | 文件 | 文渊阁来源 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 01 | [史记](01-史记/) | 130 | [130](01-史记/text/) | [129](01-史记/wyg-text/README.md) | 1 | 2 | 0 | [索引](01-史记/index.tsv) | [KR2a0002](https://github.com/kanripo/KR2a0002/tree/ed22ba62e35f1a86b049efd145416456305edb3e) |
| 02 | [汉书](02-汉书/) | 100 | [120](02-汉书/text/) | [102](02-汉书/wyg-text/README.md) | 9 | 3 | 0 | [索引](02-汉书/index.tsv) | [KR2a0007](https://github.com/kanripo/KR2a0007/tree/68795df7a89a067b6833eff979773f98c0031456) |
| 03 | [后汉书](03-后汉书/) | 120 | [130](03-后汉书/text/) | [125](03-后汉书/wyg-text/README.md) | 0 | 0 | 0 | [索引](03-后汉书/index.tsv) | [KR2a0009](https://github.com/kanripo/KR2a0009/tree/70b18eea416ce460b0fa7551b98c6c297df8710e) |
| 04 | [三国志](04-三国志/) | 65 | [66](04-三国志/text/) | [31](04-三国志/wyg-text/README.md) | 0 | 0 | 0 | [索引](04-三国志/index.tsv) | [KR2a0012](https://github.com/kanripo/KR2a0012/tree/3091efa84f2e555536999fad18203a7e474ffe48) |
| 05 | [晋书](05-晋书/) | 130 | [130](05-晋书/text/) | [34](05-晋书/wyg-text/README.md) | 1 | 0 | 0 | [索引](05-晋书/index.tsv) | [KR2a0015](https://github.com/kanripo/KR2a0015/tree/e981341a9cad788ea6a9748f9b5a6f0187b019d7) |
| 06 | [宋书](06-宋书/) | 100 | [100](06-宋书/text/) | [102](06-宋书/wyg-text/README.md) | 2 | 0 | 0 | [索引](06-宋书/index.tsv) | [KR2a0016](https://github.com/kanripo/KR2a0016/tree/ce8833ed5c90e2b454b885d430efe0a533bb09de) |
| 07 | [南齐书](07-南齐书/) | 59 | [60](07-南齐书/text/) | [61](07-南齐书/wyg-text/README.md) | 0 | 0 | 0 | [索引](07-南齐书/index.tsv) | [KR2a0017](https://github.com/kanripo/KR2a0017/tree/396ca3ffa7438a9ccf2f9dbcde2c70423ed6eefd) |
| 08 | [梁书](08-梁书/) | 56 | [57](08-梁书/text/) | [58](08-梁书/wyg-text/README.md) | 0 | 0 | 0 | [索引](08-梁书/index.tsv) | [KR2a0018](https://github.com/kanripo/KR2a0018/tree/262b7a12155ae82b64fee33a29981853b9cecc6d) |
| 09 | [陈书](09-陈书/) | 36 | [36](09-陈书/text/) | [37](09-陈书/wyg-text/README.md) | 0 | 0 | 0 | [索引](09-陈书/index.tsv) | [KR2a0019](https://github.com/kanripo/KR2a0019/tree/1650671d25dbcc71cefeae413e82eaefadd6ac0b) |
| 10 | [魏书](10-魏书/) | 114 | [131](10-魏书/text/) | [116](10-魏书/wyg-text/README.md) | 0 | 0 | 0 | [索引](10-魏书/index.tsv) | [KR2a0020](https://github.com/kanripo/KR2a0020/tree/e4a3c06313c2cadc973863a6d141a1126395acdd) |
| 11 | [北齐书](11-北齐书/) | 50 | [50](11-北齐书/text/) | [36](11-北齐书/wyg-text/README.md) | 0 | 0 | 0 | [索引](11-北齐书/index.tsv) | [KR2a0021](https://github.com/kanripo/KR2a0021/tree/1949e6bd3f2a9eeacb638d403c03cf0266502112) |
| 12 | [周书](12-周书/) | 50 | [51](12-周书/text/) | [52](12-周书/wyg-text/README.md) | 0 | 0 | 0 | [索引](12-周书/index.tsv) | [KR2a0022](https://github.com/kanripo/KR2a0022/tree/6e29882c31de66dba2a2227ab0a183f101429eb0) |
| 13 | [隋书](13-隋书/) | 85 | [86](13-隋书/text/) | [50](13-隋书/wyg-text/README.md) | 0 | 0 | 0 | [索引](13-隋书/index.tsv) | [KR2a0023](https://github.com/kanripo/KR2a0023/tree/e3ce1617e3b3cf43e9c209352dc29b317bf7f0b4) |
| 14 | [南史](14-南史/) | 80 | [80](14-南史/text/) | [81](14-南史/wyg-text/README.md) | 0 | 0 | 0 | [索引](14-南史/index.tsv) | [KR2a0024](https://github.com/kanripo/KR2a0024/tree/15943f2ff4e2595540c5e85281dbff373a31a3b5) |
| 15 | [北史](15-北史/) | 100 | [100](15-北史/text/) | [23](15-北史/wyg-text/README.md) | 0 | 0 | 0 | [索引](15-北史/index.tsv) | [KR2a0025](https://github.com/kanripo/KR2a0025/tree/a489d2ebc5cfe5c50759080eefb3f9e170192af3) |
| 16 | [旧唐书](16-旧唐书/) | 200 | [215](16-旧唐书/text/) | [188](16-旧唐书/wyg-text/README.md) | 0 | 0 | 0 | [索引](16-旧唐书/index.tsv) | [KR2a0026](https://github.com/kanripo/KR2a0026/tree/dc4f47fc079394660f6565ea07401d76432a1177) |
| 17 | [新唐书](17-新唐书/) | 225 | [249](17-新唐书/text/) | [76](17-新唐书/wyg-text/README.md) | 21 | 20 | 45 | [索引](17-新唐书/index.tsv) | [KR2a0027](https://github.com/kanripo/KR2a0027/tree/9daa52ece5abf07b19fa3ba4a115e434c1a44e85) |
| 18 | [旧五代史](18-旧五代史/) | 150 | [151](18-旧五代史/text/) | [299](18-旧五代史/wyg-text/README.md) | 0 | 0 | 0 | [索引](18-旧五代史/index.tsv) | [KR2a0029](https://github.com/kanripo/KR2a0029/tree/051f263753b774f73129731ce84373329b22d5db) |
| 19 | [新五代史](19-新五代史/) | 74 | [75](19-新五代史/text/) | [75](19-新五代史/wyg-text/README.md) | 0 | 0 | 3 | [索引](19-新五代史/index.tsv) | [KR2a0030](https://github.com/kanripo/KR2a0030/tree/a8a026608766655ef2584d1b9ce4792349f091e4) |
| 20 | [宋史](20-宋史/) | 496 | [496](20-宋史/text/) | [497](20-宋史/wyg-text/README.md) | 42 | 31 | 0 | [索引](20-宋史/index.tsv) | [KR2a0032](https://github.com/kanripo/KR2a0032/tree/88e48e1179241f6e10d750357fcc0a866bd5f4b1) |
| 21 | [辽史](21-辽史/) | 116 | [117](21-辽史/text/) | [116](21-辽史/wyg-text/README.md) | 10 | 4 | 5 | [索引](21-辽史/index.tsv) | [KR2a0033](https://github.com/kanripo/KR2a0033/tree/9d32ae0485e8747e81e954b34ba875d3d4b62b73) |
| 22 | [金史](22-金史/) | 135 | [137](22-金史/text/) | [136](22-金史/wyg-text/README.md) | 4 | 2 | 0 | [索引](22-金史/index.tsv) | [KR2a0035](https://github.com/kanripo/KR2a0035/tree/9929acf3344cc19f4f8792c5f5ca3053a11f241f) |
| 23 | [元史](23-元史/) | 210 | [212](23-元史/text/) | [211](23-元史/wyg-text/README.md) | 13 | 8 | 26 | [索引](23-元史/index.tsv) | [KR2a0036](https://github.com/kanripo/KR2a0036/tree/6ec254dddd2a037fd032c5374989773823cd3010) |
| 24 | [明史](24-明史/) | 332 | [333](24-明史/text/) | [548](24-明史/wyg-text/README.md) | 19 | 14 | 85 | [索引](24-明史/index.tsv) | [KR2a0038](https://github.com/kanripo/KR2a0038/tree/bf287705344fb88af1f58bc6d1f1c25f8b7d321b) |
| | **合计** | **3,213** | **3,312** | **3,183** | **122** | **84** | **164** | | |

通行卷数采用[武英殿本分书清单](https://www.shuge.org/meet/topic/22674/)的主卷号口径，书目次序见[故宫博物院](https://www.dpm.org.cn/lemmas/243763.html)。分卷、合卷、序跋和附录都会影响文件数。《后汉书》纪传九十卷，志三十卷另起编号。文件齐备不能保证正文完整。

## 两种来源

- **`text/` 简体分卷本**。取自 [sunjiaxin0609/history 的固定提交](https://github.com/sunjiaxin0609/history/tree/3b9e4a723d65cb4f13c8dcf33192325e321e7c94)，只收 01 至 24 的 Markdown 文件，保留原文件名，按书影校订。序跋随书保留。底本、整理者和授权范围未在上游明确标注，暂作内部检索与待校材料。对外发布前须单独核对来源与使用条件。
- **`wyg-text/` 文渊阁四库全书转录**。取自 [Kanripo 漢籍リポジトリ及各书贡献者](https://github.com/kanripo)的 [正史类](https://github.com/kanripo/KR-Catalog/blob/master/KR/KR2a.txt) WYG 分支，已清理版面符号并按书影校订，沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。《史记》采用裴骃《史记集解》，《汉书》题作《前汉书》。上表最后一列链接到各书导入时的提交。

[catalog.json](catalog.json) 记录版本和路径。简体文件的原位置为 `text_dir/原文件名`，文渊阁文件在对应仓库根目录。另一个版本缺卷时，保留缺口，不用其他来源改写原文件。

## 文渊阁本纯文本

每书的 `wyg-text/` 提供 UTF-8 纯文本，共 3,183 份。点[《旧唐书》目录](16-旧唐书/wyg-text/README.md)中的题名读[卷六](16-旧唐书/wyg-text/006_舊唐書卷六.txt)，点序号对照上游转录。文件名前三位是源文件序号，题名从转录提取，不能确定时标为“题名待核”。

正文、注文和考证按转录顺序保留汉字，合并版面折行，仅以换行分段。去除文件头、页标、缺图提示、行尾符、夹注分栏、拆字式、缺字码、方框和混入的拉丁字母等。不补缺字，不做简繁转换。缺字处可能出现前后字相接，正文与注文的界线也会丢失。`wyg-cited/` 仅留既有引文用到的原行，空行用于保持原行号。原行保留校订前的读法。

纯文本由本项目据上列 Kanripo 转录清洗，沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。各书目录链接到对应的上游提交。

## 怎样识别缺文

索引里的三个标记只对简体文件作初筛。上表统计命中的文件数，一份文件可以命中多项。`-` 表示没有标记，不能据此认定已校勘。

| 标记 | 触发条件 | 复核重点 |
| --- | --- | --- |
| `omission` | 出现“（表略）”“（表格略）”或“（略）” | 查表格或正文有无省略 |
| `short` | 文件不足 500 字节 | 检查是否只剩标题或极短内容 |
| `glyph` | 出现 `<*` | 核对疑似拆字或缺字记号 |

文渊阁本有截断和合卷。当前《三国志》《晋书》《北齐书》《隋书》《北史》《旧唐书》《新唐书》所收末份文件的卷次分别为三十、三十三、三十五、四十九、二十二、一百八十七上、七十五上。末份文件本身也可能残缺。《辽史》末份为卷一百十五，未见独立的卷一百十六。其他卷也待校。文件编号不能直接当作卷号，例如《史记集解》编号 128 的文件题为卷一百三十。

## 复核与引用

在 [lean-cn-history](https://github.com/mengmengjiang1999/lean-cn-history) 根目录运行 `python3 scripts/check_data.py` 可离线核对简体、文渊阁纯文本的文件清单、卷号和校验值。摘引另见各书的 `cited.tsv`。

引用时注明书名、卷次、所用版本、相对路径和行号，必要时补充页码标记。校勘意见另记在案例文档里。参见[武则天享年对读](https://github.com/mengmengjiang1999/lean-cn-history/blob/main/docs/tang-wu-zetian.md)。
