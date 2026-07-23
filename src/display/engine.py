"""
Display engine for text rendering with themes, typography, and reflow.
"""
from dataclasses import dataclass, field
from typing import List, Optional, Tuple, Dict
from pathlib import Path
import json
import re


@dataclass
class DisplaySettings:
    """Display configuration."""
    font_family: str = "SimSun"
    font_size: int = 16
    line_spacing: float = 1.6
    bold: bool = False

    background_color: str = "#F5F5DC"  # beige default
    text_color: str = "#333333"
    link_color: str = "#0066CC"
    accent_color: str = "#4A90D9"

    margin_top: int = 40
    margin_bottom: int = 40
    margin_left: int = 60
    margin_right: int = 60
    margin_line_start: int = 0
    margin_line_end: int = 0

    page_width: int = 800
    page_height: int = 600

    background_image: str = ""
    background_opacity: float = 0.3

    waterline_enabled: bool = False
    waterline_text: str = ""
    waterline_color: str = "#CCCCCC"
    waterline_opacity: float = 0.2
    waterline_font_size: int = 12

    traditional_chinese: bool = False
    fullscreen: bool = False

    theme_name: str = "default"


TWENTY_THEMES = [
    {"name": "默认米色", "bg": "#F5F5DC", "text": "#333333", "accent": "#8B7355"},
    {"name": "护眼绿", "bg": "#C8D9BF", "text": "#2C3E2D", "accent": "#5A7A4D"},
    {"name": "纯白", "bg": "#FFFFFF", "text": "#333333", "accent": "#0066CC"},
    {"name": "暗夜模式", "bg": "#1E1E1E", "text": "#CCCCCC", "accent": "#569CD6"},
    {"name": "深灰", "bg": "#2B2B2B", "text": "#A9B7C6", "accent": "#CC7832"},
    {"name": "羊皮纸", "bg": "#F4E4C1", "text": "#4A3728", "accent": "#8B6914"},
    {"name": "淡蓝", "bg": "#E8F0FE", "text": "#1A3A5C", "accent": "#2E86AB"},
    {"name": "淡粉", "bg": "#FFE4E1", "text": "#4A2C2C", "accent": "#C7767A"},
    {"name": "淡紫", "bg": "#F0E6FF", "text": "#2C1A4D", "accent": "#7B68EE"},
    {"name": "淡黄", "bg": "#FFF9DB", "text": "#4A3A00", "accent": "#B8860B"},
    {"name": "豆沙绿", "bg": "#B5CFA7", "text": "#1B3A1B", "accent": "#3A7D3A"},
    {"name": "蓝色", "bg": "#003366", "text": "#E0E8F0", "accent": "#66B2FF"},
    {"name": "水墨", "bg": "#F5F0E8", "text": "#333333", "accent": "#888888"},
    {"name": "复古黄", "bg": "#D4C5A9", "text": "#3D3226", "accent": "#8B7355"},
    {"name": "午夜蓝", "bg": "#0D1B2A", "text": "#E0E1DD", "accent": "#415A77"},
    {"name": "森林", "bg": "#1B4332", "text": "#D8F3DC", "accent": "#52B788"},
    {"name": "咖啡", "bg": "#3C2415", "text": "#DECBA4", "accent": "#8B5E3C"},
    {"name": "轻灰", "bg": "#D3D3D3", "text": "#2C2C2C", "accent": "#696969"},
    {"name": "樱花", "bg": "#FFF0F5", "text": "#4A2C3D", "accent": "#D4738A"},
    {"name": "海洋", "bg": "#E0F7FA", "text": "#004D40", "accent": "#00838F"},
]


