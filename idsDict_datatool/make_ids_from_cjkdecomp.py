#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
idsDict.pdata 生成器 —— CJK Decomposition Data(cjk-decomp)数据源版
====================================================================
用 cjk-decomp.txt 生成与 EOD「拆字小组」(3type/EOD)完全同构的
idsDict.pdata，供 RadicalReuse 等插件读取(get_formula / is_sibling / zi)。

为什么可以用它替代 CHISE
--------------------------------------------------------------------
CHISE IDS 库(IDS-UCS-Basic.txt 等)的许可与 GPL 相关。CJK
Decomposition Data 由 Gavin Grover 原始编译、amake 维护(then fork)，
覆盖约 75,000 个中日韩汉字，并同时提供 6 种许可证，任选其一即可:
    Apache License 2.0 / MIT / LGPL 3.0 / CC BY-SA 3.0 /
    Open Data Commons Attribution (ODC-By) 1.0 / Eclipse Public License
选择 Apache-2.0 时可用于闭源或宽松许可的插件，不必担心传染性。
数据源: https://github.com/amake/cjk-decomp  (文件 cjk-decomp.txt)

产物结构(与 EOD datatool 输出完全一致)
--------------------------------------------------------------------
    idsDict[<码位十六进制>] = {
        'zi':           汉字本身(单字符),
        'formula':      嵌套列表形式的 IDS，
                        如 明 -> ['⿰','日','月']、
                           語 -> ['⿱','言', ['⿱','五','口']]、
                           独体 -> ['○', 字, 字]，
                        键名与 Glyphs 的 glyph.unicode 一致:
                        大写 16 进制，BMP 补足 4 位(如 '4E00')，
                        BMP 之外不补零(如 '20000')。
        'totalStrokes': 总笔画数(可用 --unihan 从 Unihan 补; 缺省 0),
    }
最终以 gzip + pickle 写入 .pdata。

结构压平(改法1)
--------------------------------------------------------------------
cjk-decomp 是「二分递归」分解，左中右 / 上中下常被记成同向的嵌套
(如 树:a(木,对)，对:a(又,寸))。生成时会把外层直接部件中「与外层同向、
且由完整部件构成」的二分汉字展开一层，再把同向嵌套压平:
    [⿰, A, [⿰, B, C]]  ->  [⿲, A, B, C]
    [⿱, A, [⿱, B, C]]  ->  [⿳, A, B, C]
从而让左中右 / 上中下能被插件按顶层结构符正确区分。

cjk-decomp 记录格式
--------------------------------------------------------------------
每行一条记录:   字:类型(部件,部件)
    的:a(白,勺)         「的」左右结构，部件 白 + 勺
    範:d(⺮,38298)      「範」上下结构，下部是「中间分解」38298
    38298:a(車,㔾)      38298 是「車 + 㔾」(不在 Unicode 的中间构件)
类型码表(摘自 cjk-decomp README):
    c        component            独立构件                          0 部件
    m.*      modified in some way  变形(me 等价 / msp 特殊 / mo 轮廓 / ml 左偏旁) 1 部件
    w.*      second constituent contained within first in some way
                                   第二部件含于第一部件内             2 部件
                                   (w = 居中，wbl = 位于左下)
    ba|bd    second between first moving across or downwards
                                   第二部件夹于第一部件(横 / 竖)       2 部件
    lock     components locked together
                                   部件相互锁合                       2 部件
    s.*      first component surrounds second
                                   第一部件包围第二部件               2 部件
                                   (s = 全包，str = 包住右上)
    a        flows across          横向铺开(左右结构)                 >=2 部件
    d        flows downwards       纵向铺开(上下结构)                 >=2 部件
    r.*      repeats and/or reflects in some way
                                   重复 / 镜像                        1 部件
                                   (refh 水平镜像 / rot 转 180 /
                                    rrefr 右向镜像重复 / ra 横向重复 /
                                    r3d 纵向重复 3 次 / r3tr 三角排列 /
                                    rst 上侧环绕重复)
    s / a / d / r 码后还可跟 /t /m /s /o，表示拼接、塑形、咬合、重叠。

