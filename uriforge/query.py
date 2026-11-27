"""查询字符串有序多值解析与操作。

差异于 urllib.parse.parse_qs：保留键的顺序、重复键与空值，编码由本模块统一控制。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Optional

from .percent import quote, unquote

_PAIR_SEP = "&"
_KV_SEP = "="


def parse_query(value: str, *, strict: bool = True) -> list[tuple[str, str]]:
    """解析为有序 (key, value) 列表，保留重复项。"""
    pairs: list[tuple[str, str]] = []
    if not value:
        return pairs
    for part in value.split(_PAIR_SEP):
        if part == "":
            continue
        if _KV_SEP in part:
            raw_key, raw_value = part.split(_KV_SEP, 1)
        else:
            raw_key, raw_value = part, ""
        pairs.append((unquote(raw_key, strict=strict), unquote(raw_value, strict=strict)))
    return pairs


def build_query(pairs: Iterable[tuple[str, str]], *, safe: str = "") -> str:
    """从有序键值列表构建查询字符串。"""
    return _PAIR_SEP.join(
        quote(str(key), safe=safe) + _KV_SEP + quote(str(value), safe=safe)
        for key, value in pairs
    )


@dataclass
class Query:
    """有序多值查询集合，支持 get/set/add/remove，可链式调用。"""

    pairs: list[tuple[str, str]] = field(default_factory=list)

    @classmethod
    def from_string(cls, value: str, *, strict: bool = True) -> "Query":
        return cls(parse_query(value, strict=strict))

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        for k, v in self.pairs:
            if k == key:
                return v
        return default

    def get_all(self, key: str) -> list[str]:
        return [v for k, v in self.pairs if k == key]

    def add(self, key: str, value: str) -> "Query":
        self.pairs.append((key, value))
        return self

    def set(self, key: str, value: str) -> "Query":
        self.remove(key)
        self.pairs.append((key, value))
        return self

    def remove(self, key: str) -> "Query":
        self.pairs = [(k, v) for k, v in self.pairs if k != key]
        return self

    def __contains__(self, key: str) -> bool:
        return any(k == key for k, _ in self.pairs)

    def __len__(self) -> int:
        return len(self.pairs)

    def __iter__(self):
        return iter(self.pairs)

    def to_string(self, *, safe: str = "") -> str:
        return build_query(self.pairs, safe=safe)
