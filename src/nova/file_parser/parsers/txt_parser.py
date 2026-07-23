"""
TXT file parser with advanced encoding detection.
"""
import re
import chardet
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass

from .base import (
    BaseParser, ParsedBook, Chapter, EncodingType, 
    FileFormat
)


class TxtParser(BaseParser):
    """Parser for plain text files with encoding detection."""
    
    EXTENSIONS = ['txt', 'text', 'log', 'md', 'markdown']
    MAGIC_BYTES = {}
    
    # Chinese chapter patterns
    CHAPTER_PATTERNS = [
        # Chinese patterns
        r'^第[一二三四五六七八九十百千万\d]+[章节回卷集篇]\s*.*$',
        r'^第\s*\d+\s*[章节回卷集篇]\s*.*$',
        r'^[第卷]\s*\d+\s*[章节回卷集篇]\s*.*$',
        r'^\s*[章节回卷集篇]\s*\d+\s*[：:]\s*.*$',
        
        # English patterns
        r'^Chapter\s+\d+\s*.*$',
        r'^CHAPTER\s+\d+\s*.*$',
        r'^Ch\.\s*\d+\s*.*$',
        r'^Part\s+\d+\s*.*$',
        
        # Volume/Book patterns
        r'^第[一二三四五六七八九十百千万\d]+[卷部]\s*.*$',
        r'^Volume\s+\d+\s*.*$',
        r'^VOLUME\s+\d+\s*.*$',
        
        # Generic heading patterns
        r'^\d+\.\s+[^\n]{3,100}$',
    ]
    
    # Encoding priority for Chinese text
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
    
    def __init__(self, encoding: Optional[EncodingType] = None):
        super().__init__()
        self._forced_encoding = encoding
    
    def can_parse(self, file_path: Path) -> bool:
        """Check if this parser can handle the file."""
        if file_path.suffix.lower().lstrip('.') in self.EXTENSIONS:
            return True
        
        # Check if it's a plain text file by reading first bytes
        try:
            with open(file_path, 'rb') as f:
                header = f.read(512)
            
            # Check for binary content (null bytes, high ratio of non-ASCII)
            if b'\x00' in header:
                return False
            
            # Check if mostly text
            text_chars = sum(1 for b in header if 32 <= b <= 126 or b in (9, 10, 13))
            if len(header) > 0 and text_chars / len(header) > 0.7:
                return True
        except Exception:
            pass
        
        return False
    
    def parse(self, file_path: Path) -> ParsedBook:
        """Parse a text file."""
        self.errors = []
        self.warnings = []
        
        # Get file info
        file_size = file_path.stat().st_size
        
        # Detect encoding
        if self._forced_encoding:
            encoding = self._forced_encoding
        else:
            encoding = self._detect_encoding_advanced(file_path)
        
        # Read file content
        content = self._read_file(file_path, encoding)
        
        if not content:
            self.warnings.append("File is empty")
            return ParsedBook(
                title=file_path.stem,
                author="Unknown",
                file_path=file_path,
                file_size=file_size,
                encoding=encoding,
                format=FileFormat.TXT,
                chapters=[Chapter(title="正文", content="", start_pos=0, end_pos=0)]
            )
        
        # Normalize line endings
        content = self.normalize_line_endings(content)
        
        # Extract title from first line or filename
        title = self._extract_title(content, file_path)
        
        # Try to extract author
        author = self._extract_author(content)
        
        # Split into chapters
        chapters = self._split_chapters(content)
        
        # Calculate word count
        word_count = self._count_words(content)
        
        return ParsedBook(
            title=title,
            author=author,
            file_path=file_path,
            file_size=file_size,
            encoding=encoding,
            format=FileFormat.TXT,
            chapters=chapters,
            word_count=word_count,
            metadata={
                'encoding_confidence': getattr(encoding, 'confidence', 1.0),
                'line_count': content.count('\n') + 1,
                'char_count': len(content),
            }
        )
    
    def _detect_encoding_advanced(self, file_path: Path) -> EncodingType:
        """Advanced encoding detection with statistical analysis."""
        # Read sample for detection
        sample_size = min(1024 * 1024, file_path.stat().st_size)  # Max 1MB
        
        with open(file_path, 'rb') as f:
            raw_data = f.read(sample_size)
        
        if not raw_data:
            return EncodingType.UTF_8
        
        # 1. Check BOM
        if raw_data.startswith(b'\xef\xbb\xbf'):
            return EncodingType.UTF_8_BOM
        elif raw_data.startswith(b'\xff\xfe'):
            return EncodingType.UTF_16_LE
        elif raw_data.startswith(b'\xfe\xff'):
            return EncodingType.UTF_16_BE
        elif raw_data.startswith(b'\x00\x00\xfe\xff'):
            return EncodingType.UTF_32_BE
        elif raw_data.startswith(b'\xff\xfe\x00\x00'):
            return EncodingType.UTF_32_LE
        
        # 2. Use chardet with larger sample
        result = chardet.detect(raw_data)
        detected = result.get('encoding', '').lower()
        confidence = result.get('confidence', 0)
        
        # Map to our encoding types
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
            'iso-8859-2': EncodingType.ISO_8859_1,
            'windows-1252': EncodingType.WINDOWS_1252,
            'windows-1250': EncodingType.WINDOWS_1252,
            'ascii': EncodingType.ASCII,
        }
        
        if detected in encoding_map and confidence > 0.7:
            enc = encoding_map[detected]
            enc.confidence = confidence
            return enc
        
        # 3. Statistical analysis for Chinese encodings
        if confidence < 0.7 or detected in ('ascii', 'utf-8'):
            # Try priority encodings
            for enc in self.ENCODING_PRIORITY:
                if self._test_encoding(raw_data, enc):
                    enc.confidence = 0.8
                    return enc
        
        # 4. Fallback to UTF-8
        return EncodingType.UTF_8
    
    def _test_encoding(self, raw_data: bytes, encoding: EncodingType) -> bool:
        """Test if data can be decoded with given encoding."""
        try:
            raw_data.decode(encoding.value)
            # Additional validation for Chinese encodings
            if encoding in (EncodingType.GBK, EncodingType.GB2312, EncodingType.GB18030, EncodingType.BIG5):
                text = raw_data.decode(encoding.value)
                # Check for reasonable Chinese character ratio
                chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
                if len(text) > 0 and chinese_chars / len(text) > 0.05:
                    return True
            return True
        except UnicodeDecodeError:
            return False
    
    def _read_file(self, file_path: Path, encoding: EncodingType) -> str:
        """Read file with encoding, fallback on error."""
        encodings_to_try = [encoding]
        
        # Add fallback encodings
        if encoding != EncodingType.UTF_8:
            encodings_to_try.append(EncodingType.UTF_8)
        if encoding not in (EncodingType.GBK, EncodingType.GB18030):
            encodings_to_try.extend([EncodingType.GBK, EncodingType.GB18030])
        if encoding != EncodingType.BIG5:
            encodings_to_try.append(EncodingType.BIG5)
        
        last_error = None
        for enc in encodings_to_try:
            try:
                with open(file_path, 'r', encoding=enc.value) as f:
                    return f.read()
            except UnicodeDecodeError as e:
                last_error = e
                continue
            except Exception as e:
                last_error = e
                continue
        
        # Last resort: read with error handling
        self.warnings.append(f"Encoding detection failed, using UTF-8 with replacement: {last_error}")
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()
    
    def _extract_title(self, content: str, file_path: Path) -> str:
        """Extract title from content or use filename."""
        lines = content.split('\n')
        
        # Check first few lines for title
        for line in lines[:10]:
            line = line.strip()
            if line and len(line) < 100:
                # Skip chapter-like lines
                if not re.match(r'^(第|Chapter|Ch\.|Part|Volume)\s*\d+', line, re.IGNORECASE):
                    return line
        
        return file_path.stem
    
    def _extract_author(self, content: str) -> str:
        """Try to extract author from content."""
        lines = content.split('\n')
        
        # Check first 20 lines for author pattern
        for line in lines[:20]:
            line = line.strip()
            # Common author patterns
            patterns = [
                r'作者[:：]\s*(.+)',
                r'By\s+(.+)',
                r'Author[:：]\s*(.+)',
                r'著者[:：]\s*(.+)',
            ]
            for pattern in patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    author = match.group(1).strip()
                    if len(author) < 50:
                        return author
        
        return "Unknown"
    
    def _split_chapters(self, content: str) -> List[Chapter]:
        """Split content into chapters using patterns."""
        chapters = []
        
        # Try each pattern
        for pattern in self.CHAPTER_PATTERNS:
            chapters = self._try_split_pattern(content, pattern)
            if len(chapters) > 1:
                break
        
        # If no chapters found, create single chapter
        if not chapters:
            chapters = [Chapter(
                title="正文",
                content=content,
                start_pos=0,
                end_pos=len(content),
                level=1
            )]
        
        return chapters
    
    def _try_split_pattern(self, content: str, pattern: str) -> List[Chapter]:
        """Try splitting content with a specific pattern."""
        matches = list(re.finditer(pattern, content, re.MULTILINE))
        
        if len(matches) < 2:
            return []
        
        chapters = []
        for i, match in enumerate(matches):
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
            title = match.group(0).strip()
            
            chapter_content = content[start:end].strip()
            
            # Skip if chapter is too small (likely false positive)
            if len(chapter_content) < 50:
                continue
            
            chapter = Chapter(
                title=title,
                content=chapter_content,
                start_pos=start,
                end_pos=end,
                level=1
            )
            chapters.append(chapter)
        
        return chapters if len(chapters) > 1 else []
    
    def _count_words(self, text: str) -> int:
        """Count words in text."""
        chinese = len(re.findall(r'[\u4e00-\u9fff]', text))
        english = len(re.findall(r'\b[a-zA-Z]+\b', text))
        numbers = len(re.findall(r'\b\d+\b', text))
        return chinese + english + numbers
    
    def reparse_with_encoding(self, file_path: Path, encoding: EncodingType) -> ParsedBook:
        """Re-parse file with specific encoding."""
        self._forced_encoding = encoding
        return self.parse(file_path)