"""
Shortcut manager - keyboard shortcut configuration and conflict detection.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Set
from collections import defaultdict


@dataclass
class ShortcutBinding:
    command: str
    keys: str
    description: str = ""
    category: str = "general"
    is_global: bool = False


DEFAULT_SHORTCUTS: Dict[str, ShortcutBinding] = {
    # Navigation
    "next_page": ShortcutBinding("next_page", "PageDown", "下一页", "navigation"),
    "prev_page": ShortcutBinding("prev_page", "PageUp", "上一页", "navigation"),
    "scroll_down": ShortcutBinding("scroll_down", "Down", "向下滚动一行", "navigation"),
    "scroll_up": ShortcutBinding("scroll_up", "Up", "向上滚动一行", "navigation"),
    "page_flip": ShortcutBinding("page_flip", "Space", "翻页", "navigation"),
    "auto_scroll_toggle": ShortcutBinding("auto_scroll_toggle", "Enter", "自动卷屏", "navigation"),
    "goto_line": ShortcutBinding("goto_line", "Ctrl+G", "跳转到行", "navigation"),
    "goto_chapter": ShortcutBinding("goto_chapter", "Ctrl+Shift+G", "跳转到章节", "navigation"),

    # Reading / Display
    "fullscreen": ShortcutBinding("fullscreen", "F11", "全屏", "display"),
    "exit_fullscreen": ShortcutBinding("exit_fullscreen", "Escape", "退出全屏", "display"),
    "increase_font": ShortcutBinding("increase_font", "Ctrl+Plus", "增大字体", "display"),
    "decrease_font": ShortcutBinding("decrease_font", "Ctrl+Minus", "减小字体", "display"),
    "reset_font": ShortcutBinding("reset_font", "Ctrl+0", "重置字体", "display"),
    "toggle_bold": ShortcutBinding("toggle_bold", "Ctrl+B", "加粗切换", "display"),
    "toggle_waterline": ShortcutBinding("toggle_waterline", "Ctrl+L", "水线切换", "display"),
    "toggle_traditional": ShortcutBinding("toggle_traditional", "Ctrl+T", "简繁切换", "display"),
    "always_on_top": ShortcutBinding("always_on_top", "Ctrl+Shift+T", "窗口置顶", "display"),
    "boss_key": ShortcutBinding("boss_key", "F12", "老板键", "display"),

    # Editing
    "toggle_edit_mode": ShortcutBinding("toggle_edit_mode", "Ctrl+E", "编辑模式切换", "editing"),
    "select_all": ShortcutBinding("select_all", "Ctrl+A", "全选", "editing"),
    "copy": ShortcutBinding("copy", "Ctrl+C", "复制", "editing"),
    "paste": ShortcutBinding("paste", "Ctrl+V", "粘贴", "editing"),
    "cut": ShortcutBinding("cut", "Ctrl+X", "剪切", "editing"),
    "find": ShortcutBinding("find", "Ctrl+F", "查找", "editing"),
    "replace": ShortcutBinding("replace", "Ctrl+H", "替换", "editing"),
    "undo": ShortcutBinding("undo", "Ctrl+Z", "撤销", "editing"),
    "redo": ShortcutBinding("redo", "Ctrl+Y", "重做", "editing"),
    "save": ShortcutBinding("save", "Ctrl+S", "保存", "editing"),
    "auto_format": ShortcutBinding("auto_format", "Ctrl+Shift+F", "自动格式化", "editing"),

    # Library
    "open_file": ShortcutBinding("open_file", "Ctrl+O", "打开文件", "library"),
    "refresh_library": ShortcutBinding("refresh_library", "F5", "刷新", "library"),
    "new_group": ShortcutBinding("new_group", "Ctrl+Shift+N", "新建分组", "library"),

    # Media
    "play_pause": ShortcutBinding("play_pause", "Ctrl+P", "播放/暂停", "media"),
    "next_track": ShortcutBinding("next_track", "Ctrl+Right", "下一首", "media"),
    "prev_track": ShortcutBinding("prev_track", "Ctrl+Left", "上一首", "media"),
    "volume_up": ShortcutBinding("volume_up", "Ctrl+Up", "音量+", "media"),
    "volume_down": ShortcutBinding("volume_down", "Ctrl+Down", "音量-", "media"),
    "mute": ShortcutBinding("mute", "Ctrl+M", "静音", "media"),
    "open_player": ShortcutBinding("open_player", "Ctrl+Shift+P", "播放器", "media"),

    # UI
    "toggle_sidebar": ShortcutBinding("toggle_sidebar", "Ctrl+Shift+S", "侧边栏", "ui"),
    "settings": ShortcutBinding("settings", "Ctrl+,", "设置", "ui"),
    "help": ShortcutBinding("help", "F1", "帮助", "ui"),
}


class ShortcutManager:
    """Manages keyboard shortcut bindings and customization."""

    def __init__(self):
        self._bindings: Dict[str, ShortcutBinding] = {}
        self._command_map: Dict[str, str] = {}  # keys -> command
        self._handlers: Dict[str, List[Callable]] = defaultdict(list)

        self.reset_to_defaults()

    def reset_to_defaults(self):
        self._bindings = {k: ShortcutBinding(v.command, v.keys, v.description, v.category, v.is_global)
                         for k, v in DEFAULT_SHORTCUTS.items()}
        self._rebuild_command_map()

    def _rebuild_command_map(self):
        self._command_map = {}
        for name, binding in self._bindings.items():
            self._command_map[binding.keys.lower()] = name

    def get_binding(self, command):
        return self._bindings.get(command)

    def get_all_bindings(self):
        return dict(self._bindings)

    def get_bindings_by_category(self, category=None):
        if category:
            return {k: v for k, v in self._bindings.items() if v.category == category}
        return dict(self._bindings)

    def get_categories(self):
        cats = set()
        for v in self._bindings.values():
            cats.add(v.category)
        return sorted(cats)

    def rebind(self, command, new_keys):
        if command not in self._bindings:
            return False

        normalized = new_keys.strip().lower()
        if not normalized:
            return False

        # Check for conflicts
        conflict = self.find_conflict(normalized)
        if conflict and conflict != command:
            return False

        old_keys = self._bindings[command].keys.lower()
        if old_keys in self._command_map:
            del self._command_map[old_keys]

        self._bindings[command].keys = new_keys
        self._command_map[normalized] = command
        return True

    def find_conflict(self, keys):
        normalized = keys.lower()
        return self._command_map.get(normalized)

    def handle_key(self, keys, modifiers=None):
        combo = keys.strip().lower()
        if modifiers:
            parts = []
            if modifiers.get("ctrl"):
                parts.append("ctrl+")
            if modifiers.get("shift"):
                parts.append("shift+")
            if modifiers.get("alt"):
                parts.append("alt+")
            combo = "".join(parts) + combo

        command = self._command_map.get(combo)
        if command and command in self._handlers:
            for handler in self._handlers[command]:
                handler()
            return True
        return False

    def register_handler(self, command, handler):
        self._handlers[command].append(handler)

    def unregister_handler(self, command, handler):
        if command in self._handlers and handler in self._handlers[command]:
            self._handlers[command].remove(handler)

    def get_command_from_keys(self, keys):
        return self._command_map.get(keys.lower())

    def export_bindings(self):
        return {k: v.keys for k, v in self._bindings.items()}

    def import_bindings(self, data):
        for command, keys in data.items():
            if command in self._bindings:
                self.rebind(command, keys)
