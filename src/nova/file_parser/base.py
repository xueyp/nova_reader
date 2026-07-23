"""
File format parsing system for Nova Reader.
"""
import os
import re
import zipfile
import chardet
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Dict, Any, BinaryIO, Iterator
from enum import Enum
import struct


class FileFormat(Enum):
    """Supported file formats."""
    TXT = "txt"
    EPUB = "epub"
    MOBI = "mobi"
    AZW = "azw"
    AZW3 = "azw3"
    PRC = "prc"
    RTF = "rtf"
    DOC = "doc"
    DOCX = "docx"
    PDF = "pdf"
    PDB = "pdb"
    UMD = "umd"
    EBK2 = "ebk2"
    MEB = "meb"
    JAR = "jar"
    APK = "apk"
    SKY = "sky"
    UNKNOWN = "unknown"


class EncodingType(Enum):
    """Character encoding types."""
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
    UNKNOWN = "unknown"


@dataclass
class Chapter:
    """Represents a chapter/section in a book."""
    title: str
    content: str = ""
    start_pos: int = 0
    end_pos: int = 0
    level: int = 1
    anchor: str = ""
    sub_chapters: List['Chapter'] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.anchor:
            self.anchor = re.sub(r'[^\w\-_]', '', self.title.lower())


@dataclass
class BookMetadata:
    """Book metadata."""
    title: str = ""
    author: str = ""
    publisher: str = ""
    isbn: str = ""
    language: str = "zh-CN"
    description: str = ""
    cover_data: bytes = b""
    cover_mime: str = ""
    cover_path: str = ""
    tags: List[str] = field(default_factory=list)
    series: str = ""
    series_index: float = 0
    publication_date: str = ""
    rights: str = ""
    identifier: str = ""
    file_format: FileFormat = FileFormat.UNKNOWN
    file_size: int = 0
    encoding: EncodingType = EncodingType.UNKNOWN
    chapter_count: int = 0
    word_count: int = 0
    custom: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ParsedBook:
    """Result of parsing a book file."""
    metadata: BookMetadata
    chapters: List[Chapter]
    raw_content: str = ""
    toc: List[Chapter] = field(default_factory=list)  # Table of contents
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def get_full_text(self) -> str:
        """Get full text content."""
        if self.raw_content:
            return self.raw_content
        return "\n\n".join(ch.content for ch in self.chapters)
    
    def get_chapter_text(self, chapter_index: int) -> str:
        """Get text of a specific chapter."""
        if 0 <= chapter_index < len(self.chapters):
            return self.chapters[chapter_index].content
        return ""
    
    def find_chapter_by_position(self, position: int) -> int:
        """Find chapter index by character position."""
        for i, ch in enumerate(self.chapters):
            if ch.start_pos <= position < ch.end_pos:
                return i
        return -1


