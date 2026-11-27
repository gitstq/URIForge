"""RFC 3986 URI 引用解析器。

将 URI 引用分解为 scheme / authority / userinfo / host / port / path / query / fragment。
解析是无网络的纯字符串操作；recompose 保证 round-trip 保真（保留原始大小写与编码）。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

# RFC 3986 Appendix B 参考正则（收紧 scheme 语法）
_URI_RE = re.compile(
    r"^(?:(?P<scheme>[A-Za-z][A-Za-z0-9+.\-]*):)?"
    r"(?://(?P<authority>[^/?#]*))?"
    r"(?P<path>[^?#]*)"
    r"(?:\?(?P<query>[^#]*))?"
    r"(?:#(?P<fragment>.*))?$",
    re.DOTALL,
)


@dataclass(frozen=True)
class URI:
    """不可变的 URI 引用结构。

    ``authority`` 保存原始子串用于无损重组；
    ``userinfo``/``host``/``port`` 为派生视图（host 含 IPv6 方括号）。
    """

    scheme: Optional[str] = None
    authority: Optional[str] = None
    userinfo: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    port_raw: Optional[str] = None
    path: str = ""
    query: Optional[str] = None
    fragment: Optional[str] = None

    @property
    def is_absolute(self) -> bool:
        """是否具有 scheme（RFC 3986 §4.3 绝对 URI）。"""
        return self.scheme is not None

    @property
    def has_authority(self) -> bool:
        return self.authority is not None


def _split_authority(authority: str) -> tuple[Optional[str], str]:
    """按最后一个 @ 拆分 userinfo 与 host:port。"""
    idx = authority.rfind("@")
    if idx >= 0:
        return authority[:idx], authority[idx + 1:]
    return None, authority


def _split_hostport(hostport: str) -> tuple[str, Optional[str]]:
    """拆分 host 与端口原始串；IPv6 字面量以 [] 包裹。"""
    if hostport.startswith("["):
        end = hostport.find("]")
        if end < 0:
            raise ValueError("IPv6 字面量缺少右方括号")
        host = hostport[:end + 1]
        rest = hostport[end + 1:]
        if rest == "":
            return host, None
        if rest.startswith(":"):
            return host, rest[1:]
        raise ValueError(f"IPv6 字面量后存在非法内容: {rest!r}")
    idx = hostport.rfind(":")
    if idx >= 0:
        candidate = hostport[idx + 1:]
        if candidate == "" or candidate.isdigit():
            return hostport[:idx], candidate
        raise ValueError(f"端口不是合法数字: {candidate!r}")
    return hostport, None


def parse(value: str) -> URI:
    """解析一个 URI 引用；语法不合法时抛出 ValueError。"""
    if not isinstance(value, str):
        raise TypeError("URI 必须是 str 类型")
    match = _URI_RE.match(value)
    if match is None:
        raise ValueError(f"无法解析的 URI 引用: {value!r}")

    scheme = match.group("scheme")
    authority = match.group("authority")
    path = match.group("path") or ""
    query = match.group("query")
    fragment = match.group("fragment")

    userinfo: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    port_raw: Optional[str] = None

    if authority is not None:
        userinfo, hostport = _split_authority(authority)
        host, port_raw = _split_hostport(hostport)
        if port_raw is not None and port_raw != "":
            if not port_raw.isdigit():
                raise ValueError(f"端口不是合法数字: {port_raw!r}")
            port = int(port_raw)
            if port > 65535:
                raise ValueError(f"端口超出范围 0-65535: {port}")

    return URI(
        scheme=scheme,
        authority=authority,
        userinfo=userinfo,
        host=host,
        port=port,
        port_raw=port_raw,
        path=path,
        query=query,
        fragment=fragment,
    )


def recompose(uri: URI) -> str:
    """按 RFC 3986 §5.3 重组 URI，保留各组件原始形式（无损）。"""
    out: list[str] = []
    if uri.scheme is not None:
        out.append(uri.scheme + ":")
    if uri.authority is not None:
        out.append("//" + uri.authority)
    out.append(uri.path)
    if uri.query is not None:
        out.append("?" + uri.query)
    if uri.fragment is not None:
        out.append("#" + uri.fragment)
    return "".join(out)


def to_dict(uri: URI) -> dict:
    """导出为可 JSON 序列化的字典，供 CLI 使用。"""
    return {
        "scheme": uri.scheme,
        "authority": uri.authority,
        "userinfo": uri.userinfo,
        "host": uri.host,
        "port": uri.port,
        "path": uri.path,
        "query": uri.query,
        "fragment": uri.fragment,
        "is_absolute": uri.is_absolute,
    }