class DisplayEngine:
    """Display engine for managing text rendering and typography."""

    _CONFIG_DIR = Path.home() / ".nova-reader"
    _CONFIG_FILE = _CONFIG_DIR / "display.json"

    def __init__(self):
        self.settings = DisplaySettings()
        self._themes = TWENTY_THEMES
        self._current_theme_index = 0
        self._load()

    def get_settings(self) -> DisplaySettings:
        return self.settings

    def update_settings(self, **kwargs):
        for key, value in kwargs.items():
            if hasattr(self.settings, key):
                setattr(self.settings, key, value)

    def set_theme(self, theme_index: int):
        if 0 <= theme_index < len(self._themes):
            theme = self._themes[theme_index]
            self._current_theme_index = theme_index
            self.settings.theme_name = theme["name"]
            self.settings.background_color = theme["bg"]
            self.settings.text_color = theme["text"]
            self.settings.accent_color = theme["accent"]

    def get_themes(self) -> List[Dict]:
        return self._themes

    def get_current_theme(self) -> Dict:
        return self._themes[self._current_theme_index]

    def set_font_size(self, size: int):
        if 8 <= size <= 72:
            self.settings.font_size = size

    def increase_font_size(self, step: int = 1):
        self.set_font_size(self.settings.font_size + step)

    def decrease_font_size(self, step: int = 1):
        self.set_font_size(self.settings.font_size - step)

    def toggle_bold(self):
        self.settings.bold = not self.settings.bold

    def set_line_spacing(self, spacing: float):
        if 0.5 <= spacing <= 4.0:
            self.settings.line_spacing = spacing

    def set_margins(self, top: int = None, bottom: int = None, left: int = None, right: int = None):
        if top is not None:
            self.settings.margin_top = max(0, top)
        if bottom is not None:
            self.settings.margin_bottom = max(0, bottom)
        if left is not None:
            self.settings.margin_left = max(0, left)
        if right is not None:
            self.settings.margin_right = max(0, right)

    def set_line_margins(self, start: int, end: int):
        self.settings.margin_line_start = max(0, start)
        self.settings.margin_line_end = max(0, end)

    def set_background_color(self, color: str):
        self.settings.background_color = color

    def set_background_image(self, image_path: str, opacity: float = 1.0):
        self.settings.background_image = image_path
        if 0.0 <= opacity <= 1.0:
            self.settings.background_opacity = opacity

    def set_waterline(self, text: str = None, color: str = None, opacity: float = None, enabled: bool = None):
        if text is not None:
            self.settings.waterline_text = text
        if color is not None:
            self.settings.waterline_color = color
        if opacity is not None:
            self.settings.waterline_opacity = max(0.0, min(1.0, opacity))
        if enabled is not None:
            self.settings.waterline_enabled = enabled

    def toggle_waterline(self):
        self.settings.waterline_enabled = not self.settings.waterline_enabled

    def toggle_fullscreen(self):
        self.settings.fullscreen = not self.settings.fullscreen

    def toggle_traditional_chinese(self):
        self.settings.traditional_chinese = not self.settings.traditional_chinese

    def toggle_always_on_top(self) -> bool:
        return not getattr(self.settings, 'always_on_top', False)

    def _save(self):
        self._CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        data = {
            "font_family": self.settings.font_family,
            "font_size": self.settings.font_size,
            "theme_index": self._current_theme_index,
            "background_color": self.settings.background_color,
            "text_color": self.settings.text_color,
            "accent_color": self.settings.accent_color,
        }
        if getattr(self, '_window_geometry', None):
            data["window_x"] = self._window_geometry[0]
            data["window_y"] = self._window_geometry[1]
            data["window_width"] = self._window_geometry[2]
            data["window_height"] = self._window_geometry[3]
        self._CONFIG_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def save_window_geometry(self, x: int, y: int, width: int, height: int):
        self._window_geometry = (x, y, width, height)

    def get_window_geometry(self):
        return getattr(self, '_window_geometry', None)

    def _load(self):
        try:
            if self._CONFIG_FILE.exists():
                data = json.loads(self._CONFIG_FILE.read_text(encoding="utf-8"))
                if "font_family" in data:
                    self.settings.font_family = data["font_family"]
                if "font_size" in data:
                    self.settings.font_size = data["font_size"]
                if "theme_index" in data:
                    self.set_theme(data["theme_index"])
                if "background_color" in data:
                    self.settings.background_color = data["background_color"]
                if "text_color" in data:
                    self.settings.text_color = data["text_color"]
                if "accent_color" in data:
                    self.settings.accent_color = data["accent_color"]
                if all(k in data for k in ("window_x", "window_y", "window_width", "window_height")):
                    self._window_geometry = (
                        data["window_x"], data["window_y"],
                        data["window_width"], data["window_height"]
                    )
        except (json.JSONDecodeError, OSError):
            pass

    def calculate_layout(self, text: str, width: int, height: int) -> List[str]:
        """Calculate page breaks for given text and dimensions."""
        available_width = width - self.settings.margin_left - self.settings.margin_right - self.settings.margin_line_start - self.settings.margin_line_end
        available_height = height - self.settings.margin_top - self.settings.margin_bottom

        chars_per_line = max(1, available_width // (self.settings.font_size // 2))
        lines_per_page = max(1, int(available_height / (self.settings.font_size * self.settings.line_spacing)))

        lines = self._wrap_text(text, chars_per_line)
        pages = []

        for i in range(0, len(lines), lines_per_page):
            page = '\n'.join(lines[i:i + lines_per_page])
            pages.append(page)

        return pages if pages else [""]

    def _wrap_text(self, text: str, chars_per_line: int) -> List[str]:
        """Wrap text to fit specified line width."""
        lines = []
        for paragraph in text.split('\n'):
            if not paragraph.strip():
                lines.append("")
                continue

            current_line = ""
            for char in paragraph:
                if len(current_line) >= chars_per_line:
                    lines.append(current_line)
                    current_line = ""
                current_line += char
            if current_line:
                lines.append(current_line)

        return lines

    def get_page_count(self, text: str, width: int, height: int) -> int:
        return len(self.calculate_layout(text, width, height))

    def get_page_content(self, text: str, page: int, width: int, height: int) -> str:
        pages = self.calculate_layout(text, width, height)
        if 0 <= page < len(pages):
            return pages[page]
        return ""


class ChineseConverter:
    """Simplified/Traditional Chinese converter using character mapping."""

    SIMPLIFIED_TO_TRADITIONAL = {
        '习': '習', '书': '書', '东': '東', '关': '關', '国': '國',
        '动': '動', '发': '發', '号': '號', '后': '後', '会': '會',
        '机': '機', '经': '經', '开': '開', '来': '來', '乐': '樂',
        '门': '門', '们': '們', '难': '難', '时': '時', '说': '說',
        '万': '萬', '为': '為', '无': '無', '学': '學', '样': '樣',
        '义': '義', '与': '與', '这': '這', '个': '個', '从': '從',
        '长': '長', '电': '電', '对': '對', '风': '風', '见': '見',
        '龙': '龍', '马': '馬', '买': '買', '卖': '賣', '实': '實',
        '爱': '愛', '罢': '罷', '备': '備', '笔': '筆', '币': '幣',
        '毕': '畢', '边': '邊', '变': '變', '表': '錶', '别': '彆',
        '宾': '賓', '参': '參', '仓': '倉', '产': '產', '厂': '廠',
        '场': '場', '车': '車', '尘': '塵', '称': '稱', '处': '處',
        '传': '傳', '创': '創', '达': '達', '带': '帶', '单': '單',
        '当': '當', '党': '黨', '导': '導', '灯': '燈', '敌': '敵',
        '点': '點', '斗': '鬥', '独': '獨', '断': '斷', '队': '隊',
        '尔': '爾', '飞': '飛', '丰': '豐', '妇': '婦', '复': '復',
        '干': '乾', '刚': '剛', '钢': '鋼', '个': '個', '给': '給',
        '广': '廣', '过': '過', '汉': '漢', '号': '號', '红': '紅',
        '华': '華', '欢': '歡', '还': '還', '回': '迴', '获': '獲',
        '击': '擊', '极': '極', '计': '計', '际': '際', '济': '濟',
        '既': '既', '继': '繼', '坚': '堅', '检': '檢', '将': '將',
        '节': '節', '尽': '盡', '进': '進', '旧': '舊', '举': '舉',
        '据': '據', '卷': '捲', '觉': '覺', '军': '軍', '困': '睏',
        '兰': '蘭', '劳': '勞', '离': '離', '联': '聯', '粮': '糧',
        '临': '臨', '灵': '靈', '领': '領', '陆': '陸', '录': '錄',
        '乱': '亂', '论': '論', '罗': '羅', '满': '滿', '贸': '貿',
        '面': '麵', '灭': '滅', '纳': '納', '宁': '寧', '农': '農',
        '盘': '盤', '片': '面', '偏': '偏', '频': '頻', '平': '平',
        '凭': '憑', '扑': '撲', '齐': '齊', '气': '氣', '签': '簽',
        '钱': '錢', '强': '強', '亲': '親', '庆': '慶', '穷': '窮',
        '区': '區', '权': '權', '确': '確', '让': '讓', '热': '熱',
        '认': '認', '杀': '殺', '伤': '傷', '圣': '聖', '胜': '勝',
        '识': '識', '势': '勢', '试': '試', '书': '書', '术': '術',
        '树': '樹', '数': '數', '双': '雙', '丝': '絲', '虽': '雖',
        '随': '隨', '岁': '歲', '孙': '孫', '所': '所', '台': '臺',
        '态': '態', '谈': '談', '叹': '嘆', '体': '體', '条': '條',
        '铁': '鐵', '听': '聽', '统': '統', '头': '頭', '图': '圖',
        '团': '團', '网': '網', '卫': '衛', '问': '問', '无': '無',
        '县': '縣', '现': '現', '线': '線', '乡': '鄉', '响': '響',
        '向': '嚮', '写': '寫', '新': '新', '兴': '興', '许': '許',
        '选': '選', '压': '壓', '严': '嚴', '阳': '陽', '药': '藥',
        '业': '業', '页': '頁', '医': '醫', '义': '義', '艺': '藝',
        '阴': '陰', '银': '銀', '应': '應', '营': '營', '鱼': '魚',
        '远': '遠', '云': '雲', '运': '運', '灾': '災', '战': '戰',
        '张': '張', '证': '證', '争': '爭', '质': '質', '众': '眾',
        '周': '週', '术': '朮', '专': '專', '转': '轉', '总': '總',
        '几': '幾', '只': '隻',
    }

    @classmethod
    def to_traditional(cls, text: str) -> str:
        result = []
        for char in text:
            result.append(cls.SIMPLIFIED_TO_TRADITIONAL.get(char, char))
        return ''.join(result)

    @classmethod
    def to_simplified(cls, text: str) -> str:
        reverse = {v: k for k, v in cls.SIMPLIFIED_TO_TRADITIONAL.items()}
        result = []
        for char in text:
            result.append(reverse.get(char, char))
        return ''.join(result)
