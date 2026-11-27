"""RFC 3986 §5.2 参考解析（resolve）与 §5.3 重组，以及反向相对化。"""

from __future__ import annotations

from .normalize import remove_dot_segments
from .parser import URI, parse, recompose


def _merge(base: URI, ref_path: str) -> str:
    """§5.2.3 合并基路径与相对引用路径。"""
    if base.authority is not None and base.path == "":
        return "/" + ref_path
    idx = base.path.rfind("/")
    if idx >= 0:
        return base.path[:idx + 1] + ref_path
    return ref_path


def resolve(base: str, reference: str) -> str:
    """按 RFC 3986 §5.2.2 将引用按基 URI 解析为绝对目标。"""
    b = parse(base)
    r = parse(reference)

    scheme = authority = query = None
    path = ""
    if r.scheme is not None:
        scheme = r.scheme
        authority = r.authority
        path = remove_dot_segments(r.path)
        query = r.query
    else:
        if r.authority is not None:
            authority = r.authority
            path = remove_dot_segments(r.path)
            query = r.query
        else:
            if r.path == "":
                path = b.path
                query = r.query if r.query is not None else b.query
            else:
                path = remove_dot_segments(r.path if r.path.startswith("/") else _merge(b, r.path))
                query = r.query
            authority = b.authority
        scheme = b.scheme

    return recompose(
        URI(
            scheme=scheme,
            authority=authority,
            path=path,
            query=query,
            fragment=r.fragment,
        )
    )


def relativize(base: str, target: str) -> str:
    """生成从 base 指向 target 的相对引用（resolve 的逆运算）。

    当 scheme/authority 不同无法相对化时，直接返回 target 的绝对形式。
    """
    b = parse(base)
    t = parse(target)
    if b.scheme != t.scheme or b.authority != t.authority:
        return recompose(t)

    # 基路径的最后一段视为“文件名”，不参与目录级公共前缀比较
    b_segments = b.path.split("/")
    base_dir = b_segments[:-1]
    t_segments = t.path.split("/")
    common = 0
    limit = min(len(base_dir), len(t_segments))
    while common < limit and base_dir[common] == t_segments[common]:
        common += 1

    ups = [".."] * max(0, len(base_dir) - common)
    segments = ups + t_segments[common:]
    rel_path = "/".join(segments)
    if rel_path == "":
        # 空相对路径表示“当前文档”；若目标路径与基路径不同，需用 ./ 显式回到目录
        rel_path = "" if b.path == t.path else "./"

    return recompose(URI(path=rel_path, query=t.query, fragment=t.fragment))
