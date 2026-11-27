"""URI 合规校验：结构化问题清单（code / message / position / severity）。"""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from typing import Optional

from .parser import parse

_REG_NAME_RE = re.compile(r"^[A-Za-z0-9\-._~!$&'()*+,;=%]*$")
_PCT_BAD_RE = re.compile(r"%(?![0-9A-Fa-f]{2})")


@dataclass(frozen=True)
class Issue:
    code: str
    message: str
    position: int = -1
    severity: str = "error"


@dataclass
class ValidationResult:
    valid: bool
    issues: list[Issue] = field(default_factory=list)

    def __bool__(self) -> bool:
        return self.valid

    def to_dict(self) -> dict:
        return {
            "valid": self.valid,
            "issues": [
                {"code": i.code, "message": i.message, "position": i.position, "severity": i.severity}
                for i in self.issues
            ],
        }


def validate(value: str) -> ValidationResult:
    """校验 URI 引用的语法合规性，返回结构化结果而非抛异常。"""
    issues: list[Issue] = []

    for match in _PCT_BAD_RE.finditer(value):
        issues.append(Issue("E_PERCENT_ENCODING", "非法或不完整的百分号编码", match.start()))

    try:
        uri = parse(value)
    except ValueError as exc:
        issues.append(Issue("E_SYNTAX", str(exc)))
        return ValidationResult(False, issues)

    if uri.host:
        host = uri.host
        if host.startswith("[") and host.endswith("]"):
            literal = host[1:-1]
            try:
                ipaddress.IPv6Address(literal)
            except ValueError:
                issues.append(Issue("E_IPV6_LITERAL", f"非法 IPv6 字面量: {literal}"))
        elif ":" in host:
            issues.append(Issue("E_HOST", "host 中的冒号必须使用 [] 包裹 IPv6 字面量"))
        elif not _REG_NAME_RE.match(host):
            issues.append(Issue("E_HOST", f"host 含非法字符: {host!r}"))

    if uri.port is not None and not (0 <= uri.port <= 65535):
        issues.append(Issue("E_PORT_RANGE", f"端口超出范围: {uri.port}"))

    return ValidationResult(not any(i.severity == "error" for i in issues), issues)
