# encoding: utf-8
"""
Radical Reuse - Glyphs 3 Plugin 明文壳文件（不参与编译）
------------------------------------------------------------------
包含：
1. 从 EOD (Explosive Ordnance Disposal) 抽离的拆字工具函数。
   EOD 原始代码版权：Copyright (c) 2020-2021 3type
   原始项目：https://github.com/3type/EOD
   许可协议：Apache License 2.0
   本文件对其进行了修改与适配，用于 Radical Reuse 插件。
2. 授权证书的读取与验签逻辑（明文侧等级判定）；真正"有效期/机器绑定"
   硬核验在编译进 .so 的 license_gate 模块内，改本文件无法绕过过期。
3. 对四个已编译模块暴露 get_license_level() 与 get_eod_tools(ids)。

拆分后的模块（同目录，编译后为同名 .so）：
    license_gate 授权层 / rr_core 共享内核 /
    rr_advanced 拓展功能 / rr_basic 基础功能+总装(定义 RadicalReusePlugin)。
Glyphs 入口为 RadicalReuse.py；本文件末尾保留开发态可选加载兜底。
"""

import base64
import hashlib
import json
import os

from GlyphsApp import Glyphs


# ============================================================================
# 零依赖 RSA / PKCS#1 v1.5 + SHA-256 验签（替代 pycryptodome，只用标准库）
# 这样免费版用户无需 pip install pycryptodome，Glyphs 内置 Python 直接可用。
# ============================================================================
def _der_tlv(data, i):
    """读取一个 DER TLV，返回 (tag, value_bytes, next_index)。"""
    tag = data[i]
    first = data[i + 1]
    if first < 0x80:
        length = first
        hdr = 2
    else:
        n = first & 0x7F
        length = int.from_bytes(data[i + 2:i + 2 + n], "big")
        hdr = 2 + n
    return tag, data[i + hdr:i + hdr + length], i + hdr + length


def _der_seq_items(value):
    """拆解一个 SEQUENCE 的内容为若干 (tag, value)。"""
    items = []
    i = 0
    while i < len(value):
        tag, v, i = _der_tlv(value, i)
        items.append((tag, v))
    return items


def _parse_rsa_public_key(pem):
    """从 SubjectPublicKeyInfo(PEM) 解析出 (n, e)。"""
    b64 = "".join(
        ln.strip() for ln in pem.splitlines()
        if ln and "-----" not in ln
    )
    der = base64.b64decode(b64)
    _, outer, _ = _der_tlv(der, 0)
    seq = _der_seq_items(outer)
    bitstring = seq[1][1]              # BIT STRING，首字节是未使用位数(0x00)
    _, rsa_val, _ = _der_tlv(bitstring[1:], 0)
    nums = _der_seq_items(rsa_val)     # INTEGER n, INTEGER e
    n = int.from_bytes(nums[0][1], "big", signed=False)
    e = int.from_bytes(nums[1][1], "big", signed=False)
    return n, e


# SHA-256 的 DigestInfo DER 前缀（PKCS#1 v1.5 规定）
_SHA256_DIGESTINFO_PREFIX = bytes.fromhex("3031300d060960864801650304020105000420")


def _rsa_verify_sha256(public_key_pem, message, signature):
    """校验 RSASSA-PKCS1-v1_5 / SHA-256 签名；成功 True，失败/异常一律 False。"""
    try:
        if isinstance(message, str):
            message = message.encode("utf-8")
        n, e = _parse_rsa_public_key(public_key_pem)
        k = (n.bit_length() + 7) // 8
        if len(signature) != k:
            return False
        s = int.from_bytes(signature, "big")
        if s >= n:
            return False
        em = pow(s, e, n).to_bytes(k, "big")
        t = _SHA256_DIGESTINFO_PREFIX + hashlib.sha256(message).digest()
        if k < len(t) + 11:
            return False
        expected = b"\x00\x01" + (b"\xff" * (k - len(t) - 3)) + b"\x00" + t
        diff = 0
        for a, b in zip(em, expected):
            diff |= a ^ b
        return diff == 0
    except Exception:
        return False



