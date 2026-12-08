# 部首复用
视频地址：https://www.bilibili.com/video/BV1fgkRzGE4k/

一个 Glyphs 3 插件：按汉字的部件结构（IDS）查找**同构字**，把参考字的笔画直接复制进当前编辑框，并可实时缩放、旋转、居中、变换与「折线化变体」。
适合做中文字库时，从已有的字里「借」笔画部首来拼字——同结构的字，笔画部首形态往往可以直接复用。
这个插件分免费版、单版（当前功能）和长期支持版（后期加的扩展功能）。

## 版本说明

- **免费版**：已涵盖本插件的绝大部分功能，对于复用部首来造字已极为便利。
- **单版（付费版,200元）**：在免费版基础上增加了位置控制功能，可使用侧边栏的缩放选择、位置变换。
- **长期支持版（付费版，500元）**：作者日常设计中频繁使用的小功能以及将来的扩展功能，一次购买，长期支持。

付费版当前增加的功能不多，但很实用。可先使用免费版（长期有效）。
如果愿意支持作者的开发，可扫码购买，留言备注上邮箱地址和机器ID，证书会发你的邮箱里。

---

## 功能

### 参考字列表（点「眼睛」按钮打开）

- **卡片网格**浏览当前字的全部同构字，点卡片选中，可在卡片上**框选笔画**复制进编辑框。框住笔画上任意一点即可整条命中。
- **结构严格一致**：只列出与当前字顶层结构完全一致的同构字——左右（`⿰`）只与左右匹配，左中右（`⿲`）只与左中右匹配，上下（`⿱`）／上中下（`⿳`）／包围等结构同理；二部件与三部件不会互相混入。
- **分组与显示顺序**：匹配结果按部位分为 A／B／C 三组并着色（**A 红、B 蓝、C 墨绿**）；显示时「组内字数少的组排在前面」，字数相同则保持 A、B、C 次序，组内顺序不变。
- **每页字数**：`3 / 30 / 60`。选 `3` 时单列竖排、格子放大，便于放大观察细节。
- **找字框**：既可直接输入汉字，也支持 Unicode 码位——`3626`、`U+3626`、`u400E`、`uni400E`、`0x3626`、`\u3626`，多个可用空格/逗号混排。
- **清空 / 上一页 / 下一页**翻页浏览。

### 侧边栏面板

- **参考字来源**：`当前字体`（编辑中的字）或 `加载字体`（外部字体文件），点「加载字体」选择。
- **同构字数量**：默认 `20`。
- **变换**：缩放、旋转、X、Y 四个滑杆＋数值框，对刚复制的笔画实时生效。
- **撤销 / 重设变换 / 应用**：点「应用」后结束对这批笔画的接管，撤销与变换不再作用于它；重新框选复制可重新启用。
- **中X / 中Y**：把编辑框内全部路径作为整体，沿 X 轴或 Y 轴居中（较高权限等级）。
- **缩至**：`88 / 82 / 73` 三档，可下拉选择或手动输入百分比；`+` 把输入值存为新档位，`-` 删除当前档位（较高权限等级）。
- **变体**：`0–100%` 强度滑块，把当前字的曲线实时「折线化」，仅外推控制点、节点数不变；点「应用」把结果固化到当前字（较高权限等级）。

---

## 安装

双击RadicalReuse.glyphsPlugin安装。
到Releases中下载pdata文件，在插件的信息页中导入即可。

---

## 文件结构

`RadicalReuse.glyphsPlugin/            # Finder 中显示为单个文件`\
`└── Contents/`\
`    ├── Info.plist`\
`    ├── MacOS/`\
`    │   └── plugin                    # SDK 模板自带，无需改动`\
`    └── Resources/`\
`        ├── plugin.py                 # 壳文件（入口）`\
`        ├── corefile.py                # 主逻辑`\
`        ├── dataset/                  # 数据需单独下载`\
`        └── THIRD_PARTY_NOTICES.md`

---

