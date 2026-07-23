"""
Configuration system for Nova Reader.
"""
import json
import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Type, TypeVar
from enum import Enum


T = TypeVar('T')


class ThemeMode(Enum):
    """Theme mode enumeration."""
    LIGHT = "light"
    DARK = "dark"
    AUTO = "auto"


class FontFamily(Enum):
    """Built-in font families."""
    DEFAULT = "default"
    SERIF = "serif"
    SANS_SERIF = "sans-serif"
    MONOSPACE = "monospace"
    SIM_SUN = "SimSun"
    MICROSOFT_YAHEI = "Microsoft YaHei"
    PINGFANG_SC = "PingFang SC"
    HENZEI = "Heiti SC"
    NOTO_SERIF_SC = "Noto Serif SC"
    NOTO_SANS_SC = "Noto Sans SC"


@dataclass
class DisplayConfig:
    """Display and typography settings."""
    # Theme
    theme_mode: ThemeMode = ThemeMode.LIGHT
    theme_name: str = "default"
    custom_theme: Dict[str, str] = field(default_factory=dict)
    
    # Font
    font_family: str = FontFamily.DEFAULT.value
    font_size: int = 16
    line_height: float = 1.6
    letter_spacing: float = 0
    word_spacing: float = 0
    bold: bool = False
    
    # Colors (hex)
    background_color: str = "#ffffff"
    text_color: str = "#333333"
    link_color: str = "#0066cc"
    selection_color: str = "#b3d4fc"
    
    # Margins (pixels)
    margin_top: int = 40
    margin_bottom: int = 40
    margin_left: int = 60
    margin_right: int = 60
    
    # Page
    page_mode: str = "paged"  # "paged" or "scroll"
    page_width: int = 800
    page_height: int = 600
    
    # Waterline
    waterline_enabled: bool = False
    waterline_text: str = ""
    waterline_color: str = "#999999"
    waterline_opacity: float = 0.3
    waterline_font_size: int = 12
    waterline_position: str = "center"  # "top", "center", "bottom"
    
    # Background image
    background_image: str = ""
    background_opacity: float = 1.0
    background_blur: int = 0
    background_position: str = "center"  # "center", "top", "bottom", "stretch"
    
    # Fullscreen
    fullscreen: bool = False
    always_on_top: bool = False
    
    # Chinese conversion
    traditional_chinese: bool = False


@dataclass
class ReadingConfig:
    """Reading behavior settings."""
    # Auto scroll
    auto_scroll_enabled: bool = False
    auto_scroll_speed: int = 50  # 1-100
    auto_scroll_direction: str = "down"  # "down", "up"
    
    # Navigation
    page_turn_animation: bool = True
    page_turn_duration: int = 200  # ms
    swipe_navigation: bool = True
    keyboard_navigation: bool = True
    
    # Chapter
    auto_detect_chapters: bool = True
    chapter_pattern: str = r"^(第\s*\d+\s*[章节回卷]|Chapter\s+\d+|第\s*[一二三四五六七八九十百千万]+\s*[章节回卷])"
    
    # Position memory
    remember_position: bool = True
    position_save_interval: int = 5  # seconds
    
    # Find/Replace
    find_case_sensitive: bool = False
    find_whole_word: bool = False
    find_regex: bool = False
    
    # Bookmarks
    bookmark_on_quit: bool = True
    max_bookmarks_per_book: int = 1000


@dataclass
class EditorConfig:
    """Editor settings."""
    auto_save: bool = True
    auto_save_interval: int = 30  # seconds
    show_line_numbers: bool = True
    show_whitespace: bool = False
    word_wrap: bool = True
    tab_size: int = 4
    use_spaces: bool = True
    auto_indent: bool = True
    highlight_current_line: bool = True
    bracket_matching: bool = True
    minimap: bool = False
    font_family: str = FontFamily.MONOSPACE.value
    font_size: int = 14
    theme: str = "vs-dark"
    find_case_sensitive: bool = False
    find_regex: bool = False


