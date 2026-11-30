#!/usr/bin/env python3
"""Check that translated lessons (docs/my/...) stay in sync with the English ones.

For every docs/my/<path>.md that has an English twin docs/<path>.md, the
translation must keep exactly the same:

  * fenced code blocks (code is never translated)
  * check markers   (<!-- check: ... -->, <!-- result --> ...)
  * container kinds (::: tip / warning / details / code-group ...)
  * relative links  (./beginner/01-..., ../intermediate/...)

Usage:  python3 scripts/check_translation.py [path-filter ...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
LOCALES = ["my"]

FENCE = re.compile(r"^(`{3,})[^\n]*\n.*?^\1[ \t]*$", re.M | re.S)
MARKER = re.compile(r"<!--.*?-->", re.S)
CONTAINER = re.compile(r"^:{3,}[ \t]*([a-z-]+)", re.M)
REL_LINK = re.compile(r"\]\((\.{1,2}/[^)\s]+)\)")


def parts(text: str) -> dict[str, list[str]]:
    prose = FENCE.sub("", text)
    return {
        "code blocks": [m.group(0) for m in FENCE.finditer(text)],
        "markers": MARKER.findall(text),
        "containers": CONTAINER.findall(prose),
        "relative links": REL_LINK.findall(prose),
    }


def first_diff(a: list[str], b: list[str]) -> str:
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return f"#{i + 1} differs:\n      en: {x[:160]!r}\n      tr: {y[:160]!r}"
    return f"count differs: en={len(a)} tr={len(b)}"


def main() -> int:
    only = sys.argv[1:]
    failed = checked = 0
    for loc in LOCALES:
        for tr in sorted((DOCS / loc).rglob("*.md")):
            rel = tr.relative_to(DOCS / loc)
            en = DOCS / rel
            if not en.exists() or rel.as_posix() == "index.md":
                continue
            if only and not any(o in rel.as_posix() for o in only):
                continue
            checked += 1
            pe, pt = parts(en.read_text(encoding="utf-8")), parts(tr.read_text(encoding="utf-8"))
            errors = [f"  {k}: {first_diff(pe[k], pt[k])}" for k in pe if pe[k] != pt[k]]
            if errors:
                failed += 1
                print(f"❌ {loc}/{rel}")
                print("\n".join(errors))
            else:
                print(f"✅ {loc}/{rel}")
    print(f"\n{checked - failed}/{checked} translations in sync")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