用法
--------------------------------------------------------------------
    # 1) 最常见: 直接给 cjk-decomp.txt
    python3 make_ids_from_cjkdecomp.py cjk-decomp.txt \
        --out ./output/idsDict.pdata

    # 2) 联网自动下载数据源再用
    python3 make_ids_from_cjkdecomp.py --download \
        --out ./output/idsDict.pdata

    # 3) 顺带补笔画数(Unihan_IRGSources.txt)
    python3 make_ids_from_cjkdecomp.py cjk-decomp.txt \
        --unihan Unihan_IRGSources.txt

    # 4) 打印类型码分布，核对映射
    python3 make_ids_from_cjkdecomp.py cjk-decomp.txt --stats

    # 5) 导出可读 JSON(大文件较慢较大)
    python3 make_ids_from_cjkdecomp.py cjk-decomp.txt --json idsDict.json
"""

import argparse
import collections
import gzip
import json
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
U2FFB = "\u2ffb"   # ⿻ 穿插/重叠

CIRCLE = "\u25cb"  # ○ 独体标记(与 EOD 一致)

TYPE_NUM_RE = re.compile(r"^[0-9]{5}$")      # 中间分解: 5 位数字
LINE_RE = re.compile(r"^(.+?):([^()]*)\(([^()]*)\)$")

DEFAULT_IN = "cjk-decomp.txt"
DEFAULT_OUT = "./output/idsDict.pdata"
DEFAULT_UNIHAN = "./dataset/Unihan/Unihan_IRGSources.txt"
URL_CJKDECOMP = (
    "https://raw.githubusercontent.com/amake/cjk-decomp/master/cjk-decomp.txt"
)


# ----------------------------------------------------------------------------
# 类型码 -> IDS 结构符
# ----------------------------------------------------------------------------
def surround_idc(code):
    """s* / w* 类: 按子类型后缀推测包围符。粗粒度近似(见文末说明)。"""
    if "tr" in code:                 # 包住右上
        return U2FF9
    if "tl" in code:                 # 包住左上
        return U2FF8
    if "bl" in code or "br" in code:  # 包住左下 / 右下
        return U2FFA
    if "l" in code:                  # 左包围
        return U2FF7
    if "r" in code:                  # 右包围
        return U2FF9
    if "b" in code:                  # 下包围
        return U2FF6
    if "t" in code:                  # 上包围
        return U2FF5
    return U2FF4                    # 全包围(默认)


def chain(idc, nodes):
    """多个部件用同一结构符右结合嵌套: [idc, n0, [idc, n1, [idc, n2, n3]]]"""
    result = nodes[-1]
    for x in reversed(nodes[:-1]):
        result = [idc, x, result]
    return result


def repeat_spec(code):
    """r* 类: 解析重复次数与排列方向。"""
    m = re.search(r"r(\d+)", code)
    times = int(m.group(1)) if m else 2
    times = max(2, min(times, 4))
    if "tr" in code:                 # 三角排列
        layout = "tr"
    elif "d" in code:                # 纵向
        layout = "d"
    else:                            # 横向 / 镜像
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
    """把一条 cjk-decomp 记录转成 formula(嵌套列表)。

    resolve(token, parent_idc) 用于把「中间分解」引用或「与外层同向的二分汉字
    部件」展开为子 formula，其余字符原样返回；parent_idc 为外层结构符(⿰/⿱)。
    返回 None 表示该记录不构成 IDS 结构(独体/单构件)，由调用方置 ['○', zi, zi]。
    """
    main = (code or "").split("/")[0].strip().lower()
    head = main[:1]
    n = len(parts)

    # 1) a / d —— 横排、竖排(README 明确，已用真实数据核对:
    #    的:a(白,勺)->⿰，範:d(⺮,38298)->⿱)
    if head in ("a", "d") and n >= 2:
        if head == "a":
            idc = U2FF0 if n == 2 else (U2FF2 if n == 3 else U2FF0)
        else:
            idc = U2FF1 if n == 2 else (U2FF3 if n == 3 else U2FF1)
        nodes = [resolve(p, idc) for p in parts]
        f = [idc] + nodes if n <= 3 else chain(idc, nodes)
        # 同向嵌套压平：⿰里的同向子块合并为⿲，⿱同理合并为⿳
        return flatten_same_dir(f)

    # 2) s* / w* —— 包围 / 内含
    if head in ("s", "w") and n >= 2:
        return [surround_idc(main)] + [resolve(p, None) for p in parts]

    # 3) b(ba/bd) / lock —— 穿插 / 锁合
    if (head == "b" or main.startswith("lock")) and n >= 2:
        return [U2FFB] + [resolve(p, None) for p in parts]

    # 4) r* —— 重复 / 镜像(仅 1 个部件，需要重复成图形)
    if head == "r" and n == 1:
        node = resolve(parts[0], None)
        times, layout = repeat_spec(main)
        return repeat_compose(node, times, layout)

    # 5) c / m* / 其它 —— 视为独体 / 单构件
    return None


# ----------------------------------------------------------------------------
# 解析 cjk-decomp.txt
# ----------------------------------------------------------------------------
def parse_source(text, verbose=True):
    """返回 records: {键: (类型码, [部件...])}；键为单字符(汉字)或 5 位数字。"""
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
        print("  [解析] 共 %d 条记录: 汉字 %d 条, 中间分解 %d 条 (跳过 %d 行)"
              % (len(records), n_char, n_inter, skipped))
    return records


def key_to_hex(ch):
    """单字符 -> Glyphs 风格码位键名。BMP 补 4 位，BMP 之外不补零。"""
    v = ord(ch)
    if v <= 0xFFFF:
        return "%04X" % v
    return "%X" % v


# ----------------------------------------------------------------------------
# 构建 idsDict
# ----------------------------------------------------------------------------
def build_ids_dict(records, unihan=None, solo_circle=True, verbose=True):
    unihan = unihan or {}

    def resolve(token, parent=None, depth=0, seen=frozenset()):
        """把部件 token 解析成 formula 节点。

        - 中间分解(5 位数字) -> 递归展开成子 formula，悬空则 '○' 占位
          (保证 formula 每个元素要么是结构符、要么是字符，插件侧不拿到裸数字串)；
        - 汉字部件：当它与外层同为「左右」(⿰) 或同为「上下」(⿱)，且自身
          由 ≥2 个完整部件(汉字 / 中间分解)构成时，展开一层子 formula，
          使外层同向嵌套能被 flatten_same_dir 压平成 ⿲ / ⿳(改法1)；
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
    solo_count = 0
    for key, (code, parts) in records.items():
        if TYPE_NUM_RE.match(key):
            continue                       # 中间分解不作为顶层键
        if len(key) != 1:
            continue                       # 键必须是单个字符
        zi = key
        uni = key_to_hex(zi)
        formula = formula_for(code, parts, resolve)

        # 独体 / 单构件 / 退化为自身 —— 与 EOD 一致: ['○', 字, 字]
        if formula is None or formula == [zi] or formula == zi:
            if solo_circle:
                formula = [CIRCLE, zi, zi]
                solo_count += 1
            else:
                formula = [zi]

        total = unihan.get(uni, 0)
        ids_dict[uni] = {
            "zi": zi,
            "formula": formula,
            "totalStrokes": total,
        }

    if verbose:
        print("  [构建] 生成 %d 个字 (其中独体 %d 个)" % (len(ids_dict), solo_count))
    return ids_dict