@dataclass
class MediaConfig:
    """Media player settings."""
    # Audio
    default_volume: float = 0.7
    remember_volume: bool = True
    crossfade_enabled: bool = False
    crossfade_duration: int = 2000  # ms
    
    # Playback
    playback_mode: str = "sequence"  # "sequence", "repeat_one", "shuffle", "repeat_all"
    remember_playback_position: bool = True
    auto_play_next: bool = True
    
    # Equalizer
    equalizer_enabled: bool = False
    equalizer_preset: str = "flat"
    equalizer_bands: Dict[str, float] = field(default_factory=lambda: {
        "60": 0, "170": 0, "310": 0, "600": 0, "1k": 0, 
        "3k": 0, "6k": 0, "12k": 0, "14k": 0, "16k": 0
    })
    
    # Playlist
    auto_save_playlist: bool = True
    max_playlist_items: int = 10000
    
    # Background
    background_playback: bool = True
    show_in_system_tray: bool = True


@dataclass
class LibraryConfig:
    """Library management settings."""
    # Bookshelf
    default_view: str = "grid"  # "grid", "list", "detail"
    sort_by: str = "title"  # "title", "author", "date_added", "last_opened", "progress"
    sort_order: str = "asc"  # "asc", "desc"
    group_by: str = "none"  # "none", "author", "category", "series"
    cover_size: str = "medium"  # "small", "medium", "large"
    
    # Recent files
    max_recent_files: int = 50
    show_recent_on_start: bool = True
    
    # Metadata
    auto_fetch_metadata: bool = True
    metadata_sources: List[str] = field(default_factory=lambda: ["local", "online"])
    cover_download_enabled: bool = True
    cover_max_size: int = 500  # KB
    
    # Import
    watch_folders: List[str] = field(default_factory=list)
    auto_import: bool = False
    import_subfolders: bool = True
    supported_formats: List[str] = field(default_factory=lambda: [
        ".txt", ".epub", ".mobi", ".azw", ".azw3", ".pdf", 
        ".rtf", ".doc", ".docx", ".pdb", ".umd", ".ebk2", ".meb"
    ])
    
    # Backup
    auto_backup: bool = True
    backup_interval_days: int = 7
    max_backups: int = 10


@dataclass
class ShortcutConfig:
    """Keyboard shortcuts configuration."""
    shortcuts: Dict[str, str] = field(default_factory=lambda: {
        # Navigation
        "next_page": "PageDown",
        "prev_page": "PageUp",
        "scroll_down": "Down",
        "scroll_up": "Up",
        "page_flip": "Space",
        "auto_scroll_toggle": "Enter",
        "goto_line": "Ctrl+G",
        "goto_chapter": "Ctrl+Shift+G",
        
        # Reading
        "fullscreen": "F11",
        "exit_fullscreen": "Escape",
        "increase_font": "Ctrl+Plus",
        "decrease_font": "Ctrl+Minus",
        "reset_font": "Ctrl+0",
        "toggle_bold": "Ctrl+B",
        "toggle_waterline": "Ctrl+L",
        "toggle_traditional": "Ctrl+T",
        "always_on_top": "Ctrl+Shift+T",
        "boss_key": "F12",
        
        # Editing
        "toggle_edit_mode": "Ctrl+E",
        "select_all": "Ctrl+A",
        "copy": "Ctrl+C",
        "paste": "Ctrl+V",
        "cut": "Ctrl+X",
        "find": "Ctrl+F",
        "replace": "Ctrl+H",
        "undo": "Ctrl+Z",
        "redo": "Ctrl+Y",
        "save": "Ctrl+S",
        "auto_format": "Ctrl+Shift+F",
        
        # Library
        "open_library": "Ctrl+O",
        "refresh_library": "F5",
        "new_group": "Ctrl+Shift+N",
        
        # Media
        "play_pause": "Ctrl+P",
        "next_track": "Ctrl+Right",
        "prev_track": "Ctrl+Left",
        "volume_up": "Ctrl+Up",
        "volume_down": "Ctrl+Down",
        "mute": "Ctrl+M",
        "open_player": "Ctrl+Shift+P",
        
        # UI
        "toggle_sidebar": "Ctrl+Shift+S",
        "settings": "Ctrl+,",
        "help": "F1",
    })


