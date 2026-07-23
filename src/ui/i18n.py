"""
Internationalization support for Nova Reader.
"""
import json
import os
from pathlib import Path
from typing import Dict


def _default_locale() -> str:
    import locale
    try:
        lang = locale.getdefaultlocale()[0]
        if lang and lang.startswith("zh"):
            return "zh_CN"
    except (ValueError, TypeError):
        pass
    return "en_US"


LOCALE_DIR = Path.home() / ".nova-reader"
LOCALE_FILE = LOCALE_DIR / "locale.json"


def _load_user_locale() -> str:
    try:
        if LOCALE_FILE.exists():
            data = json.loads(LOCALE_FILE.read_text(encoding="utf-8"))
            return data.get("locale", _default_locale())
    except (json.JSONDecodeError, OSError):
        pass
    return _default_locale()


def _save_user_locale(code: str):
    LOCALE_DIR.mkdir(parents=True, exist_ok=True)
    LOCALE_FILE.write_text(json.dumps({"locale": code}, indent=2), encoding="utf-8")


# ── Translations ───────────────────────────────────────────────

TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en_US": {
        # Menu
        "_menu_file": "File",
        "_menu_open": "Open",
        "_menu_open_recent": "Open Recent",
        "_menu_close": "Close",
        "_menu_remove": "Remove",
        "_menu_exit": "Exit",
        "_menu_edit": "Edit",
        "_menu_undo": "Undo",
        "_menu_redo": "Redo",
        "_menu_cut": "Cut",
        "_menu_copy": "Copy",
        "_menu_paste": "Paste",
        "_menu_find": "Find",
        "_menu_find_next": "Find Next",
        "_menu_replace": "Replace",
        "_menu_toggle_edit": "Toggle Edit Mode",
        "_menu_view": "View",
        "_menu_toggle_sidebar": "Toggle Sidebar",
        "_menu_fullscreen": "Fullscreen",
        "_menu_always_on_top": "Always on Top",
        "_menu_theme": "Theme Selector",
        "_menu_reading": "Reading",
        "_menu_next_page": "Next Page",
        "_menu_prev_page": "Previous Page",
        "_menu_toggle_autoscroll": "Toggle Auto Scroll",
        "_menu_go_line": "Go to Line",
        "_menu_add_bookmark": "Add Bookmark",
        "_menu_show_bookmarks": "Show Bookmarks",
        "_menu_tools": "Tools",
        "_menu_media_player": "Media Player",
        "_menu_library_manager": "Library Manager",
        "_menu_encoding": "Encoding Selector",
        "_menu_settings": "Settings",
        "_menu_preferences": "Preferences",
        "_menu_shortcuts": "Shortcuts",
        "_menu_about": "About",

        # Toolbar
        "_tb_open": "Open",
        "_tb_edit": "Edit",
        "_tb_find": "Find",
        "_tb_bookmark": "Bookmark",
        "_tb_themes": "Themes",
        "_tb_font": "Font",
        "_tb_media": "Media",

        # Tabs
        "_tab_reader": "Reader",
        "_tab_editor": "Editor",
        "_tab_media": "Media",
        "_tab_bookshelf": "Bookshelf",
        "_tab_toc": "TOC",
        "_tab_bookmarks": "Bookmarks",

        # Sidebar
        "_sidebar_groups": "Groups:",
        "_sidebar_title_col": "Title",
        "_sidebar_author_col": "Author",
        "_bm_col_name": "Bookmark",
        "_toc_heading_title": "Table of Contents",

        # Status bar
        "_status_no_file": "No file open",
        "_status_enc": "ENC",
        "_status_words": "Words",
        "_status_page": "Page",

        # Media
        "_media_no_track": "No track playing",
        "_media_vol": "Vol:",
        "_media_mode": "Mode:",
        "_media_eq": "Equalizer",
        "_media_sequential": "Sequential",
        "_media_repeat_one": "Repeat One",
        "_media_shuffle": "Shuffle",
        "_media_repeat_all": "Repeat All",
        "_media_pause": "Pause",

        # Dialogs
        "_dialog_open_title": "Open File",
        "_dialog_open_types_ebooks": "E-books",
        "_dialog_open_types_all": "All Files",
        "_dialog_find_title": "Find",
        "_dialog_find_prompt": "Search:",
        "_dialog_font_title": "Font Settings",
        "_dialog_font_family": "Font family:",
        "_dialog_font_size": "Font size:",
        "_dialog_theme_title": "Select Theme",
        "_dialog_goto_title": "Go to Line",
        "_dialog_goto_prompt": "Line number:",
        "_dialog_bookmarks_title": "Bookmarks",
        "_dialog_bookmarks_prompt": "Enter number to jump:",
        "_dialog_encoding_title": "Encoding",
        "_dialog_new_group_title": "New Group",
        "_dialog_new_group_prompt": "Group name:",
        "_dialog_language_title": "Language",
        "_dialog_language_prompt": "Language (zh_CN / en_US):",

        # Notifications
        "_notify_opened": "Opened",
        "_notify_open_failed": "Failed to open file",
        "_notify_mode": "Mode",
        "_notify_found_matches": "Found {} matches",
        "_notify_no_matches": "No matches found",
        "_notify_replace_help": "Replace: Use Ctrl+H",
        "_notify_bookmark_added": "Bookmark added",
        "_notify_no_book": "No book is open",
        "_notify_no_bookmarks": "No bookmarks",
        "_notify_settings_placeholder": "Settings panel would open here",
        "_notify_shortcuts_placeholder": "Shortcut settings would open here",
        "_notify_autoscroll_on": "Auto-scroll: ON",
        "_notify_autoscroll_off": "Auto-scroll: OFF",
        "_notify_language_changed": "Language updated (restart to fully apply)",

        # About
        "_about_title": "About",
        "_about_text": (
            "Novel Reader v1.0.0\n\n"
            "A cross-platform desktop e-book reader\n"
            "with superior reading experience for\n"
            "text-heavy content.\n\n"
            "Built with Python + tkinter"
        ),

        # Others
        "_chapter_label": "Chapter",
        "_chapter": "Chapter {0}",
        "_default_group": "Default",
    },
    "zh_CN": {
        "_menu_file": "文件",
        "_menu_open": "打开",
        "_menu_open_recent": "最近打开",
        "_menu_close": "关闭",
        "_menu_remove": "移除",
        "_menu_exit": "退出",
        "_menu_edit": "编辑",
        "_menu_undo": "撤销",
        "_menu_redo": "重做",
        "_menu_cut": "剪切",
        "_menu_copy": "复制",
        "_menu_paste": "粘贴",
        "_menu_find": "查找",
        "_menu_find_next": "查找下一个",
        "_menu_replace": "替换",
        "_menu_toggle_edit": "切换编辑模式",
        "_menu_view": "视图",
        "_menu_toggle_sidebar": "切换侧边栏",
        "_menu_fullscreen": "全屏",
        "_menu_always_on_top": "窗口置顶",
        "_menu_theme": "主题选择",
        "_menu_reading": "阅读",
        "_menu_next_page": "下一页",
        "_menu_prev_page": "上一页",
        "_menu_toggle_autoscroll": "切换自动滚屏",
        "_menu_go_line": "跳转到行",
        "_menu_add_bookmark": "添加书签",
        "_menu_show_bookmarks": "显示书签",
        "_menu_tools": "工具",
        "_menu_media_player": "媒体播放器",
        "_menu_library_manager": "书架管理",
        "_menu_encoding": "编码选择",
        "_menu_settings": "设置",
        "_menu_preferences": "偏好设置",
        "_menu_shortcuts": "快捷键",
        "_menu_about": "关于",

        "_tb_open": "打开",
        "_tb_edit": "编辑",
        "_tb_find": "查找",
        "_tb_bookmark": "书签",
        "_tb_themes": "主题",
        "_tb_font": "字体",
        "_tb_media": "媒体",

        "_tab_reader": "阅读",
        "_tab_editor": "编辑",
        "_tab_media": "媒体",
        "_tab_bookshelf": "书架",
        "_tab_toc": "目录",
        "_tab_bookmarks": "书签",

        "_sidebar_groups": "分组:",
        "_sidebar_title_col": "书名",
        "_sidebar_author_col": "作者",
        "_bm_col_name": "书签名",
        "_toc_heading_title": "目录",

        "_status_no_file": "未打开文件",
        "_status_enc": "编码",
        "_status_words": "字数",
        "_status_page": "页",

        "_media_no_track": "暂无播放",
        "_media_vol": "音量:",
        "_media_mode": "模式:",
        "_media_eq": "均衡器",
        "_media_sequential": "顺序播放",
        "_media_repeat_one": "单曲循环",
        "_media_shuffle": "随机播放",
        "_media_repeat_all": "列表循环",
        "_media_pause": "暂停",

        "_dialog_open_title": "打开文件",
        "_dialog_open_types_ebooks": "电子书",
        "_dialog_open_types_all": "所有文件",
        "_dialog_find_title": "查找",
        "_dialog_find_prompt": "搜索:",
        "_dialog_font_title": "字体设置",
        "_dialog_font_family": "字体:",
        "_dialog_font_size": "字号:",
        "_dialog_theme_title": "选择主题",
        "_dialog_goto_title": "跳转到行",
        "_dialog_goto_prompt": "行号:",
        "_dialog_bookmarks_title": "书签",
        "_dialog_bookmarks_prompt": "输入编号跳转:",
        "_dialog_encoding_title": "编码",
        "_dialog_new_group_title": "新建分组",
        "_dialog_new_group_prompt": "分组名称:",
        "_dialog_language_title": "语言",
        "_dialog_language_prompt": "语言 (zh_CN / en_US):",

        "_notify_opened": "已打开",
        "_notify_open_failed": "打开文件失败",
        "_notify_mode": "模式",
        "_notify_found_matches": "找到 {} 处匹配",
        "_notify_no_matches": "未找到匹配项",
        "_notify_replace_help": "替换: 使用 Ctrl+H",
        "_notify_bookmark_added": "书签已添加",
        "_notify_no_book": "未打开书籍",
        "_notify_no_bookmarks": "无书签",
        "_notify_settings_placeholder": "设置面板将在此打开",
        "_notify_shortcuts_placeholder": "快捷键设置将在此打开",
        "_notify_autoscroll_on": "自动滚屏: 开",
        "_notify_autoscroll_off": "自动滚屏: 关",
        "_notify_language_changed": "语言已更新（重启后完全生效）",

        "_about_title": "关于",
        "_about_text": (
            "Novel Reader v1.0.0\n\n"
            "跨平台桌面电子书阅读器\n"
            "专为长篇文字内容提供\n"
            "卓越阅读体验。\n\n"
            "基于 Python + tkinter 构建"
        ),

        "_chapter_label": "章节",
        "_chapter": "第{0}章",
        "_default_group": "默认",
    },
}


class LocaleManager:
    """Manages current locale and provides t(key) access."""

    def __init__(self):
        self._code = _load_user_locale()
        self._strings = TRANSLATIONS.get(self._code, TRANSLATIONS["en_US"])
        # observation callback list [(widget, func), ...]
        self._observers = []

    @property
    def code(self) -> str:
        return self._code

    def t(self, key: str, *args) -> str:
        text = self._strings.get(key, key)
        if args:
            text = text.format(*args)
        return text

    def set_locale(self, code: str):
        if code not in TRANSLATIONS:
            raise ValueError(f"Unsupported locale: {code}")
        self._code = code
        self._strings = TRANSLATIONS[code]
        _save_user_locale(code)
        # notify observers
        for widget, func in self._observers:
            try:
                func()
            except Exception:
                pass

    def on_lang_change(self, widget, func):
        """Register a callback to be called when language changes."""
        self._observers.append((widget, func))


_locale_manager = None


def get_locale() -> LocaleManager:
    global _locale_manager
    if _locale_manager is None:
        _locale_manager = LocaleManager()
    return _locale_manager
