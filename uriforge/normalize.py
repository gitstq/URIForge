"""URI 规范化：点段消除、大小写归一、默认端口剥离、百分号归一。"""

from __future__ import annotations

from typing import Union

from .parser import URI, parse, recompose
from .percent import normalize_percent

DEFAULT_PORTS = {"http": 80, "https": 443, "ftp": 21, "ws": 80, "wss": 443}


def _remove_last_segment(output: str) -> str:
    """删除 output 的最后一个路径段及其前导斜杠。"""
    idx = output.rfind("/")
    return output[:idx] if idx >= 0 else ""


def remove_dot_segments(path: str) -> str:
    """RFC 3986 §5.2.4 点段消除算法（原创实现，逐字节扫描）。"""
    input_buf = path
    output = ""
    while input_buf:
        if input_buf.startswith("../"):
            input_buf = input_buf[3:]
        elif input_buf.startswith("./"):
            input_buf = input_buf[2:]
        elif input_buf.startswith("/./"):
            input_buf = "/" + input_buf[3:]
        elif input_buf == "/.":
            input_buf = "/"
        elif input_buf.startswith("/../"):
            input_buf = "/" + input_buf[4:]
            output = _remove_last_segment(output)
        elif input_buf == "/..":
            input_buf = "/"
            output = _remove_last_segment(output)
        elif input_buf in (".", ".."):
            input_buf = ""
        else:
            start = 1 if input_buf.startswith("/") else 0
            idx = input_buf.find("/", start)
            if idx < 0:
                output += input_buf
                input_buf = ""
            else:
                output += input_buf[:idx]
                input_buf = input_buf[idx:]
    return output


def normalize(
    value: Union[str, URI],
    *,
    lowercase_scheme: bool = True,
    lowercase_host: bool = True,
    normalize_pct: bool = True,
    collapse_dot_segments: bool = True,
    strip_default_port: bool = True,
    drop_empty_query: bool = False,
    drop_empty_fragment: bool = False,
) -> str:
    """返回规范化后的 URI 字符串。

    规范化是语义保持的：解析等价 URI 经规范化后应得到相同输出。
    每个开关均可在构造时关闭，便于精细控制。
    """
    uri = parse(value) if isinstance(value, str) else value
    scheme = uri.scheme.lower() if (lowercase_scheme and uri.scheme) else uri.scheme

    authority = uri.authority
    if authority is not None:
        userinfo = uri.userinfo
        host = uri.host
        port_raw = uri.port_raw
        if normalize_pct and userinfo is not None:
            userinfo = normalize_percent(userinfo)
        if host is not None:
            if normalize_pct:
                host = normalize_percent(host)
            if lowercase_host:
                host = host.lower()
        if strip_default_port and scheme and port_raw and port_raw.isdigit():
            if DEFAULT_PORTS.get(scheme) == int(port_raw):
                port_raw = None
        rebuilt = ""
        if userinfo is not None:
            rebuilt += userinfo + "@"
        rebuilt += host or ""
        if port_raw is not None and port_raw != "":
            rebuilt += ":" + port_raw
        authority = rebuilt

    path = uri.path
    if normalize_pct:
        path = normalize_percent(path)
    if collapse_dot_segments:
        path = remove_dot_segments(path)
    if authority is not None and path == "":
        path = "/"

    query = normalize_percent(uri.query) if (normalize_pct and uri.query is not None) else uri.query
    fragment = normalize_percent(uri.fragment) if (normalize_pct and uri.fragment is not None) else uri.fragment
    if drop_empty_query and query == "":
        query = None
    if drop_empty_fragment and fragment == "":
        fragment = None

    return recompose(
        URI(scheme=scheme, authority=authority, path=path, query=query, fragment=fragment)
    )
