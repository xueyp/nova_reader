"""
Database models and management for Nova Reader.
"""
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, List
from contextlib import contextmanager

from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime, 
    Boolean, ForeignKey, Index, UniqueConstraint, event
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session, relationship
from sqlalchemy.pool import StaticPool

Base = declarative_base()


class Book(Base):
    """Book model - represents a book in the library."""
    __tablename__ = 'books'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, default='')
    author = Column(String(200), nullable=True)
    file_path = Column(String(1000), nullable=False, unique=True)
    file_format = Column(String(50), nullable=True)
    file_size = Column(Integer, nullable=True)
    cover_path = Column(String(1000), nullable=True)
    cover_data = Column(Text, nullable=True)  # Base64 encoded
    category = Column(String(100), nullable=True)
    tags = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    last_position = Column(Integer, nullable=True, default=0)
    last_chapter = Column(Integer, nullable=True, default=0)
    total_chapters = Column(Integer, nullable=True, default=0)
    word_count = Column(Integer, nullable=True, default=0)
    reading_progress = Column(Integer, nullable=True, default=0)  # percentage 0-100
    is_favorite = Column(Boolean, nullable=True, default=False)
    date_added = Column(DateTime, nullable=True, default=datetime.now)
    date_modified = Column(DateTime, nullable=True, default=datetime.now, onupdate=datetime.now)
    last_opened = Column(DateTime, nullable=True)
    
    # Relationships
    bookmarks = relationship("Bookmark", back_populates="book", cascade="all, delete-orphan")
    reading_sessions = relationship("ReadingSession", back_populates="book", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_books_file_path', 'file_path'),
        Index('idx_books_last_opened', 'last_opened'),
        Index('idx_books_category', 'category'),
    )
    
    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', author='{self.author}')>"


class Bookmark(Base):
    """Bookmark model - user bookmarks within books."""
    __tablename__ = 'bookmarks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    book_id = Column(Integer, ForeignKey('books.id', ondelete='CASCADE'), nullable=False)
    position = Column(Integer, nullable=False)  # character position
    chapter_index = Column(Integer, nullable=True)
    label = Column(String(200), nullable=True)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=True, default=datetime.now)
    
    # Relationship
    book = relationship("Book", back_populates="bookmarks")
    
    __table_args__ = (
        Index('idx_bookmarks_book_id', 'book_id'),
        Index('idx_bookmarks_position', 'position'),
    )
    
    def __repr__(self):
        return f"<Bookmark(id={self.id}, book_id={self.book_id}, position={self.position})>"


class ReadingSession(Base):
    """Reading session model - tracks reading history."""
    __tablename__ = 'reading_sessions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    book_id = Column(Integer, ForeignKey('books.id', ondelete='CASCADE'), nullable=False)
    start_time = Column(DateTime, nullable=True, default=datetime.now)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, nullable=True, default=0)
    start_position = Column(Integer, nullable=True, default=0)
    end_position = Column(Integer, nullable=True, default=0)
    pages_read = Column(Integer, nullable=True, default=0)
    
    # Relationship
    book = relationship("Book", back_populates="reading_sessions")
    
    __table_args__ = (
        Index('idx_reading_sessions_book_id', 'book_id'),
        Index('idx_reading_sessions_start_time', 'start_time'),
    )
    
    def __repr__(self):
        return f"<ReadingSession(id={self.id}, book_id={self.book_id}, duration={self.duration_seconds}s)>"


