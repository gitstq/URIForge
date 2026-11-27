"""RFC 3986 百分号编码/解码。

仅依赖 Python 标准库。设计要点：
- unreserved 字符（ALPHA / DIGIT / - . _ ~）永远不编码；
- 编码输出统一使用大写十六进制，保证确定性；
- unquote 在 strict 模式下拒绝任何非法 % 序列，避免静默损坏数据。
"""

from __future__ import annotations

import re

# RFC 3986 §2.3 字符集
UNRESERVED = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"
)
GEN_DELIMS = frozenset(":/?#[]@")
SUB_DELIMS = frozenset("!$&'()*+,;=")
RESERVED = GEN_DELIMS | SUB_DELIMS

_HEX = "0123456789ABCDEF"
_PCT_RE = re.compile(r"%([0-9A-Fa-f]{2})")


def quote(value: str, safe: str = "", *, encoding: str = "utf-8") -> str:
    """按 RFC 3986 对字符串做百分号编码。

    :param value: 待编码文本。
    :param safe: 额外视为安全、不编码的字符集合（如 query 中的 ``=&``）。
    :param encoding: 字节化编码，默认 UTF-8。
    """
    safe_set = set(safe)
    out: list[str] = []
    for byte in value.encode(encoding):
        ch = chr(byte)
        if ch in UNRESERVED or ch in safe_set:
            out.append(ch)
        else:
            out.append("%" + _HEX[byte >> 4] + _HEX[byte & 0x0F])
    return "".join(out)


def unquote(value: str, *, strict: bool = True, encoding: str = "utf-8") -> str:
    """解码百分号序列。strict=True 时遇到非法 % 序列抛出 ValueError。"""
    out = bytearray()
    i = 0
    n = len(value)
    while i < n:
        ch = value[i]
        if ch == "%":
            if i + 2 >= n:
                if strict:
                    raise ValueError(f"位置 {i}: 不完整的百分号编码")
                out.append(0x25)
                i += 1
                continue
            pair = value[i + 1:i + 3]
            if len(pair) != 2 or not all(c in "0123456789abcdefABCDEF" for c in pair):
                if strict:
                    raise ValueError(f"位置 {i}: 非法百分号编码 %{pair}")
                out.append(0x25)
                i += 1
                continue
            out.append(int(pair, 16))
            i += 3
        else:
            out.extend(ch.encode(encoding))
            i += 1
    if strict:
        return out.decode(encoding)
    return out.decode(encoding, errors="replace")


def normalize_percent(value: str) -> str:
    """规范化百分号编码：解码 unreserved 字符，其余字节统一为大写十六进制。"""
    if "%" not in value:
        return value

    def _replace(match: re.Match[str]) -> str:
        byte = int(match.group(1), 16)
        ch = chr(byte)
        if ch in UNRESERVED:
            return ch
        return "%" + match.group(1).upper()

    return _PCT_RE.sub(_replace, value)


def is_pct_encoded(value: str) -> bool:
    """判断字符串中所有 % 序列是否合法。"""
    i = 0
    while i < len(value):
        if value[i] == "%":
            if i + 2 >= len(value):
                return False
            pair = value[i + 1:i + 3]
            if not all(c in "0123456789abcdefABCDEF" for c in pair):
                return False
            i += 3
        else:
            i += 1
    return True
