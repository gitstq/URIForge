"""URIForge 全量单元测试。覆盖 RFC 3986 §5.4 官方参考样例与边界条件。"""

import subprocess
import sys
import unittest

sys.path.insert(0, "/workspace/URIForge")

from uriforge import (  # noqa: E402
    Query,
    build_query,
    normalize,
    parse,
    parse_query,
    quote,
    relativize,
    remove_dot_segments,
    resolve,
    unquote,
    validate,
)
from uriforge.percent import normalize_percent  # noqa: E402


class TestParser(unittest.TestCase):
    def test_full_uri(self):
        u = parse("http://user:pass@example.com:8080/a/b?x=1#frag")
        self.assertEqual(u.scheme, "http")
        self.assertEqual(u.userinfo, "user:pass")
        self.assertEqual(u.host, "example.com")
        self.assertEqual(u.port, 8080)
        self.assertEqual(u.path, "/a/b")
        self.assertEqual(u.query, "x=1")
        self.assertEqual(u.fragment, "frag")
        self.assertTrue(u.is_absolute)

    def test_ipv6_literal(self):
        u = parse("https://[2001:db8::1]:443/x")
        self.assertEqual(u.host, "[2001:db8::1]")
        self.assertEqual(u.port, 443)

    def test_relative_ref(self):
        u = parse("../a/b?c#d")
        self.assertIsNone(u.scheme)
        self.assertEqual(u.path, "../a/b")
        self.assertEqual(u.query, "c")
        self.assertEqual(u.fragment, "d")
        self.assertFalse(u.is_absolute)

    def test_roundtrip(self):
        from uriforge import recompose
        for raw in ["HTTP://Example.COM:80/a/./b/../c?q=%7e#f", "//host/p", "?q=1", "#x", "a:b", ""]:
            with self.subTest(raw=raw):
                self.assertEqual(recompose(parse(raw)), raw)

    def test_invalid_port(self):
        with self.assertRaises(ValueError):
            parse("http://example.com:abc/")

    def test_port_out_of_range(self):
        with self.assertRaises(ValueError):
            parse("http://example.com:70000/")


class TestRemoveDotSegments(unittest.TestCase):
    def test_cases(self):
        cases = {
            "/a/b/c/./../../g": "/a/g",
            "mid/content=5/../6": "mid/6",
            "/a/b/../../..": "/",
            "/./": "/",
            "/../g": "/g",
            "": "",
        }
        for src, expected in cases.items():
            with self.subTest(src=src):
                self.assertEqual(remove_dot_segments(src), expected)


class TestNormalize(unittest.TestCase):
    def test_scheme_host_case(self):
        self.assertEqual(normalize("HTTP://EXAMPLE.COM/Path"), "http://example.com/Path")

    def test_default_port(self):
        self.assertEqual(normalize("http://example.com:80/a"), "http://example.com/a")
        self.assertEqual(normalize("https://example.com:443/a"), "https://example.com/a")
        self.assertEqual(normalize("http://example.com:8080/a"), "http://example.com:8080/a")

    def test_percent_normalization(self):
        self.assertEqual(normalize("http://h/%7euser"), "http://h/~user")
        self.assertEqual(normalize("http://h/%2f"), "http://h/%2F")

    def test_empty_path(self):
        self.assertEqual(normalize("http://example.com"), "http://example.com/")

    def test_idempotent(self):
        src = "HTTP://EXAMPLE.COM:80/a/./b/../%7e?q=1#f"
        once = normalize(src)
        self.assertEqual(normalize(once), once)


