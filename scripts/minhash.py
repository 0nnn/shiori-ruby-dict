"""32-dim 3-gram FNV-1a MinHash for Japanese lyric lines.

Bit-identical with `com.asahi.shiori.lyrics.ruby.LyricsMinHash` in Shiori Android client.
Only hashes folded Japanese lyric lines (lines containing Hiragana/Katakana) into 3-grams;
no copyrighted lyric text is ever stored or transmitted.
"""

from __future__ import annotations

from cjk_fold import fold_for_fingerprint, is_kana

NUM_HASHES = 32
MIN_SHINGLES = 6

FNV_OFFSET_32 = 0x811C9DC5
FNV_PRIME_32 = 0x01000193
MASK_32 = 0xFFFFFFFF

# Fixed odd multipliers & offsets (generated deterministically, identical in Kotlin client)
PERM_A: tuple[int, ...] = (
    0x27D4EB2D, 0x85EBCA6B, 0xC2B2AE35, 0x165667B1,
    0x9E3779B1, 0x7FEB352D, 0x846CA68B, 0x45D9F3B1,
    0x119DE1F3, 0x5BD1E995, 0xCC9E2D51, 0x1B873593,
    0xB5297A4D, 0x68E31DA5, 0x1B56C4E9, 0x2C1B3C6D,
    0x297A2D39, 0x75A3D4C5, 0xA511E9B3, 0x63D83595,
    0xD8163841, 0x94D049BB, 0xBF58476D, 0x369DEA0F,
    0xF1C5A3B7, 0x4CF5AD43, 0xE7037ED1, 0x8A5CD789,
    0x3C6EF373, 0xA54FF53B, 0x510E527F, 0x9B05688D,
)

PERM_B: tuple[int, ...] = (
    0x1B873593, 0x9E3779B9, 0x243F6A88, 0x85A308D3,
    0x13198A2E, 0x03707344, 0xA4093822, 0x299F31D0,
    0x082EFA98, 0xEC4E6C89, 0x452821E6, 0x38D01377,
    0xBE5466CF, 0x34E90C6C, 0xC0AC29B7, 0xC97C50DD,
    0x3F84D5B5, 0xB5470917, 0x9216D5D9, 0x8979FB1B,
    0xD1310BA6, 0x98DFB5AC, 0x2FFD72DB, 0xD01ADFB7,
    0xB8E1AFED, 0x6A267E96, 0xBA7C9045, 0xF12C7F99,
    0x24A19947, 0xB3916CF7, 0x0801F2E2, 0x858EFC16,
)


def fnv1a_32(text: str) -> int:
    h = FNV_OFFSET_32
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * FNV_PRIME_32) & MASK_32
    return h


def compute_minhash(lines: list[str]) -> list[int] | None:
    shingles: set[str] = set()
    for line in lines:
        if not any(is_kana(ch) for ch in line):
            continue
        folded = fold_for_fingerprint(line)
        if len(folded) < 3:
            continue
        for i in range(len(folded) - 2):
            shingles.add(folded[i : i + 3])

    if len(shingles) < MIN_SHINGLES:
        return None

    sig = [MASK_32] * NUM_HASHES
    for sh in shingles:
        h = fnv1a_32(sh)
        for k in range(NUM_HASHES):
            v = (PERM_A[k] * h + PERM_B[k]) & MASK_32
            if v < sig[k]:
                sig[k] = v
    return sig


def encode_hex(sig: list[int]) -> str:
    return "".join(f"{v:08x}" for v in sig)


def decode_hex(hex_str: str) -> list[int] | None:
    s = hex_str.strip().lower()
    if len(s) != NUM_HASHES * 8:
        return None
    try:
        return [int(s[i : i + 8], 16) for i in range(0, len(s), 8)]
    except ValueError:
        return None
