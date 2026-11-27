"""URIForge — 零依赖、离线优先的 RFC 3986 URI/URL 工具箱。

纯 Python 标准库实现，提供解析、规范化、参考解析、相对化、查询操作、
百分号编解码与合规校验。无任何第三方依赖、无网络访问、结果确定。
"""

from .normalize import normalize, remove_dot_segments
from .parser import URI, parse, recompose, to_dict
from .percent import (
    GEN_DELIMS,
    RESERVED,
    SUB_DELIMS,
    UNRESERVED,
    is_pct_encoded,
    normalize_percent,
    quote,
    unquote,
)
from .query import Query, build_query, parse_query
from .resolve import relativize, resolve
from .validate import Issue, ValidationResult, validate

__version__ = "1.0.0"
__all__ = [
    "URI", "parse", "recompose", "to_dict",
    "normalize", "remove_dot_segments",
    "resolve", "relativize",
    "Query", "parse_query", "build_query",
    "quote", "unquote", "normalize_percent", "is_pct_encoded",
    "UNRESERVED", "RESERVED", "GEN_DELIMS", "SUB_DELIMS",
    "validate", "ValidationResult", "Issue",
    "__version__",
]