## 数据文件（dataset）

`dataset/` 下存放多个 `idsDict_*.pdata`（gzip + pickle 格式的结构字典），插件启动时**逐个读取并合并**，支持按语言拆分、按需增删。pdata文件需单独到Releases中下载。

| 文件 | 收录范围 | 字数 |
| --- | --- | --- |
| `idsDict_SC.pdata` | 简体常用（GB2312） | 6,763 |
| `idsDict_TC.pdata` | 繁体常用（Big5） | 13,061 |
| `idsDict_JP.pdata` | 日文常用（JIS X 0208） | 6,356 |
| `idsDict_KR.pdata` | 韩文常用（KS X 1001） | 4,620 |
| `idsDict_Ext.pdata` | 扩展 A/B/C/D ＋兼容区＋部首笔画＋罕见字 | 58,340 |

合并去重后共 **74,751** 字（共有字会在多个文件中重复出现）。扩展表较大，可按需放置。
下载地址：在release中下载idsDict_split压缩包，按需下载后在软件中加载一次即可。

本套 pdata 由 cjk-decomp 生成，生成时做了**结构归一化**（见下节），可正确区分左中右（`⿲`）、上中下（`⿳`）与左右（`⿰`）、上下（`⿱`）。
插件只按 pdata 的内容读取，因此也能加载你自行准备的其它 `idsDict.pdata`；其结构能否严格区分，取决于该数据本身的结构粒度。

---

## 生成与更新数据

`idsDict_datatool/` 收录了数据源、生成脚本与说明：

`idsDict_datatool/`\
`├── README.md                     生成说明、命令、许可合规`\
`├── cjk-decomp.txt                原始数据源`\
`├── split_ids_dict_by_lang.py     生成本项目的 5 个拆分 pdata`\
`├── make_ids_from_cjkdecomp.py    同算法的单文件版`\
`├── THIRD_PARTY_NOTICES.md        归属声明`\
`└── idsDict_split/                5 个 .pdata 成品`

重新生成：

`python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir ./idsDict_split`

**结构归一化（改法1）**：cjk-decomp 是「同向二分」分解，真实的左中右、上中下常被记成同向的 `⿰` / `⿱`。生成脚本会把这类记录展开并压平——`[⿰, A, [⿰, B, C]] → [⿲, A, B, C]`、`[⿱, A, [⿱, B, C]] → [⿳, A, B, C]`，使三分结构不再被误记为二分。该处理只对「指向同向、且由完整部件构成」的记录生效（保守，避免过度合并）。
已知残留：以 `w`（内含）记录的字（如 街、班）仍记为 `⿴`。

---

## 第三方数据与许可

- 结构数据来自 **cjk-decomp**（原始编译者 Gavin Grover，仓库 `github.com/amake/cjk-decomp`），本项目采用其中的 **Apache License 2.0** 授权方式。
- 分发时请随包附上 Apache-2.0 许可证全文（`LICENSE-APACHE-2.0.txt`）与本仓库的 `THIRD_PARTY_NOTICES.md`（含数据来源、「由文本改写为 pdata」以及「结构归一化」的修改说明）。
- 采用 Apache-2.0 后，插件源码可保持闭源，不受传染性许可约束。
- 本项目在 IDS 结构的读取与比对函数（`get_eod_tools` 的 `get_formula` / `is_sibling` / `zi`）
  上参考 / 沿用了 EOD（拆字小组，3type/EOD, https://github.com/3type/EOD ）的实现，并做了修改：为 `is_sibling` 增加了「顶层结构符必须一致」的一致性校验。EOD 为独立开源项目，遵循其自身许可。
  本插件不含 EOD 自带的数据文件，结构数据来源见上文 cjk-decomp。

---

## 环境

- Glyphs 3（macOS）,python 3.11.9

Video：https://www.bilibili.com/video/BV1fgkRzGE4k/

# RadicalReuse