# ============================================================================
# 机器码（本机硬件 UUID）读取与比对
# ----------------------------------------------------------------------------
# 证书里的 machine_id 用来把证书绑定到指定机器：
#   - 缺失 / 为空  -> 不绑定，任何机器可用（兼容旧证书）；
#   - 非空         -> 必须与本机硬件 UUID 一致（忽略大小写、连字符、空格）。
# 机器码取主板（逻辑板）的 IOPlatformUUID：换硬盘、重装系统不变，换主板才变。
# ============================================================================
def _get_machine_id():
    """读取本机硬件 UUID（主板 / 逻辑板的 IOPlatformUUID）。取不到返回空串。"""
    try:
        import subprocess
        out = subprocess.check_output(
            ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
            stderr=subprocess.DEVNULL,
        ).decode("utf-8", "ignore")
        for line in out.splitlines():
            if "IOPlatformUUID" in line:
                parts = line.split('"')
                if len(parts) >= 4:
                    return parts[3].strip()
    except Exception:
        pass
    return ""


def _norm_id(value):
    """归一化机器码：只保留字母数字并转大写，忽略连字符、空格与大小写差异。"""
    return "".join(ch for ch in str(value or "").upper() if ch.isalnum())


def _machine_ok(machine_id):
    """机器绑定判断：
    - 证书里 machine_id 缺失 / 为空 -> 不限制，任何机器可用（兼容旧证书）；
    - 否则需与本机硬件 UUID 一致（忽略大小写、连字符、空格）；
    - 本机 UUID 读取失败时保守判为不通过。
    """
    want = str(machine_id).strip() if machine_id is not None else ""
    if not want:
        return True
    have = _get_machine_id()
    if not have:
        return False
    return _norm_id(want) == _norm_id(have)


# ============================================================================
# 授权常量
# ============================================================================
LICENSE_FREE = 0
LICENSE_TIER1 = 1
LICENSE_TIER2 = 2

# 内嵌 RSA 公钥（PEM 格式的字符串），仅用于验证签名
# 测试阶段请替换为你在第一步生成的公钥
PUBLIC_KEY_PEM = """-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA2OywPojq8YfP4IOlMZv3
RFVXk9GVAskwiIo/AsSdQy3rQf1zXPTJaiJzjAyUSCEWfVOwKBxGlx9eQktmu9cN
pZlfYvqc/3UyhxtxC7+cadbzqdjBkySqyyhnGrUHoxq1EURpgAPWDu/qBF0xPv1t
MjJJyENxZsxFDzIn87xeuY4dx9IhOpbqxWd40/gB0Tk2ukDHwUwciP2VO8a2b1Ec
e+1s6twzlvb5zMwidUlIkQKhCvj+b1LUsBzS5hi+b6YU99SX2JkmWBNrMvDWQNbt
CRmJA9pnlabui5sRZIYuXKWlw/lwEyv7qOXhGyCRUfxJyq9sViZR3NKmsEqzvDmM
+wIDAQAB
-----END PUBLIC KEY-----"""


# ============================================================================
# 授权验签
# ============================================================================
def _read_license_file():
    """读取插件目录下的 license.json 文件，返回 (payload_json, signature_bytes) 或 None。"""
    path = os.path.join(os.path.dirname(__file__), "license.json")
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        payload_b64 = data.get("payload", "")
        sig_b64 = data.get("signature", "")
        if not payload_b64 or not sig_b64:
            return None
        payload = base64.b64decode(payload_b64)
        signature = base64.b64decode(sig_b64)
        return payload, signature
    except Exception as e:
        print(f"[License] 读取证书文件失败: {e}")
        return None


