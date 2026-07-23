"""
Library manager - bookshelf organization, groups, metadata, recent files.
"""
import os
import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Tuple


@dataclass
class Book:
    title: str = ""
    author: str = "Unknown"
    file_path: str = ""
    file_format: str = ""
    file_size: int = 0
    cover_path: str = ""
    cover_data: str = ""
    category: str = ""
    tags: List[str] = field(default_factory=list)
    description: str = ""
    last_position: int = 0
    last_chapter: int = 0
    total_chapters: int = 0
    word_count: int = 0
    reading_progress: float = 0.0
    is_favorite: bool = False
    group_name: str = "Default"
    sort_order: int = 0
    date_added: str = ""
    last_opened: str = ""

    def __post_init__(self):
        if not self.date_added:
            self.date_added = datetime.now().isoformat()


class LibraryManager:
    """Manages bookshelf, groups, recent files, and metadata."""

    def __init__(self):
        self._books: Dict[str, Book] = {}
        self._groups: Dict[str, List[str]] = {"Default": []}
        self._recent_files: List[Dict] = []
        self._max_recent: int = 50
        self._sort_by: str = "title"
        self._sort_asc: bool = True

    # Group operations
    def create_group(self, name):
        if name not in self._groups:
            self._groups[name] = []

    def rename_group(self, old_name, new_name):
        if old_name in self._groups and new_name not in self._groups:
            self._groups[new_name] = self._groups.pop(old_name)
            for book in self._books.values():
                if book.group_name == old_name:
                    book.group_name = new_name

    def delete_group(self, name):
        if name in self._groups and name != "Default":
            for path in self._groups.pop(name, []):
                if path in self._books:
                    self._books[path].group_name = "Default"
            if name == "Default":
                self._groups["Default"] = []

    def get_groups(self):
        return list(self._groups.keys())

    # Book operations
    def add_book(self, book: Book):
        self._books[book.file_path] = book
        group = book.group_name or "Default"
        if group not in self._groups:
            self._groups[group] = []
        if book.file_path not in self._groups[group]:
            self._groups[group].append(book.file_path)

    def remove_book(self, file_path):
        book = self._books.pop(file_path, None)
        if book:
            group = book.group_name or "Default"
            if group in self._groups and file_path in self._groups[group]:
                self._groups[group].remove(file_path)

    def get_book(self, file_path):
        return self._books.get(file_path)

    def update_book(self, file_path, **kwargs):
        book = self._books.get(file_path)
        if book:
            for key, value in kwargs.items():
                if hasattr(book, key):
                    setattr(book, key, value)

    def get_books(self, group_name=None, sort_by=None, sort_asc=True):
        if group_name:
            paths = self._groups.get(group_name, [])
            books = [self._books[p] for p in paths if p in self._books]
        else:
            books = list(self._books.values())

        sort_key = sort_by or self._sort_by
        reverse = not sort_asc

        if sort_key == "title":
            books.sort(key=lambda b: b.title.lower(), reverse=reverse)
        elif sort_key == "author":
            books.sort(key=lambda b: b.author.lower(), reverse=reverse)
        elif sort_key == "date_added":
            books.sort(key=lambda b: b.date_added, reverse=reverse)
        elif sort_key == "last_opened":
            books.sort(key=lambda b: b.last_opened or "", reverse=reverse)
        elif sort_key == "file_size":
            books.sort(key=lambda b: b.file_size, reverse=reverse)
        elif sort_key == "progress":
            books.sort(key=lambda b: b.reading_progress, reverse=reverse)

        return books

    def move_books_to_group(self, file_paths, group_name):
        if group_name not in self._groups:
            self._groups[group_name] = []
        for path in file_paths:
            book = self._books.get(path)
            if book:
                old_group = book.group_name or "Default"
                if old_group in self._groups and path in self._groups[old_group]:
                    self._groups[old_group].remove(path)
                book.group_name = group_name
                if path not in self._groups[group_name]:
                    self._groups[group_name].append(path)

    def batch_delete(self, file_paths):
        for path in file_paths:
            self.remove_book(path)

    def get_book_count(self, group_name=None):
        if group_name:
            return len(self._groups.get(group_name, []))
        return len(self._books)

    # Recent files
    def add_recent(self, file_path, title="", position=0):
        self._recent_files = [r for r in self._recent_files if r["path"] != file_path]
        self._recent_files.insert(0, {
            "path": file_path,
            "title": title or Path(file_path).stem,
            "position": position,
            "opened_at": datetime.now().isoformat()
        })
        if len(self._recent_files) > self._max_recent:
            self._recent_files = self._recent_files[:self._max_recent]

    def get_recent_files(self, limit=None):
        return self._recent_files[:limit or self._max_recent]

    def set_max_recent(self, count):
        self._max_recent = max(1, count)
        if len(self._recent_files) > self._max_recent:
            self._recent_files = self._recent_files[:self._max_recent]

    def clear_recent(self):
        self._recent_files = []

    # Metadata
    def update_metadata(self, file_path, title=None, author=None, cover_path=None, tags=None, description=None):
        book = self._books.get(file_path)
        if book:
            if title:
                book.title = title
            if author:
                book.author = author
            if cover_path:
                book.cover_path = cover_path
            if tags is not None:
                book.tags = tags
            if description is not None:
                book.description = description

    # Reading position
    def save_position(self, file_path, position, chapter=0):
        book = self._books.get(file_path)
        if book:
            book.last_position = position
            book.last_chapter = chapter
            book.last_opened = datetime.now().isoformat()
            if book.total_chapters > 0:
                book.reading_progress = (chapter / book.total_chapters) * 100

    def get_position(self, file_path):
        book = self._books.get(file_path)
        if book:
            return {"position": book.last_position, "chapter": book.last_chapter}
        return {"position": 0, "chapter": 0}

    # Import
    def import_file(self, file_path):
        path = Path(file_path)
        if not path.exists():
            return None

        book = Book(
            title=path.stem,
            file_path=str(path.absolute()),
            file_format=path.suffix.lower().lstrip('.'),
            file_size=path.stat().st_size,
        )
        self.add_book(book)
        return book

    def scan_directory(self, directory, extensions=None, recursive=True):
        if extensions is None:
            extensions = {'.txt', '.epub', '.mobi', '.azw', '.azw3', '.prc',
                         '.rtf', '.doc', '.docx', '.pdf', '.pdb', '.umd'}

        found = []
        dir_path = Path(directory)
        if not dir_path.exists():
            return found

        pattern = '**/*' if recursive else '*'
        for fpath in dir_path.glob(pattern):
            if fpath.is_file() and fpath.suffix.lower() in extensions:
                found.append(str(fpath.absolute()))

        return found