A Glyphs 3 plugin: it finds **homomorphic glyphs** by the component structure (IDS) of Chinese characters, copies the strokes of a reference glyph directly into the current edit view, and supports real-time scaling, rotation, centering, transformation, and "polyline variant". It is designed for CJK font work — "borrowing" strokes and radicals from existing characters to assemble new ones; for characters sharing the same structure, the forms of strokes and radicals can often be reused as-is. The plugin comes in a Free edition, a Single edition (current features), and a Long-term Support edition (extended features added later).

## Version Notes

- **Free edition**: already covers the vast majority of this plugin's features, making radical reuse for creating characters extremely convenient.
- **Single edition (paid,RMB200)**: adds position-control features on top of the Free edition, enabling the sidebar's scale selection and position transformation.
- **Long-term Support edition (paid,RMB500)**: the small utilities the author uses frequently in daily design work, plus future extended features — buy once, support long term.

The paid editions currently add only a few features, but they are quite practical. You may start with the Free edition (valid long term). If you would like to support the author's development, scan the QR code to purchase; leave a note with your email address and machine ID, and the certificate will be sent to your email.

---

## Features

### Reference Glyph List (opened with the "eye" button)

- **Card grid**: browse all homomorphic glyphs of the current character; click a card to select it, and you can **marquee-select strokes** on the card to copy them into the edit view. Framing any single point on a stroke selects the entire stroke.
- **Strict structure match**: only homomorphic glyphs whose top-level structure exactly matches the current character are listed — left-right (`⿰`) matches only left-right, left-middle-right (`⿲`) matches only left-middle-right, and top-bottom (`⿱`) / top-middle-bottom (`⿳`) / surrounding structures likewise; two-part and three-part structures never mix.
- **Grouping and display order**: matched results are grouped by side into A / B / C and colored (**A red, B blue, C dark green**); the group with fewer members is displayed first, and when two groups have the same count the A, B, C order is kept, with the order inside each group unchanged.
- **Glyphs per page**: `3 / 30 / 60`. When `3` is selected, the layout becomes a single column arranged vertically with enlarged cells, making it easy to zoom in and inspect details.
- **Search box**: you can type Chinese characters directly, and it also supports Unicode code points — `3626`, `U+3626`, `u400E`, `uni400E`, `0x3626`, `\u3626`; multiple entries can be mixed with spaces/commas.
- **Clear / Previous Page / Next Page** for paging through results.

### Sidebar Panel

- **Reference glyph source**: `Current Font` (the character being edited) or `Load Font` (an external font file); click "Load Font" to choose.
- **Number of homomorphic glyphs**: default `20`.
- **Transform**: four sliders + numeric fields for scale, rotation, X, and Y, applied in real time to the just-copied strokes.
- **Undo / Reset Transform / Apply**: clicking "Apply" ends the plugin's control over this batch of strokes, so Undo and Transform no longer affect them; marquee-selecting and copying again re-enables control.
- **Center X / Center Y**: treat all paths in the edit view as a whole and center them along the X axis or Y axis (higher permission level).
- **Scale to**: three presets `88 / 82 / 73`; choose from the drop-down or type a percentage manually; `+` saves the entered value as a new preset, `-` deletes the current preset (higher permission level).
- **Variant**: a `0–100%` strength slider that turns the current character's curves into a "polyline" in real time, extrapolating only the control points while keeping the node count unchanged; clicking "Apply" bakes the result into the current character (higher permission level).

---

## Installation

Double-click RadicalReuse.glyphsPlugin to install.
pdata files need to be downloaded separately in Releases and imported from plugin Infor page.

---

## File Structure

`RadicalReuse.glyphsPlugin/            # displays as a single file in Finder`\
`└── Contents/`\
`    ├── Info.plist`\
`    ├── MacOS/`\
`    │   └── plugin                    # included with the SDK template, no changes needed`\
`    └── Resources/`\
`        ├── plugin.py                 # shell file (entry point)`\
`        ├── corefile.py               # main logic`\
`        ├── dataset/                  # data must be downloaded separately`\
`        └── THIRD_PARTY_NOTICES.md`