class TestResolve(unittest.TestCase):
    BASE = "http://a/b/c/d;p?q"

    def test_rfc_5_4_normal(self):
        cases = {
            "g:h": "g:h",
            "g": "http://a/b/c/g",
            "./g": "http://a/b/c/g",
            "g/": "http://a/b/c/g/",
            "/g": "http://a/g",
            "//g": "http://g",
            "?y": "http://a/b/c/d;p?y",
            "g?y": "http://a/b/c/g?y",
            "#s": "http://a/b/c/d;p?q#s",
            "g#s": "http://a/b/c/g#s",
            "g?y#s": "http://a/b/c/g?y#s",
            ";x": "http://a/b/c/;x",
            "g;x": "http://a/b/c/g;x",
            "g;x?y#s": "http://a/b/c/g;x?y#s",
            "": "http://a/b/c/d;p?q",
            ".": "http://a/b/c/",
            "./": "http://a/b/c/",
            "..": "http://a/b/",
            "../": "http://a/b/",
            "../g": "http://a/b/g",
            "../..": "http://a/",
            "../../": "http://a/",
            "../../g": "http://a/g",
        }
        for ref, expected in cases.items():
            with self.subTest(ref=ref):
                self.assertEqual(resolve(self.BASE, ref), expected)

    def test_rfc_5_4_abnormal(self):
        cases = {
            "../../../g": "http://a/g",
            "../../../../g": "http://a/g",
            "/./g": "http://a/g",
            "/../g": "http://a/g",
            "g.": "http://a/b/c/g.",
            ".g": "http://a/b/c/.g",
            "g..": "http://a/b/c/g..",
            "..g": "http://a/b/c/..g",
            "./../g": "http://a/b/g",
            "./g/.": "http://a/b/c/g/",
            "g/./h": "http://a/b/c/g/h",
            "g/../h": "http://a/b/c/h",
            "g;x=1/./y": "http://a/b/c/g;x=1/y",
            "g;x=1/../y": "http://a/b/c/y",
            "g?y/./x": "http://a/b/c/g?y/./x",
            "g#s/../x": "http://a/b/c/g#s/../x",
        }
        for ref, expected in cases.items():
            with self.subTest(ref=ref):
                self.assertEqual(resolve(self.BASE, ref), expected)

    def test_relativize_roundtrip(self):
        base = "http://a/b/c/d;p?q"
        for target in [
            "http://a/b/c/g", "http://a/g", "http://a/b/c/d;p?q#s", "http://a/b/c/", "http://other/x",
        ]:
            with self.subTest(target=target):
                rel = relativize(base, target)
                self.assertEqual(resolve(base, rel), target)


class TestPercent(unittest.TestCase):
    def test_quote_unquote(self):
        for raw in ["hello world", "中文测试", "a/b?c=1&d=2", "~-._"]:
            with self.subTest(raw=raw):
                self.assertEqual(unquote(quote(raw)), raw)

    def test_safe_chars(self):
        self.assertEqual(quote("a/b", safe="/"), "a/b")
        self.assertEqual(quote("a/b"), "a%2Fb")

    def test_strict_unquote(self):
        with self.assertRaises(ValueError):
            unquote("%ZZ")
        self.assertEqual(unquote("%ZZ", strict=False), "%ZZ")

    def test_normalize_percent(self):
        self.assertEqual(normalize_percent("%7e%2f%41"), "~%2FA")


class TestQuery(unittest.TestCase):
    def test_ordered_duplicates(self):
        pairs = parse_query("a=1&a=2&b=3&c=&d")
        self.assertEqual(pairs, [("a", "1"), ("a", "2"), ("b", "3"), ("c", ""), ("d", "")])

    def test_build_roundtrip(self):
        src = "a=1&a=2&b=%E4%B8%AD"
        self.assertEqual(build_query(parse_query(src)), src)

    def test_query_class(self):
        q = Query.from_string("a=1&a=2&b=3")
        self.assertEqual(q.get("a"), "1")
        self.assertEqual(q.get_all("a"), ["1", "2"])
        q.set("a", "9").add("c", "4").remove("b")
        self.assertEqual(q.to_string(), "a=9&c=4")


class TestValidate(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(validate("https://example.com/a?b=1#c"))
        self.assertTrue(validate("https://[2001:db8::1]:443/x"))

    def test_invalid_percent(self):
        result = validate("http://h/%ZZ")
        self.assertFalse(result)
        self.assertTrue(any(i.code == "E_PERCENT_ENCODING" for i in result.issues))

    def test_invalid_ipv6(self):
        result = validate("http://[notipv6]/")
        self.assertFalse(result)
        self.assertTrue(any(i.code == "E_IPV6_LITERAL" for i in result.issues))


class TestCLI(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "uriforge.cli", *args],
            cwd="/workspace/URIForge",
            capture_output=True,
            text=True,
        )

    def test_parse_json(self):
        p = self.run_cli("parse", "http://example.com/a?q=1")
        self.assertEqual(p.returncode, 0)
        self.assertIn('"host": "example.com"', p.stdout)

    def test_resolve(self):
        p = self.run_cli("resolve", "http://a/b/c", "../g")
        self.assertIn("http://a/g", p.stdout)

    def test_format_flag_after_subcommand(self):
        p = self.run_cli("resolve", "http://a/b/c/d;p?q", "../g", "-f", "text")
        self.assertEqual(p.returncode, 0)
        self.assertIn("http://a/b/g", p.stdout)

    def test_version(self):
        p = self.run_cli("--version")
        self.assertIn("1.0.0", p.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
