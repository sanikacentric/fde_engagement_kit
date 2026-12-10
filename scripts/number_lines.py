"""Add stable line IDs to a raw customer source file.

Every non-blank, non-heading line gets a prefix like ``[T1-L007]`` so that
AI-generated artifacts can cite exactly which words a requirement came from.

Usage:
    python scripts/number_lines.py customer/T3-new-call.md --prefix T3
    python scripts/number_lines.py raw.md --prefix E2 --out customer/E2-thread.md

Lines that already carry an ID are left alone, so the script is safe to re-run
after appending new lines (new lines continue the numbering).
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ID_RE = re.compile(r"^\[(?P<src>[A-Z]\d+)-L(?P<num>\d{3})\]\s")


def number_lines(text: str, prefix: str) -> str:
    existing = [int(m.group("num")) for m in map(ID_RE.match, text.splitlines()) if m]
    counter = max(existing, default=0)
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ID_RE.match(line):
            out.append(line)
            continue
        counter += 1
        out.append(f"[{prefix}-L{counter:03d}] {stripped}")
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path", type=Path)
    parser.add_argument("--prefix", required=True, help="Source ID, e.g. T1 or E1")
    parser.add_argument("--out", type=Path, help="Write here instead of in place")
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Z]\d+", args.prefix):
        parser.error("--prefix must look like T1, T2, E1 ...")
    result = number_lines(args.path.read_text(encoding="utf-8"), args.prefix)
    (args.out or args.path).write_text(result, encoding="utf-8")
    print(f"Numbered {args.out or args.path}")


if __name__ == "__main__":
    main()
