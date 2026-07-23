"""
EPUB file parser.
"""
import re
import zipfile
import io
from pathlib import Path
from typing import List, Optional, Dict, Tuple
from xml.etree import ElementTree as ET

from src.file_parser.base import FileParser, ParsedBook, Chapter, BookMetadata, FileFormat


class EpubParser(FileParser):
    EXTENSIONS = ['epub']
    FORMAT = FileFormat.EPUB

    def __init__(self):
        super().__init__()
        self._opf_root = None
        self._opf_path = ""
        self._spine_items: List[Dict] = []
        self._ncx_data: List[Dict] = []
        self._cover_data = b""
        self._cover_mime = ""

    def can_parse(self, file_path: Path) -> bool:
        if file_path.suffix.lower() != '.epub':
            return False
        try:
            with zipfile.ZipFile(file_path, 'r') as zf:
                return 'META-INF/container.xml' in zf.namelist()
        except Exception:
            return False

    def parse(self, file_path: Path) -> ParsedBook:
        self.errors = []
        self.warnings = []

        try:
            with zipfile.ZipFile(file_path, 'r') as zf:
                self._parse_container(zf)
                self._parse_toc(zf)
                self._extract_content(zf)

            chapters = self._build_chapters()
            metadata = self._build_metadata(file_path)
            full_text = "\n\n".join(ch.content for ch in chapters)

            return ParsedBook(
                metadata=metadata,
                chapters=chapters,
                raw_content=full_text,
                errors=self.errors,
                warnings=self.warnings
            )
        except Exception as e:
            self.errors.append(f"EPUB parse error: {str(e)}")
            return ParsedBook(
                metadata=BookMetadata(title=file_path.stem, file_format=FileFormat.EPUB, file_size=file_path.stat().st_size),
                chapters=[Chapter(title="正文", content="")],
                errors=self.errors,
                warnings=self.warnings
            )

    def _parse_container(self, zf: zipfile.ZipFile):
        try:
            with zf.open('META-INF/container.xml') as f:
                tree = ET.parse(f)
            root = tree.getroot()
            ns = {'c': 'urn:oasis:names:tc:opendocument:xmlns:container'}
            rootfile = root.find('.//c:rootfile', ns)
            if rootfile is not None:
                self._opf_path = rootfile.get('full-path', '')
        except Exception as e:
            self.errors.append(f"Container parse error: {e}")

        if self._opf_path and self._opf_path in zf.namelist():
            try:
                with zf.open(self._opf_path) as f:
                    tree = ET.parse(f)
                self._opf_root = tree.getroot()

                opf_ns = {
                    'opf': 'http://www.idpf.org/2007/opf',
                    'dc': 'http://purl.org/dc/elements/1.1/'
                }

                for itemref in self._opf_root.findall('.//{http://www.idpf.org/2007/opf}itemref'):
                    idref = itemref.get('idref', '')
                    if idref:
                        self._spine_items.append({'idref': idref, 'linear': itemref.get('linear', 'yes')})

                manifest_items = {}
                for item in self._opf_root.findall('.//{http://www.idpf.org/2007/opf}item'):
                    item_id = item.get('id', '')
                    manifest_items[item_id] = {
                        'href': item.get('href', ''),
                        'media_type': item.get('media-type', '')
                    }

                for spine_item in self._spine_items:
                    if spine_item['idref'] in manifest_items:
                        spine_item.update(manifest_items[spine_item['idref']])

                self._manifest_items = manifest_items
            except Exception as e:
                self.errors.append(f"OPF parse error: {e}")

    def _parse_toc(self, zf: zipfile.ZipFile):
        ncx_path = None
        if self._opf_root is not None:
            for item in self._opf_root.findall('.//{http://www.idpf.org/2007/opf}item'):
                if item.get('media-type', '') == 'application/x-dtbncx+xml':
                    ncx_path = item.get('href', '')
                    break

        if ncx_path:
            opf_dir = '/'.join(self._opf_path.split('/')[:-1])
            if opf_dir:
                ncx_path = opf_dir + '/' + ncx_path

            if ncx_path in zf.namelist():
                try:
                    with zf.open(ncx_path) as f:
                        tree = ET.parse(f)
                    root = tree.getroot()
                    ns = {'ncx': 'http://www.daisy.org/z3986/2005/ncx/'}
                    for navpoint in root.findall('.//ncx:navPoint', ns):
                        label = navpoint.find('ncx:navLabel/ncx:text', ns)
                        content = navpoint.find('ncx:content', ns)
                        if label is not None and content is not None:
                            self._ncx_data.append({
                                'title': label.text or '',
                                'src': content.get('src', '')
                            })
                except Exception:
                    pass

    def _extract_content(self, zf: zipfile.ZipFile):
        self._content_files: Dict[str, str] = {}
        opf_dir = '/'.join(self._opf_path.split('/')[:-1])

        for spine_item in self._spine_items:
            href = spine_item.get('href', '')
            if href and spine_item.get('media_type', '').startswith('application/xhtml'):
                full_path = opf_dir + '/' + href if opf_dir else href
                if full_path in zf.namelist():
                    try:
                        with zf.open(full_path) as f:
                            html = f.read().decode('utf-8', errors='replace')
                        text = self._html_to_text(html)
                        self._content_files[full_path] = text
                    except Exception:
                        pass

    def _build_chapters(self) -> List[Chapter]:
        chapters = []

        if self._ncx_data:
            for item in self._ncx_data:
                chapters.append(Chapter(
                    title=item['title'],
                    content="",
                    start_pos=0, end_pos=0
                ))

        if self._content_files:
            position = 0
            for path, text in self._content_files.items():
                chapter_title = Path(path).stem
                chapters.append(Chapter(
                    title=chapter_title,
                    content=text,
                    start_pos=position,
                    end_pos=position + len(text)
                ))
                position += len(text) + 2

        if not chapters:
            chapters.append(Chapter(title="正文", content="", start_pos=0, end_pos=0))

        return chapters

    def _build_metadata(self, file_path: Path) -> BookMetadata:
        metadata = BookMetadata(
            title=file_path.stem,
            file_format=FileFormat.EPUB,
            file_size=file_path.stat().st_size,
            chapter_count=len(self._spine_items)
        )

        if self._opf_root is not None:
            dc_elements = {
                'title': 'title', 'creator': 'author',
                'publisher': 'publisher', 'identifier': 'identifier',
                'language': 'language', 'description': 'description',
                'rights': 'rights', 'date': 'publication_date'
            }

            for dc_name, attr_name in dc_elements.items():
                elements = self._opf_root.findall(f'.//{{http://purl.org/dc/elements/1.1/}}{dc_name}')
                if elements:
                    values = [e.text for e in elements if e.text]
                    if values:
                        if attr_name == 'author':
                            metadata.author = ', '.join(values)
                        else:
                            setattr(metadata, attr_name, values[0])

        return metadata

    def _html_to_text(self, html: str) -> str:
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL | re.IGNORECASE)
        html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL | re.IGNORECASE)

        for tag in ['p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'blockquote', 'pre', 'br', 'hr']:
            html = re.sub(f'</{tag}>', '\n', html, flags=re.IGNORECASE)
            html = re.sub(f'<{tag}[^>]*>', '\n', html, flags=re.IGNORECASE)

        html = re.sub(r'<[^>]+>', '', html)
        html = html.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"')

        html = re.sub(r'\n\s*\n\s*\n+', '\n\n', html)
        html = re.sub(r'[ \t]+', ' ', html)

        return html.strip()
