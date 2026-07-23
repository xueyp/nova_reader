"""
Encoding detection module for Nova Reader.
Multi-stage detection pipeline: BOM → priority try → statistical → fallback.
"""
import os
import re
from pathlib import Path
from typing import Optional, Tuple, List
from dataclasses import dataclass

import chardet


class EncodingType:
    """Character encoding constants."""
    UTF_8 = "utf-8"
    UTF_8_BOM = "utf-8-sig"
    UTF_16_LE = "utf-16-le"
    UTF_16_BE = "utf-16-be"
    UTF_7 = "utf-7"
    GBK = "gbk"
    GB2312 = "gb2312"
    GB18030 = "gb18030"
    BIG5 = "big5"
    BIG5_HKSCS = "big5hkscs"
    SHIFT_JIS = "shift-jis"
    EUC_KR = "euc-kr"
    ISO_8859_1 = "iso-8859-1"
    WINDOWS_1252 = "windows-1252"
    ASCII = "ascii"
    UNKNOWN = "unknown"


BOM_MAP = {
    b'\xef\xbb\xbf': EncodingType.UTF_8_BOM,
    b'\xff\xfe': EncodingType.UTF_16_LE,
    b'\xfe\xff': EncodingType.UTF_16_BE,
    b'\x00\x00\xfe\xff': 'utf-32-be',
    b'\xff\xfe\x00\x00': 'utf-32-le',
}

ENCODING_PRIORITY = [
    EncodingType.UTF_8,
    EncodingType.GBK,
    EncodingType.GB2312,
    EncodingType.GB18030,
    EncodingType.BIG5,
    EncodingType.BIG5_HKSCS,
    EncodingType.SHIFT_JIS,
    EncodingType.EUC_KR,
    EncodingType.ISO_8859_1,
    EncodingType.WINDOWS_1252,
]

CHARDET_ENCODING_MAP = {
    'utf-8': EncodingType.UTF_8,
    'utf-8-sig': EncodingType.UTF_8_BOM,
    'utf-16': EncodingType.UTF_16_LE,
    'utf-16le': EncodingType.UTF_16_LE,
    'utf-16be': EncodingType.UTF_16_BE,
    'utf-7': EncodingType.UTF_7,
    'gbk': EncodingType.GBK,
    'gb2312': EncodingType.GB2312,
    'gb18030': EncodingType.GB18030,
    'big5': EncodingType.BIG5,
    'big5hkscs': EncodingType.BIG5_HKSCS,
    'shift_jis': EncodingType.SHIFT_JIS,
    'euc-kr': EncodingType.EUC_KR,
    'iso-8859-1': EncodingType.ISO_8859_1,
    'windows-1252': EncodingType.WINDOWS_1252,
    'ascii': EncodingType.ASCII,
}


@dataclass
class EncodingResult:
    """Result of encoding detection."""
    encoding: str
    confidence: float
    detected_by: str  # "bom", "chardet", "priority", "statistical", "fallback"
    description: str = ""


def detect_encoding(file_path: str) -> EncodingResult:
    """
    Auto-detect file encoding using 4-stage pipeline:
    1. BOM check
    2. chardet library
    3. Priority-based attempt
    4. Statistical analysis
    5. UTF-8 fallback
    """
    path = Path(file_path)
    sample_size = min(1024 * 1024, path.stat().st_size) if path.exists() else 1024

    with open(file_path, 'rb') as f:
        raw_data = f.read(sample_size)

    if not raw_data:
        return EncodingResult(EncodingType.UTF_8, 1.0, "fallback", "empty file")

    # Stage 1: BOM check
    for bom, encoding in BOM_MAP.items():
        if raw_data.startswith(bom):
            return EncodingResult(encoding, 1.0, "bom")

    # Stage 2: chardet
    result = chardet.detect(raw_data)
    detected = result.get('encoding', '').lower()
    confidence = result.get('confidence', 0)

    if detected in CHARDET_ENCODING_MAP and confidence > 0.7:
        enc = CHARDET_ENCODING_MAP[detected]
        return EncodingResult(enc, confidence, "chardet")

    # Stage 3: Priority-based attempt
    for enc in ENCODING_PRIORITY:
        if _test_encoding(raw_data, enc):
            return EncodingResult(enc, 0.8, "priority")

    # Stage 4: Statistical analysis for Chinese encodings
    stat_result = _statistical_analysis(raw_data)
    if stat_result:
        return EncodingResult(stat_result, 0.6, "statistical")

    # Stage 5: UTF-8 fallback
    return EncodingResult(EncodingType.UTF_8, 0.3, "fallback")


