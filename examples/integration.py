"""URIForge 库集成示例（零依赖，直接 import 即可）。

运行：python3 examples/integration.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from uriforge import (  # noqa: E402
    Query,
    normalize,
    parse,
    resolve,
    to_dict,
    validate,
)


def main() -> None:
    raw = "HTTP://Example.COM:80/a/./b/../%7euser?q=hello%20world&page=1#top"
    print("解析:", to_dict(parse(raw)))
    print("规范化:", normalize(raw))
    print("参考解析:", resolve("http://a/b/c/d;p?q", "../g"))
    print("校验:", validate(raw).to_dict())

    q = Query.from_string("tag=python&tag=uri&page=1")
    q.add("tag", "rfc3986").set("page", "2")
    print("查询操作:", q.to_string())


if __name__ == "__main__":
    main()