def _verify_license():
    """验证证书并返回等级（0/1/2）。验证失败或没有证书均返回 FREE。"""
    lic = _read_license_file()
    if lic is None:
        return LICENSE_FREE

    payload, signature = lic
    try:
        # 零依赖验签：标准库实现的 RSA/PKCS#1 v1.5 + SHA-256
        if not _rsa_verify_sha256(PUBLIC_KEY_PEM, payload, signature):
            raise ValueError("签名不匹配")

    except Exception as e:
        print(f"[License] 签名验证失败: {e}")
        return LICENSE_FREE

    try:
        info = json.loads(payload.decode("utf-8"))
        # 机器码绑定：证书里的 machine_id 必须与本机硬件 UUID 一致，
        # 为空表示不绑定任何机器（兼容旧证书）。
        if not _machine_ok(info.get("machine_id")):
            print("[License] 证书绑定的机器与本机不符")
            return LICENSE_FREE
        tier = int(info.get("tier", 0))
        if tier not in (LICENSE_TIER1, LICENSE_TIER2):
            return LICENSE_FREE
        return tier
    except Exception as e:
        print(f"[License] 解析授权内容失败: {e}")
        return LICENSE_FREE

# ============================================================================
# EOD 衍生工具函数（从 EOD 的 isSlibing / getFormula 逻辑抽离）
# 这些函数不依赖插件实例，只依赖 idsDict，通过 dict 注入核心类。
# ============================================================================
def zi(xUni):
    return chr(int(xUni, 16))


def get_formula(ids_dict, xUni):
    if (v := ids_dict.get(xUni)):
        return v.get('formula')
    return ['○', zi(xUni), zi(xUni)]


def is_sibling(ids_dict, xUni, yUni):
    result = [None, None, 'No Match']
    xGet = get_formula(ids_dict, xUni)
    yGet = get_formula(ids_dict, yUni)
    # —— 结构严格一致（修正）——
    # 顶层结构符必须完全相同，否则一律判为不同构：
    #   ⿰ / ⿱（左右 / 上下，两部件）不会与 ⿲ / ⿳（左中右 / 上中下，三部件）互串，
    #   包围、半包围等其它结构同理。
    # 结构符不同即意味着部件数不同，因此这一步同时保证「部件数一致」，
    # 无论调用方（参考字列表 / 生成参考字）是否事先做过结构过滤都成立。
    if xGet[0] != yGet[0]:
        return result
    xA, xB = xGet[1], xGet[2]
    yA, yB = yGet[1], yGet[2]
    if xA == yA:
        result = ['A', xA, 'A-side match']
    elif xB == yB:
        result = ['B', xB, 'B-side match']
    elif isinstance(xA, list) and isinstance(yA, list):
        if len(xA) == len(yA) and (xA[0:2] == yA[0:2] or xA[0:3:2] == yA[0:3:2]):
            result = ['A-sub', xA, 'A-side match']
    elif isinstance(xB, list) and isinstance(yB, list):
        if len(xB) == len(yB) and (xB[0:2] == yB[0:2] or xB[0:3:2] == yB[0:3:2]):
            result = ['B-sub', xB, 'B-side match']
    elif len(xGet) > 3 and xGet[-1] == yGet[-1]:
        result = ['C', xGet[-1], 'C-side match']
    return result

# ============================================================================
# 壳类：继承核心主类，在类级别注入依赖
# =======================================================================
    
# plugin.py 底部（删掉原来的类，只保留函数）

def get_license_level():
    """获取并缓存授权等级"""
    if not hasattr(get_license_level, "_cached"):
        get_license_level._cached = _verify_license()
    return get_license_level._cached

def get_eod_tools(ids_dict):
    """返回包含 EOD 工具函数的字典"""
    return {
        'get_formula': lambda u: get_formula(ids_dict, u),
        'is_sibling': lambda x, y: is_sibling(ids_dict, x, y),
        'zi': zi,
    }

# ============================================================================
# 开发态可选加载（仅当尚未放置入口薄壳 RadicalReuse.py 时兜底）
# 发布编译后入口是 build_so.sh 生成的 RadicalReuse.py，不会走到这里；
# 任一层缺失（如源码/so 不在）都安静跳过，不报错。
# ============================================================================
try:
    from rr_basic import RadicalReusePlugin  # noqa: F401
except Exception:
    pass
