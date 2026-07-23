#!/usr/bin/env python3
"""
Nova Reader - Main Application Controller
"""
import sys
import os
from pathlib import Path
from typing import Optional

from src.nova.logging_config import setup_logging, get_logger

logger = get_logger(__name__)


class ApplicationState:
    """Application state constants."""
    READING = "reading"
    EDITING = "editing"
    LIBRARY = "library"
    MEDIA = "media"


class Application:
    """Main application controller."""

    def __init__(self):
        self.current_state = ApplicationState.LIBRARY
        self.current_book = None
        self.logger = setup_logging()
        self._init_config_dir()

    def _init_config_dir(self):
        config_dir = Path.home() / ".nova-reader"
        config_dir.mkdir(parents=True, exist_ok=True)
        self.config_dir = config_dir

    def run(self):
        import tkinter as tk
        from src.ui.main_window import MainWindow

        root = tk.Tk()
        root.title("nova_reader")
        window = MainWindow(root)
        root.protocol("WM_DELETE_WINDOW", window.on_close)
        root.mainloop()
        return 0


def main():
    app = Application()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
