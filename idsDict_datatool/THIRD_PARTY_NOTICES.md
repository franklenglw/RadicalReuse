Third-Party Notices

The IDS structural data files included with this plugin (RadicalReuse), specifically (idsDict_SC.pdata, idsDict_TC.pdata, idsDict_JP.pdata, idsDict_KR.pdata, idsDict_Ext.pdata), are generated from the third-party data listed below. This notice is distributed with the plugin in accordance with the terms of the chosen licenses.
1. CJK Decomposition Data (cjk-decomp)

    Data Name: CJK Decomposition Data

    Original Compiler: Gavin Grover

    Upstream Archive: https://github.com/amake/cjk-decomp

    Upstream File: cjk-decomp.txt (UTF-8)

    License Option Chosen for This Project: Apache License 2.0

    The original author provides this data in parallel under the following 6 licenses; users may choose any one of them:
    Apache License 2.0, LGPL 3.0, Creative Commons BY-SA 3.0, MIT License,
    Open Data Commons Attribution License (ODC-By) v1.0, Eclipse Public License.
    This plugin selects and declares the use of Apache License 2.0.
    The full text of the license can be found in the accompanying file LICENSE-APACHE-2.0.txt.

1.1 Identification of the Data Snapshot Used

To avoid confusion with subsequent upstream versions, the exact version of the file used is fixed below:

    File: cjk-decomp.txt

    SHA-256: 5accf5661dd509d4bc5966afaeb7f763231a39f23b00acda89d6c040740b8ab6

    Date Obtained: 2026-12-06

    Data Scale: Approximately 74,751 character records (the source file has a total of 85,238 lines)

The SHA-256 hashes of the 5 final packaged data files for this plugin (for verifying the integrity of the distributed content):
File	Bytes	SHA-256
idsDict_SC.pdata	66,904	6a6300257ead63a406bb0aef54f51ad2ec1f8811c42c32c2473f533ed974c2ee
idsDict_TC.pdata	126,239	079029a4832a94b6ab6e100a68f22d1a5a688c80d80e014765738855231c3b0f
idsDict_JP.pdata	65,812	c84c89186a04b25e54a450fd9bd246f3fcb6f69738c82b9cbd0009ff39a8b3d8
idsDict_KR.pdata	48,454	8f7a0dd42d37e1d1348a0658a40ec9c9f56f47a550ccca73dba4b406c5c4f429
idsDict_Ext.pdata	676,600	037b5f48abb2ba5ffff43aaac65ce45968a07541bacaccbc661e59add0b43582

    The hashes above can be reproduced byte-for-byte using the generation script split_ids_dict_by_lang.py included in this repository:
    The script fixes the gzip header timestamp (mtime=0) when writing the .pdata files. Therefore, "the same cjk-decomp.txt + the same script" will generate files identical to the table above on any machine, at any time.
    If regenerated under older versions of the script (without the fixed timestamp), the data content (when decompressed) will be identical, but the gzip header will record the generation time, resulting in a different overall file hash. The byte counts and hashes listed in this table shall be considered authoritative.

1.2 Modifications Made to the Original Data by This Project (Apache-2.0 §4(b) Notice)

    Parsed the original "character:type:component list" text into a nested component tree (formula).

    Mapped decomposition type codes (a / d / s.* / w.* / ba / bd / lock / r.* / m.* / c) to structural IDCs (⿰ ⿱ ⿲ ⿳ ⿴ ⿵ ⿶ ⿷ ⿸ ⿹ ⿺ ⿻ ○, etc.).

    Recursively expanded intermediate components that are not in Unicode (5-digit numeric IDs), preventing them from becoming standalone entries.

    Split into 5 data files by language/charset: SC (Simplified Chinese common), TC (Traditional Chinese common), JP (Japanese common), KR (Korean common), Ext (Extension A/B/C/D, compatibility zones, radicals/strokes, and rare characters).

    Standardized keys to uppercase hexadecimal code points (padded to 4 digits for BMP).

    Repackaged as .pdata binary files using gzip compression and pickle serialization.

The modifications above are strictly format conversions and data organization; no original decomposition relationships were added, removed, or altered.
2. Basis for Determining Inclusion Scope

The inclusion scope for the SC / TC / JP / KR files is determined based on the following character set standards:

    SC: GB 2312

    TC: Big5

    JP: JIS X 0208

    KR: KS X 1001

