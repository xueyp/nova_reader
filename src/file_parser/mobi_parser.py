"""
MOBI/AZW/AZW3/PRC file parser.
"""
import re
import struct
from pathlib import Path
from typing import List, Optional, Dict, BinaryIO
from dataclasses import dataclass

from src.file_parser.base import FileParser, ParsedBook, Chapter, BookMetadata, FileFormat


class MobiParser(FileParser):
    EXTENSIONS = ['.mobi', '.azw', '.azw3', '.prc']
    FORMAT = FileFormat.MOBI

    def __init__(self):
        super().__init__()
        self._records: List[bytes] = []
        self._record_offsets: List[tuple] = []
        self._mobi_header: Optional[Dict] = None
        self._exth_data: Dict[int, bytes] = {}

    def can_parse(self, file_path: Path) -> bool:
        if file_path.suffix.lower() not in self.EXTENSIONS:
            return False
        try:
            with open(file_path, 'rb') as f:
                header = f.read(78)
                if len(header) < 78:
                    return False
                pdb_type = header[60:64]
                return pdb_type in (b'BOOK', b'MOBI', b'TEXt', b'TEXT', b'FLDT')
        except Exception:
            return False

    def parse(self, file_path: Path) -> ParsedBook:
        self.errors = []
        self.warnings = []

        try:
            with open(file_path, 'rb') as f:
                self._parse_pdb_header(f)
                self._read_records(f)
                self._parse_mobi_header()
                self._parse_exth_header()

            chapters = self._extract_text()
            metadata = self._extract_metadata(file_path)
            full_text = "\n\n".join(ch.content for ch in chapters)

            return ParsedBook(
                metadata=metadata,
                chapters=chapters,
                raw_content=full_text,
                errors=self.errors,
                warnings=self.warnings
            )
        except Exception as e:
            self.errors.append(f"MOBI parse error: {str(e)}")
            return ParsedBook(
                metadata=BookMetadata(title=file_path.stem, file_format=FileFormat.MOBI, file_size=file_path.stat().st_size),
                chapters=[Chapter(title="正文", content="")],
                errors=self.errors,
                warnings=self.warnings
            )

    def _parse_pdb_header(self, f: BinaryIO):
        data = f.read(78)
        if len(data) < 78:
            return

        fields = struct.unpack('>32sHHIIIIII4s4sIII', data)
        num_records = fields[12]

        record_list = f.read(num_records * 8)
        self._record_offsets = []
        for i in range(num_records):
            offset = struct.unpack('>I', record_list[i*8:i*8+4])[0]
            attrs = record_list[i*8+4:i*8+8]
            self._record_offsets.append((offset, attrs))

    def _read_records(self, f: BinaryIO):
        self._records = []
        for i, (offset, attrs) in enumerate(self._record_offsets):
            if i + 1 < len(self._record_offsets):
                size = self._record_offsets[i + 1][0] - offset
            else:
                f.seek(0, 2)
                size = f.tell() - offset
            f.seek(offset)
            self._records.append(f.read(size))

    def _parse_mobi_header(self):
        if not self._records:
            return
        record0 = self._records[0]
        for marker in [b'MOBI', b'BOOK', b'TEXt', b'TEXT']:
            pos = record0.find(marker)
            if pos != -1:
                break
        else:
            return

        header_data = record0[pos:]
        if len(header_data) < 232:
            return

        try:
            fields = struct.unpack('>4sIIIIIIIIIIIIIIIIIIIIIIIIIIIIII', header_data[:232])
            self._mobi_header = {
                'identifier': fields[0].decode('ascii', errors='ignore'),
                'header_length': fields[1],
                'mobi_type': fields[2],
                'text_encoding': fields[3],
                'first_content_record': fields[28],
                'last_content_record': fields[29],
                'exth_flags': fields[30],
            }
        except struct.error:
            pass

    def _parse_exth_header(self):
        if not self._mobi_header or not self._records:
            return
        record0 = self._records[0]
        exth_pos = record0.find(b'EXTH')
        if exth_pos == -1:
            return
        try:
            exth_length = struct.unpack('>I', record0[exth_pos+4:exth_pos+8])[0]
            exth_count = struct.unpack('>I', record0[exth_pos+8:exth_pos+12])[0]
            pos = exth_pos + 12
            for _ in range(exth_count):
                if pos + 8 > len(record0):
                    break
                rec_type = struct.unpack('>I', record0[pos:pos+4])[0]
                rec_len = struct.unpack('>I', record0[pos+4:pos+8])[0]
                if pos + 8 + rec_len > len(record0):
                    break
                self._exth_data[rec_type] = record0[pos+8:pos+8+rec_len]
                pos += 8 + rec_len
        except struct.error:
            pass

    def _extract_text(self) -> List[Chapter]:
        if self._mobi_header:
            first = self._mobi_header['first_content_record']
            last = self._mobi_header['last_content_record']
            if 0 < first < len(self._records):
                if last >= len(self._records):
                    last = len(self._records) - 1
                return self._extract_from_records(first, last)

        full_text = ""
        for record in self._records:
            text = self._decompress(record)
            if text.strip():
                full_text += text + "\n\n"

        return self._split_text(full_text)

    def _extract_from_records(self, first: int, last: int) -> List[Chapter]:
        full_text = ""
        for i in range(first, last + 1):
            text = self._decompress(self._records[i])
            if text.strip():
                full_text += text + "\n\n"
        return self._split_text(full_text)

    def _decompress(self, data: bytes) -> str:
        if not data:
            return ""
        if len(data) < 2:
            return data.decode('utf-8', errors='replace')

        comp_type = data[0] >> 4
        if comp_type not in (1, 2):
            try:
                return data.decode('utf-8')
            except UnicodeDecodeError:
                return data.decode('cp1252', errors='replace')

        result = bytearray()
        i = 2
        while i < len(data):
            byte = data[i]
            if byte < 0x80:
                result.append(byte)
                i += 1
            else:
                length = (byte & 0x0F) + 3
                if length == 18:
                    if i + 1 < len(data):
                        length = data[i + 1] + 3
                    else:
                        break
                    i += 1
                if i + 1 < len(data):
                    offset = ((byte & 0x70) << 4) | data[i + 1]
                    i += 2
                    if offset == 0:
                        break
                    start = len(result) - offset
                    for _ in range(length):
                        if 0 <= start < len(result):
                            result.append(result[start])
                            start += 1
                        else:
                            break
                else:
                    break
        try:
            return result.decode('utf-8')
        except UnicodeDecodeError:
            return result.decode('cp1252', errors='replace')

    def _split_text(self, text: str) -> List[Chapter]:
        from src.file_parser.chapter_patterns import get_mobi_patterns
        chapters = self.extract_chapters_by_pattern(text, get_mobi_patterns())
        return chapters

    def _extract_metadata(self, file_path: Path) -> BookMetadata:
        metadata = BookMetadata(
            title=file_path.stem,
            file_format=FileFormat.MOBI,
            file_size=file_path.stat().st_size
        )

        exth_types = {
            100: 'title', 101: 'author', 102: 'publisher',
            103: 'description', 104: 'isbn', 105: 'subject',
            106: 'date', 107: 'rights', 108: 'identifier', 109: 'language'
        }

        for rec_type, data in self._exth_data.items():
            if rec_type in exth_types:
                value = data.decode('utf-8', errors='replace').rstrip('\x00')
                attr_name = exth_types[rec_type]
                if attr_name in ('title', 'author', 'publisher', 'description', 'identifier', 'language'):
                    setattr(metadata, attr_name, value)
                elif attr_name == 'subject':
                    metadata.tags.append(value)

        return metadata
