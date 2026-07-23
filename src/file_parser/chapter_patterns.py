"""
Comprehensive chapter title detection patterns for web novels.
Supports Chinese, English, and hybrid formats.
"""
import re
from typing import List

# ─── Pattern groups ──────────────────────────────────────────────

# Group 1: Chinese numbered chapters (most common, highest priority)
PATTERNS_CHINESE_NUMBERED = [
    # 第一章 废柴少年, 第二十二回, 第三卷, 第五篇
    r'^第[一二三四五六七八九十百千万零\d]+[章节回卷集篇部]\s*.*$',
    # 第 1 章, 第 12 回, 第   999   节 (with spaces)
    r'^第\s*\d+\s*[章节回卷集篇部]\s*.*$',
    # 第1章 (no space, compact)
    r'^第\d+[章节回卷集篇部]\s*.*$',
    # 第一卷 第一章 废柴少年 (hierarchical: 卷+章)
    r'^第[一二三四五六七八九十百千万\d]+[卷部]\s+第[一二三四五六七八九十百千万\d]+[章节回集篇].*$',
]

# Group 2: Chinese pure number/dot style (日轻、精简)
PATTERNS_CHINESE_DOT = [
    # 一、重生, 二十二、道别
    r'^\s*[零一二三四五六七八九十百千万]+[、．.]\s*[^\n]{2,80}$',
    # 第1话, 第2节, 第1页 (Japanese-influenced)
    r'^第\s*\d+\s*[话节页]\s*.*$',
    # 二十二 道别 (Chinese number + space + title)
    r'^\s*[一二三四五六七八九十百千万]+(?:\s+[一二三四五六七八九十百千万]+)*\s+[\u4e00-\u9fff\w][^\n]{1,80}$',
]

# Group 3: Pure number prefix (e.g., "1. Awakening", "01 归来")
PATTERNS_NUMBER_PREFIX = [
    # 1. 觉醒, 01. 归来, 001. Prologue
    r'^\s*\d{1,4}\.\s+[^\n]{2,100}$',
    # 1、觉醒 (Chinese comma separator)
    r'^\s*\d{1,4}[、]\s*[^\n]{2,80}$',
    # 1 归来 (number + space + title)
    r'^\s*\d{1,4}\s{1,3}[^\n]{2,60}$',
]

# Group 4: English chapter patterns
PATTERNS_ENGLISH = [
    # Chapter/CHAPTER/Ch. X (unified)
    r'^\s*(?:Chapter|CHAPTER|Ch\.?)\s*\d+\s*.*$',
    # Part 1, Part One
    r'^\s*Part\s+(\d+|[Oo]ne|[Tt]wo|[Tt]hree|[Ff]our|[Ff]ive|I{1,3}V?)\s*.*$',
    # Volume 1, VOLUME I
    r'^\s*[Vv]olume\s+(\d+|[Oo]ne|[Tt]wo|[Tt]hree|I{1,3}V?)\s*.*$',
    # Section 1, SECTION I
    r'^\s*Section\s+\d+\s*.*$',
]

# Group 5: Roman numerals
PATTERNS_ROMAN = [
    # III. The Council, VII. 终章
    r'^\s*(?=[MDCLXVI])M{0,4}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})\.?\s+[^\n]{2,100}$',
]

# Group 6: Special sections (prologue, epilogue, etc.)
PATTERNS_SPECIAL = [
    # 序章, 楔子, 后记, 尾声, 附录, 番外, 番外 十年后
    r'^\s*(序[章言]|[前楔]言|楔子|引言|后记|尾声|[终结]章|附录|番外|外传|补遗).*$',
    # 序 (bare) - standalone 序 line (limited to prevent false positives)
    r'^\s*序\s*$',
    # Prologue, Epilogue, Interlude, etc.
    r'^\s*[Pp]rologue?\.?\s*.*$',
    r'^\s*[Ee]pilogue?\.?\s*.*$',
    r'^\s*[Ii]nterlude\s*.*$',
    r'^\s*[Ff]oreword\s*.*$',
    r'^\s*[Aa]fterword\s*.*$',
    r'^\s*[Cc]ontents?\s*$',
]

# Group 7: Volume/Book headers
PATTERNS_VOLUME = [
    # 第1卷, 第二部, 第三集
    r'^第[一二三四五六七八九十百千万\d]+[卷部集]\s*.*$',
    # Volume 1, Book 1
    r'^\s*[Vv]olume\s+\d+\s*.*$',
    r'^\s*[Bb]ook\s+\d+\s*.*$',
    # Vol.1, Vol. I
    r'^\s*[Vv]ol\.?\s*(\d+|I{1,3}V?)\s*.*$',
    # 卷一, 卷二十三 (bare "卷" prefix, no "第")
    r'^\s*卷[一二三四五六七八九十百千万\d]+\s*.*$',
    # 上卷, 中卷, 下卷 (directional volume names)
    r'^\s*[上中下]卷\s*.*$',
    # 正文 (txt dump section marker)
    r'^\s*正文\s*$',
]

