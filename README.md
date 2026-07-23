# Nova Reader — 项目简要说明

## 项目功能

**Nova Reader** 是一款跨平台桌面端电子书/小说阅读器，基于 Python + tkinter 构建，专注于为长篇文字内容提供沉浸式阅读体验。主要功能包括：

| 功能模块         | 说明                                                                                                             |
| ---------------- | ---------------------------------------------------------------------------------------------------------------- |
| **多格式解析**   | 支持 TXT、EPUB、MOBI/AZW/AZW3/PRC、RTF、DOC 等主流电子书格式，通过 `src/file_parser/` 模块注册式扩展             |
| **智能编码检测** | 4 阶段编码识别流水线（BOM → chardet → 优先级尝试 → 统计分析），特别优化了中文编码（GBK/GB2312/GB18030/BIG5）检测 |
| **章节自动识别** | 通过正则模式自动拆分章节，构建目录树（TOC）                                                                      |
| **主题与排版**   | 内置 20 种阅读主题（护眼绿、暗夜模式、羊皮纸等），支持字体/字号/行距/边距自定义，支持简繁转换                    |
| **书架管理**     | 书籍导入、分组管理、最近文件记录、元数据编辑                                                                     |
| **阅读进度**     | 目录导航、书签管理、阅读位置记忆（断点续读）                                                                     |
| **国际化**       | 中英文双语界面，自动检测系统语言                                                                                 |
| **本地数据存储** | 全部数据存储于本地 `~/.nova-reader/nova.db`（SQLite + SQLAlchemy ORM），无需云端同步                             |

**全部功能由AI自动生成**

## 项目结构

```
src/
├── cli/main.py           # CLI 入口（open / gui / info 命令）
├── main/
│   ├── main.py           # 顶层入口（委托给 CLI）
│   └── controller.py     # 应用控制器，启动 GUI
├── ui/
│   ├── main_window.py    # 主窗口（三栏布局：侧边栏+阅读区+状态栏）
│   ├── i18n.py           # 中英文翻译字典
│   ├── components.py     # UI 组件（通知等）
│   └── shortcuts.py      # 快捷键管理
├── file_parser/          # 文件解析器（TXT/EPUB/MOBI/RTF/DOC）
├── encoding/detection.py # 编码检测（chardet + 统计分析）
├── display/engine.py     # 显示引擎（主题/排版/换行）
├── database/manager.py   # 数据库管理（SQLAlchemy ORM）
├── reading/manager.py    # 阅读管理（导航/书签/搜索）
├── library/manager.py    # 书架管理（分组/元数据/导入）
├── editor/manager.py     # 编辑器（撤销/重做/查找替换）
├── media/player.py       # 媒体播放器
└── nova/                 # 新版模块化代码（开发中：database/config/logging/parsers）
```

## 运行方式

### 1. 直接运行（开发模式）

```bash
# 启动 GUI
python3 src/main/main.py gui

# 或使用启动脚本
bash start.sh      # Linux/macOS
start.cmd           # Windows

# CLI 模式
python3 src/main/main.py open <文件路径>     # 打开并解析文件
python3 src/main/main.py info <文件路径>     # 显示文件信息
```

### 2. npm 脚本

```bash
npm start           # → python3 src/main/main.py
npm run build       # → cp -r src/* dist/
```

### 3. 安装为系统命令（pip）

```bash
pip install .
nova-reader gui
nova-cli open <文件路径>
```

## 技术栈

- **运行时**：Python ≥ 3.8
- **GUI 框架**：tkinter (ttk)
- **数据库**：SQLite + SQLAlchemy 2.0 ORM
- **依赖库**：chardet（编码检测）、ebooklib（EPUB 解析）、lxml、Pillow、pyglet（音频）、watchdog
- **打包工具**：PyInstaller（可选，`npm run build:linux` / `build:windows`）
- **测试**：pytest + pytest-cov