class BaseParser(ABC):
    """Base class for file parsers."""
    
    # Supported file extensions
    EXTENSIONS: List[str] = []
    
    # Magic bytes for format detection
    MAGIC_BYTES: Dict[bytes, FileFormat] = {}
    
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    @abstractmethod
    def can_parse(self, file_path: Path) -> bool:
        """Check if this parser can handle the file."""
        pass
    
    @abstractmethod
    def parse(self, file_path: Path) -> ParsedBook:
        """Parse the file and return a ParsedBook."""
        pass
    
    def detect_encoding(self, file_path: Path) -> EncodingType:
        """Detect file encoding."""
        # Read first 64KB for detection
        with open(file_path, 'rb') as f:
            raw_data = f.read(65536)
        
        # Check BOM
        if raw_data.startswith(b'\xef\xbb\xbf'):
            return EncodingType.UTF_8_BOM
        elif raw_data.startswith(b'\xff\xfe'):
            return EncodingType.UTF_16_LE
        elif raw_data.startswith(b'\xfe\xff'):
            return EncodingType.UTF_16_BE
        
        # Use chardet for detection
        result = chardet.detect(raw_data)
        encoding = result.get('encoding', '').lower()
        confidence = result.get('confidence', 0)
        
        # Map common encodings
        encoding_map = {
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
        }
        
        if encoding in encoding_map and confidence > 0.5:
            return encoding_map[encoding]
        
        # Priority-based fallback for Chinese text
        priority_encodings = [
            EncodingType.UTF_8,
            EncodingType.GBK,
            EncodingType.GB2312,
            EncodingType.GB18030,
            EncodingType.BIG5,
            EncodingType.SHIFT_JIS,
            EncodingType.EUC_KR,
            EncodingType.ISO_8859_1,
        ]
        
        for enc in priority_encodings:
            try:
                with open(file_path, 'r', encoding=enc.value) as f:
                    f.read(1024)
                return enc
            except UnicodeDecodeError:
                continue
        
        return EncodingType.UNKNOWN
    
    def read_with_encoding(self, file_path: Path, encoding: EncodingType) -> str:
        """Read file with specified encoding."""
        try:
            with open(file_path, 'r', encoding=encoding.value) as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with error handling
            with open(file_path, 'r', encoding=encoding.value, errors='replace') as f:
                return f.read()
    
    def normalize_line_endings(self, text: str) -> str:
        """Normalize line endings to LF."""
        # Replace CRLF and CR with LF
        text = text.replace('\r\n', '\n')
        text = text.replace('\r', '\n')
        return text
    
    def extract_chapters_by_pattern(self, text: str, pattern: str) -> List[Chapter]:
        """Extract chapters using regex pattern."""
        chapters = []
        matches = list(re.finditer(pattern, text, re.MULTILINE))
        
        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            title = match.group(0).strip()
            
            chapter = Chapter(
                title=title,
                content=text[start:end].strip(),
                start_pos=start,
                end_pos=end,
                level=1
            )
            chapters.append(chapter)
        
        # If no chapters found, create single chapter
        if not chapters:
            chapters.append(Chapter(
                title="正文",
                content=text,
                start_pos=0,
                end_pos=len(text)
            ))
        
        return chapters


class ParserRegistry:
    """Registry for file parsers."""
    
    def __init__(self):
        self._parsers: List[BaseParser] = []
        self._format_map: Dict[FileFormat, BaseParser] = {}
        self._extension_map: Dict[str, BaseParser] = {}
    
    def register(self, parser: BaseParser) -> None:
        """Register a parser."""
        self._parsers.append(parser)
        
        # Register by format
        for ext in parser.EXTENSIONS:
            self._extension_map[ext.lower()] = parser
        
        # Register by magic bytes
        for magic, fmt in parser.MAGIC_BYTES.items():
            self._format_map[fmt] = parser
    
    def get_parser(self, file_path: Path) -> Optional[BaseParser]:
        """Get parser for a file."""
        # Try extension first
        ext = file_path.suffix.lower().lstrip('.')
        if ext in self._extension_map:
            parser = self._extension_map[ext]
            if parser.can_parse(file_path):
                return parser
        
        # Try magic bytes
        try:
            with open(file_path, 'rb') as f:
                header = f.read(32)
            for magic, fmt in self._parsers[0].MAGIC_BYTES.items():
                if header.startswith(magic):
                    parser = self._format_map.get(fmt)
                    if parser and parser.can_parse(file_path):
                        return parser
        except Exception:
            pass
        
        # Try all parsers
        for parser in self._parsers:
            if parser.can_parse(file_path):
                return parser
        
        return None
    
    def parse(self, file_path: Path) -> ParsedBook:
        """Parse a file using the appropriate parser."""
        parser = self.get_parser(file_path)
        if parser is None:
            # Fallback to TXT parser
            from .parsers.txt_parser import TxtParser
            parser = TxtParser()
        
        return parser.parse(file_path)
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file extensions."""
        return list(self._extension_map.keys())


# Global parser registry
_parser_registry: Optional[ParserRegistry] = None


def get_parser_registry() -> ParserRegistry:
    """Get global parser registry."""
    global _parser_registry
    if _parser_registry is None:
        _parser_registry = ParserRegistry()
        # Register built-in parsers
        from .parsers.txt_parser import TxtParser
        from .parsers.epub_parser import EpubParser
        _parser_registry.register(TxtParser())
        _parser_registry.register(EpubParser())
    return _parser_registry


def parse_book(file_path: Path) -> ParsedBook:
    """Parse a book file."""
    registry = get_parser_registry()
    return registry.parse(file_path)


def get_supported_formats() -> List[str]:
    """Get supported file formats."""
    return get_parser_registry().get_supported_formats()