# ----------------------------------------------------------------------------
# Unihan 笔画数(可选)
# ----------------------------------------------------------------------------
def load_unihan(path, encoding="utf-8", verbose=True):
    unihan = {}
    if not path or not os.path.isfile(path):
        if verbose and path:
            print("  [Unihan] 文件不存在，跳过: %s" % path)
        return unihan
    with open(path, "r", encoding=encoding, errors="replace") as f:
        for line in f:
            if line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) >= 3 and fields[1] == "kTotalStrokes":
                m = re.match(r"^[Uu](?:[+-])?(.+)$", fields[0].strip())
                token = m.group(1) if m else fields[0]
                token = token.strip().upper()
                try:
                    v = int(token, 16)
                    uni = "%04X" % v if v <= 0xFFFF else "%X" % v
                except ValueError:
                    continue
                try:
                    unihan[uni] = int(fields[2].split()[0])
                except (ValueError, IndexError):
                    unihan[uni] = 0
    if verbose:
        print("  [Unihan] 取得 %d 个字的笔画数" % len(unihan))
    return unihan


# ----------------------------------------------------------------------------
# 统计 / 写出 / 下载
# ----------------------------------------------------------------------------
def print_stats(records):
    counter = collections.Counter()
    for key, (code, parts) in records.items():
        if TYPE_NUM_RE.match(key):
            continue
        main = (code or "").split("/")[0].strip().lower() or "(空)"
        counter[main[:1] if main else "(空)"] += 1
    print("  [类型分布] (按主码)")
    total = sum(counter.values())
    for k, v in sorted(counter.items(), key=lambda x: -x[1]):
        print("    %-4s %6d  %5.1f%%" % (k, v, 100.0 * v / max(1, total)))


