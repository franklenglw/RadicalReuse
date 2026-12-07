# RadicalReuse · 部首复用

一个 Glyphs 3 插件：按汉字的部件结构（IDS）查找**同构字**，把参考字的笔画直接复制进当前编辑框，并可实时缩放、旋转、居中、变换与「折线化变体」。
适合做中文字库时，从已有的字里「借」笔画部首来拼字——同结构的字，笔画部首形态往往可以直接复用。
这个插件分免费版、单版（当前功能）和长期支持版（后期加的扩展功能）。

## 版本说明

免费版：已涵盖本插件的绝大部分功能，对于复用部首来造字已极为便利。
单版（付费版）：在免费版基础上增加了位置控制功能，可使用侧边栏的缩放选择、位置变换。
长期支持版（付费版）：作者日常设计中频繁使用的小功能以及将来的扩展功能，一次购买，长期支持。
付费版当前增加的功能不多，但很实用。可先使用免费版（长期有效）。
如果愿意支持作者的开发，可扫码购买，留言备注上邮箱地址和机器ID，证书会发你的邮箱里。
---

## 功能

### 参考字列表（点「眼睛」按钮打开）

- **卡片网格**浏览当前字的全部同构字，点卡片选中，可在卡片上**框选笔画**复制进编辑框。框住笔画上任意一点即可整条命中。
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
`        ├── dataset/                  # 数据需单独下载
`        └── THIRD_PARTY_NOTICES.md`

---

## 数据文件（dataset）

`dataset/` 下存放多个 `idsDict_*.pdata`（gzip + pickle 格式的结构字典），插件启动时**逐个读取并合并**，支持按语言拆分、按需增删。

| 文件 | 收录范围 | 字数 |
| --- | --- | --- |
| `idsDict_SC.pdata` | 简体常用（GB2312） | 6,763 |
| `idsDict_TC.pdata` | 繁体常用（Big5） | 13,061 |
| `idsDict_JP.pdata` | 日文常用（JIS X 0208） | 6,356 |
| `idsDict_KR.pdata` | 韩文常用（KS X 1001） | 4,620 |
| `idsDict_Ext.pdata` | 扩展 A/B/C/D ＋兼容区＋部首笔画＋罕见字 | 58,340 |

合并去重后共 **74,751** 字（共有字会在多个文件中重复出现）。扩展表较大，可按需放置。
下载地址：在release中下载idsDict_split压缩包，按需下载后在软件中加载一次即可。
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

---

## 第三方数据与许可

- 结构数据来自 **cjk-decomp**（原始编译者 Gavin Grover，仓库 `github.com/amake/cjk-decomp`），本项目采用其中的 **Apache License 2.0** 授权方式。
- 分发时请随包附上 Apache-2.0 许可证全文（`LICENSE-APACHE-2.0.txt`）与本仓库的 `THIRD_PARTY_NOTICES.md`（含数据来源与「由文本改写为 pdata」的修改说明）。
- 采用 Apache-2.0 后，插件源码可保持闭源，不受传染性许可约束。

---

## 环境

- Glyphs 3（macOS）
- 读取外部字体原始轮廓需要 `fontTools`；缺失时自动回退到系统字体接口。

RadicalReuse

A Glyphs 3 plugin: Finds isomorphic characters based on the structural components (IDS) of Chinese characters, allowing you to directly copy the strokes of a reference character into the current editing box. It also supports real-time scaling, rotation, centering, transformation, and "polygonal variant" effects.
This is ideal for Chinese font design, allowing you to "borrow" strokes and components from existing characters to construct new ones—characters with the same structure often allow for direct reuse of their component shapes.

The plugin is available in a Free version, a Single version (current features), and a Long-Term Support (LTS) version (with extended features added later).
Version Description

    Free Version: Covers the vast majority of the plugin's features, making it highly convenient for reusing components to create characters.

    Single Version (Paid): Builds upon the Free version by adding position control features, allowing the use of sidebar scaling options and positional transformations.

    Long-Term Support (LTS) Version (Paid): Includes small daily-use features frequently used by the author, as well as future extended features. One-time purchase, long-term support.

The paid versions currently add only a few features, but they are very practical. You can start by using the Free version (which is valid indefinitely).
If you wish to support the author's development, you can scan the QR code to purchase. Please leave a message with your email address and machine ID, and the certificate will be sent to your email.
Features
Reference Character List (Open by clicking the "Eye" button)

    Card Grid: Browse all isomorphic characters of the current character. Click a card to select it, and you can box-select strokes on the card to copy them into the editing box. Clicking anywhere on a stroke will select the entire stroke.

    Characters per Page: 3 / 30 / 60. Selecting 3 displays a single vertical column with enlarged grids, making it easier to observe details.

    Search Box: You can directly input Chinese characters or Unicode code points—3626, U+3626, u400E, uni400E, 0x3626, \u3626. Multiple entries can be mixed and separated by spaces or commas.

    Clear / Previous Page / Next Page: For page navigation.

Sidebar Panel

    Reference Character Source: Current Font (the character being edited) or Load Font (external font file). Click "Load Font" to select.

    Isomorphic Character Count: Default is 20.

    Transformation: Sliders and numeric input boxes for Scale, Rotation, X, and Y, applied in real-time to the just-copied strokes.

    Undo / Reset Transformation / Apply: Clicking "Apply" ends the takeover of these strokes; Undo and Transformation will no longer affect them. Box-selecting and copying again will re-enable these features.

    Center X / Center Y: Treats all paths in the editing box as a whole and centers them along the X-axis or Y-axis (requires a higher permission level).

    Scale To: Three presets (88 / 82 / 73). Can be selected from a dropdown or entered manually as a percentage. + saves the input value as a new preset; - deletes the current preset (requires a higher permission level).

    Variant: A 0–100% intensity slider that real-time "polygonalizes" the curves of the current character by extrapolating control points while keeping the number of nodes unchanged. Click "Apply" to solidify the result into the current character (requires a higher permission level).

Installation

Double-click RadicalReuse.glyphsPlugin to install.
File Structure
text

RadicalReuse.glyphsPlugin/            # Displays as a single file in Finder
└── Contents/
    ├── Info.plist
    ├── MacOS/
    │   └── plugin                    # Included with SDK template, no changes needed
    └── Resources/
        ├── plugin.py                 # Shell file (entry point)
        ├── corefile.py               # Main logic
        ├── dataset/                  # Data must be downloaded separately
        └── THIRD_PARTY_NOTICES.md

Data Files (dataset)

The dataset/ folder stores multiple idsDict_*.pdata files (structural dictionaries in gzip + pickle format). The plugin reads and merges them one by one on startup, supporting splitting by language and on-demand addition/removal.
File	Scope	Character Count
idsDict_SC.pdata	Simplified Chinese Common (GB2312)	6,763
idsDict_TC.pdata	Traditional Chinese Common (Big5)	13,061
idsDict_JP.pdata	Japanese Common (JIS X 0208)	6,356
idsDict_KR.pdata	Korean Common (KS X 1001)	4,620
idsDict_Ext.pdata	Extension A/B/C/D + Compatibility Zone + Radicals/Strokes + Rare Characters	58,340

Total of 74,751 characters after merging and deduplication (shared characters will appear repeatedly in multiple files). The extension table is relatively large and can be placed as needed.
Download Address: Download the idsDict_split ZIP file from the Releases page. After downloading as needed, load them once in the software.
Generating and Updating Data

The idsDict_datatool/ directory contains data sources, generation scripts, and documentation:
text

idsDict_datatool/
├── README.md                     Generation instructions, commands, license compliance
├── cjk-decomp.txt                Original data source
├── split_ids_dict_by_lang.py     Script to generate the 5 split pdata files for this project
├── make_ids_from_cjkdecomp.py    Single-file version using the same algorithm
├── THIRD_PARTY_NOTICES.md        Attribution notice
└── idsDict_split/                The 5 finalized .pdata files

To regenerate:

python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir ./idsDict_split
Third-Party Data and Licensing

    The structural data comes from cjk-decomp (original compiler Gavin Grover, repository github.com/amake/cjk-decomp). This project uses the Apache License 2.0 authorization option.

    When distributing, please include the full text of the Apache-2.0 license (LICENSE-APACHE-2.0.txt) and the repository's THIRD_PARTY_NOTICES.md (which includes the data source and modifications such as "rewriting text into pdata").

    By adopting Apache-2.0, the plugin source code can remain closed-source, free from copyleft restrictions.

Environment

    Glyphs 3 (macOS)

    Reading raw outlines from external fonts requires fontTools; if missing, it automatically falls back to the system font interface.