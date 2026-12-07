# Third-Party Notices

The IDS structure data files bundled with this plugin (RadicalReuse) (`idsDict_SC.pdata`, `idsDict_TC.pdata`, `idsDict_JP.pdata`, `idsDict_KR.pdata`, `idsDict_Ext.pdata`) are generated from the third-party data listed below. This notice is distributed together with the plugin in accordance with the terms of the selected license.

---

## 1. CJK Decomposition Data (cjk-decomp)

- Data name: CJK Decomposition Data
- Original compiler: Gavin Grover
- Upstream: https://github.com/amake/cjk-decomp
- Upstream file: `cjk-decomp.txt` (UTF-8)
- **License option adopted by this project: Apache License 2.0**

> The rights holder offers this data under the following six licenses in parallel; a user may choose any one of them: Apache License 2.0, LGPL 3.0, Creative Commons BY-SA 3.0, MIT License, Open Data Commons Attribution License (ODC-By) v1.0, Eclipse Public License. This plugin selects and declares adoption of the **Apache License 2.0**. The full license text is provided in the bundled file `LICENSE-APACHE-2.0.txt`.

### 1.1 Identification of the data snapshot used

To avoid confusion with later upstream versions, the exact file version actually used is pinned below:

- File: `cjk-decomp.txt`
- SHA-256: `5accf5661dd509d4bc5966afaeb7f763231a39f23b00acda89d6c040740b8ab6`
- Date obtained: `2026-12-06`
- Data size: approximately 74,751 character records (source file: 85,238 lines in total)

The five data files finally packaged with this plugin and their SHA-256 values (for verifying that the distributed contents have not been altered):

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `idsDict_SC.pdata` | 72,265 | `29c1e2a8d819a0bb1ecc3148d0922dee8a818052b55f3d9aa3895e5a3133e0bb` |
| `idsDict_TC.pdata` | 137,964 | `ab3fe3e245fea1a87f95ecd06e061c6b0af1dd7896cd4c6f18a4c7a3e6c013f5` |
| `idsDict_JP.pdata` | 71,187 | `f7e41a2e65cf6a12170fbf5dc250147f9bc77447a684132809f2cd8cedea64ae` |
| `idsDict_KR.pdata` | 52,472 | `9588f3d962465e717736af13870f1deae4c7ce14ed819d37ab53cb970bb69478` |
| `idsDict_Ext.pdata` | 732,910 | `5b7138a9f6f2eb002fc6fd19db13e8f4be7440bcc066d3f1695e5e56fcb2daaa` |

> The five hashes above are **byte-for-byte reproducible** with the generation script `split_ids_dict_by_lang.py` bundled in this repository: when writing `.pdata` files, the script pins the gzip header timestamp (`mtime=0`), so "the same `cjk-decomp.txt` + the same script" will yield files identical to the table above on any machine at any time. If you regenerate with an older version of the script (without the pinned timestamp, or without the structure normalization described in 1.2 item 4), the data content (after decompression) will differ, resulting in a different whole-file hash — treat the bytes listed in this table as authoritative.

### 1.2 Modifications made by this project to the original data (Apache-2.0 §4(b) notice)

1. Parsed the original "character:type:component list" text into a nested component tree (formula).
2. Mapped decomposition type codes (`a` / `d` / `s.*` / `w.*` / `ba` / `bd` / `lock` / `r.*` / `m.*` / `c`) to structural symbols (⿰ ⿱ ⿲ ⿳ ⿴ ⿵ ⿶ ⿷ ⿸ ⿹ ⿺ ⿻ ○ etc.).
3. Recursively expanded intermediate components that are not in Unicode (five-digit numeric IDs); these are not kept as separate entries.
4. **Normalized same-direction nested decompositions (structure flattening).** Because cjk-decomp uses a binary-recursive decomposition, a left-middle-right character is usually recorded as a same-direction nested `⿰` (e.g. 树 = `a(木, 对)`, with 对 = `a(又, 寸)`) and a top-middle-bottom character as a nested `⿱`; the top-level symbol alone therefore cannot distinguish "left-right" from "left-middle-right". When the outer symbol is `⿰` / `⿱` and one of its components is itself a same-direction binary decomposition made of complete components, that component is expanded by one level and the whole is flattened into `⿲` / `⿳` (e.g. 树 → `⿲木又寸`, 京 → `⿳亠口小`). Flattening is applied only when the result is exactly three non-nested components; otherwise the original formula is kept unchanged.
5. Split the data into five data files by language / character set: `SC` (Simplified Chinese common), `TC` (Traditional Chinese common), `JP` (Japanese common), `KR` (Korean common), `Ext` (Extensions A/B/C/D, compatibility area, radicals and strokes, and rare characters).
6. Normalized key names to uppercase hexadecimal code points (padded to 4 digits for the BMP).
7. Repackaged everything into `.pdata` binary files using gzip compression + pickle serialization.

