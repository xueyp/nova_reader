"""
DOC (OLE2) file parser - extracts text from legacy Word documents.
"""
import re
import struct
from pathlib import Path
from typing import List, Optional, BinaryIO

from src.file_parser.base import FileParser, ParsedBook, Chapter, BookMetadata, FileFormat
from src.file_parser.chapter_patterns import get_lightweight_patterns


class DocParser(FileParser):
    EXTENSIONS = ['doc']
    FORMAT = FileFormat.DOC

    def can_parse(self, file_path: Path) -> bool:
        if file_path.suffix.lower() != '.doc':
            return False
        try:
            with open(file_path, 'rb') as f:
                header = f.read(8)
            return header == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1'
        except Exception:
            return False

    def parse(self, file_path: Path) -> ParsedBook:
        self.errors = []
        self.warnings = []

        try:
            with open(file_path, 'rb') as f:
                text = self._extract_text_from_ole2(f)

            chapters = self.extract_chapters_by_pattern(text, get_lightweight_patterns())

            return ParsedBook(
                metadata=BookMetadata(
                    title=file_path.stem, author="Unknown",
                    file_format=FileFormat.DOC, file_size=file_path.stat().st_size,
                    chapter_count=len(chapters), word_count=self.count_words(text)
                ),
                chapters=chapters,
                raw_content=text,
                errors=self.errors,
                warnings=self.warnings
            )
        except Exception as e:
            self.errors.append(f"DOC parse error: {str(e)}")
            return ParsedBook(
                metadata=BookMetadata(title=file_path.stem, file_format=FileFormat.DOC, file_size=file_path.stat().st_size),
                chapters=[Chapter(title="正文", content="")],
                errors=self.errors, warnings=self.warnings
            )

    def _extract_text_from_ole2(self, f: BinaryIO) -> str:
        # Read OLE2 header
        f.seek(0)
        header = f.read(512)

        if header[:8] != b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
            return ""

        # Get sector size
        sector_size = 1 << struct.unpack_from('<H', header, 30)[0]
        if sector_size < 512:
            sector_size = 512

        # Get directory
        dir_start = struct.unpack_from('<I', header, 48)[0]
        f.seek((dir_start + 1) * sector_size)

        # Read directory entries
        entries = []
        while True:
            entry = f.read(128)
            if len(entry) < 128 or entry[0] == 0:
                break
            name = entry[:64].decode('utf-16-le', errors='replace').rstrip('\x00')
            entry_type = entry[66]
            if name:
                entries.append({
                    'name': name,
                    'type': entry_type,
                    'start_sector': struct.unpack_from('<I', entry, 116)[0],
                    'size_low': struct.unpack_from('<I', entry, 120)[0],
                })

        # Find WordDocument stream
        for entry in entries:
            if entry['name'] == 'WordDocument':
                self.warnings.append("Found WordDocument stream")
                break

        # Extract text (simplified: scan for readable text)
        raw_text = self._scan_unicode_text(f, sector_size)
        return raw_text

    def _scan_unicode_text(self, f: BinaryIO, sector_size: int) -> str:
        """Scan file for Unicode text fragments."""
        f.seek(0, 2)
        file_size = f.tell()

        text_parts = []
        chunk_size = 4096
        current_text = []

        for offset in range(0, min(file_size, 1024 * 1024), chunk_size):
            f.seek(offset)
            chunk = f.read(chunk_size)

            try:
                # Try decoding as UTF-16LE (common in DOC files)
                decoded = chunk.decode('utf-16-le', errors='replace')
                # Filter for printable characters
                for char in decoded:
                    if char == '\x00':
                        continue
                    if char.isprintable() or char in ('\n', '\r', '\t'):
                        current_text.append(char)
                    else:
                        if len(current_text) > 3:
                            segment = ''.join(current_text).strip()
                            if len(segment) > 5:
                                text_parts.append(segment)
                        current_text = []
            except Exception:
                pass

        if current_text:
            segment = ''.join(current_text).strip()
            if len(segment) > 5:
                text_parts.append(segment)

        text = '\n'.join(text_parts)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text