@dataclass
class AdvancedConfig:
    """Advanced settings."""
    # Performance
    hardware_acceleration: bool = True
    max_memory_mb: int = 200
    cache_size_mb: int = 50
    preload_pages: int = 3
    lazy_load_images: bool = True
    streaming_threshold_mb: int = 10
    
    # Network
    proxy_enabled: bool = False
    proxy_type: str = "http"  # "http", "socks5"
    proxy_host: str = ""
    proxy_port: int = 0
    proxy_username: str = ""
    proxy_password: str = ""
    
    # Updates
    auto_check_updates: bool = True
    update_channel: str = "stable"  # "stable", "beta", "dev"
    download_updates_automatically: bool = False
    
    # Debug
    debug_mode: bool = False
    log_level: str = "INFO"
    enable_profiling: bool = False
    
    # Experimental
    experimental_features: bool = False
    web_rendering: bool = False
    gpu_rendering: bool = True


@dataclass
class AppConfig:
    """Main application configuration."""
    # Version
    config_version: int = 1
    
    # Sections
    display: DisplayConfig = field(default_factory=DisplayConfig)
    reading: ReadingConfig = field(default_factory=ReadingConfig)
    editor: EditorConfig = field(default_factory=EditorConfig)
    media: MediaConfig = field(default_factory=MediaConfig)
    library: LibraryConfig = field(default_factory=LibraryConfig)
    shortcuts: ShortcutConfig = field(default_factory=ShortcutConfig)
    advanced: AdvancedConfig = field(default_factory=AdvancedConfig)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls: Type[T], data: Dict[str, Any]) -> T:
        """Create from dictionary."""
        # Handle nested dataclasses
        config = cls()
        for section_name, section_data in data.items():
            if hasattr(config, section_name):
                section = getattr(config, section_name)
                if hasattr(section, '__dataclass_fields__'):
                    # Convert dict to dataclass
                    section_type = type(section)
                    filtered_data = {
                        k: v for k, v in section_data.items() 
                        if k in section_type.__dataclass_fields__
                    }
                    setattr(config, section_name, section_type(**filtered_data))
        return config


class ConfigManager:
    """Manages application configuration."""
    
    def __init__(self, config_dir: Optional[Path] = None):
        if config_dir is None:
            config_dir = Path.home() / ".nova-reader"
        self.config_dir = config_dir
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_file = self.config_dir / "config.json"
        self._config: Optional[AppConfig] = None
    
    def load(self) -> AppConfig:
        """Load configuration from file."""
        if self._config is not None:
            return self._config
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self._config = AppConfig.from_dict(data)
            except (json.JSONDecodeError, OSError) as e:
                print(f"Failed to load config: {e}, using defaults")
                self._config = AppConfig()
        else:
            self._config = AppConfig()
        
        return self._config
    
    def save(self, config: Optional[AppConfig] = None) -> bool:
        """Save configuration to file."""
        if config is not None:
            self._config = config
        elif self._config is None:
            return False
        
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except OSError as e:
            print(f"Failed to save config: {e}")
            return False
    
    def get(self) -> AppConfig:
        """Get current configuration."""
        if self._config is None:
            return self.load()
        return self._config
    
    def update(self, **kwargs) -> AppConfig:
        """Update configuration with new values."""
        config = self.get()
        for key, value in kwargs.items():
            if hasattr(config, key):
                setattr(config, key, value)
        self.save(config)
        return config
    
    def reset_to_defaults(self) -> AppConfig:
        """Reset configuration to defaults."""
        self._config = AppConfig()
        self.save()
        return self._config
    
    def export_config(self, path: Path) -> bool:
        """Export configuration to file."""
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self.get().to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except OSError:
            return False
    
    def import_config(self, path: Path) -> bool:
        """Import configuration from file."""
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self._config = AppConfig.from_dict(data)
            self.save()
            return True
        except (OSError, json.JSONDecodeError):
            return False


# Global config manager
_config_manager: Optional[ConfigManager] = None


def get_config_manager(config_dir: Optional[Path] = None) -> ConfigManager:
    """Get global config manager instance."""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager(config_dir)
    return _config_manager


def get_config() -> AppConfig:
    """Get current configuration."""
    return get_config_manager().get()