Items 1–7 are format conversion, data organization and structural normalization. The constituent parts of every character are preserved; the only change to the decomposition itself is that same-direction nested binary decompositions are re-expressed as ternary ones (`⿲` / `⿳`) so that the two structures can be told apart. No constituent part was added, removed or renamed.

---

## 2. EOD / 拆字小组 (Explosive Ordnance Disposal )

- Project: EOD (拆字小组, "Explosive Ordnance Disposal "), repository https://github.com/3type/EOD
- Use: the IDS structure reading and comparison functions in this project (get_formula / is_sibling / zi), as well as the parsing and structural-symbol mapping algorithms in the generation scripts, reference / adapt the implementation of that project.
- License: as stated in the LICENSE file of the upstream repository.
- Modifications: this project adapted and extended these implementations (multi-file merged loading, splitting by language, strict structure matching, etc.).
- Note: the five idsDict\_\*.pdata files bundled with this project do not contain EOD's data; see Section 1 for the data provenance.

---

## 3. Basis for determining the coverage scope

The coverage of the four files `SC` / `TC` / `JP` / `KR` is determined according to the following character set standards:

- SC: GB 2312
- TC: Big5
- JP: JIS X 0208
- KR: KS X 1001

Character set standards themselves are not subject to copyright protection; this plugin uses them only as the basis for defining "common characters." Characters belonging to multiple character sets appear in multiple files (the duplicated content is identical).

---

## 4. Third-party data not used (note)

This plugin's IDS data does **not** use Unihan data; the `totalStrokes` field in the `.pdata` files is currently 0, so no license obligations relating to Unicode data files are involved. If Unihan is later used to supply stroke counts, an additional attribution notice for Unicode, Inc. and its license terms must be added separately to this file.

---

*This file is distributed together with the plugin. If you have questions about the licensing of this plugin, please refer to the bundled* `LICENSE-APACHE-2.0.txt`*and the documentation of the upstream repository https://github.com/amake/cjk-decomp.*


# 第三方数据归属声明 / Third-Party Notices

本插件（RadicalReuse / 部首复用）随附的 IDS 结构数据文件
（`idsDict_SC.pdata`、`idsDict_TC.pdata`、`idsDict_JP.pdata`、`idsDict_KR.pdata`、`idsDict_Ext.pdata`）
由下列第三方数据生成。本声明依据所选许可证的条款随插件一并发布。

---

## 1. CJK Decomposition Data（cjk-decomp）

- 数据名称：CJK Decomposition Data（汉字分解数据）
- 原始编纂者（Original compiler）：Gavin Grover
- 上游存档（Upstream）：https://github.com/amake/cjk-decomp
- 上游文件：`cjk-decomp.txt`（UTF-8）
- **本项目采用的许可证选项：Apache License 2.0**

> 该数据由权利人并列提供以下 6 种许可证，使用者任选其一即可：
> Apache License 2.0、LGPL 3.0、Creative Commons BY-SA 3.0、MIT License、
> Open Data Commons Attribution License (ODC-By) v1.0、Eclipse Public License。
> 本插件选择并声明采用其中的 **Apache License 2.0**。
> 许可证全文见随包文件 `LICENSE-APACHE-2.0.txt`


### 1.1 所用数据快照的标识

为避免与上游后续版本混淆，固定本次实际使用的文件版本：

- 文件：`cjk-decomp.txt`
- SHA-256：`5accf5661dd509d4bc5966afaeb7f763231a39f23b00acda89d6c040740b8ab6`
- 获取日期：`2026-12-06`
- 数据规模：约 74,751 个字符记录（源文件共 85,238 行）

本插件最终打包的 5 个数据文件及其 SHA-256（便于校验分发内容是否被改动）：

| 文件 | 字节数 | SHA-256 |
|---|---|---|
| `idsDict_SC.pdata` | 72,265 | `29c1e2a8d819a0bb1ecc3148d0922dee8a818052b55f3d9aa3895e5a3133e0bb` |
| `idsDict_TC.pdata` | 137,964 | `ab3fe3e245fea1a87f95ecd06e061c6b0af1dd7896cd4c6f18a4c7a3e6c013f5` |
| `idsDict_JP.pdata` | 71,187 | `f7e41a2e65cf6a12170fbf5dc250147f9bc77447a684132809f2cd8cedea64ae` |
| `idsDict_KR.pdata` | 52,472 | `9588f3d962465e717736af13870f1deae4c7ce14ed819d37ab53cb970bb69478` |
| `idsDict_Ext.pdata` | 732,910 | `5b7138a9f6f2eb002fc6fd19db13e8f4be7440bcc066d3f1695e5e56fcb2daaa` |