---

## Data Files (dataset)

The `dataset/` folder holds one or more `idsDict_*.pdata` files (structure dictionaries in gzip + pickle format). At startup the plugin **reads and merges them one by one**, supporting splitting by language and on-demand addition/removal. pdata files need to be downloaded separately in Releases.

| File | Coverage | Characters |
| --- | --- | --- |
| `idsDict_SC.pdata` | Simplified Chinese common (GB2312) | 6,763 |
| `idsDict_TC.pdata` | Traditional Chinese common (Big5) | 13,061 |
| `idsDict_JP.pdata` | Japanese common (JIS X 0208) | 6,356 |
| `idsDict_KR.pdata` | Korean common (KS X 1001) | 4,620 |
| `idsDict_Ext.pdata` | Extensions A/B/C/D + compatibility area + radicals and strokes + rare characters | 58,340 |

After merging and de-duplication, there are **74,751** characters in total (characters shared across sets appear repeatedly in multiple files). The Ext table is fairly large, so you may place it as needed. Download: get the idsDict_split archive from the releases, download what you need, and load it once in the software.

These pdata files are generated from cjk-decomp with **structure normalization** applied at generation time (see the next section), so left-middle-right (`⿲`) and top-middle-bottom (`⿳`) are correctly distinguished from left-right (`⿰`) and top-bottom (`⿱`).
The plugin reads only the content of the pdata files, so it can also load other `idsDict.pdata` files you prepare yourself; whether their structures can be strictly distinguished depends on the structural granularity of that data itself.

---

## Generating and Updating Data

`idsDict_datatool/` contains the data source, generation scripts, and documentation:

`idsDict_datatool/`\
`├── README.md                     generation notes, commands, license compliance`\
`├── cjk-decomp.txt                original data source`\
`├── split_ids_dict_by_lang.py     generates this project's 5 split pdata files`\
`├── make_ids_from_cjkdecomp.py    single-file version using the same algorithm`\
`├── THIRD_PARTY_NOTICES.md        attribution notice`\
`└── idsDict_split/                the 5 finished .pdata files`

To regenerate:

`python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir ./idsDict_split`

**Structure normalization (Approach 1)**: cjk-decomp uses "same-direction binary" decomposition, so characters that are really left-middle-right or top-middle-bottom are often recorded as same-direction `⿰` / `⿱`. The generator expands and flattens such records — `[⿰, A, [⿰, B, C]] → [⿲, A, B, C]` and `[⿱, A, [⿱, B, C]] → [⿳, A, B, C]` — so three-part structures are no longer misrecorded as two-part ones. This applies only to records that are "same-direction and composed of whole parts" (conservative, to avoid over-merging).
Known residual: characters recorded with `w` (containment), such as 街 and 班, are still recorded as `⿴`.

---

## Third-Party Data and Licensing

- The structure data comes from **cjk-decomp** (original compiler Gavin Grover, repository `github.com/amake/cjk-decomp`), and this project uses the **Apache License 2.0** option among the available licenses.
- When distributing, please include the full Apache-2.0 license text (`LICENSE-APACHE-2.0.txt`) and this repository's `THIRD_PARTY_NOTICES.md` (which contains the data provenance, the notice that the data was "modified from text into pdata", and the "structure normalization" notice).
- With Apache-2.0, the plugin's source code may remain closed-source without being bound by a copyleft license.
- For the IDS structure reading and comparison functions (`get_eod_tools`'s `get_formula` / `is_sibling` / `zi`), this project references / adapts the implementation of EOD (Explosive Ordnance Disposal, 3type/EOD, https://github.com/3type/EOD ), an independent open-source project governed by its own license, and has modified it: a "top-level structural symbol must match" consistency check was added to `is_sibling`. This plugin does not include EOD's own data files; see the cjk-decomp source above for the structure data.

---

## Requirements

- Glyphs 3 (macOS),python 3.11.9

