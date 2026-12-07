# idsDict 数据生成套件（CJK Decomposition Data 版）

本目录用于从公开的 **CJK Decomposition Data** 重新生成 Glyphs 插件所用的
`idsDict_*.pdata` 数据文件，供插件按语言/字集按需加载。

## 目录内容

| 文件 | 说明 |
|---|---|
| `cjk-decomp.txt` | 原始数据源（UTF-8），约 85,238 行 / 74,751 个字符记录 |
| `split_ids_dict_by_lang.py` | **实际用于生成这 5 个 pdata 的脚本**（自包含，无需其它文件） |
| `make_ids_from_cjkdecomp.py` | 同算法的「合成单文件」版本（生成一个 `idsDict.pdata`），备用 |
| `THIRD_PARTY_NOTICES.md` | 第三方数据归属声明（含所用数据快照与产物的 SHA-256） |
| `idsDict_split/` | 生成结果，5 个 `.pdata`，可直接放入插件 `dataset/` 目录 |

## 生成命令

```bash
# 5 个语言/字集拆分文件（推荐）
python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir ./idsDict_split

# 只统计各文件收字数、不写文件
python3 split_ids_dict_by_lang.py cjk-decomp.txt --dry-run

# 顺带补笔画数（可选，需 Unihan_IRGSources.txt）
python3 split_ids_dict_by_lang.py cjk-decomp.txt \
    --outdir ./idsDict_split --unihan Unihan_IRGSources.txt

# 用自定义字表覆盖某语言字集（每行一个字符或一个码位）
python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir out \
    --sc-list sc.txt --tc-list tc.txt --jp-list jp.txt --kr-list kr.txt

# 合成单文件版本（生成一个 idsDict.pdata）
python3 make_ids_from_cjkdecomp.py cjk-decomp.txt --out ./idsDict.pdata
```

## 产物说明

拆分结果（与 EOD datatool 的 `idsDict.pdata` 完全同构，被同一套读取代码使用）：

| 文件 | 收录范围 | 记录数 |
|---|---|---|
| `idsDict_SC.pdata` | 简体常用（GB 2312） | 6,763 |
| `idsDict_TC.pdata` | 繁体常用（Big5） | 13,061 |
| `idsDict_JP.pdata` | 日文常用（JIS X 0208） | 6,356 |
| `idsDict_KR.pdata` | 韩文常用（KS X 1001） | 4,620 |
| `idsDict_Ext.pdata` | 扩展 A/B/C/D＋兼容区＋部首笔画＋罕见字 | 58,340 |

- 多语言共有字（如「一」）在每个命中的语言文件里都收；无法归入任何语言字集的字并入扩展文件。
- 格式：gzip + pickle；键 = 大写十六进制码位（BMP 补 4 位），值 = `{'zi', 'formula', 'totalStrokes'}`。
- 写出时固定了 gzip 头部时间戳（`mtime=0`），**同一源文件 + 同一脚本可逐字节复现**，
  产物哈希与 `THIRD_PARTY_NOTICES.md` 中列出的一致。

## 结构归一化（改法 1）

cjk-decomp 采用「二分递归」分解，左中右结构的字往往被记成**同向嵌套**的 `⿰`
（如 树 = `a(木, 对)`、对 = `a(又, 寸)`），上中下结构则记成嵌套的 `⿱`；
仅看顶层结构符，插件无法区分「左右」与「左中右」。脚本在生成时会把这些
同向嵌套展开一层并**压平**：

```
[⿰, A, [⿰, B, C]]  ->  [⿲, A, B, C]
[⿱, A, [⿱, B, C]]  ->  [⿳, A, B, C]
```

- 触发条件很窄：仅当外层为 `⿰` / `⿱`，且某部件本身是「由完整部件构成的同向二分分解」，
  且压平后恰为 3 个非嵌套部件时才执行；否则原样保留。
- 举例：树 → `⿲木又寸`、湖 → `⿲氵古月`、谢 → `⿲讠身寸`、例 → `⿲亻歹刂`、
  京 → `⿳亠口小`、曼 → `⿳日罒又`、意 → `⿳立日心`。
- 由此，`⿰` / `⿱`（两部件）与 `⿲` / `⿳`（三部件）在数据层被区分开，
  插件据此筛选同构字时不会把「左中右 / 上中下」与「左右 / 上下」互串。
- 已知残留：cjk-decomp 中以 `w`（内含）记录的字覆盖不到，**街、班** 等仍为 `⿴`。

## 许可与合规

- 数据源 **CJK Decomposition Data**，原始编纂者 Gavin Grover，上游存档
  <https://github.com/amake/cjk-decomp>；权利人并列提供 6 种许可证，本项目选用
  **Apache License 2.0**。
- 随插件分发时，请一并放入该许可证全文（从上游仓库的 `LICENSE` 文件复制，
  或取 <https://www.apache.org/licenses/LICENSE-2.0.txt>），文件名为
  `LICENSE-APACHE-2.0.txt`，与 `THIRD_PARTY_NOTICES.md` 一起放在插件包内。
- 已按 Apache-2.0 §4(b) 在 `THIRD_PARTY_NOTICES.md` 中声明了本项目对原始数据所做的修改
  （含上面这条「结构归一化」）。

## 放入插件的位置

把 `idsDict_split/` 下的 5 个 `.pdata` 复制到插件包的 `dataset/` 目录
（与插件核心 `.py` 同级），插件启动时会自动合并加载全部 `idsDict*.pdata`。


