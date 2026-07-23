"""
Parser registry - manages file parsers.
"""
from pathlib import Path
from typing import List, Optional, Dict
import zipfile

from src.file_parser.base import FileParser, ParsedBook, FileFormat, Chapter, BookMetadata


class ParserRegistry:
    """Registry for file parsers with format auto-detection."""

    def __init__(self):
        self._parsers: List[FileParser] = []
        self._extension_map: Dict[str, FileParser] = {}

    def register(self, parser: FileParser):
        self._parsers.append(parser)
        for ext in parser.EXTENSIONS:
            self._extension_map[ext.lower()] = parser

    def get_parser(self, file_path: Path) -> Optional[FileParser]:
        ext = file_path.suffix.lower().lstrip('.')
        if ext in self._extension_map:
            parser = self._extension_map[ext]
            if parser.can_parse(file_path):
                return parser
        for parser in self._parsers:
            if parser.can_parse(file_path):
                return parser
        return None

    def parse(self, file_path: Path) -> ParsedBook:
        parser = self.get_parser(file_path)
        if parser is None:
            from src.file_parser.txt_parser import TxtParser
            parser = TxtParser()
        return parser.parse(file_path)

    def get_supported_formats(self) -> List[str]:
        return list(self._extension_map.keys())

    def detect_format(self, file_path: Path) -> str:
        ext = file_path.suffix.lower().lstrip('.')
        format_map = {
            'txt': FileFormat.TXT, 'text': FileFormat.TXT, 'log': FileFormat.TXT,
            'md': FileFormat.TXT, 'markdown': FileFormat.TXT,
            'epub': FileFormat.EPUB,
            'mobi': FileFormat.MOBI,
            'azw': FileFormat.AZW, 'azw3': FileFormat.AZW3, 'prc': FileFormat.PRC,
            'rtf': FileFormat.RTF,
            'doc': FileFormat.DOC, 'docx': FileFormat.DOCX,
            'pdb': FileFormat.PDB,
            'umd': FileFormat.UMD,
            'ebk2': FileFormat.EBK2,
            'meb': FileFormat.MEB,
            'jar': FileFormat.JAR, 'apk': FileFormat.APK,
            'sky': FileFormat.SKY,
            'pdf': FileFormat.PDF,
        }
        if ext in format_map:
            return format_map[ext]

        try:
            with open(file_path, 'rb') as f:
                header = f.read(64)
            if header[:4] == b'PK\x03\x04':
                try:
                    with zipfile.ZipFile(file_path) as zf:
                        if 'META-INF/container.xml' in zf.namelist():
                            return FileFormat.EPUB
                        if any(name.endswith('.class') for name in zf.namelist()):
                            return FileFormat.JAR
                        if 'AndroidManifest.xml' in zf.namelist():
                            return FileFormat.APK
                except Exception:
                    pass
            if header[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
                return FileFormat.DOC
            if header[:5] == b'{\\rtf':
                return FileFormat.RTF
            if header[60:64] in (b'BOOK', b'MOBI', b'TEXt', b'TEXT'):
                return FileFormat.MOBI
        except Exception:
            pass

        return FileFormat.UNKNOWN


_registry: Optional[ParserRegistry] = None


def get_registry() -> ParserRegistry:
    global _registry
    if _registry is None:
        _registry = ParserRegistry()
        from src.file_parser.txt_parser import TxtParser
        from src.file_parser.epub_parser import EpubParser
        from src.file_parser.mobi_parser import MobiParser
        from src.file_parser.rtf_parser import RtfParser
        from src.file_parser.doc_parser import DocParser
        _registry.register(TxtParser())
        _registry.register(EpubParser())
        _registry.register(MobiParser())
        _registry.register(RtfParser())
        _registry.register(DocParser())
    return _registry


def parse_file(file_path: Path) -> ParsedBook:
    return get_registry().parse(file_path)
