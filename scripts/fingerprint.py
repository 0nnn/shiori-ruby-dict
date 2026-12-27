#!/usr/bin/env python3
"""Generate a 32-dim MinHash fingerprint locally from an .lrc file without saving lyrics."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from minhash import compute_minhash, encode_hex

LRC_TS_RE = re.compile(r"\[[^\]]*\]|<[^>]*>")


def strip_lrc_markup(raw: str) -> list[str]:
    lines: list[str] = []
    for line in raw.splitlines():
        trimmed = line.strip()
        if not trimmed or trimmed.lower().startswith(("[ruby:", "[furi:", "[#ruby:", "[#furi:")):
            continue
        clean = LRC_TS_RE.sub("", trimmed).strip()
        if clean:
            lines.append(clean)
    return lines


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/fingerprint.py <lyrics.lrc>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    lines = strip_lrc_markup(path.read_text(encoding="utf-8"))
    sig = compute_minhash(lines)
    if sig is None:
        print("Error: not enough Japanese 3-grams to compute MinHash.", file=sys.stderr)
        return 1
    print(f"# minhash: {encode_hex(sig)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