The character set standards themselves are not subject to copyright protection; this plugin uses them merely as a basis for distinguishing "common characters". Shared characters belonging to multiple character sets will appear in multiple files (with identical duplicated content).
3. Unused Third-Party Data (Notice)

The IDS data in this plugin does not use Unihan data. The totalStrokes field in the .pdata files is currently 0, and therefore does not involve the licensing obligations of Unicode data files. If Unihan is used in the future to supplement stroke counts, an attribution notice for Unicode, Inc. and its license terms must be added to this file separately.

This file is distributed with the plugin. If you have any questions regarding the licensing of this plugin, please refer to the accompanying LICENSE-APACHE-2.0.txt and the description in the upstream repository https://github.com/amake/cjk-decomp.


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
| `idsDict_SC.pdata` | 66,904 | `6a6300257ead63a406bb0aef54f51ad2ec1f8811c42c32c2473f533ed974c2ee` |
| `idsDict_TC.pdata` | 126,239 | `079029a4832a94b6ab6e100a68f22d1a5a688c80d80e014765738855231c3b0f` |
| `idsDict_JP.pdata` | 65,812 | `c84c89186a04b25e54a450fd9bd246f3fcb6f69738c82b9cbd0009ff39a8b3d8` |
| `idsDict_KR.pdata` | 48,454 | `8f7a0dd42d37e1d1348a0658a40ec9c9f56f47a550ccca73dba4b406c5c4f429` |
| `idsDict_Ext.pdata` | 676,600 | `037b5f48abb2ba5ffff43aaac65ce45968a07541bacaccbc661e59add0b43582` |

> 上面 5 个哈希对本仓库附带的生成脚本 `split_ids_dict_by_lang.py` 可**逐字节复现**：
> 该脚本写出 `.pdata` 时固定了 gzip 头部时间戳（`mtime=0`），因此「同一份 `cjk-decomp.txt`
> + 同一脚本」在任何机器、任何时刻重新生成，都会得到与上表完全一致的文件。
> 若你在旧版本脚本（未固定时间戳）下重新生成，数据内容（解压后）完全相同，
> 但 gzip 头部会写入生成时刻，导致整文件哈希不同——以本表所列字节为准。

### 1.2 本项目对原始数据所做的修改（Apache-2.0 §4(b) 声明）

1. 将原始「字符:类型:部件列表」文本解析为嵌套的部件树（formula）。
2. 将分解类型码（`a` / `d` / `s.*` / `w.*` / `ba` / `bd` / `lock` / `r.*` / `m.*` / `c`）
   映射为结构符（⿰ ⿱ ⿲ ⿳ ⿴ ⿵ ⿶ ⿷ ⿸ ⿹ ⿺ ⿻ ○ 等）。
3. 将不在 Unicode 中的中间构件（5 位数字编号）递归展开，不单独成条。
4. 按语言 / 字集拆分为 5 个数据文件：`SC`（简体常用）、`TC`（繁体常用）、
   `JP`（日文常用）、`KR`（韩文常用）、`Ext`（扩展 A/B/C/D、兼容区、部首笔画及罕见字）。
5. 键名统一为大写十六进制码位（BMP 补足 4 位）。
6. 以 gzip 压缩 + pickle 序列化重新打包为 `.pdata` 二进制文件。

上述修改均为格式转换与数据组织，未新增、删减或改变原始分解关系本身。

---

## 2. 收录范围的判定依据

`SC` / `TC` / `JP` / `KR` 四个文件的收录范围，依据下列字符集标准判定：

- SC：GB 2312
- TC：Big5
- JP：JIS X 0208
- KR：KS X 1001

字符集标准本身不属于著作权保护的客体；本插件仅用其作为「常用字」的划分依据。
同时属于多套字集的共有字会出现在多个文件中（重复内容一致）。

---

## 3. 未使用的第三方数据（说明）

本插件的 IDS 数据**未**使用 Unihan 数据，`.pdata` 中的 `totalStrokes` 字段当前为 0，
因此不涉及 Unicode 数据文件的许可义务。若日后改用 Unihan 补充笔画数，
须在本文件中另行增加 Unicode, Inc. 的归属声明及其许可条款。

---

*本文件随插件一同分发。若对本插件的授权有疑问，请对照随包的 `LICENSE-APACHE-2.0.txt`
及上游仓库 https://github.com/amake/cjk-decomp 的说明。*
