#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
idsDict.pdata 语言拆分器 —— 把一份 CJK Decomposition Data(cjk-decomp.txt)
按「语言 / 常用字集」拆成多个 pdata 文件，供 Glyphs 插件按需加载。

数据源: https://github.com/amake/cjk-decomp  (文件 cjk-decomp.txt)
原始编译者 Gavin Grover；可选 Apache-2.0 / MIT / LGPL-3.0 / CC BY-SA 3.0 等 6 种许可。

产物(与 EOD datatool 的 idsDict.pdata 完全同构，可被同一读取代码使用)
--------------------------------------------------------------------
    gzip + pickle，键 = 大写十六进制码位(BMP 补 4 位，之外不补零)
    值 = {'zi': 汉字, 'formula': 嵌套 IDS 列表, 'totalStrokes': 笔画数}

结构压平(改法1)
--------------------------------------------------------------------
与 make_ids_from_cjkdecomp.py 一致: 外层直接部件中「与外层同向、且由完整
部件构成」的二分汉字会展开一层，同向嵌套再被压平:
    [⿰, A, [⿰, B, C]]  ->  [⿲, A, B, C]
    [⿱, A, [⿱, B, C]]  ->  [⿳, A, B, C]

拆分方案
--------------------------------------------------------------------
    idsDict_SC.pdata   简体常用   —— GB2312 全部字符
    idsDict_TC.pdata   繁体常用   —— Big5 全部字符
    idsDict_JP.pdata   日文常用   —— JIS X 0208 全部字符(EUC-JP)
    idsDict_KR.pdata   韩文常用   —— KS X 1001 全部汉字(EUC-KR)
    idsDict_Ext.pdata  扩展与非常用 —— CJK 扩展 A/B/C/D 等区 + 兼容区
                        + 部首 / 笔画 + 不属于上述任何字集的罕见字

    多语言共有字(如「一」)在每个命中的语言文件里都收(共有都收)；
    无法归入任何语言字集的字并入扩展文件(罕见入扩展)。

用法
--------------------------------------------------------------------
    python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir ./idsDict_split

    # 只看各文件收字数、不写文件
    python3 split_ids_dict_by_lang.py cjk-decomp.txt --dry-run

    # 顺带补笔画数(Unihan_IRGSources.txt)
    python3 split_ids_dict_by_lang.py cjk-decomp.txt \
        --outdir ./idsDict_split --unihan Unihan_IRGSources.txt

    # 用自定义字表(每行一个码位或一个字符)覆盖某语言字集
    python3 split_ids_dict_by_lang.py cjk-decomp.txt --outdir out \
        --sc-list sc.txt --tc-list tc.txt --jp-list jp.txt --kr-list kr.txt
