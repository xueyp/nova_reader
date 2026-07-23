"""
MOBI/AZW/AZW3/PRC parser for Nova Reader.
"""
import struct
import re
import zlib
from pathlib import Path
from typing import List, Dict, Any, Optional, BinaryIO
from dataclasses import dataclass

from nova.file_parser.base import (
    BaseParser, FileFormat, EncodingType, BookMetadata,
    Chapter, ParsedBook
)


@dataclass
class PalmDBHeader:
    """Palm Database header."""
    name: bytes
    attributes: int
    version: int
    ctime: int
    mtime: int
    backup_time: int
    mod_num: int
    app_info_id: int
    sort_info_id: int
    type: bytes
    creator: bytes
    unique_id_seed: int
    next_record_list_id: int
    num_records: int


@dataclass
class MOBIHeader:
    """MOBI header data."""
    identifier: str
    header_length: int
    mobi_type: int
    text_encoding: int
    unique_id: int
    file_version: int
    ortographic_index: int
    inflection_index: int
    index_names: int
    index_keys: int
    extra_index_0: int
    extra_index_1: int
    extra_index_2: int
    extra_index_3: int
    extra_index_4: int
    extra_index_5: int
    first_non_book_index: int
    full_name_offset: int
    full_name_length: int
    locale: int
    input_language: int
    output_language: int
    min_version: int
    first_image_index: int
    huffman_record_offset: int
    huffman_record_count: int
    huffman_table_offset: int
    huffman_table_length: int
    exth_flags: int
    drm_offset: int
    drm_count: int
    drm_size: int
    drm_flags: int
    first_content_record: int
    last_content_record: int
    unknown: bytes