# Group 8: Numbered sections/回 without "第" (classic novel, some modern novels)
PATTERNS_NUMBERED_WITHOUT_DI = [
    # 二十四章 少羽外卖店开业了！(bare number + 章/回/节, no 第)
    r'^\s*[一二三四五六七八九十百千万\d]+[章回节]\s*.*$',
    # 第一回, 第二十一回 (classic novel 回 style - already partly in Group 1)
    # Covered by Group 1, but reaffirmed via bare pattern above
]

# Group 9: Bracket-wrapped chapters (common in txt dumps)
PATTERNS_BRACKET_WRAPPED = [
    # 【第1章】 废柴少年, [第一章] 废柴少年
    r'^\s*[【\[]\s*第[一二三四五六七八九十百千万零\d]+\s*[章节回集卷篇部]\s*[】\]].*$',
    # 【第 1 章】 废柴少年 (with spaces inside brackets)
    r'^\s*[【\[]\s*第\s+\d+\s+[章节回集卷篇部]\s*[】\]].*$',
]

# Group 10: Chapter + special suffix markers (番外, 上, 中, 下, 续, 终, etc.)
PATTERNS_CHAPTER_SUFFIX = [
    # 第八十八章 番外一（海边度假上）— captured by Group 1 + content after
    # 第四章 榊原折泽 续 — captured by Group 1 + content after
    # 第十二章:觉醒 (colon separator)
    r'^第[一二三四五六七八九十百千万零\d]+[章节回集卷篇部][：:]\s*.*$',
    # 第十二章、觉醒 (Chinese tone mark separator)
    r'^第[一二三四五六七八九十百千万零\d]+[章节回集卷篇部][、．·]\s*.*$',
]

# ─── Combined lists ──────────────────────────────────────────────

# Standard chapter patterns (ranked: high confidence first)
STANDARD_CHAPTER_PATTERNS = (
    PATTERNS_CHINESE_NUMBERED +
    PATTERNS_BRACKET_WRAPPED +
    PATTERNS_CHAPTER_SUFFIX +
    PATTERNS_CHINESE_DOT +
    PATTERNS_NUMBERED_WITHOUT_DI +
    PATTERNS_ENGLISH +
    PATTERNS_NUMBER_PREFIX +
    PATTERNS_SPECIAL +
    PATTERNS_ROMAN +
    PATTERNS_VOLUME
)

# Lightweight patterns for non-TXT formats that parse differently
LIGHTWEIGHT_CHAPTER_PATTERNS = (
    PATTERNS_CHINESE_NUMBERED[:3] +  # only top 3 Chinese patterns
    PATTERNS_ENGLISH[:4] +           # Chapter/CHAPTER/Ch./Section
    PATTERNS_SPECIAL[:1] +           # only Chinese specials
    PATTERNS_VOLUME[:2]             # only top volume patterns
)

# Patterns specific to MOBI (uses \n prefix instead of ^)
MOBI_CHAPTER_PATTERNS = [
    r'\n\s*第\s*\d+\s*[章节回卷集篇话节]\s*.*',
    r'\n\s*Chapter\s+\d+\s*.*',
    r'\n\s*CHAPTER\s+\d+\s*.*',
    r'\n\s*Ch\.?\s*\d+\s*.*',
    r'\n\s*Section\s+\d+\s*.*',
    r'\n\s*卷\s*\d+\s*.*',
    r'\n\s*Part\s+\d+\s*.*',
    r'\n\s*第[一二三四五六七八九十百千万\d]+[章节回卷集篇部]\s*.*',
    r'\n\s*[一二三四五六七八九十百千万\d]+[章回节]\s*.*',
    r'\n\s*序[章言]\s*.*',
    r'\n\s*[Pp]rologue\s*.*',
    r'\n\s*[Ee]pilogue\s*.*',
    r'\n\s*[上中下]卷\s*.*',
    r'\n\s*【?\s*第[一二三四五六七八九十百千万零\d]+\s*[章节回集卷篇部]\s*】?\s*.*',
    r'\n\s*正文\s*$',
]


def compile_patterns(patterns: List[str]) -> List[re.Pattern]:
    """Compile a list of regex strings into compiled patterns."""
    return [re.compile(p, re.MULTILINE) for p in patterns]


def get_all_patterns() -> List[str]:
    """Return the full list of chapter detection patterns."""
    return list(STANDARD_CHAPTER_PATTERNS)


def get_lightweight_patterns() -> List[str]:
    """Return lightweight chapter patterns for DOC/RTF parsers."""
    return list(LIGHTWEIGHT_CHAPTER_PATTERNS)


def get_mobi_patterns() -> List[str]:
    """Return patterns optimized for MOBI format."""
    return list(MOBI_CHAPTER_PATTERNS)