"""

import argparse
import gzip
import os
import pickle
import re
import sys

# ----------------------------------------------------------------------------
# IDS 结构符(Ideographic Description Character, U+2FF0..U+2FFB)
# ----------------------------------------------------------------------------
U2FF0 = "\u2ff0"   # ⿰ 左右
U2FF1 = "\u2ff1"   # ⿱ 上下
U2FF2 = "\u2ff2"   # ⿲ 左中右
U2FF3 = "\u2ff3"   # ⿳ 上中下
U2FF4 = "\u2ff4"   # ⿴ 全包围
U2FF5 = "\u2ff5"   # ⿵ 上三包围
U2FF6 = "\u2ff6"   # ⿶ 下三包围
U2FF7 = "\u2ff7"   # ⿷ 左三包围
U2FF8 = "\u2ff8"   # ⿸ 左上包围
U2FF9 = "\u2ff9"   # ⿹ 右上包围
U2FFA = "\u2ffa"   # ⿺ 左下包围
U2FFB = "\u2ffb"   # ⿻ 穿插 / 重叠

CIRCLE = "\u25cb"  # ○ 独体标记(与 EOD 一致)

TYPE_NUM_RE = re.compile(r"^[0-9]{5}$")           # 中间分解: 5 位数字
LINE_RE = re.compile(r"^(.+?):([^()]*)\(([^()]*)\)$")

# 语言 / 文件标识
LANGS = ("SC", "TC", "JP", "KR")
EXT_TAG = "Ext"

# CJK 扩展区(含 E..I，数据本身只到 D，向后兼容)
EXT_RANGES = [
    (0x3400, 0x4DBF),      # A
    (0x20000, 0x2A6DF),    # B
    (0x2A700, 0x2B73F),    # C
    (0x2B740, 0x2B81F),    # D
    (0x2B820, 0x2CEAF),    # E
    (0x2CEB0, 0x2EBEF),    # F
    (0x30000, 0x3134F),    # G
    (0x31350, 0x323AF),    # H
    (0x2EBF0, 0x2EE5F),    # I
]
# CJK 兼容表意文字(基本区 + 补充区)
COMPAT_RANGES = [(0xF900, 0xFAFF), (0x2F800, 0x2FA1F)]


# ----------------------------------------------------------------------------
# 字集枚举: 直接借 Python 自带编码表，无需额外下载
# ----------------------------------------------------------------------------
def _enum_two_byte(enc, b1_range, b2_ranges):
    """枚举双字节编码的全部有效码位。返回 ord() 集合。"""
    out = set()
    for b1 in b1_range:
        for b2 in b2_ranges:
            try:
                ch = bytes([b1, b2]).decode(enc)
            except Exception:
                continue
            if len(ch) == 1:
                out.add(ord(ch))
    return out


def enum_gb2312():
    """简体常用: GB2312(6763 字)。"""
    return _enum_two_byte("gb2312", range(0xA1, 0xF8), range(0xA1, 0xFF))


def enum_gbk():
    """更简体集: GBK(约 2.1 万字，含 GB2312)。"""
    return _enum_two_byte("gbk", range(0x81, 0xFF),
                          list(range(0x40, 0x7F)) + list(range(0x80, 0xFF)))


def enum_big5():
    """繁体常用: Big5(台湾标准)。"""
    return _enum_two_byte("big5", range(0xA1, 0xFA),
                          list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF)))


def enum_jis0208():
    """日文常用: JIS X 0208(EUC-JP 双字节)。"""
    return _enum_two_byte("euc_jp", range(0xA1, 0xFF), range(0xA1, 0xFF))


def enum_ks1001():
    """韩文常用: KS X 1001 汉字(EUC-KR 双字节)。"""
    return _enum_two_byte("euc_kr", range(0xA1, 0xFF), range(0xA1, 0xFF))


def filter_cjk(cps):
    """只保留 CJK 相关码位(汉字 / 部首 / 笔画 / 兼容区)，去掉假名、谚文等。"""
    keep = []
    for cp in cps:
        if (0x3400 <= cp <= 0x9FFF) or (0xF900 <= cp <= 0xFAFF) \
                or (0x20000 <= cp <= 0x323AF) or (0x2E80 <= cp <= 0x2FDF) \
                or (0x31C0 <= cp <= 0x31EF):
            keep.append(cp)
    return set(keep)


def load_cp_list(path):
    """读取自定义码位表: 每行一个字符或一个十六进制/十进制的码位。"""
    cps = set()
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            tok = line.strip()
            if not tok or tok.startswith("#"):
                continue
            tok = tok.split()[0]
            if len(tok) == 1:                       # 直接是字符
                cps.add(ord(tok))
                continue
            t = tok.upper().lstrip("U").lstrip("+")
            if t.startswith("0X"):
                t = t[2:]
            try:
                cps.add(int(t, 16))                 # 十六进制
            except ValueError:
                try:
                    cps.add(int(tok))               # 十进制
                except ValueError:
                    pass
    return filter_cjk(cps)


# ----------------------------------------------------------------------------
# 类型码 -> IDS 结构符(粗粒度近似，与 cjk-decomp README 语义对应)
# ----------------------------------------------------------------------------
def surround_idc(code):
    if "tr" in code:
        return U2FF9
    if "tl" in code:
        return U2FF8
    if "bl" in code or "br" in code:
        return U2FFA
    if "l" in code:
        return U2FF7
    if "r" in code:
        return U2FF9
    if "b" in code:
        return U2FF6
    if "t" in code:
        return U2FF5
    return U2FF4


def chain(idc, nodes):
    result = nodes[-1]
    for x in reversed(nodes[:-1]):
        result = [idc, x, result]
    return result


def repeat_spec(code):
    m = re.search(r"r(\d+)", code)
    times = int(m.group(1)) if m else 2
    times = max(2, min(times, 4))
    if "tr" in code:
        layout = "tr"
    elif "d" in code:
        layout = "d"
    else:
        layout = "a"
    return times, layout


def repeat_compose(node, times, layout):
    if times <= 1:
        return node
    if layout == "tr" and times == 3:
        return [U2FF1, node, [U2FF0, node, node]]
    if layout == "d":
        if times == 2:
            return [U2FF1, node, node]
        if times == 3:
            return [U2FF3, node, node, node]
        return chain(U2FF1, [node] * times)
    if times == 2:
        return [U2FF0, node, node]
    if times == 3:
        return [U2FF2, node, node, node]
    return chain(U2FF0, [node] * times)


def is_han_char(ch):
    """是否为 CJK 表意文字(基本区 / 扩展 A 及以后 / 兼容区)，排除部首、笔画等符号。"""
    if len(ch) != 1:
        return False
    o = ord(ch)
    return (0x4E00 <= o <= 0x9FFF) or (0x3400 <= o <= 0x4DBF) \
        or (0x20000 <= o <= 0x2FFFF) or (0xF900 <= o <= 0xFAFF)


def _same_dir_leaves(node, idc):
    """把 node 中所有「与外层同向」(结构符 == idc)的层完全展开，返回叶子部件列表；
    遇到不同向的子块(或字符)则整体作为一个叶子保留。"""
    if isinstance(node, list) and len(node) == 3 and node[0] == idc:
        return (_same_dir_leaves(node[1], idc)
                + _same_dir_leaves(node[2], idc))
    return [node]


def flatten_same_dir(f):
    """同向嵌套压平(改法1):
       [⿰, A, [⿰, B, C]] / [⿰, [⿰, A, B], C]  ->  [⿲, A, B, C]
       [⿱, ...] 同理升为 [⿳, ...]
    仅当压平后恰为 3 个「非嵌套」部件时执行，否则原样返回(保守，避免过度合并)。"""
    if not isinstance(f, list) or len(f) != 3:
        return f
    idc = f[0]
    if idc in (U2FF0, U2FF1):
        leaves = _same_dir_leaves(f, idc)
        if len(leaves) == 3 and all(not isinstance(x, list) for x in leaves):
            return [(U2FF2 if idc == U2FF0 else U2FF3)] + leaves
    return f


def formula_for(code, parts, resolve):
    """把一条记录转成 formula(嵌套列表)。返回 None 表示独体/单构件。

    resolve(token, parent_idc) 会把「中间分解」或「与外层同向的二分汉字部件」
    展开为子 formula；同向嵌套在返回前被压平成 ⿲ / ⿳(改法1)。
    """
    main = (code or "").split("/")[0].strip().lower()
    head = main[:1]
    n = len(parts)

    if head in ("a", "d") and n >= 2:                       # 横排 / 竖排
        if head == "a":
            idc = U2FF0 if n == 2 else (U2FF2 if n == 3 else U2FF0)
        else:
            idc = U2FF1 if n == 2 else (U2FF3 if n == 3 else U2FF1)
        nodes = [resolve(p, idc) for p in parts]
        f = [idc] + nodes if n <= 3 else chain(idc, nodes)
        return flatten_same_dir(f)

    if head in ("s", "w") and n >= 2:                       # 包围 / 内含
        return [surround_idc(main)] + [resolve(p, None) for p in parts]

    if (head == "b" or main.startswith("lock")) and n >= 2:  # 穿插 / 锁合
        return [U2FFB] + [resolve(p, None) for p in parts]

    if head == "r" and n == 1:                              # 重复 / 镜像
        node = resolve(parts[0], None)
        times, layout = repeat_spec(main)
        return repeat_compose(node, times, layout)

    return None                                             # c / m* / 其它


# ----------------------------------------------------------------------------
# 解析 cjk-decomp.txt
# ----------------------------------------------------------------------------
def parse_source(text, verbose=True):
    records = {}
    skipped = 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = LINE_RE.match(line)
        if not m:
            skipped += 1
            continue
        key = m.group(1).strip()
        code = m.group(2).strip()
        body = m.group(3).strip()
        parts = [p.strip() for p in body.split(",") if p.strip()] if body else []
        records[key] = (code, parts)
    if verbose:
        n_char = sum(1 for k in records if not TYPE_NUM_RE.match(k))
        n_inter = len(records) - n_char
        print("  [解析] 记录 %d 条: 字 %d, 中间分解 %d (跳过 %d 行)"
              % (len(records), n_char, n_inter, skipped))
    return records


def key_to_hex(ch):
    v = ord(ch)
    return "%04X" % v if v <= 0xFFFF else "%X" % v


def build_ids_dict(records, unihan=None, verbose=True):
    unihan = unihan or {}

    def resolve(token, parent=None, depth=0, seen=frozenset()):
        """把部件 token 解析成 formula 节点。

        - 中间分解(5 位数字) -> 递归展开成子 formula，悬空则 '○' 占位；
        - 汉字部件：与外层同为「左右」(⿰) 或同为「上下」(⿱)，且自身由
          ≥2 个完整部件构成时，展开一层子 formula，使外层同向嵌套能被
          flatten_same_dir 压平成 ⿲ / ⿳(改法1)；
        - 其余字符原样返回。
        `parent` 为外层结构符：a/d 节点传 ⿰ / ⿱，其它情况传 None。
        """
        if depth > 32:
            return CIRCLE
        if token in seen:
            return token if not TYPE_NUM_RE.match(token) else CIRCLE
        if TYPE_NUM_RE.match(token):
            if token not in records:
                return CIRCLE
            code, parts = records[token]
            f = formula_for(code, parts,
                            lambda t, p: resolve(t, p, depth + 1,
                                                 seen | {token}))
            return f if f is not None else CIRCLE
        rec = records.get(token)
        if rec and len(token) == 1 and parent in (U2FF0, U2FF1):
            code, parts = rec
            head = (code or "").split("/")[0].strip().lower()[:1]
            if (head in ("a", "d") and len(parts) >= 2
                    and all(is_han_char(p) or TYPE_NUM_RE.match(p)
                            for p in parts)):
                idc2 = U2FF0 if head == "a" else U2FF1
                if idc2 == parent:
                    f = formula_for(code, parts,
                                    lambda t, p: resolve(t, None, depth + 1,
                                                         seen | {token}))
                    if f is not None:
                        return f
        return token

    ids_dict = {}
    solo = 0
    for key, (code, parts) in records.items():
        if TYPE_NUM_RE.match(key) or len(key) != 1:
            continue
        zi = key
        uni = key_to_hex(zi)
        formula = formula_for(code, parts, resolve)
        if formula is None or formula == [zi] or formula == zi:
            formula = [CIRCLE, zi, zi]
            solo += 1
        ids_dict[uni] = {"zi": zi, "formula": formula,
                         "totalStrokes": unihan.get(uni, 0)}
    if verbose:
        print("  [构建] 生成 %d 个字 (独体 %d)" % (len(ids_dict), solo))
    return ids_dict


def load_unihan(path, verbose=True):
    unihan = {}
    if not path or not os.path.isfile(path):
        if verbose and path:
            print("  [Unihan] 文件不存在，跳过: %s" % path)
        return unihan
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) >= 3 and fields[1] == "kTotalStrokes":
                m = re.match(r"^[Uu](?:[+-])?(.+)$", fields[0].strip())
                token = (m.group(1) if m else fields[0]).strip().upper()
                try:
                    v = int(token, 16)
                except ValueError:
                    continue
                uni = "%04X" % v if v <= 0xFFFF else "%X" % v
                try:
                    unihan[uni] = int(fields[2].split()[0])
                except (ValueError, IndexError):
                    unihan[uni] = 0
    if verbose:
        print("  [Unihan] 取得 %d 个笔画数" % len(unihan))
    return unihan


# ----------------------------------------------------------------------------
# 分类
# ----------------------------------------------------------------------------
def in_ranges(cp, ranges):
    return any(a <= cp <= b for a, b in ranges)


def classify(cp, lang_sets):
    """返回该码位应写入的文件标识集合。"""
    if in_ranges(cp, EXT_RANGES) or in_ranges(cp, COMPAT_RANGES):
        return {EXT_TAG}
    hit = {name for name in LANGS if cp in lang_sets[name]}
    return hit if hit else {EXT_TAG}


def build_lang_sets(args, verbose=True):
    lang_sets = {}
    loaders = {"SC": enum_gb2312, "TC": enum_big5,
               "JP": enum_jis0208, "KR": enum_ks1001}
    custom = {"SC": args.sc_list, "TC": args.tc_list,
              "JP": args.jp_list, "KR": args.kr_list}
    for name in LANGS:
        if custom[name]:
            s = load_cp_list(custom[name])
            src = "自定义:%s" % custom[name]
        else:
            s = filter_cjk(loaders[name]())
            src = loaders[name].__name__
        lang_sets[name] = s
        if verbose:
            print("  [字集] %s <- %s : %d 字" % (name, src, len(s)))
    return lang_sets


# ----------------------------------------------------------------------------
# 写出 / 校验
# ----------------------------------------------------------------------------
def write_pdata(sub, out_path):
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    # mtime=0 固定 gzip 头部时间戳 -> 同样输入必得同样字节，SHA-256 可复现
    with open(out_path, "wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
            pickle.dump(sub, out, protocol=pickle.HIGHEST_PROTOCOL)
    print("  [写入] %-22s %6d 字  %.1f KB"
          % (os.path.basename(out_path), len(sub),
             os.path.getsize(out_path) / 1024.0))


def load_pdata(path):
    """与插件一致的读法: gzip 解压 + pickle。"""
    with gzip.open(path, "rb") as f:
        return pickle.load(f)


def read_text(path, encoding="utf-8"):
    with open(path, "r", encoding=encoding, errors="replace") as f:
        text = f.read()
    if text.startswith("\ufeff"):
        text = text[1:]
    return text


def main(argv=None):
    p = argparse.ArgumentParser(
        description="按语言/常用字集拆分 cjk-decomp 为多个 idsDict.pdata",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", nargs="?", default="cjk-decomp.txt",
                   help="cjk-decomp.txt 路径")
    p.add_argument("--outdir", default="./idsDict_split",
                   help="输出目录，默认 ./idsDict_split")
    p.add_argument("--unihan", default=None,
                   help="Unihan_IRGSources.txt，用于补 totalStrokes")
    p.add_argument("--encoding", default="utf-8", help="源文件编码")
    p.add_argument("--sc-list", default=None, help="简体自定义字表文件")
    p.add_argument("--tc-list", default=None, help="繁体自定义字表文件")
    p.add_argument("--jp-list", default=None, help="日文自定义字表文件")
    p.add_argument("--kr-list", default=None, help="韩文自定义字表文件")
    p.add_argument("--dry-run", action="store_true", help="只统计，不写文件")
    args = p.parse_args(argv)

    print("== idsDict.pdata 语言拆分器 (cjk-decomp) ==")
    if not os.path.isfile(args.source):
        print("!! 找不到数据文件: %s" % args.source)
        print("   下载: https://github.com/amake/cjk-decomp/blob/master/cjk-decomp.txt")
        return 2

    print("[1/4] 读取 %s" % args.source)
    records = parse_source(read_text(args.source, args.encoding))

    print("[2/4] 构建全量 idsDict(递归展开中间分解)")
    unihan = load_unihan(args.unihan) if args.unihan else {}
    ids_dict = build_ids_dict(records, unihan)

    print("[3/4] 构建字集并分类")
    lang_sets = build_lang_sets(args)

    buckets = {name: {} for name in LANGS}
    buckets[EXT_TAG] = {}
    multi = 0
    for uni, info in ids_dict.items():
        cp = ord(info["zi"])
        tags = classify(cp, lang_sets)
        if len(tags) > 1:
            multi += 1
        for t in tags:
            buckets[t][uni] = info

    print("  [分类] 多语言共有字 %d 个(各语言文件均收)" % multi)

    if args.dry_run:
        print("\n-- 统计(--dry-run，未写文件) --")
        for name in LANGS + (EXT_TAG,):
            print("  %-22s %6d 字" % ("idsDict_%s.pdata" % name, len(buckets[name])))
        return 0

    print("[4/4] 写出")
    outdir = args.outdir
    files = {}
    for name in LANGS + (EXT_TAG,):
        path = os.path.join(outdir, "idsDict_%s.pdata" % name)
        write_pdata(buckets[name], path)
        files[name] = path

    print("\n-- 回读校验(与插件相同读法) --")
    for name, path in files.items():
        d = load_pdata(path)
        print("  %s -> %d 记录, 抽样 E4E00=%s"
              % (os.path.basename(path), len(d),
                 d.get("4E00", {}).get("formula")))
    print("\n完成。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
