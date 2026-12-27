#!/usr/bin/env python3
"""Generate a 32-dim MinHash fingerprint locally from an .lrc file without saving lyrics."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from minhash import compute_minhash, encode_hex

LRC_TS_RE = re.compile(r"\[[^\]]*\]|<[^>]*>")
CREDIT_LINE_RE = re.compile(
    r"^[\s【\[(（「『《〈—–\-·•*※]*"
    r"(?:作词|作詞|填词|填詞|词曲|詞曲|作曲|编曲|編曲|作编曲|作編曲|演唱|原唱|翻唱|主唱|歌唱|和声|和聲|"
    r"制作人|製作人|制作|製作|出品|监制|監製|录音|錄音|混音|母带|母帶|后期|後期|翻译|翻譯|译词|譯詞|"
    r"吉他|贝斯|貝斯|钢琴|鋼琴|键盘|鍵盤|弦乐|弦樂|鼓|"
    r"ボーカル|コーラス|演奏|ギター|ベース|ドラム|ピアノ|キーボード|ストリングス|"
    r"ミックス|ミキシング|マスタリング|レコーディング|プロデュース|プロデューサー|イラスト|動画|翻訳|訳詞|歌詞|"
    r"lyrics|lyricist|words|music|composer|arranger|arranged|vocal|vocals|singer|producer|mix|mixing|mastering|"
    r"[词詞曲歌唄])"
    r"(?:\s*[/／、,&＆·・+]\s*\S+)*\s*[:：=—–/／]\s*",
    re.IGNORECASE,
)


def strip_lrc_markup(raw: str) -> list[str]:
    lines: list[str] = []
    for line in raw.splitlines():
        trimmed = line.strip()
        if not trimmed or trimmed.lower().startswith(("[ruby:", "[furi:", "[#ruby:", "[#furi:")):
            continue
        clean = LRC_TS_RE.sub("", trimmed).strip()
        if not clean or CREDIT_LINE_RE.match(clean):
            continue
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