# idsDict Data Generation Kit (CJK Decomposition Data Edition)

This directory is used to regenerate the `idsDict_*.pdata` data files used by the Glyphs plugin from the public **CJK Decomposition Data**, so the plugin can load them on demand by language / character set.

## Directory Contents

| File | Description |
| --- | --- |
| `cjk-decomp.txt` | Original data source (UTF-8), approx. 85,238 lines / 74,751 character records |
| `split_ids_dict_by_lang.py` | **The script actually used to produce these 5 pdata files** (self-contained, no other files required) |
| `make_ids_from_cjkdecomp.py` | "Combined single-file" version of the same algorithm (produces one `idsDict.pdata`), kept as a fallback |
| `THIRD_PARTY_NOTICES.md` | Third-party data attribution notice (including the data snapshot used and the SHA-256 of the outputs) |
| `idsDict_split/` | Generated results, 5 `.pdata` files, ready to drop into the plugin's `dataset/` directory |

## Generation Commands

`# 5 language / character-set split files (recommended)`\
`python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir ./idsDict_split`\
\
`# Only count records per file, write nothing`\
`python3 split_ids_dict_by_lang.py cjk-decomp.txt --dry-run`\
\
`# Optionally fill in stroke counts (requires Unihan_IRGSources.txt)`\
`python3 split_ids_dict_by_lang.py cjk-decomp.txt \`\
`    --outdir ./idsDict_split --unihan Unihan_IRGSources.txt`\
\
`# Override a language's character set with a custom list (one character or code point per line)`\
`python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir out \`\
`    --sc-list sc.txt --tc-list tc.txt --jp-list jp.txt --kr-list kr.txt`\
\
`# Combined single-file version (produces one idsDict.pdata)`\
`python3 make_ids_from_cjkdecomp.py cjk-decomp.txt --out ./idsDict.pdata`

## Output Notes

The split results (fully isomorphic with the EOD datatool's `idsDict.pdata`, and consumed by the same reading code):

| File | Coverage | Records |
| --- | --- | --- |
| `idsDict_SC.pdata` | Simplified Chinese common use (GB 2312) | 6,763 |
| `idsDict_TC.pdata` | Traditional Chinese common use (Big5) | 13,061 |
| `idsDict_JP.pdata` | Japanese common use (JIS X 0208) | 6,356 |
| `idsDict_KR.pdata` | Korean common use (KS X 1001) | 4,620 |
| `idsDict_Ext.pdata` | Extension A/B/C/D + Compatibility + radicals and strokes + rare characters | 58,340 |

- Characters shared across languages (e.g. "一") are included in every language file they match; characters that cannot be assigned to any language character set are merged into the extended file.
- Format: gzip + pickle; key = uppercase hexadecimal code point (BMP padded to 4 digits), value = `{'zi', 'formula', 'totalStrokes'}`.
- The gzip header timestamp is pinned when writing (`mtime=0`), so **the same source file plus the same script reproduce byte-for-byte**, and the output hashes match those listed in `THIRD_PARTY_NOTICES.md`.

## Structure Normalization (Method 1)

cjk-decomp uses a binary-recursive decomposition, so a left-middle-right character is usually recorded as a **same-direction nested** `⿰` (e.g. 树 = `a(木, 对)`, 对 = `a(又, 寸)`), and a top-middle-bottom character as a nested `⿱`. From the top-level symbol alone the plugin cannot tell "left-right" from "left-middle-right". The script expands such same-direction nesting by one level and **flattens** it:

```
[⿰, A, [⿰, B, C]]  ->  [⿲, A, B, C]
[⿱, A, [⿱, B, C]]  ->  [⿳, A, B, C]
```

- The trigger is deliberately narrow: it fires only when the outer symbol is `⿰` / `⿱`, one component is itself a same-direction binary decomposition made of complete components, and the flattened result is exactly three non-nested components; otherwise the original formula is kept.
- Examples: 树 → `⿲木又寸`, 湖 → `⿲氵古月`, 谢 → `⿲讠身寸`, 例 → `⿲亻歹刂`, 京 → `⿳亠口小`, 曼 → `⿳日罒又`, 意 → `⿳立日心`.
- As a result, `⿰` / `⿱` (two components) and `⿲` / `⿳` (three components) are separated at the data level, so the plugin never mixes "left-middle-right / top-middle-bottom" with "left-right / top-bottom" when filtering isomorphic characters.
- Known residue: characters recorded in cjk-decomp with type `w` (surround) are not covered — e.g. **街, 班** remain `⿴`.

## License and Compliance

- Data source: **CJK Decomposition Data**, original compiler Gavin Grover, upstream archive <https://github.com/amake/cjk-decomp>; the rights holder offers 6 licenses in parallel, and this project selects **Apache License 2.0**.
- When distributing with the plugin, please also include the full text of that license (copy it from the upstream repository's `LICENSE` file, or fetch <https://www.apache.org/licenses/LICENSE-2.0.txt>), named `LICENSE-APACHE-2.0.txt`, placed inside the plugin bundle together with `THIRD_PARTY_NOTICES.md`.
- Per Apache-2.0 §4(b), the modifications this project made to the original data (including the "structure normalization" above) are declared in `THIRD_PARTY_NOTICES.md`.

## Where to Place Inside the Plugin

Copy the 5 `.pdata` files under `idsDict_split/` to the plugin bundle's `dataset/` directory (sibling to the plugin's core `.py`). The plugin merges and loads all `idsDict*.pdata` at startup.
