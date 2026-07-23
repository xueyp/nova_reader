"""
EPUB parser for Nova Reader.
"""
import zipfile
import re
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from xml.etree import ElementTree as ET
from io import BytesIO

from nova.file_parser.base import (
    BaseParser, FileFormat, EncodingType, BookMetadata,
    Chapter, ParsedBook, ParserRegistry
)


class EpubParser(BaseParser):
    """Parser for EPUB format files."""
    
    EXTENSIONS = ['.epub']
    FORMAT = FileFormat.EPUB
    
    # XML namespaces
    NAMESPACES = {
        'opf': 'http://www.idpf.org/2007/opf',
        'dc': 'http://purl.org/dc/elements/1.1/',
        'ncx': 'http://www.daisy.org/z3986/2005/ncx/',
        'xhtml': 'http://www.w3.org/1999/xhtml',
        'container': 'urn:oasis:names:tc:opendocument:xmlns:container',
        'ops': 'http://www.idpf.org/2007/ops',
    }
    
    def __init__(self):
        super().__init__()
        self._zip: Optional[zipfile.ZipFile] = None
        self._opf_path: str = ""
        self._opf_root = None
        self._spine_items: List[Dict[str, str]] = []
        self._manifest: Dict[str, Dict[str, str]] = {}
        self._ncx_toc: List[Dict[str, Any]] = []
        self._nav_toc: List[Dict[str, Any]] = []
        self._cover_data: bytes = b""
        self._cover_mime: str = ""
    
    def can_parse(self, file_path: Path) -> bool:
        """Check if file is EPUB."""
        if file_path.suffix.lower() != '.epub':
            return False
        try:
            with zipfile.ZipFile(file_path, 'r') as zf:
                return 'META-INF/container.xml' in zf.namelist()
        except (zipfile.BadZipFile, OSError):
            return False
    
    def parse(self, file_path: Path) -> ParsedBook:
        """Parse EPUB file."""
        self.errors = []
        self.warnings = []
        
        try:
            self._zip = zipfile.ZipFile(file_path, 'r')
            
            # Parse container.xml to find OPF
            self._parse_container()
            
            # Parse OPF for metadata, manifest, spine
            self._parse_opf()
            
            # Parse navigation (NCX or Nav Document)
            self._parse_navigation()
            
            # Extract chapters from spine
            chapters = self._extract_chapters()
            
            # Extract metadata
            metadata = self._extract_metadata(file_path)
            
            # Build full text
            full_text = "\n\n".join(ch.content for ch in chapters)
            
            # Count words
            word_count = self._count_words(full_text)
            
            return ParsedBook(
                metadata=metadata,
                chapters=chapters,
                raw_content=full_text,
                toc=self._build_toc(),
                errors=self.errors,
                warnings=self.warnings
            )
            
        except Exception as e:
            self.errors.append(f"EPUB parse error: {str(e)}")
            return ParsedBook(
                metadata=BookMetadata(
                    title=file_path.stem,
                    file_format=FileFormat.EPUB,
                    file_size=file_path.stat().st_size
                ),
                chapters=[],
                errors=self.errors,
                warnings=self.warnings
            )
        finally:
            if self._zip:
                self._zip.close()
    
    def _parse_container(self):
        """Parse META-INF/container.xml to find OPF file."""
        try:
            container_data = self._zip.read('META-INF/container.xml')
            root = ET.fromstring(container_data)
            
            # Find rootfile
            for rootfile in root.findall('.//{urn:oasis:names:tc:opendocument:xmlns:container}rootfile'):
                self._opf_path = rootfile.get('full-path', '')
                break
        except Exception:
            # Fallback: look for .opf file
            for name in self._zip.namelist():
                if name.endswith('.opf'):
                    self._opf_path = name
                    break
    
    def _parse_opf(self):
        """Parse OPF file for metadata, manifest, spine."""
        if not self._opf_path or self._opf_path not in self._zip.namelist():
            return
        
        try:
            opf_data = self._zip.read(self._opf_path)
            self._opf_root = ET.fromstring(opf_data)
            
            # Parse manifest
            for item in self._opf_root.findall('.//{http://www.idpf.org/2007/opf}item'):
                item_id = item.get('id', '')
                href = item.get('href', '')
                media_type = item.get('media-type', '')
                self._manifest[item_id] = {
                    'href': href,
                    'media_type': media_type
                }
            
            # Parse spine
            for itemref in self._opf_root.findall('.//{http://www.idpf.org/2007/opf}itemref'):
                idref = itemref.get('idref', '')
                linear = itemref.get('linear', 'yes')
                if idref in self._manifest:
                    self._spine_items.append({
                        'id': idref,
                        'href': self._manifest[idref]['href'],
                        'media_type': self._manifest[idref]['media_type'],
                        'linear': linear == 'yes'
                    })
            
            # Extract cover
            self._extract_cover()
            
        except ET.ParseError as e:
            self.errors.append(f"OPF parse error: {str(e)}")
    
    def _extract_cover(self):
        """Extract cover image from OPF metadata."""
        if not self._opf_root:
            return
        
        try:
            # Find cover in meta
            for meta in self._opf_root.findall('.//{http://www.idpf.org/2007/opf}meta'):
                if meta.get('name') == 'cover':
                    cover_id = meta.get('content', '')
                    if cover_id in self._manifest:
                        cover_href = self._manifest[cover_id]['href']
                        self._load_cover(cover_href)
                        break
            
            # Also check for cover in manifest with properties="cover-image"
            for item_id, item in self._manifest.items():
                if item.get('properties') == 'cover-image':
                    self._load_cover(item['href'])
                    break
        except Exception:
            pass
    
    def _load_cover(self, cover_href: str):
        """Load cover image data."""
        try:
            opf_dir = os.path.dirname(self._opf_path)
            cover_path = os.path.join(opf_dir, cover_href) if opf_dir else cover_href
            cover_path = cover_path.replace('\\', '/')
            
            if cover_path in self._zip.namelist():
                self._cover_data = self._zip.read(cover_path)
                # Determine mime type from extension
                ext = os.path.splitext(cover_href)[1].lower()
                mime_map = {
                    '.jpg': 'image/jpeg',
                    '.jpeg': 'image/jpeg',
                    '.png': 'image/png',
                    '.gif': 'image/gif',
                    '.webp': 'image/webp',
                    '.bmp': 'image/bmp',
                }
                self._cover_mime = mime_map.get(ext, 'application/octet-stream')
        except Exception:
            pass
    
    def _parse_navigation(self):
        """Parse navigation document (NCX or Nav)."""
        # Try NCX first (EPUB 2)
        for item_id, item in self._manifest.items():
            if item['media_type'] == 'application/x-dtbncx+xml':
                self._parse_ncx(item['href'])
                return
        
        # Try Navigation Document (EPUB 3)
        for item_id, item in self._manifest.items():
            if item['media_type'] == 'application/xhtml+xml' and 'nav' in item['href'].lower():
                self._parse_nav_doc(item['href'])
                return
    
    def _parse_ncx(self, ncx_href: str):
        """Parse NCX file."""
        try:
            opf_dir = os.path.dirname(self._opf_path)
            ncx_path = os.path.join(opf_dir, ncx_href) if opf_dir else ncx_href
            ncx_path = ncx_path.replace('\\', '/')
            
            if ncx_path not in self._zip.namelist():
                return
            
            ncx_data = self._zip.read(ncx_path)
            root = ET.fromstring(ncx_data)
            
            nav_points = root.findall('.//{http://www.daisy.org/z3986/2005/ncx/}navPoint')
            for i, nav_point in enumerate(nav_points):
                nav_label = nav_point.find('.//{http://www.daisy.org/z3986/2005/ncx/}navLabel')
                text_elem = nav_label.find('.//{http://www.daisy.org/z3986/2005/ncx/}text') if nav_label is not None else None
                title = text_elem.text if text_elem is not None else f"Chapter {i + 1}"
                
                content = nav_point.find('.//{http://www.daisy.org/z3986/2005/ncx/}content')
                src = content.get('src', '') if content is not None else ''
                
                play_order = nav_point.get('playOrder')
                order = int(play_order) if play_order and play_order.isdigit() else i + 1
                
                self._ncx_toc.append({
                    'title': title,
                    'src': src,
                    'play_order': order
                })
        except Exception as e:
            self.warnings.append(f"NCX parse error: {str(e)}")
    
    def _parse_nav_doc(self, nav_href: str):
        """Parse EPUB 3 Navigation Document."""
        try:
            opf_dir = os.path.dirname(self._opf_path)
            nav_path = os.path.join(opf_dir, nav_href) if opf_dir else nav_href
            nav_path = nav_path.replace('\\', '/')
            
            if nav_path not in self._zip.namelist():
                return
            
            nav_data = self._zip.read(nav_path)
            root = ET.fromstring(nav_data)
            
            # Find nav with epub:type="toc"
            for nav in root.findall('.//{http://www.w3.org/1999/xhtml}nav'):
                if nav.get('{http://www.idpf.org/2007/ops}type') == 'toc':
                    self._extract_nav_items(nav)
                    break
        except Exception as e:
            self.warnings.append(f"Nav document parse error: {str(e)}")
    
    def _extract_nav_items(self, nav_element):
        """Extract navigation items from nav element."""
        self._nav_toc = []
        for ol in nav_element.findall('.//{http://www.w3.org/1999/xhtml}ol'):
            for li in ol.findall('{http://www.w3.org/1999/xhtml}li'):
                a = li.find('{http://www.w3.org/1999/xhtml}a')
                if a is not None:
                    title = a.text or ''
                    href = a.get('href', '')
                    self._nav_toc.append({'title': title, 'href': href})
    
    def _extract_chapters(self) -> List[Chapter]:
        """Extract chapters from spine items."""
        chapters = []
        position = 0
        
        for i, item in enumerate(self._spine_items):
            if not item['linear']:
                continue
            
            if item['media_type'] not in ('application/xhtml+xml', 'text/html'):
                continue
            
            href = item['href']
            opf_dir = os.path.dirname(self._opf_path)
            full_path = os.path.join(opf_dir, href) if opf_dir else href
            full_path = full_path.replace('\\', '/')
            
            if full_path not in self._zip.namelist():
                # Try without opf_dir
                if href in self._zip.namelist():
                    full_path = href
                else:
                    continue
            
            try:
                content = self._zip.read(full_path).decode('utf-8', errors='replace')
                text = self._html_to_text(content)
                
                if text.strip():
                    title = self._get_chapter_title(i, full_path, text)
                    
                    chapter = Chapter(
                        title=title,
                        content=text,
                        start_pos=position,
                        end_pos=position + len(text),
                        level=1
                    )
                    chapters.append(chapter)
                    position += len(text) + 2
            except Exception as e:
                self.warnings.append(f"Failed to extract chapter from {full_path}: {str(e)}")
        
        return chapters
    
    def _extract_all_html_chapters(self) -> List[Chapter]:
        """Extract chapters from all HTML files in manifest."""
        chapters = []
        position = 0
        
        for item_id, item in self._manifest.items():
            if item['media_type'] not in ('application/xhtml+xml', 'text/html'):
                continue
            
            href = item['href']
            opf_dir = os.path.dirname(self._opf_path)
            full_path = os.path.join(opf_dir, href) if opf_dir else href
            full_path = full_path.replace('\\', '/')
            
            if full_path not in self._zip.namelist():
                continue
            
            try:
                content = self._zip.read(full_path).decode('utf-8', errors='replace')
                text = self._html_to_text(content)
                
                if text.strip():
                    title = self._get_chapter_title(len(chapters), full_path, text)
                    
                    chapter = Chapter(
                        title=title,
                        content=text,
                        start_pos=position,
                        end_pos=position + len(text),
                        level=1
                    )
                    chapters.append(chapter)
                    position += len(text) + 2
            except Exception:
                continue
        
        return chapters
    
    def _get_chapter_title(self, index: int, file_path: str, text: str) -> str:
        """Get chapter title from TOC or content."""
        # Try NCX TOC
        if index < len(self._ncx_toc):
            return self._ncx_toc[index]['title']
        
        # Try Nav TOC
        if index < len(self._nav_toc):
            return self._nav_toc[index]['title']
        
        # Try to extract from HTML title
        try:
            content = self._zip.read(file_path).decode('utf-8', errors='replace')
            title_match = re.search(r'<title[^>]*>([^<]+)</title>', content, re.IGNORECASE)
            if title_match:
                return title_match.group(1).strip()
        except Exception:
            pass
        
        # Try to extract from first heading in text
        lines = text.split('\n')
        for line in lines[:5]:
            line = line.strip()
            if line and len(line) < 100:
                return line
        
        return f"Chapter {index + 1}"
    
    def _html_to_text(self, html: str) -> str:
        """Convert HTML to plain text."""
        # Remove scripts and styles
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
        html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)
        
        # Convert block elements to newlines
        block_tags = ['p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 
                     'li', 'blockquote', 'pre', 'br', 'hr']
        for tag in block_tags:
            html = re.sub(f'</{tag}>', '\n', html, flags=re.IGNORECASE)
            html = re.sub(f'<{tag}[^>]*>', '\n', html, flags=re.IGNORECASE)
        
        # Remove remaining tags
        html = re.sub(r'<[^>]+>', '', html)
        
        # Decode HTML entities
        html = html.replace('&nbsp;', ' ')
        html = html.replace('&', '&')
        html = html.replace('<', '<')
        html = html.replace('>', '>')
        html = html.replace('"', '"')
        html = html.replace(''', "'")
        
        # Normalize whitespace
        html = re.sub(r'\n\s*\n\s*\n+', '\n\n', html)
        html = re.sub(r'[ \t]+', ' ', html)
        
        return html.strip()
    
    def _extract_metadata(self, file_path: Path) -> BookMetadata:
        """Extract metadata from OPF."""
        metadata = BookMetadata(
            title=file_path.stem,
            file_format=FileFormat.EPUB,
            file_size=file_path.stat().st_size,
            cover_data=self._cover_data,
            cover_mime=self._cover_mime
        )
        
        if not self._opf_root:
            return metadata
        
        try:
            # DC metadata
            dc_elements = {
                'title': 'title',
                'creator': 'author',
                'publisher': 'publisher',
                'identifier': 'identifier',
                'language': 'language',
                'description': 'description',
                'subject': 'subject',
                'date': 'date',
                'rights': 'rights',
            }
            
            for dc_name, attr_name in dc_elements.items():
                elements = self._opf_root.findall(f'.//{{http://purl.org/dc/elements/1.1/}}{dc_name}')
                if elements:
                    values = [e.text for e in elements if e.text]
                    if values:
                        if attr_name == 'author':
                            metadata.author = ', '.join(values)
                        elif attr_name == 'subject':
                            metadata.tags = values
                        else:
                            setattr(metadata, attr_name, values[0])
            
            # Additional OPF metadata
            for meta in self._opf_root.findall('.//{http://www.idpf.org/2007/opf}meta'):
                name = meta.get('name', '')
                content = meta.get('content', '')
                if name == 'cover' and content:
                    metadata.identifier = content
            
            metadata.chapter_count = len(self._spine_items)
            
        except Exception as e:
            self.warnings.append(f"Metadata extraction error: {str(e)}")
        
        return metadata
    
    def _build_toc(self) -> List[Chapter]:
        """Build table of contents from NCX or Nav."""
        toc = []
        
        if self._ncx_toc:
            for item in self._ncx_toc:
                toc.append(Chapter(
                    title=item['title'],
                    content="",
                    start_pos=0,
                    end_pos=0,
                    level=1
                ))
        elif self._nav_toc:
            for item in self._nav_toc:
                toc.append(Chapter(
                    title=item['title'],
                    content="",
                    start_pos=0,
                    end_pos=0,
                    level=1
                ))
        
        return toc
    
    def _count_words(self, text: str) -> int:
        """Count words in text."""
        chinese = len(re.findall(r'[\u4e00-\u9fff]', text))
        english = len(re.findall(r'\b[a-zA-Z]+\b', text))
        numbers = len(re.findall(r'\b\d+\b', text))
        return chinese + english + numbers


def register_epub_parser(registry: ParserRegistry):
    """Register EPUB parser."""
    registry.register(EpubParser())