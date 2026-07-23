"""
TXT file parser with advanced encoding detection.
"""
import re
from pathlib import Path
from typing import List

from src.file_parser.base import FileParser, ParsedBook, Chapter, BookMetadata, FileFormat
from src.encoding.detection import (
    detect_encoding, read_file_with_encoding, normalize_line_endings
)

from src.file_parser.chapter_patterns import get_all_patterns

CHAPTER_PATTERNS = get_all_patterns()


class TxtParser(FileParser):
    EXTENSIONS = ['txt', 'text', 'log', 'md', 'markdown', '']
    FORMAT = FileFormat.TXT

    def can_parse(self, file_path: Path) -> bool:
        ext = file_path.suffix.lower().lstrip('.')
        if ext in self.EXTENSIONS:
            return True
        try:
            with open(file_path, 'rb') as f:
                header = f.read(512)
            if b'\x00' in header:
                return False
            text_chars = sum(1 for b in header if 32 <= b <= 126 or b in (9, 10, 13))
            return len(header) > 0 and text_chars / len(header) > 0.7
        except Exception:
            return False

    def parse(self, file_path: Path) -> ParsedBook:
        self.errors = []
        self.warnings = []
        file_size = file_path.stat().st_size

        if file_size == 0:
            return ParsedBook(
                metadata=BookMetadata(title=file_path.stem, file_format=FileFormat.TXT, file_size=0),
                chapters=[Chapter(title="正文", content="", start_pos=0, end_pos=0)]
            )

        encoding_result = detect_encoding(str(file_path))
        encoding = encoding_result.encoding
        content = read_file_with_encoding(str(file_path), encoding)

        if not content:
            self.warnings.append("File is empty")
            return ParsedBook(
                metadata=BookMetadata(
                    title=file_path.stem, file_format=FileFormat.TXT,
                    file_size=file_size, encoding=encoding
                ),
                chapters=[Chapter(title="正文", content="", start_pos=0, end_pos=0)]
            )

        content = normalize_line_endings(content)
        title = self._extract_title(content, file_path)
        author = self._extract_author(content)
        chapters = self._split_chapters(content)
        word_count = self.count_words(content)

        book = ParsedBook(
            metadata=BookMetadata(
                title=title, author=author, file_format=FileFormat.TXT,
                file_size=file_size, encoding=encoding,
                chapter_count=len(chapters), word_count=word_count
            ),
            chapters=chapters,
            raw_content=content,
            errors=self.errors,
            warnings=self.warnings
        )
        book.build_toc()
        return book

    def _extract_title(self, content: str, file_path: Path) -> str:
        lines = content.split('\n')
        for line in lines[:10]:
            line = line.strip()
            if line and len(line) < 100:
                if not re.match(r'^(第|Chapter|Ch\.|Part|Volume|卷)\s*\d+', line, re.IGNORECASE):
                    return line
        return file_path.stem

    def _extract_author(self, content: str) -> str:
        lines = content.split('\n')
        patterns = [
            r'作者[:：]\s*(.+)',
            r'By\s+(.+)',
            r'Author[:：]\s*(.+)',
            r'著者[:：]\s*(.+)',
        ]
        for line in lines[:30]:
            line = line.strip()
            for pattern in patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    author = match.group(1).strip()
                    if len(author) < 50:
                        return author
        return "Unknown"

    def _split_chapters(self, content: str) -> List[Chapter]:
        return self.extract_chapters_by_pattern(content, CHAPTER_PATTERNS)

    def reparse_with_encoding(self, file_path: Path, encoding: str) -> ParsedBook:
        file_size = file_path.stat().st_size
        content = read_file_with_encoding(str(file_path), encoding)
        content = normalize_line_endings(content)
        chapters = self._split_chapters(content)

        return ParsedBook(
            metadata=BookMetadata(
                title=file_path.stem, file_format=FileFormat.TXT,
                file_size=file_size, encoding=encoding,
                word_count=self.count_words(content), chapter_count=len(chapters)
            ),
            chapters=chapters,
            raw_content=content,
            errors=self.errors,
            warnings=self.warnings
        )
