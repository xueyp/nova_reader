"""
Reading manager - navigation, bookmarks, position memory, search.
"""
import re
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Tuple
from datetime import datetime


@dataclass
class Bookmark:
    id: int = 0
    position: int = 0
    chapter_index: int = 0
    chapter_title: str = ""
    label: str = ""
    note: str = ""
    created_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()


@dataclass
class ReadingState:
    """Current reading state."""
    current_page: int = 0
    current_chapter: int = 0
    scroll_position: int = 0
    total_pages: int = 0
    total_chapters: int = 0
    auto_scroll: bool = False
    auto_scroll_speed: int = 50


class ReadingManager:
    """Manages reading navigation, bookmarks, position, and search."""

    def __init__(self):
        self.state = ReadingState()
        self.bookmarks: List[Bookmark] = []
        self._reading_positions: Dict[str, Dict] = {}
        self._chapter_titles: List[str] = []
        self._full_text: str = ""
        self._search_results: List[Tuple[int, int]] = []
        self._current_search_index: int = -1

    # Navigation
    def set_content(self, text: str, chapter_titles: List[str] = None):
        self._full_text = text
        if chapter_titles:
            self._chapter_titles = chapter_titles
        else:
            self._chapter_titles = [ch for ch in text.split('\n') if ch.strip() and len(ch) < 100][:100]

    def next_page(self, lines_per_page: int = 40):
        self.state.current_page += 1
        if self.state.current_page >= self.state.total_pages:
            self.state.current_page = max(0, self.state.total_pages - 1)

    def prev_page(self, lines_per_page: int = 40):
        self.state.current_page -= 1
        if self.state.current_page < 0:
            self.state.current_page = 0

    def scroll_down(self, lines: int = 1):
        self.state.scroll_position += lines

    def scroll_up(self, lines: int = 1):
        self.state.scroll_position = max(0, self.state.scroll_position - lines)

    def goto_line(self, line_number: int):
        self.state.scroll_position = max(0, line_number)

    def toggle_auto_scroll(self):
        self.state.auto_scroll = not self.state.auto_scroll
        return self.state.auto_scroll

    def set_auto_scroll_speed(self, speed: int):
        if 1 <= speed <= 100:
            self.state.auto_scroll_speed = speed

    # Chapter navigation
    def set_chapters(self, chapters: List[str]):
        self._chapter_titles = chapters
        self.state.total_chapters = len(chapters)

    def next_chapter(self):
        if self.state.current_chapter < self.state.total_chapters - 1:
            self.state.current_chapter += 1
            self.state.scroll_position = 0

    def prev_chapter(self):
        if self.state.current_chapter > 0:
            self.state.current_chapter -= 1
            self.state.scroll_position = 0

    def goto_chapter(self, chapter_index: int):
        if 0 <= chapter_index < self.state.total_chapters:
            self.state.current_chapter = chapter_index
            self.state.scroll_position = 0

    def get_chapter_list(self) -> List[Tuple[int, str]]:
        return [(i, title) for i, title in enumerate(self._chapter_titles)]

    # Bookmarks
    def add_bookmark(self, position: int, chapter_index: int = 0,
                    chapter_title: str = "", label: str = "", note: str = "") -> Bookmark:
        bookmark = Bookmark(
            id=len(self.bookmarks) + 1,
            position=position,
            chapter_index=chapter_index,
            chapter_title=chapter_title,
            label=label,
            note=note
        )
        self.bookmarks.append(bookmark)
        return bookmark

    def delete_bookmark(self, bookmark_id: int):
        self.bookmarks = [b for b in self.bookmarks if b.id != bookmark_id]

    def get_bookmarks(self) -> List[Bookmark]:
        return sorted(self.bookmarks, key=lambda b: b.position)

    def goto_bookmark(self, bookmark_id: int):
        for b in self.bookmarks:
            if b.id == bookmark_id:
                self.state.scroll_position = b.position
                break

    # Reading position
    def save_position(self, file_path: str):
        self._reading_positions[file_path] = {
            'page': self.state.current_page,
            'chapter': self.state.current_chapter,
            'scroll': self.state.scroll_position,
        }

    def restore_position(self, file_path: str) -> bool:
        if file_path in self._reading_positions:
            pos = self._reading_positions[file_path]
            self.state.current_page = pos['page']
            self.state.current_chapter = pos['chapter']
            self.state.scroll_position = pos['scroll']
            return True
        return False

    def get_saved_position(self, file_path: str) -> Optional[Dict]:
        return self._reading_positions.get(file_path)

    # Search
    def search(self, pattern: str, use_regex: bool = False,
              case_sensitive: bool = False) -> List[Tuple[int, int]]:
        self._search_results = []
        self._current_search_index = -1

        if not pattern:
            return []

        flags = 0 if case_sensitive else re.IGNORECASE

        try:
            if use_regex:
                for match in re.finditer(pattern, self._full_text, flags):
                    self._search_results.append((match.start(), match.end()))
            else:
                escaped = re.escape(pattern)
                for match in re.finditer(escaped, self._full_text, flags):
                    self._search_results.append((match.start(), match.end()))
        except re.error:
            return []

        return self._search_results

    def next_search_result(self) -> Optional[Tuple[int, int]]:
        if not self._search_results:
            return None
        self._current_search_index = (self._current_search_index + 1) % len(self._search_results)
        return self._search_results[self._current_search_index]

    def prev_search_result(self) -> Optional[Tuple[int, int]]:
        if not self._search_results:
            return None
        self._current_search_index = (self._current_search_index - 1) % len(self._search_results)
        return self._search_results[self._current_search_index]

    def replace(self, pattern: str, replacement: str, use_regex: bool = False,
               case_sensitive: bool = False, replace_all: bool = False) -> str:
        if not pattern:
            return self._full_text

        flags = 0 if case_sensitive else re.IGNORECASE

        try:
            if replace_all:
                if use_regex:
                    self._full_text = re.sub(pattern, replacement, self._full_text, flags=flags)
                else:
                    escaped = re.escape(pattern)
                    self._full_text = re.sub(escaped, replacement, self._full_text, flags=flags)
            else:
                if use_regex:
                    self._full_text = re.sub(pattern, replacement, self._full_text, count=1, flags=flags)
                else:
                    escaped = re.escape(pattern)
                    self._full_text = re.sub(escaped, replacement, self._full_text, count=1, flags=flags)
        except re.error:
            pass

        return self._full_text

    def get_search_stats(self) -> Tuple[int, int]:
        return (len(self._search_results), self._current_search_index)
