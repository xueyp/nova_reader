"""
RTF file parser - extracts plain text from RTF documents.
"""
import re
from pathlib import Path
from typing import List

from src.file_parser.base import FileParser, ParsedBook, Chapter, BookMetadata, FileFormat
from src.file_parser.chapter_patterns import get_lightweight_patterns


class RtfParser(FileParser):
    EXTENSIONS = ['rtf']
    FORMAT = FileFormat.RTF

    def can_parse(self, file_path: Path) -> bool:
        if file_path.suffix.lower() != '.rtf':
            return False
        try:
            with open(file_path, 'rb') as f:
                header = f.read(5)
            return header == b'{\\rtf'
        except Exception:
            return False

    def parse(self, file_path: Path) -> ParsedBook:
        self.errors = []
        self.warnings = []

        try:
            with open(file_path, 'rb') as f:
                raw = f.read()

            encoding = self._detect_rtf_encoding(raw)
            text = raw.decode(encoding, errors='replace')
            plain_text = self._parse_rtf(text)
            chapters = self.extract_chapters_by_pattern(plain_text, get_lightweight_patterns())

            return ParsedBook(
                metadata=BookMetadata(
                    title=file_path.stem, author="Unknown",
                    file_format=FileFormat.RTF, file_size=file_path.stat().st_size,
                    chapter_count=len(chapters), word_count=self.count_words(plain_text)
                ),
                chapters=chapters,
                raw_content=plain_text,
                errors=self.errors,
                warnings=self.warnings
            )
        except Exception as e:
            self.errors.append(f"RTF parse error: {str(e)}")
            return ParsedBook(
                metadata=BookMetadata(title=file_path.stem, file_format=FileFormat.RTF, file_size=file_path.stat().st_size),
                chapters=[Chapter(title="正文", content="")],
                errors=self.errors, warnings=self.warnings
            )

    def _detect_rtf_encoding(self, raw: bytes) -> str:
        if b'\\ansicpg936' in raw:
            return 'gbk'
        if b'\\ansicpg950' in raw:
            return 'big5'
        if b'\\ansicpg1252' in raw:
            return 'cp1252'
        if b'\\ansicpg' in raw:
            idx = raw.find(b'\\ansicpg')
            end = raw.find(b'\\', idx + 1)
            codepage = raw[idx:end].decode('ascii', errors='ignore')
            num = re.search(r'(\d+)', codepage)
            if num:
                cp = int(num.group(1))
                if cp == 65001:
                    return 'utf-8'
                if cp == 936:
                    return 'gbk'
        return 'utf-8'

    def _parse_rtf(self, text: str) -> str:
        # Remove control words
        text = re.sub(r'\\[a-zA-Z]+\d* ?', '', text)
        # Remove control symbols
        text = re.sub(r'\\\'[0-9a-fA-F]{2}', '', text)
        text = re.sub(r'\\"', '', text)
        # Remove group braces (preserve content)
        text = text.replace('{', '').replace('}', '')
        # Convert RTF newlines
        text = text.replace('\\par', '\n').replace('\\line', '\n')
        # Remove remaining RTF symbols
        text = re.sub(r'\\~', ' ', text)
        text = re.sub(r'\\_', '-', text)

        # Clean whitespace
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        lines = [line.strip() for line in text.split('\n')]
        return '\n'.join(line for line in lines if line)
