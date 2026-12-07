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

## 许可与合规

- 数据源 **CJK Decomposition Data**，原始编纂者 Gavin Grover，上游存档
  <https://github.com/amake/cjk-decomp>；权利人并列提供 6 种许可证，本项目选用
  **Apache License 2.0**。
- 随插件分发时，请一并放入该许可证全文（从上游仓库的 `LICENSE` 文件复制，
  或取 <https://www.apache.org/licenses/LICENSE-2.0.txt>），文件名为
  `LICENSE-APACHE-2.0.txt`，与 `THIRD_PARTY_NOTICES.md` 一起放在插件包内。
- 已按 Apache-2.0 §4(b) 在 `THIRD_PARTY_NOTICES.md` 中声明了本项目对原始数据所做的修改。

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

## License and Compliance

- Data source: **CJK Decomposition Data**, original compiler Gavin Grover, upstream archive <https://github.com/amake/cjk-decomp>; the rights holder offers 6 licenses in parallel, and this project selects **Apache License 2.0**.
- When distributing with the plugin, please also include the full text of that license (copy it from the upstream repository's `LICENSE` file, or fetch <https://www.apache.org/licenses/LICENSE-2.0.txt>), named `LICENSE-APACHE-2.0.txt`, placed inside the plugin bundle together with `THIRD_PARTY_NOTICES.md`.
- Per Apache-2.0 §4(b), the modifications this project made to the original data are declared in `THIRD_PARTY_NOTICES.md`.

## Where to Place Inside the Plugin

Copy the 5 `.pdata` files under `idsDict_split/` into the plugin bundle's `dataset/` directory (sibling to the plugin's core `.py`). The plugin merges and loads all `idsDict*.pdata` at startup.