def write_pdata(ids_dict, out_path):
    out_dir = os.path.dirname(os.path.abspath(out_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    # mtime=0 固定 gzip 头部时间戳 -> 同样输入必得同样字节，SHA-256 可复现
    with open(out_path, "wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as out:
            pickle.dump(ids_dict, out, protocol=pickle.HIGHEST_PROTOCOL)
    print("  [写入] %s (%.1f KB)" % (out_path, os.path.getsize(out_path) / 1024.0))


def write_json(ids_dict, json_path):
    out_dir = os.path.dirname(os.path.abspath(json_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(ids_dict, f, ensure_ascii=False, indent=0)
    print("  [写入] %s" % json_path)


def download_source(dest=DEFAULT_IN):
    import urllib.request
    print("  [下载] cjk-decomp.txt ...")
    with urllib.request.urlopen(URL_CJKDECOMP, timeout=180) as r:
        data = r.read()
    with open(dest, "wb") as f:
        f.write(data)
    print("         -> %s (%.1f KB)" % (dest, len(data) / 1024.0))
    return dest


def read_text(path, encoding="utf-8"):
    with open(path, "r", encoding=encoding, errors="replace") as f:
        text = f.read()
    if text.startswith('\ufeff'):   # 去掉 UTF-8 BOM
        text = text[1:]
    return text


# ----------------------------------------------------------------------------
# 主流程
# ----------------------------------------------------------------------------
def main(argv=None):
    p = argparse.ArgumentParser(
        description="用 CJK Decomposition Data 生成 idsDict.pdata(EOD 同构)",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", nargs="?", default=DEFAULT_IN,
                   help="cjk-decomp.txt 路径。默认 %s" % DEFAULT_IN)
    p.add_argument("--out", default=DEFAULT_OUT,
                   help="输出的 .pdata 路径。默认 %s" % DEFAULT_OUT)
    p.add_argument("--unihan", default=DEFAULT_UNIHAN,
                   help="Unihan_IRGSources.txt，用于补 totalStrokes。默认 %s" % DEFAULT_UNIHAN)
    p.add_argument("--json", dest="json_out", default=None,
                   help="可选: 同时导出可读 JSON")
    p.add_argument("--encoding", default="utf-8", help="源文件编码，默认 utf-8")
    p.add_argument("--solo-component", action="store_true",
                   help="独体/单构件不写成 ['○', 字, 字]，而写成 [构件]")
    p.add_argument("--stats", action="store_true", help="打印类型码分布")
    p.add_argument("--download", action="store_true",
                   help="先从网络下载 cjk-decomp.txt 再生成")
    args = p.parse_args(argv)

    print("== idsDict.pdata 生成器 (cjk-decomp) ==")

    src = args.source
    if args.download:
        src = download_source(args.source if args.source else DEFAULT_IN)

    if not os.path.isfile(src):
        print("!! 找不到数据文件: %s" % src)
        print("   请先下载: https://github.com/amake/cjk-decomp/blob/master/cjk-decomp.txt")
        print("   或使用 --download。")
        return 2

    print("[1/4] 读取 %s" % src)
    records = parse_source(read_text(src, args.encoding))

    if args.stats:
        print_stats(records)

    print("[2/4] 读取 Unihan 笔画数")
    unihan = load_unihan(args.unihan, args.encoding)

    print("[3/4] 解析分解并构建 idsDict")
    ids_dict = build_ids_dict(records, unihan,
                              solo_circle=not args.solo_component)

    print("[4/4] 写出")
    write_pdata(ids_dict, args.out)
    if args.json_out:
        write_json(ids_dict, args.json_out)

    # 抽样核对(与 EOD datatool 相同的检查点)
    print("\n-- 抽样 --")
    for sample in ("4E00", "660E", "7684", "7BC4", "56A2", "5F5D", "3C50"):
        if sample in ids_dict:
            print("  idsDict[%s] = %s" % (sample, ids_dict[sample]))
    print("\n完成。共 %d 字。" % len(ids_dict))
    return 0


if __name__ == "__main__":
    sys.exit(main())
