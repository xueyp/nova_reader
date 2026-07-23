"""
File parser base module for Nova Reader.
"""
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Dict, Any, BinaryIO


class FileFormat:
    TXT = "txt"
    EPUB = "epub"
    MOBI = "mobi"
    AZW = "azw"
    AZW3 = "azw3"
    PRC = "prc"
    RTF = "rtf"
    DOC = "doc"
    DOCX = "docx"
    PDB = "pdb"
    UMD = "umd"
    EBK2 = "ebk2"
    MEB = "meb"
    JAR = "jar"
    APK = "apk"
    SKY = "sky"
    PDF = "pdf"
    UNKNOWN = "unknown"


@dataclass
class Chapter:
    title: str = ""
    content: str = ""
    start_pos: int = 0
    end_pos: int = 0
    level: int = 1
    anchor: str = ""

    def __post_init__(self):
        if not self.anchor and self.title:
            self.anchor = self.title.lower().replace(" ", "-")


@dataclass
class BookMetadata:
    title: str = ""
    author: str = "Unknown"
    publisher: str = ""
    language: str = ""
    description: str = ""
    cover_data: bytes = b""
    cover_mime: str = ""
    tags: List[str] = field(default_factory=list)
    file_format: str = FileFormat.UNKNOWN
    file_size: int = 0
    encoding: str = ""
    chapter_count: int = 0
    word_count: int = 0


@dataclass
class TOCEntry:
    """A single entry in the table of contents."""
    index: int = 0
    title: str = ""
    level: int = 1
    start_pos: int = 0
    chapter_title: str = ""


@dataclass
class ParsedBook:
    metadata: BookMetadata = field(default_factory=BookMetadata)
    chapters: List[Chapter] = field(default_factory=list)
    toc: List[TOCEntry] = field(default_factory=list)
    raw_content: str = ""
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def build_toc(self):
        """Build table of contents from parsed chapters."""
        self.toc = [
            TOCEntry(
                index=i,
                title=ch.title,
                level=ch.level,
                start_pos=ch.start_pos,
                chapter_title=ch.title,
            )
            for i, ch in enumerate(self.chapters)
        ]

    def get_full_text(self) -> str:
        if self.raw_content:
            return self.raw_content
        return "\n\n".join(ch.content for ch in self.chapters)

    def get_chapter_text(self, chapter_index: int) -> str:
        if 0 <= chapter_index < len(self.chapters):
            return self.chapters[chapter_index].content
        return ""

    def find_chapter_by_position(self, position: int) -> int:
        for i, ch in enumerate(self.chapters):
            if ch.start_pos <= position < ch.end_pos:
                return i
        return -1


class FileParser(ABC):
    EXTENSIONS: List[str] = []
    FORMAT: str = FileFormat.UNKNOWN

    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []

    @abstractmethod
    def can_parse(self, file_path: Path) -> bool:
        pass

    @abstractmethod
    def parse(self, file_path: Path) -> ParsedBook:
        pass

    def normalize_line_endings(self, text: str) -> str:
        text = text.replace('\r\n', '\n')
        text = text.replace('\r', '\n')
        return text

    def extract_chapters_by_pattern(self, text: str, patterns: List[str]) -> List[Chapter]:
        from src.encoding.detection import normalize_line_endings
        text = normalize_line_endings(text)

        best_chapters: List[Chapter] = []
        best_pattern = None

        for pattern in patterns:
            matches = list(re.finditer(pattern, text, re.MULTILINE))
            if len(matches) < 2:
                continue

            chapters = []
            for i, match in enumerate(matches):
                start = match.start()
                end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
                title = match.group(0).strip()
                content = text[start:end].strip()
                if len(content) >= 50:
                    chapters.append(Chapter(
                        title=title, content=content,
                        start_pos=start, end_pos=end
                    ))

            # Prefer pattern with most valid chapters; for ties, prefer first pattern (higher priority)
            if len(chapters) > len(best_chapters):
                best_chapters = chapters
                best_pattern = pattern

        if best_chapters:
            return best_chapters

        return [Chapter(title="正文", content=text, start_pos=0, end_pos=len(text))]

    def count_words(self, text: str) -> int:
        chinese = len(re.findall(r'[\u4e00-\u9fff]', text))
        english = len(re.findall(r'\b[a-zA-Z]+\b', text))
        return chinese + english
