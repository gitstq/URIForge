<div align="center">

# URIForge

**Zero-dependency · offline-first · deterministic** RFC 3986 URI/URL toolkit

[简体中文](README.md) · [繁體中文](README_zh-TW.md) · [English](README_EN.md)

</div>

---

## 🎉 Introduction

Working with URLs often means fighting small, stubborn problems: a `../` that resolves to the wrong path, mixed casing that makes one resource look like two, a query-parameter reorder that breaks a signature, or the simple need to turn an absolute address into a relative reference.

**URIForge** is built for exactly these cases. It is a URI/URL toolkit written in **pure Python standard library**, faithfully implementing [RFC 3986](https://www.rfc-editor.org/rfc/rfc3986): parsing, normalization, reference resolution, relativization, query manipulation, percent encoding, and compliance validation.

Three commitments:

- **Zero dependencies** — no third-party packages; `import uriforge` is all it takes.
- **Offline-first** — pure string operations, no network calls, no ambient state.
- **Deterministic** — identical input always yields identical output, ready for signatures, cache keys, and diffing.

Whether you are deduplicating crawler results, signing API requests, repairing links in a static site, or normalizing URLs for an AI agent, URIForge has you covered.

## ✨ Features

- 🧩 **Strict parsing** — splits scheme / authority / userinfo / host / port / path / query / fragment per RFC 3986 Appendix B, with IPv6 literal support.
- 🧹 **Normalization** — dot-segment removal (§5.2.4), lowercased scheme/host, default-port stripping, and percent-encoding canonicalization, collapsing semantically equivalent URIs into one string.
- 🔗 **Reference resolution** — a complete §5.2 resolve implementation, regression-tested against every official example in RFC 3986 §5.4.
- 🔄 **Relativization** — the inverse of `resolve`, rewriting absolute addresses as relative references with round-trip guarantees.
- 🏷️ **Ordered multi-value queries** — preserves key order, duplicate keys, and empty values, with `get` / `get_all` / `set` / `add` / `remove`.
- 🔐 **Deterministic percent encoding** — unreserved characters stay untouched, hex digits are always uppercase, and strict mode rejects malformed `%` sequences.
- ✅ **Structured validation** — returns a list of issues with codes and positions instead of throwing.
- 🪶 **Single zero-dependency package** — standard library only, Python 3.8+, shippable as a wheel or droppable as source.

## 🚀 Quick Start

No install needed — clone and run:

```bash
git clone https://github.com/gitstq/URIForge.git
cd URIForge
python3 -m unittest discover -s tests -v   # all 28 tests should pass
```

From the command line:

```bash
# Parse
python3 -m uriforge.cli parse "http://user@example.com:8080/a/b?q=1#top"

# Normalize (casing, default port, dot segments, percent encoding in one pass)
python3 -m uriforge.cli normalize "HTTP://EXAMPLE.COM:80/a/./b/../%7euser"

# Resolve a reference
python3 -m uriforge.cli resolve "http://a/b/c/d;p?q" "../g"
# => http://a/b/g
```

As a library:

```python
from uriforge import normalize, resolve, Query

normalize("HTTP://EXAMPLE.COM:80/a/./b/../%7euser")
# 'http://example.com/a/~user'

resolve("http://a/b/c/d;p?q", "../../g")
# 'http://a/g'

q = Query.from_string("tag=python&tag=uri")
q.add("tag", "rfc3986").set("page", "2")
q.to_string()  # 'tag=python&tag=uri&tag=rfc3986&page=2'
```

## 📖 Usage Guide

### Library API

| Function | Description |
| --- | --- |
| `parse(uri)` | Parse into an immutable `URI` with `scheme`/`host`/`port`/`path` fields |
| `recompose(uri)` | Losslessly rebuild a `URI` into a string (round-trip faithful) |
| `normalize(uri)` | Normalize and return a string; each rule is toggleable via keyword args |
| `resolve(base, ref)` | Resolve a reference to an absolute URI per RFC 3986 §5.2 |
| `relativize(base, target)` | Produce a relative reference, the inverse of `resolve` |
| `parse_query(q)` / `build_query(pairs)` | Convert between query strings and ordered key/value lists |
| `Query` | Chainable query operations: `get` / `get_all` / `set` / `add` / `remove` |
| `quote(s, safe)` / `unquote(s)` | Percent encoding/decoding; strict mode rejects malformed input |
| `validate(uri)` | Return a `ValidationResult` with codes, messages, and positions |

See [examples/integration.py](examples/integration.py) for a complete example.

### CLI Commands

```bash
uriforge parse       <uri>                  # component breakdown, --format json|text
uriforge normalize   <uri>                  # normalization
uriforge resolve     <base> <reference>     # reference resolution
uriforge relativize  <base> <target>        # relativization
uriforge query       <query> [--get KEY] [--get-all KEY] [--set K V] [--add K V] [--remove KEY]
uriforge encode      <value> [--safe CHARS] # encoding
uriforge decode      <value> [--no-strict]  # decoding
uriforge validate    <uri>                  # compliance validation
```

Every command supports both `-f json` (default) and `-f text` output.

### Design Choices

- `Query` keeps duplicate keys and their order, unlike `urllib.parse.parse_qs` which merges into a dict — signature checks and replay depend on the original order.
- Default-port stripping in `normalize` is limited to http/https/ftp/ws/wss so custom schemes are left alone.
- `validate` returns issues structurally, so CI can scan in bulk without aborting on the first problem.

## 💡 Design & Iteration

The goal is not to build yet another URI parser, but to find a solid balance between standards correctness and everyday usability.

**Iteration path**

1. **v1.0 — standards foundation**: get parsing, dot-segment removal, and resolve right first, then pin every official example from §5.4 as a test — the bedrock of correctness.
2. **Differentiating engineering details**:
   - 🧠 **Fidelity vs. canonicalization, separated**: `parse`/`recompose` guarantee lossless round-trips; only `normalize` collapses semantics. The two never interfere.
   - 🧠 **Ordered query model**: preserves duplicate keys and order for API signing and replay.
   - 🧠 **Determinism first**: uppercase hex everywhere and a fixed canonicalization order, so output is safe to hash.
3. **Next up**: optional URI Template (RFC 6570) support, IDNA domain conversion, and a streaming batch-validation CLI.

**Compatibility**: Python 3.8+ standard library only, no platform-specific code, identical behavior on Windows, macOS, and Linux.

## 📦 Packaging & Deployment

Integrate as a library, choose any of three ways:

```bash
# Option 1: local install
pip install .

# Option 2: use the source directly (zero install)
# drop the uriforge/ directory into your project, then from uriforge import ...

# Option 3: build distributions
python3 -m pip install build
python3 -m build --sdist --wheel
```

As a library, no separate Release artifact is required; see [examples/integration.py](examples/integration.py). After installation, the `uriforge` command is available globally.

No server, no config files, no network dependency — a natural fit for CI, serverless functions, and offline environments.

## 🤝 Contributing

Issues and pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) first and observe:

- Keep it zero-dependency — standard library only.
- Behavior changes must come with unit tests.
- Commit messages follow the Angular convention (`feat:` / `fix:` / `docs:` / `refactor:` / `test:`).
- Changes touching RFC behavior should cite the relevant section.

Run `make test` and ensure everything passes before opening a PR.

## 📄 License

Released under the [MIT License](LICENSE). Free to use, modify, and distribute.

> This is an independent, from-scratch implementation. It references only RFC 3986 and publicly available product concepts — no third-party project source code was used.
