# 部首复用
视频地址：https://www.bilibili.com/video/BV1fgkRzGE4k/

## 前言
汉字的字体设计是个耗时的大工程。现有的专业字库设计软件Glyphs，在汉字设计上欠缺不少，不是没有技术手段，而是从事这个职业的人比较少，而用Glyphs的人中专注汉字设计的功能开发就更少了，这就造成这款软件在汉字设计上的缺憾。Glyphs在汉字设计中有个"部件“功能可以用，但是设计部件本身又会耗费很多时间，而当这个部件用到具体字的时候，还要经过反复修改才能使用，因为不同字的构造仍有差异。反复把时间耗费在了基础工作上。所以，原来我在设计到一定数量的部件时就不再设计部件，而是复用笔画部首来绕过耗时的部件设计，节省了更多的时间。编辑这个插件，就是为了绕过设计部件的工序，直接从设计好的字中复用笔画和偏旁部首，设计的字越多，可用的就越多。结合设计中感觉很多耗时的地方，用插件来加快完成这些重复性高又耗时的工序，让字体设计不再那么折磨人，让字体设计变得更轻松愉悦，才是这个工作的本意。
数据源方面，我选的是cjk-decomp的数据，cjk-decomp 是「同向二分」分解，真实的左中右、上中下常被记成同向的左右或上下。虽然使用了结构归一化把很多数据进行了修正，效果已不逊于用CHISE数据源制作的pdata，但仍有漏网之鱼（网上使用CHISE制作的pdata也会有这个问题），未能尽善尽美。然而，使用cjk-decomp生成的pdata 涵盖了74751字，插件中的结构解析数据更全面，不容易出现找不到相同结构字的情况。


## 版本说明

- **免费版**：这个插件的免费版已经涵盖了大部分功能，界面上简单，而界面之后，是插件把耗时重复的工序完成后的呈现（分析字形、找同构字、找部首、拆字、按字形分类、最终供你选笔画或部首），已经足够你使用。谨以此免费版，献给默默耕耘的字体设计师。
- **基础版（付费版,200元）**：付费的基础版（长期有效）提供了灵活操控的面板模块。在免费版基础上增加了位置控制功能，可使用侧边栏的缩放选择、位置变换。
- **高级版（付费版，500元）**：包括了基础版的功能和作者设计时频繁使用的小功能（一些功能，当前一些免费脚本也可以完成，你可以在官方插件管理器中找，用免费脚本完全可以弥补一下这块）以及预留长期开发拓展功能。一次购买，长期支持。

如果愿意支持作者的开发，可在插件内扫码购买，留言备注上邮箱地址和机器ID，证书会发你的邮箱里。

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
  本插件不含 EOD 自带的数据文件（通过 datatool-idsDict.py 生成的 idsDict.pdata 共涵盖 ‌27570 个字‌），结构数据来源见上文 cjk-decomp（通过cjk-decomp生成的pdata共涵盖74751字 ）。

---

## 环境

- Glyphs 3（macOS），python 3.11.9



# RadicalReuse

## Preface

Chinese character font design is a large, time-consuming undertaking. The existing professional type-design software Glyphs falls short in many respects for Chinese character design — not for lack of technical means, but because relatively few people work in this profession, and among those who use Glyphs, even fewer focus on developing features for Chinese character design; this is what leaves the software deficient in this area. Glyphs does offer a "component" feature that can be used in Chinese character design, but designing the components themselves also consumes a great deal of time, and when such a component is applied to a specific character it still has to be revised repeatedly before it can be used, because the structures of different characters still differ. Again and again, time was spent on basic work. So once I had designed a certain number of components, I stopped designing components and instead reused strokes and radicals to bypass the time-consuming component design, which saved much more time. Editing this plugin is precisely about bypassing the component-design step and reusing strokes and radicals directly from already-designed characters — the more characters you design, the more become available. Drawing on all the time-consuming spots I noticed during design, using the plugin to speed through these highly repetitive and time-consuming steps, so that font design is no longer so torturous and becomes easier and more enjoyable — that is the true purpose of this work.

As for the data source, I chose the data from cjk-decomp. cjk-decomp uses "same-direction binary" decomposition, so true left-middle-right and top-middle-bottom structures are often recorded as same-direction left-right or top-bottom. Although structure normalization was applied to correct a great deal of the data, and the result is already no worse than the pdata made from the CHISE data source, some still slip through (pdata made from CHISE online has the same problem), so it is not perfect. But, pdata from cjk-decomp covers 74751 glyphs, which make the structure decomposition in the plugin more comprehansive.

## Version Notes

- **Free edition**: The free edition of this plugin already covers most of its features, and the interface is simple; behind the interface is what the plugin presents after completing the time-consuming, repetitive steps (analyzing glyph shapes, finding homomorphic characters, finding radicals, decomposing characters, classifying by glyph shape, and finally letting you choose strokes or radicals) — already enough for you to use. This free edition is dedicated to the font designers who work quietly and diligently.
- **Basic edition (paid, RMB 200)**: The paid Basic edition (valid long term) provides flexible panel modules. On top of the Free edition it adds position-control features, allowing use of the sidebar's scale selection and position transformation.
- **Advanced edition (paid, RMB 500)**: Includes the features of the Basic edition and the small utilities the author uses frequently in design work (some of these can also be done by some free scripts available today — you can find them in the official plugin manager, and free scripts can fully make up for this area), as well as reserved long-term development and extended features. Buy once, support long term.

If you would like to support the author's development, you can scan the QR code inside the plugin to purchase; leave a note with your email address and machine ID, and the certificate will be sent to your email.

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
- For the IDS structure reading and comparison functions (`get_eod_tools`'s `get_formula` / `is_sibling` / `zi`), this project references / adapts the implementation of EOD (3type/EOD, https://github.com/3type/EOD ), an independent open-source project governed by its own license, and has modified it: a "top-level structural symbol must match" consistency check was added to `is_sibling`. This plugin does not include EOD's own data files(including ‌27570 glyphs); see the cjk-decomp source above for the structure data(including ‌74751 glyphs).

---

## Requirements

- Glyphs 3 (macOS), python 3.11.9
