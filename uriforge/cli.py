"""URIForge 命令行入口。支持 parse/normalize/resolve/relativize/query/encode/decode/validate。"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from . import __version__
from .normalize import normalize
from .parser import parse, to_dict
from .percent import quote, unquote
from .query import Query
from .resolve import relativize, resolve
from .validate import validate


def _emit(obj, fmt: str) -> None:
    if fmt == "json":
        print(json.dumps(obj, ensure_ascii=False, indent=2))
    else:
        if isinstance(obj, dict):
            for key, value in obj.items():
                print(f"{key}: {value}")
        elif isinstance(obj, list):
            for item in obj:
                print(item)
        else:
            print(obj)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="uriforge",
        description="URIForge — 零依赖 RFC 3986 URI/URL 工具箱",
    )
    p.add_argument("--version", action="version", version=f"uriforge {__version__}")
    p.add_argument("-f", "--format", choices=["json", "text"], default="json", help="输出格式")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("parse", help="解析 URI 为各组件").add_argument("uri")
    sub.add_parser("normalize", help="规范化 URI").add_argument("uri")

    rp = sub.add_parser("resolve", help="按基 URI 解析引用")
    rp.add_argument("base")
    rp.add_argument("reference")

    rvp = sub.add_parser("relativize", help="生成相对引用")
    rvp.add_argument("base")
    rvp.add_argument("target")

    qp = sub.add_parser("query", help="查询字符串操作")
    qp.add_argument("query", help="查询字符串，如 a=1&a=2&b=3")
    qp.add_argument("--get", help="取第一个匹配键的值")
    qp.add_argument("--get-all", help="取某键的全部值")
    qp.add_argument("--set", nargs=2, metavar=("KEY", "VALUE"), help="设置键（覆盖）")
    qp.add_argument("--add", nargs=2, metavar=("KEY", "VALUE"), help="追加键值")
    qp.add_argument("--remove", help="删除键")

    ep = sub.add_parser("encode", help="百分号编码")
    ep.add_argument("value")
    ep.add_argument("--safe", default="", help="额外安全字符集")
    dp = sub.add_parser("decode", help="百分号解码")
    dp.add_argument("value")
    dp.add_argument("--no-strict", action="store_true", help="宽松模式")

    sub.add_parser("validate", help="校验 URI 合规").add_argument("uri")

    # 允许 -f/--format 出现在子命令之后（SUPPRESS 避免覆盖全局默认值）
    for sp in sub.choices.values():
        sp.add_argument(
            "-f", "--format", choices=["json", "text"], default=argparse.SUPPRESS,
            help="输出格式",
        )
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "parse":
            _emit(to_dict(parse(args.uri)), args.format)
        elif args.command == "normalize":
            _emit({"normalized": normalize(args.uri)}, args.format)
        elif args.command == "resolve":
            _emit({"resolved": resolve(args.base, args.reference)}, args.format)
        elif args.command == "relativize":
            _emit({"relative": relativize(args.base, args.target)}, args.format)
        elif args.command == "query":
            q = Query.from_string(args.query)
            if args.get is not None:
                _emit({"value": q.get(args.get)}, args.format)
            elif args.get_all is not None:
                _emit({"values": q.get_all(args.get_all)}, args.format)
            elif args.set is not None:
                q.set(*args.set)
                _emit({"query": q.to_string()}, args.format)
            elif args.add is not None:
                q.add(*args.add)
                _emit({"query": q.to_string()}, args.format)
            elif args.remove is not None:
                q.remove(args.remove)
                _emit({"query": q.to_string()}, args.format)
            else:
                _emit({"pairs": [list(pair) for pair in q]}, args.format)
        elif args.command == "encode":
            _emit({"encoded": quote(args.value, safe=args.safe)}, args.format)
        elif args.command == "decode":
            _emit({"decoded": unquote(args.value, strict=not args.no_strict)}, args.format)
        elif args.command == "validate":
            _emit(validate(args.uri).to_dict(), args.format)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
