# Contributing to URIForge

Thanks for your interest in improving URIForge. This project stays **zero-dependency and standard-library only** by design; please keep that constraint in mind.

## Ground rules

- No third-party runtime dependencies. Use the Python standard library.
- Every behavioral change must come with unit tests under `tests/`.
- RFC 3986 behaviour changes must reference the relevant section number.
- Keep results deterministic — no network calls, no ambient state, no clock reads.

## Development workflow

```bash
git clone https://github.com/gitstq/URIForge.git
cd URIForge
python3 -m unittest discover -s tests -v
```

Before opening a pull request:

1. `make test` passes locally.
2. Commit messages follow the Angular convention: `feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `chore:`.
3. Describe the motivation in the PR body and list the RFC clauses involved, if any.

## Reporting issues

Include the input URI, the expected result, the actual result, and your Python version. For parser bugs, a minimal reproducing case is essential.

By contributing you agree that your contributions are licensed under the MIT License.
