#!/usr/bin/env python3
"""Generate a 32-dim MinHash fingerprint locally from an .lrc file without saving lyrics.

Credit-line filtering mirrors `com.asahi.shiori.lyrics.parser.LyricCreditFilter` in ShioriPlayer.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from minhash import compute_minhash, encode_hex

LRC_TS_RE = re.compile(r"\[[^\]]*\]|<[^>]*>")
LEADING_WRAPPERS_RE = re.compile(r"^[\s【\[(（「『《〈—–\-·•*※]+")

_CJK_MULTI_ROLES = (
    r"作词|作詞|填词|填詞|词曲|詞曲|词曲编|詞曲編|作曲|编曲|編曲|作编曲|作編曲|"
    r"演唱|原唱|翻唱|主唱|和声编写|和聲編寫|和声|和聲|合声|合聲|伴唱|合唱|人声编辑|人聲編輯|人声|人聲|"
    r"配唱制作人|配唱製作人|配唱|声乐指导|聲樂指導|"
    r"制作人|製作人|执行制作人|執行製作人|联合制作人|聯合製作人|制作|製作|出品人|出品方|出品|监制|監製|统筹|統籌|企划|企劃|策划|策劃|文案|"
    r"录音师|錄音師|录音棚|錄音棚|录音室|錄音室|录音|錄音|"
    r"混音工程师|混音工程師|混音师|混音師|混音棚|混音室|混音|缩混|縮混|"
    r"母带处理|母帶處理|母带工程|母帶工程|母带后期|母帶後期|母带|母帶|后期|後期|"
    r"音频编辑|音頻編輯|修音|编舞|編舞|"
    r"原声吉他|原聲吉他|木吉他|电吉他|電吉他|12弦吉他|吉他|箱琴|贝斯|貝斯|贝司|貝司|架子鼓|打击乐|打擊樂|钢琴|鋼琴|键盘|鍵盤|"
    r"弦乐编写|弦樂編寫|弦乐团|弦樂團|弦乐|弦樂|小提琴|中提琴|大提琴|管弦乐|管弦樂|"
    r"爱尔兰竖琴|愛爾蘭豎琴|竖琴|豎琴|哨音|手风琴|手風琴|曼陀林|布祖基琴|笛子|古筝|古箏|二胡|唢呐|嗩吶|琵琶|萨克斯|薩克斯|小号|小號|合成器|采样|採樣|程序|编程|編程|"
    r"发行方|發行方|发行|發行|版权方|版權方|词曲版权|詞曲版權|录音版权|錄音版權|版权|版權|"
    r"推广|推廣|营销|營銷|宣发|宣發|视觉|視覺|封面设计|封面設計|封面|美工|海报|海報|"
    r"翻译|翻譯|译词|譯詞|校对|校對|制谱|製譜|打轴|打軸|歌词制作|歌詞製作|歌词编辑|歌詞編輯|歌词提供|歌詞提供|歌词来源|歌詞來源|"
    r"特别鸣谢|特別鳴謝|鸣谢|鳴謝|致谢|致謝|"
    r"歌唱|ボーカル|コーラス|演奏|ギター|ベース|ドラム|ピアノ|キーボード|ストリングス|"
    r"ミックス|ミキシング|マスタリング|レコーディング|サウンドプロデュース|プロデューサー|プロデュース|ディレクター|"
    r"イラスト|動画|映像|翻訳|訳詞|歌詞|"
    r"작사|작곡|편곡|노래|보컬|코러스|프로듀서|프로듀싱|믹싱|마스터링|레코딩|기타|베이스|드럼|피아노|키보드|스트링"
)

_EN_ROLES = (
    r"lyricist|lyrics|words|music|composer|composed|written|writer|arranger|arranged|arrangement|original|"
    r"vocalist|vocals|vocal|singer|artist|performed|chorus|backing vocals|"
    r"executive producer|executive produce|sound producer|sound produce|co-producer|co-produce|producer|produced|produce|director|"
    r"recording engineer|recording studio|recording|recorded|"
    r"mixing engineer|mixing|mixed|mix|"
    r"mastering engineer|mastering|mastered|master|"
    r"electric guitar|acoustic guitar|guitars?|bass|drums?|percussion|piano|keyboards?|keys|"
    r"strings?|violin|viola|cello|flute|harp|accordion|mandolin|bouzouki|synthesizer|synth|programming|sound engineer|engineer|studio|"
    r"label|publisher|publishing|copyright|distributed|released|artwork|cover|illustration|"
    r"translation|translated|synced|lrc"
)

_ROLE_JOINER = r"(?:\s*(?:[/／、,&＆·・+]|and)\s*)"

_SINGLE_CHAR_ROLE_RE = re.compile(r"^(?:[词詞曲歌唄鼓]|词/曲|詞/曲|词曲|詞曲)\s*[:：]\s*.+$")
_BRACKETED_ROLE_RE = re.compile(
    rf"^[【\[(（](?:{_CJK_MULTI_ROLES}|{_EN_ROLES}|OP|SP|CV)(?:{_ROLE_JOINER}(?:{_CJK_MULTI_ROLES}|{_EN_ROLES}|OP|SP|CV))*[】\])）]\s*[:：\-—]?\s*.*$",
    re.IGNORECASE,
)
_CJK_ROLE_LINE_RE = re.compile(
    rf"^(?:{_CJK_MULTI_ROLES})(?:{_ROLE_JOINER}(?:{_CJK_MULTI_ROLES}))*(?:\s*[:：=—–/／]\s*.*|\s+\S.*)$"
)
_EN_ROLE_LINE_RE = re.compile(
    rf"^(?:{_EN_ROLES})(?:{_ROLE_JOINER}(?:{_EN_ROLES}))*(?:\s*[:：]\s*.*|\s+by\s+\S.*)$",
    re.IGNORECASE,
)
_OP_SP_RE = re.compile(r"^(?:OP|SP|CV)(?:\s*[/／&＆]\s*(?:OP|SP|CV))*\s*[:：]\s*.*$", re.IGNORECASE)
_SECTION_HEADER_RE = re.compile(
    r"^(?:[—–\-·•*\s]*)(?:制作人员|製作人員|制作团队|製作團隊|演职员表|演職員表|演职人员|工作人员|工作人員|credits|staff)(?:[—–\-·•*\s]*)$",
    re.IGNORECASE,
)
_DISCLAIMER_RE = re.compile(
    r"(?:未经著作权人许可|未經著作權人許可|未经许可|未經許可|不得翻唱|不得翻录|不得翻錄|不得使用|"
    r"版权所有|版權所有|著作权归|著作權歸|本歌曲来自|歌词由.+提供|歌詞由.+提供|"
    r"腾讯音乐|騰訊音樂|网易云音乐|網易雲音樂|QQ音乐|QQ音樂|酷狗音乐|酷狗音樂|酷我音乐|酷我音樂|咪咕音乐|咪咕音樂|"
    r"all rights reserved|[©℗])",
    re.IGNORECASE,
)


def is_credit_line(raw_text: str) -> bool:
    trimmed = raw_text.strip()
    if not trimmed:
        return False
    if _DISCLAIMER_RE.search(trimmed):
        return True
    if _SECTION_HEADER_RE.match(trimmed):
        return True
    if _BRACKETED_ROLE_RE.match(trimmed):
        return True
    normalized = LEADING_WRAPPERS_RE.sub("", trimmed).strip()
    if not normalized:
        return False
    return bool(
        _SINGLE_CHAR_ROLE_RE.match(normalized)
        or _OP_SP_RE.match(normalized)
        or _CJK_ROLE_LINE_RE.match(normalized)
        or _EN_ROLE_LINE_RE.match(normalized)
    )


# Backward-compatible alias for single-regex callers
CREDIT_LINE_RE = _CJK_ROLE_LINE_RE


def strip_lrc_markup(raw: str) -> list[str]:
    lines: list[str] = []
    for line in raw.splitlines():
        trimmed = line.strip()
        if not trimmed or trimmed.lower().startswith(("[ruby:", "[furi:", "[#ruby:", "[#furi:")):
            continue
        clean = LRC_TS_RE.sub("", trimmed).strip()
        if not clean or is_credit_line(clean):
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