def _test_encoding(raw_data: bytes, encoding: str) -> bool:
    """Test if data can be decoded with given encoding."""
    try:
        text = raw_data.decode(encoding)
        if encoding in (EncodingType.GBK, EncodingType.GB2312, EncodingType.GB18030, EncodingType.BIG5, EncodingType.BIG5_HKSCS):
            chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
            if len(text) > 0 and chinese_chars / len(text) > 0.05:
                return True
            return False
        return True
    except UnicodeDecodeError:
        return False
    except LookupError:
        return False


def _statistical_analysis(raw_data: bytes) -> Optional[str]:
    """Statistical encoding analysis for ambiguous cases."""
    best_encoding = None
    best_score = 0

    for enc in [EncodingType.GBK, EncodingType.GB18030, EncodingType.BIG5, EncodingType.SHIFT_JIS, EncodingType.EUC_KR]:
        try:
            text = raw_data.decode(enc)
            total = len(text)
            if total == 0:
                continue
            cjk_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff' or '\u3040' <= c <= '\u30ff' or '\uac00' <= c <= '\ud7af')
            score = cjk_chars / total
            if score > best_score and score > 0.05:
                best_score = score
                best_encoding = enc
        except (UnicodeDecodeError, LookupError):
            continue

    return best_encoding


def try_encodings(file_path: str, encodings: List[str]) -> Tuple[Optional[str], Optional[str]]:
    """Try multiple encodings and return first successful one."""
    for enc in encodings:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                text = f.read(4096)
            return text, enc
        except (UnicodeDecodeError, LookupError):
            continue
    return None, None


def read_file_with_encoding(file_path: str, encoding: str) -> str:
    """Read file content with specified encoding."""
    encodings_to_try = [encoding]
    if encoding != EncodingType.UTF_8:
        encodings_to_try.append(EncodingType.UTF_8)
    encodings_to_try.extend([EncodingType.GBK, EncodingType.GB18030, EncodingType.BIG5])

    last_error = None
    for enc in encodings_to_try:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, LookupError) as e:
            last_error = e
            continue

    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        return f.read()


def normalize_line_endings(text: str) -> str:
    """Normalize CRLF, CR, LF to LF."""
    text = text.replace('\r\n', '\n')
    text = text.replace('\r', '\n')
    return text


def is_binary_file(file_path: str) -> bool:
    """Check if file appears to be binary."""
    try:
        with open(file_path, 'rb') as f:
            header = f.read(1024)
        if b'\x00' in header:
            return True
        printable = set(range(32, 127)) | {9, 10, 13}
        text_chars = sum(1 for b in header
                         if b in printable or b >= 0x80)
        if len(header) > 0 and text_chars / len(header) < 0.7:
            return True
        return False
    except Exception:
        return False


def get_supported_encodings() -> List[str]:
    """Get list of supported encoding names."""
    return [
        EncodingType.UTF_8, EncodingType.UTF_8_BOM,
        EncodingType.UTF_16_LE, EncodingType.UTF_16_BE, EncodingType.UTF_7,
        EncodingType.GBK, EncodingType.GB2312, EncodingType.GB18030,
        EncodingType.BIG5, EncodingType.BIG5_HKSCS,
        EncodingType.SHIFT_JIS, EncodingType.EUC_KR,
        EncodingType.ISO_8859_1, EncodingType.WINDOWS_1252,
        EncodingType.ASCII,
    ]
