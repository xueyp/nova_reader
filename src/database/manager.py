"""
Database manager module for Nova Reader.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Any, Dict
from contextlib import contextmanager

from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime,
    Boolean, ForeignKey, Float
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session, relationship


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, default='')
    author = Column(String(200), default='Unknown')
    file_path = Column(String(1000), nullable=False, unique=True, index=True)
    file_format = Column(String(50), default='')
    file_size = Column(Integer, default=0)
    cover_path = Column(String(1000), default='')
    category = Column(String(100), default='')
    tags = Column(String(500), default='')
    description = Column(Text, default='')
    last_position = Column(Integer, default=0)
    last_chapter = Column(Integer, default=0)
    total_chapters = Column(Integer, default=0)
    word_count = Column(Integer, default=0)
    reading_progress = Column(Float, default=0.0)
    is_favorite = Column(Boolean, default=False)
    group_name = Column(String(200), default='Default')
    sort_order = Column(Integer, default=0)
    date_added = Column(DateTime, default=datetime.now)
    last_opened = Column(DateTime)

    bookmarks = relationship("Bookmark", back_populates="book", cascade="all, delete-orphan")
    reading_sessions = relationship("ReadingSession", back_populates="book", cascade="all, delete-orphan")


class Bookmark(Base):
    __tablename__ = 'bookmarks'

    id = Column(Integer, primary_key=True, autoincrement=True)
    book_id = Column(Integer, ForeignKey('books.id', ondelete='CASCADE'), nullable=False, index=True)
    position = Column(Integer, nullable=False)
    chapter_index = Column(Integer, default=0)
    chapter_title = Column(String(500), default='')
    label = Column(String(200), default='')
    note = Column(Text, default='')
    created_at = Column(DateTime, default=datetime.now)

    book = relationship("Book", back_populates="bookmarks")


class ReadingSession(Base):
    __tablename__ = 'reading_sessions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    book_id = Column(Integer, ForeignKey('books.id', ondelete='CASCADE'), nullable=False, index=True)
    start_time = Column(DateTime, default=datetime.now)
    end_time = Column(DateTime)
    duration_seconds = Column(Integer, default=0)
    start_position = Column(Integer, default=0)
    end_position = Column(Integer, default=0)

    book = relationship("Book", back_populates="reading_sessions")


class Playlist(Base):
    __tablename__ = 'playlists'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, default='')
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    is_default = Column(Boolean, default=False)

    tracks = relationship("PlaylistTrack", back_populates="playlist", cascade="all, delete-orphan",
                         order_by="PlaylistTrack.track_order")


class PlaylistTrack(Base):
    __tablename__ = 'playlist_tracks'

    id = Column(Integer, primary_key=True, autoincrement=True)
    playlist_id = Column(Integer, ForeignKey('playlists.id', ondelete='CASCADE'), nullable=False, index=True)
    file_path = Column(String(1000), nullable=False)
    title = Column(String(500), default='')
    artist = Column(String(200), default='')
    album = Column(String(200), default='')
    duration = Column(Float, default=0.0)
    track_order = Column(Integer, default=0)
    added_at = Column(DateTime, default=datetime.now)

    playlist = relationship("Playlist", back_populates="tracks")


class RecentFile(Base):
    __tablename__ = 'recent_files'

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_path = Column(String(1000), nullable=False, unique=True, index=True)
    title = Column(String(500), default='')
    opened_at = Column(DateTime, default=datetime.now, index=True)
    position = Column(Integer, default=0)


class Setting(Base):
    __tablename__ = 'settings'

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(200), nullable=False, unique=True, index=True)
    value = Column(Text, default='')
    category = Column(String(100), default='general')
    description = Column(Text, default='')
    updated_at = Column(DateTime, default=datetime.now)


class BookshelfGroup(Base):
    __tablename__ = 'bookshelf_groups'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, unique=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.now)


class DatabaseManager:
    """Database manager for application data."""

    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_dir = Path.home() / ".nova-reader"
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / "nova.db")

        self.engine = create_engine(
            f"sqlite:///{db_path}",
            connect_args={"check_same_thread": False},
            echo=False
        )
        self.SessionLocal = sessionmaker(bind=self.engine)

        with self.engine.connect() as conn:
            from sqlalchemy import text
            conn.execute(text("PRAGMA journal_mode=WAL"))

    def init_db(self):
        """Create all tables."""
        Base.metadata.create_all(bind=self.engine)

    @contextmanager
    def get_session(self) -> Session:
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    # Book operations
    def add_book(self, title: str, file_path: str, **kwargs) -> Book:
        with self.get_session() as session:
            book = Book(title=title, file_path=file_path, **kwargs)
            session.add(book)
            session.flush()
            session.refresh(book)
            # Detach safely
            session.expunge(book)
            return book

    def get_book(self, file_path: str) -> Optional[Book]:
        with self.get_session() as session:
            result = session.query(Book).filter(Book.file_path == file_path).first()
            if result:
                session.expunge(result)
            return result

    def get_or_create_book(self, file_path: str) -> Book:
        with self.get_session() as session:
            book = session.query(Book).filter(Book.file_path == file_path).first()
            if book is None:
                book = Book(title=Path(file_path).stem, file_path=file_path)
                session.add(book)
                session.flush()
                session.refresh(book)
            session.expunge(book)
            return book

    def update_book(self, file_path: str, **kwargs):
        with self.get_session() as session:
            book = session.query(Book).filter(Book.file_path == file_path).first()
            if book:
                for key, value in kwargs.items():
                    if hasattr(book, key):
                        setattr(book, key, value)

    def get_all_books(self, sort_by: str = "title", group_name: str = None) -> List[Book]:
        with self.get_session() as session:
            query = session.query(Book)
            if group_name:
                query = query.filter(Book.group_name == group_name)
            if sort_by == "last_opened":
                query = query.order_by(Book.last_opened.desc())
            elif sort_by == "date_added":
                query = query.order_by(Book.date_added.desc())
            else:
                query = query.order_by(Book.title.asc())
            results = query.all()
            for r in results:
                session.expunge(r)
            return results

    def delete_book(self, file_path: str):
        with self.get_session() as session:
            session.query(Book).filter(Book.file_path == file_path).delete()

    def batch_delete_books(self, file_paths: List[str]):
        with self.get_session() as session:
            session.query(Book).filter(Book.file_path.in_(file_paths)).delete()

    def get_books_in_group(self, group_name: str) -> List[Book]:
        with self.get_session() as session:
            results = session.query(Book).filter(Book.group_name == group_name).all()
            for r in results:
                session.expunge(r)
            return results

    def move_books_to_group(self, file_paths: List[str], group_name: str):
        with self.get_session() as session:
            session.query(Book).filter(Book.file_path.in_(file_paths)).update(
                {"group_name": group_name}
            )

    # Bookmark operations
    def add_bookmark(self, book_id: int, position: int, chapter_index: int = 0,
                    chapter_title: str = "", label: str = "", note: str = "") -> Bookmark:
        with self.get_session() as session:
            bookmark = Bookmark(
                book_id=book_id, position=position,
                chapter_index=chapter_index, chapter_title=chapter_title,
                label=label, note=note
            )
            session.add(bookmark)
            session.flush()
            session.refresh(bookmark)
            session.expunge(bookmark)
            return bookmark

    def get_bookmarks(self, book_id: int) -> List[Bookmark]:
        with self.get_session() as session:
            results = session.query(Bookmark).filter(
                Bookmark.book_id == book_id
            ).order_by(Bookmark.position.asc()).all()
            for r in results:
                session.expunge(r)
            return results

    def delete_bookmark(self, bookmark_id: int):
        with self.get_session() as session:
            session.query(Bookmark).filter(Bookmark.id == bookmark_id).delete()

    # Reading position
    def save_reading_position(self, file_path: str, position: int, chapter_index: int = 0):
        with self.get_session() as session:
            book = session.query(Book).filter(Book.file_path == file_path).first()
            if not book:
                book = Book(title=Path(file_path).stem, file_path=file_path)
                session.add(book)
                session.flush()
            book.last_position = position
            book.last_chapter = chapter_index
            book.last_opened = datetime.now()

    def get_reading_position(self, file_path: str) -> Dict:
        book = self.get_book(file_path)
        if book:
            return {"position": book.last_position, "chapter": book.last_chapter}
        return {"position": 0, "chapter": 0}

    # Recent files
    def add_recent_file(self, file_path: str, title: str = "", position: int = 0):
        with self.get_session() as session:
            recent = session.query(RecentFile).filter(RecentFile.file_path == file_path).first()
            if recent:
                recent.opened_at = datetime.now()
                recent.position = position
                if title:
                    recent.title = title
            else:
                session.add(RecentFile(file_path=file_path, title=title, position=position))

    def get_recent_files(self, limit: int = 50) -> List[RecentFile]:
        with self.get_session() as session:
            results = session.query(RecentFile).order_by(
                RecentFile.opened_at.desc()
            ).limit(limit).all()
            for r in results:
                session.expunge(r)
            return results

    def trim_recent_files(self, max_count: int = 50):
        with self.get_session() as session:
            recent = session.query(RecentFile).order_by(RecentFile.opened_at.desc()).all()
            if len(recent) > max_count:
                for old in recent[max_count:]:
                    session.delete(old)

    # Playlist operations
    def create_playlist(self, name: str, description: str = "") -> Playlist:
        with self.get_session() as session:
            playlist = Playlist(name=name, description=description)
            session.add(playlist)
            session.flush()
            session.refresh(playlist)
            session.expunge(playlist)
            return playlist

    def get_playlists(self) -> List[Playlist]:
        with self.get_session() as session:
            results = session.query(Playlist).all()
            for r in results:
                session.expunge(r)
            return results

    def get_playlist(self, playlist_id: int) -> Optional[Playlist]:
        with self.get_session() as session:
            result = session.query(Playlist).get(playlist_id)
            if result:
                session.expunge(result)
            return result

    def delete_playlist(self, playlist_id: int):
        with self.get_session() as session:
            session.query(Playlist).filter(Playlist.id == playlist_id).delete()

    def add_track_to_playlist(self, playlist_id: int, file_path: str, title: str = "",
                             artist: str = "", album: str = "", duration: float = 0.0):
        with self.get_session() as session:
            playlist = session.query(Playlist).get(playlist_id)
            if not playlist:
                return None
            max_order = max((t.track_order for t in playlist.tracks), default=0)
            track = PlaylistTrack(
                playlist_id=playlist_id, file_path=file_path,
                title=title, artist=artist, album=album,
                duration=duration, track_order=max_order + 1
            )
            session.add(track)
            session.flush()
            return track

    def remove_track_from_playlist(self, playlist_id: int, track_id: int):
        with self.get_session() as session:
            session.query(PlaylistTrack).filter(
                PlaylistTrack.id == track_id,
                PlaylistTrack.playlist_id == playlist_id
            ).delete()

    def get_playlist_tracks(self, playlist_id: int) -> List[PlaylistTrack]:
        with self.get_session() as session:
            return session.query(PlaylistTrack).filter(
                PlaylistTrack.playlist_id == playlist_id
            ).order_by(PlaylistTrack.track_order.asc()).all()

    # Settings
    def set_setting(self, key: str, value: Any, category: str = "general", description: str = ""):
        with self.get_session() as session:
            json_value = json.dumps(value) if not isinstance(value, str) else value
            setting = session.query(Setting).filter(Setting.key == key).first()
            if setting:
                setting.value = json_value
                setting.category = category
                setting.description = description
                setting.updated_at = datetime.now()
            else:
                session.add(Setting(key=key, value=json_value, category=category, description=description))

    def get_setting(self, key: str, default: Any = None) -> Any:
        with self.get_session() as session:
            setting = session.query(Setting).filter(Setting.key == key).first()
            if setting:
                try:
                    return json.loads(setting.value)
                except (json.JSONDecodeError, TypeError):
                    return setting.value
            return default

    # Group operations
    def create_group(self, name: str) -> BookshelfGroup:
        with self.get_session() as session:
            group = BookshelfGroup(name=name)
            session.add(group)
            session.flush()
            session.refresh(group)
            session.expunge(group)
            return group

    def get_groups(self) -> List[BookshelfGroup]:
        with self.get_session() as session:
            results = session.query(BookshelfGroup).order_by(BookshelfGroup.sort_order.asc()).all()
            for r in results:
                session.expunge(r)
            return results

    def rename_group(self, old_name: str, new_name: str):
        with self.get_session() as session:
            group = session.query(BookshelfGroup).filter(BookshelfGroup.name == old_name).first()
            if group:
                group.name = new_name
            session.query(Book).filter(Book.group_name == old_name).update({"group_name": new_name})

    def delete_group(self, name: str):
        with self.get_session() as session:
            session.query(BookshelfGroup).filter(BookshelfGroup.name == name).delete()
            session.query(Book).filter(Book.group_name == name).update({"group_name": "Default"})


_db_manager: Optional[DatabaseManager] = None


def get_database() -> DatabaseManager:
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
        _db_manager.init_db()
    return _db_manager