class Playlist(Base):
    """Playlist model for media player."""
    __tablename__ = 'playlists'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=True, default=datetime.now)
    updated_at = Column(DateTime, nullable=True, default=datetime.now, onupdate=datetime.now)
    is_default = Column(Boolean, nullable=True, default=False)
    
    # Relationships
    tracks = relationship("PlaylistTrack", back_populates="playlist", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Playlist(id={self.id}, name='{self.name}')>"


class PlaylistTrack(Base):
    """Track in a playlist."""
    __tablename__ = 'playlist_tracks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    playlist_id = Column(Integer, ForeignKey('playlists.id', ondelete='CASCADE'), nullable=False)
    file_path = Column(String(1000), nullable=False)
    title = Column(String(500), nullable=True)
    artist = Column(String(200), nullable=True)
    album = Column(String(200), nullable=True)
    duration = Column(Integer, nullable=True)  # seconds
    position = Column(Integer, nullable=True, default=0)
    added_at = Column(DateTime, nullable=True, default=datetime.now)
    
    # Relationship
    playlist = relationship("Playlist", back_populates="tracks")
    
    __table_args__ = (
        Index('idx_playlist_tracks_playlist_id', 'playlist_id'),
        Index('idx_playlist_tracks_position', 'position'),
        UniqueConstraint('playlist_id', 'file_path', name='uq_playlist_track'),
    )
    
    def __repr__(self):
        return f"<PlaylistTrack(id={self.id}, playlist_id={self.playlist_id}, title='{self.title}')>"


class Setting(Base):
    """Application settings key-value store."""
    __tablename__ = 'settings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(200), nullable=False, unique=True)
    value = Column(Text, nullable=True)
    category = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    updated_at = Column(DateTime, nullable=True, default=datetime.now, onupdate=datetime.now)
    
    __table_args__ = (
        Index('idx_settings_key', 'key'),
        Index('idx_settings_category', 'category'),
    )
    
    def __repr__(self):
        return f"<Setting(key='{self.key}', value='{self.value}')>"


class RecentFile(Base):
    """Recent files tracking."""
    __tablename__ = 'recent_files'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    file_path = Column(String(1000), nullable=False, unique=True)
    title = Column(String(500), nullable=True)
    opened_at = Column(DateTime, nullable=True, default=datetime.now)
    position = Column(Integer, nullable=True, default=0)
    
    __table_args__ = (
        Index('idx_recent_files_opened_at', 'opened_at'),
    )
    
    def __repr__(self):
        return f"<RecentFile(file_path='{self.file_path}', opened_at={self.opened_at})>"


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            db_dir = Path.home() / ".nova-reader"
            db_dir.mkdir(parents=True, exist_ok=True)
            db_path = str(db_dir / "nova.db")
        
        self.db_path = db_path
        self.engine = create_engine(
            f"sqlite:///{db_path}",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
            echo=False
        )
        self.SessionLocal = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        
        # Enable WAL mode for better concurrency
        with self.engine.connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("PRAGMA cache_size=10000")
            conn.execute("PRAGMA temp_store=MEMORY")
    
    def init_db(self):
        """Initialize database - create all tables."""
        Base.metadata.create_all(bind=self.engine)
        self._run_migrations()
    
    def _run_migrations(self):
        """Run database migrations."""
        with self.get_session() as session:
            # Check current schema version
            from sqlalchemy import inspect
            inspector = inspect(self.engine)
            
            # Add any missing columns (simple migration approach)
            if 'reading_progress' not in [c['name'] for c in inspector.get_columns('books')]:
                with self.engine.connect() as conn:
                    conn.execute("ALTER TABLE books ADD COLUMN reading_progress INTEGER DEFAULT 0")
            
            if 'word_count' not in [c['name'] for c in inspector.get_columns('books')]:
                with self.engine.connect() as conn:
                    conn.execute("ALTER TABLE books ADD COLUMN word_count INTEGER DEFAULT 0")
            
            if 'total_chapters' not in [c['name'] for c in inspector.get_columns('books')]:
                with self.engine.connect() as conn:
                    conn.execute("ALTER TABLE books ADD COLUMN total_chapters INTEGER DEFAULT 0")
            
            if 'last_chapter' not in [c['name'] for c in inspector.get_columns('books')]:
                with self.engine.connect() as conn:
                    conn.execute("ALTER TABLE books ADD COLUMN last_chapter INTEGER DEFAULT 0")
            
            session.commit()
    
    @contextmanager
    def get_session(self) -> Session:
        """Get a database session."""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_or_create_book(self, file_path: str) -> Book:
        """Get existing book or create new one."""
        with self.get_session() as session:
            book = session.query(Book).filter(Book.file_path == file_path).first()
            if book is None:
                book = Book(file_path=file_path)
                session.add(book)
                session.flush()
            return book
    
    def add_recent_file(self, file_path: str, title: str = "", position: int = 0):
        """Add or update a recent file entry."""
        with self.get_session() as session:
            recent = session.query(RecentFile).filter(RecentFile.file_path == file_path).first()
            if recent:
                recent.opened_at = datetime.now()
                recent.position = position
                if title:
                    recent.title = title
            else:
                recent = RecentFile(file_path=file_path, title=title, position=position)
                session.add(recent)
            
            # Limit recent files to configured max
            config_manager = __import__('nova.config', fromlist=['get_config_manager']).get_config_manager()
            max_recent = config_manager.get().library.max_recent_files
            
            recent_files = session.query(RecentFile).order_by(RecentFile.opened_at.desc()).all()
            if len(recent_files) > max_recent:
                for old in recent_files[max_recent:]:
                    session.delete(old)
    
    def get_recent_files(self, limit: int = 50) -> List[RecentFile]:
        """Get recent files."""
        with self.get_session() as session:
            return session.query(RecentFile).order_by(RecentFile.opened_at.desc()).limit(limit).all()
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a setting value."""
        with self.get_session() as session:
            setting = session.query(Setting).filter(Setting.key == key).first()
            if setting:
                try:
                    return json.loads(setting.value)
                except (json.JSONDecodeError, TypeError):
                    return setting.value
            return default
    
    def set_setting(self, key: str, value: Any, category: str = "general", description: str = ""):
        """Set a setting value."""
        import json
        with self.get_session() as session:
            setting = session.query(Setting).filter(Setting.key == key).first()
            if setting:
                setting.value = json.dumps(value) if not isinstance(value, str) else value
                setting.category = category
                setting.description = description
                setting.updated_at = datetime.now()
            else:
                setting = Setting(
                    key=key,
                    value=json.dumps(value) if not isinstance(value, str) else value,
                    category=category,
                    description=description
                )
                session.add(setting)


# Global database manager instance
_db_manager: Optional[DatabaseManager] = None


def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
        _db_manager.init_db()
    return _db_manager


def init_database(db_path: Optional[str] = None) -> DatabaseManager:
    """Initialize the database."""
    global _db_manager
    _db_manager = DatabaseManager(db_path)
    _db_manager.init_db()
    return _db_manager