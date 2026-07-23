"""
File parser package initialization.
"""
from nova.file_parser.base import (
    BaseParser, ParsedBook, Chapter, BookMetadata,
    FileFormat, EncodingType, ParserRegistry,
    get_parser_registry, parse_book, get_supported_formats
)
from nova.file_parser.parsers.txt_parser import TxtParser
from nova.file_parser.parsers.epub_parser import EpubParser

__all__ = [
    'BaseParser',
    'ParsedBook',
    'Chapter',
    'BookMetadata',
    'FileFormat',
    'EncodingType',
    'ParserRegistry',
    'get_parser_registry',
    'parse_book',
    'get_supported_formats',
    'TxtParser',
    'EpubParser',
]

# Initialize parser registry
from nova.file_parser.parsers.txt_parser import register_txt_parser
from nova.file_parser.parsers.epub_parser import register_epub_parser

def init_parsers():
    """Initialize all parsers."""
    registry = get_parser_registry()
    register_txt_parser(registry)
    register_epub_parser(registry)