class MobiParser(BaseParser):
    """Parser for MOBI/AZW/PRC format files."""
    
    EXTENSIONS = ['.mobi', '.azw', '.azw3', '.prc']
    FORMAT = FileFormat.MOBI
    
    # MOBI type constants
    MOBI_TYPE_PALMDOC = 2
    MOBI_TYPE_MOBI = 3
    MOBI_TYPE_KF8 = 4  # AZW3
    
    # Text encoding
    ENCODING_CP1252 = 1252
    ENCODING_UTF8 = 65001
    
    def __init__(self):
        super().__init__()
        self._records: List[bytes] = []
        self._mobi_header: Optional[MOBIHeader] = None
        self._pdb_header: Optional[PalmDBHeader] = None
        self._exth_data: Dict[int, bytes] = {}
    
    def can_parse(self, file_path: Path) -> bool:
        """Check if file is MOBI/PRC format."""
        if file_path.suffix.lower() not in self.EXTENSIONS:
            return False
        
        try:
            with open(file_path, 'rb') as f:
                # Check PalmDB header
                header = f.read(78)
                if len(header) < 78:
                    return False
                
                # Check for known types
                pdb_type = header[60:64]
                return pdb_type in (b'BOOK', b'MOBI', b'TEXt', b'TEXT')
        except Exception:
            return False
    
    def parse(self, file_path: Path) -> ParsedBook:
        """Parse MOBI file."""
        self.errors = []
        self.warnings = []
        
        try:
            with open(file_path, 'rb') as f:
                # Parse PalmDB header
                self._parse_pdb_header(f)
                
                # Read all records
                self._read_records(f)
                
                # Parse MOBI header (record 0)
                self._parse_mobi_header()
                
                # Parse EXTH header if present
                self._parse_exth_header()
                
                # Extract text content
                chapters = self._extract_text()
                
                # Extract metadata
                metadata = self._extract_metadata(file_path)
            
            full_text = "\n\n".join(ch.content for ch in chapters)
            word_count = self._count_words(full_text)
            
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
                metadata=BookMetadata(
                    title=file_path.stem,
                    file_format=FileFormat.MOBI,
                    file_size=file_path.stat().st_size
                ),
                chapters=[],
                errors=self.errors,
                warnings=self.warnings
            )
    
    def _parse_pdb_header(self, f: BinaryIO):
        """Parse PalmDB header."""
        data = f.read(78)
        if len(data) < 78:
            raise ValueError("Invalid PalmDB header")
        
        (name, attributes, version, ctime, mtime, backup_time,
         mod_num, app_info_id, sort_info_id, pdb_type, creator,
         unique_id_seed, next_record_list_id, num_records) = struct.unpack(
            '>32sHHIIIIII4s4sII', data
        )
        
        self._pdb_header = PalmDBHeader(
            name=name.rstrip(b'\x00'),
            attributes=attributes,
            version=version,
            ctime=ctime,
            mtime=mtime,
            backup_time=backup_time,
            mod_num=mod_num,
            app_info_id=app_info_id,
            sort_info_id=sort_info_id,
            type=pdb_type,
            creator=creator,
            unique_id_seed=unique_id_seed,
            next_record_list_id=next_record_list_id,
            num_records=num_records
        )
        
        # Read record list
        record_list = f.read(num_records * 8)
        self._record_offsets = []
        for i in range(num_records):
            offset = struct.unpack('>I', record_list[i*8:i*8+4])[0]
            attrs = record_list[i*8+4:i*8+8]
            self._record_offsets.append((offset, attrs))
    
    def _read_records(self, f: BinaryIO):
        """Read all records."""
        for i, (offset, attrs) in enumerate(self._record_offsets):
            if i + 1 < len(self._record_offsets):
                next_offset = self._record_offsets[i + 1][0]
                size = next_offset - offset
            else:
                # Last record - read to end
                f.seek(0, 2)
                size = f.tell() - offset
            
            f.seek(offset)
            record_data = f.read(size)
            self._records.append(record_data)
    
    def _parse_mobi_header(self):
        """Parse MOBI header from record 0."""
        if not self._records:
            return
        
        record0 = self._records[0]
        
        # Find MOBI header
        mobi_pos = record0.find(b'MOBI')
        if mobi_pos == -1:
            # Check for other types
            for marker in [b'BOOK', b'TEXt', b'TEXT']:
                mobi_pos = record0.find(marker)
                if mobi_pos != -1:
                    break
        
        if mobi_pos == -1:
            self.warnings.append("No MOBI header found in record 0")
            return
        
        header_data = record0[mobi_pos:]
        
        if len(header_data) < 232:
            self.warnings.append("MOBI header too short")
            return
        
        # Parse MOBI header
        try:
            (identifier, header_length, mobi_type, text_encoding,
             unique_id, file_version, ortographic_index, inflection_index,
             index_names, index_keys, extra_index_0, extra_index_1,
             extra_index_2, extra_index_3, extra_index_4, extra_index_5,
             first_non_book_index, full_name_offset, full_name_length,
             locale, input_language, output_language, min_version,
             first_image_index, huffman_record_offset, huffman_record_count,
             huffman_table_offset, huffman_table_length, exth_flags,
             drm_offset, drm_count, drm_size, drm_flags,
             first_content_record, last_content_record) = struct.unpack(
                '>4sIIIIIIIIIIIIIIIIIIIIIIIIIIIIII',
                header_data[:232]
            )
            
            self._mobi_header = MOBIHeader(
                identifier=identifier.decode('ascii', errors='ignore'),
                header_length=header_length,
                mobi_type=mobi_type,
                text_encoding=text_encoding,
                unique_id=unique_id,
                file_version=file_version,
                ortographic_index=ortographic_index,
                inflection_index=inflection_index,
                index_names=index_names,
                index_keys=index_keys,
                extra_index_0=extra_index_0,
                extra_index_1=extra_index_1,
                extra_index_2=extra_index_2,
                extra_index_3=extra_index_3,
                extra_index_4=extra_index_4,
                extra_index_5=extra_index_5,
                first_non_book_index=first_non_book_index,
                full_name_offset=full_name_offset,
                full_name_length=full_name_length,
                locale=locale,
                input_language=input_language,
                output_language=output_language,
                min_version=min_version,
                first_image_index=first_image_index,
                huffman_record_offset=huffman_record_offset,
                huffman_record_count=huffman_record_count,
                huffman_table_offset=huffman_table_offset,
                huffman_table_length=huffman_table_length,
                exth_flags=exth_flags,
                drm_offset=drm_offset,
                drm_count=drm_count,
                drm_size=drm_size,
                drm_flags=drm_flags,
                first_content_record=first_content_record,
                last_content_record=last_content_record,
                unknown=header_data[232:header_length] if header_length > 232 else b''
            )
        except struct.error:
            self.warnings.append("Failed to parse MOBI header")
    
    def _parse_exth_header(self):
        """Parse EXTH header."""
        if not self._mobi_header or not self._records:
            return
        
        record0 = self._records[0]
        mobi_pos = record0.find(b'MOBI')
        
        if mobi_pos == -1:
            return
        
        exth_pos = record0.find(b'EXTH', mobi_pos)
        if exth_pos == -1:
            return
        
        try:
            exth_length = struct.unpack('>I', record0[exth_pos+4:exth_pos+8])[0]
            exth_record_count = struct.unpack('>I', record0[exth_pos+8:exth_pos+12])[0]
            
            pos = exth_pos + 12
            for _ in range(exth_record_count):
                if pos + 8 > len(record0):
                    break
                
                exth_type = struct.unpack('>I', record0[pos:pos+4])[0]
                exth_length = struct.unpack('>I', record0[pos+4:pos+8])[0]
                
                if pos + 8 + exth_length > len(record0):
                    break
                
                exth_data = record0[pos+8:pos+8+exth_length]
                self._exth_data[exth_type] = exth_data
                pos += 8 + exth_length
                
        except struct.error:
            pass
    
    def _extract_text(self) -> List[Chapter]:
        """Extract text content from records."""
        chapters = []
        
        if not self._mobi_header:
            # Try to extract text from all records
            return self._extract_text_simple()
        
        first_rec = self._mobi_header.first_content_record
        last_rec = self._mobi_header.last_content_record
        
        if first_rec == 0 or first_rec >= len(self._records):
            return self._extract_text_simple()
        
        if last_rec >= len(self._records):
            last_rec = len(self._records) - 1
        
        full_text = ""
        position = 0
        
        for i in range(first_rec, last_rec + 1):
            record_data = self._records[i]
            text = self._decompress_record(record_data, i)
            
            if text.strip():
                # Split into chapters by pattern
                chapter_texts = self._split_into_chapters(text)
                for ch_text in chapter_texts:
                    chapter = Chapter(
                        title=f"Chapter {len(chapters) + 1}",
                        content=ch_text,
                        start_pos=position,
                        end_pos=position + len(ch_text)
                    )
                    chapters.append(chapter)
                    position += len(ch_text) + 2
        
        # If no chapters found, use simple extraction
        if not chapters:
            return self._extract_text_simple()
        
        return chapters
    
    def _extract_text_simple(self) -> List[Chapter]:
        """Simple text extraction from all records."""
        full_text = ""
        
        for record_data in self._records:
            text = self._decompress_record(record_data, 0)
            if text.strip():
                full_text += text + "\n\n"
        
        if not full_text.strip():
            return [Chapter(title="正文", content="", start_pos=0, end_pos=0)]
        
        # Try to split into chapters
        chapter_texts = self._split_into_chapters(full_text)
        chapters = []
        position = 0
        
        for ch_text in chapter_texts:
            chapter = Chapter(
                title=f"Chapter {len(chapters) + 1}",
                content=ch_text,
                start_pos=position,
                end_pos=position + len(ch_text)
            )
            chapters.append(chapter)
            position += len(ch_text) + 2
        
        if len(chapters) <= 1:
            return [Chapter(title="正文", content=full_text, start_pos=0, end_pos=len(full_text))]
        
        return chapters
    
    def _decompress_record(self, record_data: bytes, record_index: int) -> str:
        """Decompress a record (PalmDoc or Huffman)."""
        if not record_data:
            return ""
        
        # Check compression type from record attributes
        if record_index < len(self._record_offsets):
            attrs = self._record_offsets[record_index][1]
            # Bit 0: compressed, Bit 1: encrypted
            compressed = attrs[0] & 0x01
        else:
            compressed = True
        
        if not compressed:
            return record_data.decode('utf-8', errors='replace')
        
        # Try PalmDoc decompression
        try:
            return self._palmdoc_decompress(record_data)
        except Exception:
            pass
        
        # Try raw decode
        try:
            return record_data.decode('utf-8', errors='replace')
        except Exception:
            pass
        
        return record_data.decode('cp1252', errors='replace')
    
    def _palmdoc_decompress(self, data: bytes) -> str:
        """PalmDoc decompression."""
        if len(data) < 2:
            return data.decode('utf-8', errors='replace')
        
        # Check for PalmDoc header
        comp_type = data[0] >> 4
        if comp_type not in (1, 2):
            return data.decode('utf-8', errors='replace')
        
        result = bytearray()
        i = 2  # Skip 2-byte header
        
        while i < len(data):
            byte = data[i]
            if byte < 0x80:
                # Literal byte
                result.append(byte)
                i += 1
            else:
                # Back-reference
                length = (byte & 0x0F) + 3
                if length == 18:  # 0x0F + 3
                    length = data[i+1] + 3
                    i += 1
                
                offset = ((byte & 0x70) << 4) | data[i+1]
                i += 2
                
                if offset == 0:
                    break
                
                start = len(result) - offset
                for _ in range(length):
                    if start < len(result):
                        result.append(result[start])
                        start += 1
                    else:
                        break
        
        # Try to decode as UTF-8, fallback to cp1252
        try:
            return result.decode('utf-8')
        except UnicodeDecodeError:
            return result.decode('cp1252', errors='replace')
    
    def _split_into_chapters(self, text: str) -> List[str]:
        """Split text into chapters."""
        # Common chapter patterns
        patterns = [
            r'\n\s*第\s*\d+\s*[章节回卷集篇]\s*.*',
            r'\n\s*Chapter\s+\d+\s*.*',
            r'\n\s*CHAPTER\s+\d+\s*.*',
            r'\n\s*卷\s*\d+\s*.*',
            r'\n\s*Part\s+\d+\s*.*',
        ]
        
        for pattern in patterns:
            matches = list(re.finditer(pattern, text))
            if len(matches) > 1:
                chapters = []
                for i, match in enumerate(matches):
                    start = match.start()
                    end = matches[i+1].start() if i+1 < len(matches) else len(text)
                    chapter_text = text[start:end].strip()
                    if chapter_text:
                        chapters.append(chapter_text)
                if chapters:
                    return chapters
        
        return [text]
    
    def _extract_metadata(self, file_path: Path) -> BookMetadata:
        """Extract metadata from EXTH data."""
        metadata = BookMetadata(
            title=file_path.stem,
            file_format=FileFormat.MOBI,
            file_size=file_path.stat().st_size
        )
        
        # EXTH record types
        EXTH_TYPES = {
            100: 'title',
            101: 'author',
            102: 'publisher',
            103: 'description',
            104: 'isbn',
            105: 'subject',
            106: 'date',
            107: 'rights',
            108: 'identifier',
            109: 'language',
            110: 'cover_offset',
            111: 'thumb_offset',
            113: 'contributor',
            114: 'source',
            115: 'relation',
            116: 'coverage',
            117: 'identifier_scheme',
            201: 'drm_server_id',
            202: 'drm_commerce_id',
            203: 'drm_ebookbase_book_id',
        }
        
        for exth_type, data in self._exth_data.items():
            if exth_type in EXTH_TYPES:
                attr_name = EXTH_TYPES[exth_type]
                value = data.decode('utf-8', errors='replace').rstrip('\x00')
                
                if attr_name in ('title', 'author', 'publisher', 'description',
                                'isbn', 'language', 'rights', 'identifier'):
                    setattr(metadata, attr_name, value)
                elif attr_name == 'subject':
                    metadata.tags = [value]
                elif attr_name in ('cover_offset', 'thumb_offset'):
                    try:
                        offset = int(value)
                        # Could load cover here
                    except ValueError:
                        pass
        
        # Also check PalmDB name
        if self._pdb_header and self._pdb_header.name:
            name = self._pdb_header.name.decode('utf-8', errors='replace').strip()
            if name and name != file_path.stem:
                metadata.title = name
        
        return metadata
    
    def _count_words(self, text: str) -> int:
        """Count words in text."""
        chinese = len(re.findall(r'[\u4e00-\u9fff]', text))
        english = len(re.findall(r'\b[a-zA-Z]+\b', text))
        numbers = len(re.findall(r'\b\d+\b', text))
        return chinese + english + numbers