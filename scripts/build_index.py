#!/usr/bin/env python3
"""Validate songs/*.txt ruby dictionaries and compile dist/index.min.json."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from cjk_fold import fold_metadata_key
from minhash import decode_hex

ROOT = Path(__file__).resolve().parent.parent
SONGS_DIR = ROOT / "songs"
DIST_DIR = ROOT / "dist"
INDEX_PATH = DIST_DIR / "index.min.json"


def parse_song_file(path: Path) -> tuple[dict, list[str]]:
    meta: dict[str, str] = {}
    rules: list[str] = []
    errors: list[str] = []

    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            body = line[1:].strip()
            if body == "---" or not body:
                continue
            if ":" in body:
                k, v = body.split(":", 1)
                meta[k.strip().lower()] = v.strip()
            continue

        if "=" not in line and "＝" not in line:
            errors.append(f"{path.name}:{lineno}: rule must contain '=': {line}")
            continue
        eq = line.find("=") if "=" in line else line.find("＝")
        left = line[:eq].strip()
        right = line[eq + 1 :].strip()
        if not left or not right:
            errors.append(f"{path.name}:{lineno}: empty key or reading: {line}")
            continue
        rules.append(f"{left}={right}")

    title = meta.get("title", "").strip()
    if not title:
        errors.append(f"{path.name}: missing '# title: ...'")

    artist = meta.get("artist", "").strip()
    duration_raw = meta.get("duration", "").strip()
    duration_sec: int | None = None
    if duration_raw:
        try:
            duration_sec = int(duration_raw)
            if duration_sec <= 0:
                raise ValueError
        except ValueError:
            errors.append(f"{path.name}: invalid '# duration: {duration_raw}'")

    minhash_hex = meta.get("minhash", "").strip().lower() or None
    if minhash_hex is not None and decode_hex(minhash_hex) is None:
        errors.append(f"{path.name}: invalid '# minhash' (must be 256 hex chars)")

    if not rules:
        errors.append(f"{path.name}: must contain at least one ruby rule")

    aliases = [a.strip() for a in meta.get("aliases", "").split(",") if a.strip()]
    title_keys = list(dict.fromkeys(
        k for k in [fold_metadata_key(title), *(fold_metadata_key(a) for a in aliases)] if k
    ))

    entry = {
        "id": path.stem,
        "path": f"songs/{path.name}",
        "title": title,
        "titleKeys": title_keys,
        "artist": artist,
        "artistKey": fold_metadata_key(artist),
        "durationSec": duration_sec,
        "minhash": minhash_hex,
        "ruleCount": len(rules),
    }
    return entry, errors


def main() -> int:
    if not SONGS_DIR.exists():
        print("songs/ directory missing", file=sys.stderr)
        return 1

    entries: list[dict] = []
    all_errors: list[str] = []

    for song_file in sorted(SONGS_DIR.glob("*.txt")):
        entry, errors = parse_song_file(song_file)
        all_errors.extend(errors)
        entries.append(entry)

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    payload = {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "songs": entries,
    }
    INDEX_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"Built {INDEX_PATH} with {len(entries)} song(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
