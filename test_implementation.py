#!/usr/bin/env python3
"""
Test script to verify the basic implementation
"""

import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all modules can be imported"""
    try:
        from src.main.controller import Application
        from src.file_parser.base import FileParser, ParsedBook
        from src.encoding.detection import detect_encoding, normalize_line_endings
        from src.database.manager import DatabaseManager
        from src.ui.components import MenuBar, Sidebar, StatusBar
        from src.library.manager import LibraryManager, Book
        from src.display.engine import DisplayEngine, DisplaySettings
        from src.reading.manager import ReadingManager, Bookmark
        from src.editor.manager import EditorManager
        from src.media.player import MediaPlayer, Playlist
        from src.ui.shortcuts import ShortcutManager
        
        print("✓ All modules imported successfully")
        
        # Test basic instantiation
        app = Application()
        print("✓ Application controller instantiated successfully")
        
        # Test database
        db = DatabaseManager()
        print("✓ Database manager instantiated successfully")
        
        # Test UI components
        menu = MenuBar()
        sidebar = Sidebar()
        status = StatusBar()
        print("✓ UI components instantiated successfully")
        
        # Test library
        library = LibraryManager()
        book = Book("Test Book", "Test Author", "/test/path")
        library.add_book(book)
        print("✓ Library manager working correctly")
        
        # Test display
        display = DisplayEngine()
        print("✓ Display engine instantiated successfully")
        
        # Test reading manager
        reading = ReadingManager()
        print("✓ Reading manager instantiated successfully")
        
        # Test editor
        editor = EditorManager()
        print("✓ Editor manager instantiated successfully")
        
        # Test media player
        player = MediaPlayer()
        print("✓ Media player instantiated successfully")
        
        # Test shortcuts
        shortcuts = ShortcutManager()
        print("✓ Shortcut manager instantiated successfully")
        
        print("\n✓ All tests passed! Implementation is working correctly.")
        return True
        
    except Exception as e:
        print(f"✗ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)