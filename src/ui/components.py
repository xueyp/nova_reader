"""
UI components - menus, sidebar, status bar, settings panels.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Callable, Any
from enum import Enum


class NotificationType:
    INFO = "info"
    SUCCESS = "success"
    WARNING = "warning"
    ERROR = "error"
    PROGRESS = "progress"


@dataclass
class Notification:
    id: int = 0
    type: str = NotificationType.INFO
    message: str = ""
    title: str = ""
    duration: int = 5000  # ms
    progress: int = 0  # for progress type
    dismissible: bool = True
    action: Optional[Callable] = None
    action_label: str = ""


class MenuBar:
    """Six-level menu system: File, Edit, View, Reading, Tools, Settings."""

    MENU_ITEMS = {
        "File": {
            "Open": {"shortcut": "Ctrl+O", "action": "open_file"},
            "Open Recent": {"submenu": True},
            "Close": {"shortcut": "Ctrl+W", "action": "close_file"},
            "sep1": None,
            "Save": {"shortcut": "Ctrl+S", "action": "save"},
            "Save As": {"shortcut": "Ctrl+Shift+S", "action": "save_as"},
            "sep2": None,
            "Import": {"action": "import_file"},
            "Export": {"action": "export_file"},
            "sep3": None,
            "Exit": {"shortcut": "Ctrl+Q", "action": "exit"},
        },
        "Edit": {
            "Undo": {"shortcut": "Ctrl+Z", "action": "undo"},
            "Redo": {"shortcut": "Ctrl+Y", "action": "redo"},
            "sep1": None,
            "Cut": {"shortcut": "Ctrl+X", "action": "cut"},
            "Copy": {"shortcut": "Ctrl+C", "action": "copy"},
            "Paste": {"shortcut": "Ctrl+V", "action": "paste"},
            "Delete": {"shortcut": "Del", "action": "delete"},
            "sep2": None,
            "Select All": {"shortcut": "Ctrl+A", "action": "select_all"},
            "sep3": None,
            "Find": {"shortcut": "Ctrl+F", "action": "find"},
            "Replace": {"shortcut": "Ctrl+H", "action": "replace"},
            "sep4": None,
            "Toggle Edit Mode": {"shortcut": "Ctrl+E", "action": "toggle_edit"},
            "Auto Format": {"shortcut": "Ctrl+Shift+F", "action": "auto_format"},
        },
        "View": {
            "Toggle Sidebar": {"shortcut": "Ctrl+Shift+B", "action": "toggle_sidebar"},
            "Toggle Status Bar": {"action": "toggle_statusbar"},
            "sep1": None,
            "Fullscreen": {"shortcut": "F11", "action": "fullscreen"},
            "Always on Top": {"shortcut": "Ctrl+Shift+T", "action": "always_on_top"},
            "sep2": None,
            "Zoom In": {"shortcut": "Ctrl++", "action": "zoom_in"},
            "Zoom Out": {"shortcut": "Ctrl+-", "action": "zoom_out"},
            "Reset Zoom": {"shortcut": "Ctrl+0", "action": "reset_zoom"},
            "sep3": None,
            "Theme Selector": {"action": "theme_selector"},
            "Waterline Settings": {"action": "waterline_settings"},
        },
        "Reading": {
            "Next Page": {"shortcut": "PageDown", "action": "next_page"},
            "Previous Page": {"shortcut": "PageUp", "action": "prev_page"},
            "sep1": None,
            "Toggle Auto Scroll": {"shortcut": "Enter", "action": "auto_scroll"},
            "Auto Scroll Speed": {"submenu": True},
            "sep2": None,
            "Go to Line": {"shortcut": "Ctrl+G", "action": "goto_line"},
            "Go to Chapter": {"shortcut": "Ctrl+Shift+G", "action": "goto_chapter"},
            "sep3": None,
            "Add Bookmark": {"shortcut": "Ctrl+D", "action": "add_bookmark"},
            "Show Bookmarks": {"action": "show_bookmarks"},
            "sep4": None,
            "Font Size +": {"shortcut": "Ctrl+=", "action": "font_inc"},
            "Font Size -": {"shortcut": "Ctrl+-", "action": "font_dec"},
            "Toggle Bold": {"shortcut": "Ctrl+B", "action": "toggle_bold"},
            "Toggle Waterline": {"shortcut": "Ctrl+L", "action": "toggle_waterline"},
            "S/T Chinese": {"shortcut": "Ctrl+T", "action": "toggle_traditional"},
        },
        "Tools": {
            "Media Player": {"shortcut": "Ctrl+Shift+P", "action": "toggle_media"},
            "Play/Pause": {"shortcut": "Ctrl+P", "action": "play_pause"},
            "Next Track": {"shortcut": "Ctrl+Right", "action": "next_track"},
            "Previous Track": {"shortcut": "Ctrl+Left", "action": "prev_track"},
            "sep1": None,
            "Library Manager": {"action": "show_library"},
            "Statistics": {"action": "show_stats"},
            "sep2": None,
            "Encoding Selector": {"action": "encoding_selector"},
        },
        "Settings": {
            "Preferences": {"shortcut": "Ctrl+,", "action": "open_settings"},
            "sep1": None,
            "Shortcuts": {"action": "shortcut_settings"},
            "sep2": None,
            "About": {"action": "show_about"},
            "Help": {"shortcut": "F1", "action": "show_help"},
        },
    }


class Sidebar:
    """Bookshelf sidebar with groups and book list."""

    def __init__(self):
        self.visible = True
        self.width = 250
        self.min_width = 180
        self.max_width = 400
        self.current_tab = "bookshelf"

    def toggle(self):
        self.visible = not self.visible

    def resize(self, delta):
        self.width = max(self.min_width, min(self.max_width, self.width + delta))


class StatusBar:
    """Status bar showing file info, position, encoding."""

    def __init__(self):
        self.visible = True
        self._file_info = ""
        self._position_info = ""
        self._encoding_info = ""
        self._progress = 0
        self._message = ""

    def set_file_info(self, file_path, file_size, file_format):
        import os
        size_str = f"{file_size / 1024:.1f}KB" if file_size < 1024 * 1024 else f"{file_size / (1024*1024):.1f}MB"
        self._file_info = f"{os.path.basename(file_path)} | {size_str} | {file_format}"

    def set_position(self, page, total_pages, position, chapter=0, total_chapters=0):
        info = f"Page {page + 1}/{total_pages}"
        if total_chapters > 0:
            info += f" | Chapter {chapter + 1}/{total_chapters}"
        self._position_info = info
        if total_pages > 0:
            self._progress = int((page + 1) / total_pages * 100)

    def set_encoding(self, encoding, confidence=0.0):
        conf_str = f" ({confidence:.0%})" if confidence > 0 else ""
        self._encoding_info = f"Encoding: {encoding}{conf_str}"

    def set_message(self, message):
        self._message = message

    def get_info(self):
        return {
            "file": self._file_info,
            "position": self._position_info,
            "encoding": self._encoding_info,
            "progress": self._progress,
            "message": self._message,
        }


class SettingsPanel:
    """Tabbed settings dialog with live preview."""

    TABS = [
        ("General", "general_settings"),
        ("Display", "display_settings"),
        ("Reading", "reading_settings"),
        ("Editor", "editor_settings"),
        ("Media", "media_settings"),
        ("Shortcuts", "shortcut_settings"),
        ("About", "about_panel"),
    ]

    def __init__(self):
        self.visible = False
        self.current_tab = 0
        self._on_setting_changed = None

    def show(self):
        self.visible = True

    def hide(self):
        self.visible = False

    def set_callback(self, callback):
        self._on_setting_changed = callback

    def notify_change(self, section, key, value):
        if self._on_setting_changed:
            self._on_setting_changed(section, key, value)


class NotificationManager:
    """Manages application notifications (5 types)."""

    def __init__(self):
        self._notifications: List[Notification] = []
        self._counter = 0

    def show(self, type, message, title="", duration=5000, action=None, action_label=""):
        self._counter += 1
        notif = Notification(
            id=self._counter,
            type=type,
            message=message,
            title=title,
            duration=duration,
            action=action,
            action_label=action_label
        )
        self._notifications.append(notif)
        return notif

    def info(self, message, title="Info"):
        return self.show(NotificationType.INFO, message, title)

    def success(self, message, title="Success"):
        return self.show(NotificationType.SUCCESS, message, title, duration=3000)

    def warning(self, message, title="Warning"):
        return self.show(NotificationType.WARNING, message, title, duration=5000)

    def error(self, message, title="Error"):
        return self.show(NotificationType.ERROR, message, title, duration=0)

    def progress(self, message, title="Progress"):
        return self.show(NotificationType.PROGRESS, message, title, duration=0)

    def dismiss(self, notif_id):
        self._notifications = [n for n in self._notifications if n.id != notif_id]

    def get_active(self):
        return list(self._notifications)

    def clear(self):
        self._notifications.clear()


class MainWindowConfig:
    """Main window layout configuration."""

    def __init__(self):
        self.title = "Novel Reader"
        self.width = 1200
        self.height = 800
        self.min_width = 800
        self.min_height = 600
        self.show_menu_bar = True
        self.show_toolbar = True
        self.show_sidebar = True
        self.show_status_bar = True
        self.sidebar_width = 250
        self.always_on_top = False
        self.fullscreen = False