> 上面 5 个哈希对本仓库附带的生成脚本 `split_ids_dict_by_lang.py` 可**逐字节复现**：
> 该脚本写出 `.pdata` 时固定了 gzip 头部时间戳（`mtime=0`），因此「同一份 `cjk-decomp.txt`
> + 同一脚本」在任何机器、任何时刻重新生成，都会得到与上表完全一致的文件。
> 若你在旧版本脚本下重新生成（未固定时间戳，或未做 1.2 第 4 条的结构归一化），
> 数据内容（解压后）会不同，导致整文件哈希不同——以本表所列字节为准。

### 1.2 本项目对原始数据所做的修改（Apache-2.0 §4(b) 声明）

1. 将原始「字符:类型:部件列表」文本解析为嵌套的部件树（formula）。
2. 将分解类型码（`a` / `d` / `s.*` / `w.*` / `ba` / `bd` / `lock` / `r.*` / `m.*` / `c`）
   映射为结构符（⿰ ⿱ ⿲ ⿳ ⿴ ⿵ ⿶ ⿷ ⿸ ⿹ ⿺ ⿻ ○ 等）。
3. 将不在 Unicode 中的中间构件（5 位数字编号）递归展开，不单独成条。
4. **对「同向嵌套」的二分分解做结构归一化（压平）。**
   因 cjk-decomp 采用「二分递归」分解，左中右结构的字通常被记成同向嵌套的 `⿰`
   （如 树 = `a(木, 对)`，对 = `a(又, 寸)`），上中下结构则记成嵌套的 `⿱`，
   仅看顶层结构符无法区分「左右」与「左中右」。当外层为 `⿰` / `⿱`，
   且其某个部件本身是由完整部件构成的同向二分分解时，该部件被展开一层，
   整体压平为 `⿲` / `⿳`（如 树 → `⿲木又寸`、京 → `⿳亠口小`）。
   仅当压平结果恰为 3 个「非嵌套」部件时执行，否则保留原 formula。
5. 按语言 / 字集拆分为 5 个数据文件：`SC`（简体常用）、`TC`（繁体常用）、
   `JP`（日文常用）、`KR`（韩文常用）、`Ext`（扩展 A/B/C/D、兼容区、部首笔画及罕见字）。
6. 键名统一为大写十六进制码位（BMP 补足 4 位）。
7. 以 gzip 压缩 + pickle 序列化重新打包为 `.pdata` 二进制文件。

上述 1–7 项均为格式转换、数据组织与结构归一化。每个字的构成部件都被保留；
对分解关系本身唯一的改动，是把「同向嵌套的二分分解」改写成三元形式（`⿲` / `⿳`），
以便区分两种结构。未新增、删减或改名任何构成部件。

---

## 2. EOD / 拆字小组（代码与工具链）

- 项目：EOD（拆字小组），仓库 https://github.com/3type/EOD
- 用途：本项目 IDS 结构的读取与比对函数（get_formula / is_sibling / zi），
  以及生成脚本中的解析与结构符映射算法，参考 / 沿用了该项目的实现。
- 许可证：以上游仓库 LICENSE 文件为准。
- 修改说明：本项目对这些实现做了适配与扩展（多文件合并加载、按语言拆分、结构严格匹配等）。
- 说明：本项目随包的 5 个 idsDict_*.pdata 不含 EOD 的数据，数据来源见第 1 节。

---

## 3. 收录范围的判定依据

`SC` / `TC` / `JP` / `KR` 四个文件的收录范围，依据下列字符集标准判定：

- SC：GB 2312
- TC：Big5
- JP：JIS X 0208
- KR：KS X 1001

字符集标准本身不属于著作权保护的客体；本插件仅用其作为「常用字」的划分依据。
同时属于多套字集的共有字会出现在多个文件中（重复内容一致）。

---

## 4. 未使用的第三方数据（说明）

本插件的 IDS 数据**未**使用 Unihan 数据，`.pdata` 中的 `totalStrokes` 字段当前为 0，
因此不涉及 Unicode 数据文件的许可义务。若日后改用 Unihan 补充笔画数，
须在本文件中另行增加 Unicode, Inc. 的归属声明及其许可条款。

---

*本文件随插件一同分发。若对本插件的授权有疑问，请对照随包的 `LICENSE-APACHE-2.0.txt`
及上游仓库 https://github.com/amake/cjk-decomp 的说明。*
