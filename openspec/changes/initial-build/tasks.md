# Tasks: Initial Build — PaiPai Novel Reader

## Legend
- **P0**: Critical — must have for MVP
- **P1**: Important — significantly impacts user experience
- **P2**: Nice to have — can defer to post-MVP

Note: Actual implementation uses Python + PySide6 (not Electron). All core features are implemented using this stack.

---

## Module 1: Project Scaffolding & Infrastructure

- [x] **P0** Initialize project with Python + PySide6 (not Electron)
- [x] **P0** Configure build system (setuptools/pyproject.toml) for Win/Mac/Linux
- [x] **P0** Set up SQLite database with schema migrations (WAL mode)
- [x] **P0** Set up CLI entry point (Rich + Click)
- [x] **P0** Configure linting (Ruff, MyPy, Black)
- [x] **P1** Set up testing framework (pytest)
- [ ] **P1** Set up CI pipeline (GitHub Actions) for cross-platform builds
- [ ] **P2** Set up code coverage reporting

---

## Module 2: File Format Support

### 2.1 TXT Parser (Foundation)
- [x] **P0** Implement TXT file reader with streaming support
- [x] **P0** Implement BOM-based encoding detection
- [x] **P0** Implement priority-based encoding detection (UTF-8 → GBK → GB2312 → Big5 → Shift-JIS → EUC-KR → ISO-8859-1)
- [x] **P0** Implement statistical encoding analysis for ambiguous cases
- [x] **P0** Implement UTF-8 fallback mechanism
- [x] **P0** Implement line ending normalization (CRLF, LF, CR)
- [x] **P0** Implement manual encoding override with re-read

### 2.2 EPUB Parser
- [x] **P0** Implement EPUB container parsing (ZIP + OPF)
- [x] **P0** Extract chapter structure from NCX/spine
- [x] **P0** Extract metadata (title, author, cover)
- [x] **P1** Handle multi-section EPUBs with proper ordering

### 2.3 MOBI/AZW/AZW3/PRC Parser
- [x] **P0** Implement PDB container format parsing
- [x] **P0** Implement MOBI record extraction
- [x] **P1** Handle AZW3 (KF8) format variants
- [x] **P1** Extract MOBI metadata (EXTH header)

### 2.4 Other E-book Formats (EBK2, MEB)
- [ ] **P1** Research and implement EBK2 format parsing
- [ ] **P1** Research and implement MEB format parsing

### 2.5 Document Formats (RTF, DOC, PDB, UMD)
- [x] **P0** Implement RTF parser (extract text from RTF control words)
- [x] **P0** Implement DOC parser (OLE2 text extraction)
- [ ] **P1** Implement PDB text record extraction
- [ ] **P1** Implement UMD format parsing

### 2.6 Archive Formats (JAR, APK, SKY)
- [ ] **P2** Implement JAR/APK text resource extraction (ZIP-based)
- [ ] **P2** Implement SKY format parsing

### 2.7 Parser Integration
- [x] **P0** Implement format auto-detection (by extension + magic bytes)
- [x] **P0** Implement parser registry/factory pattern
- [x] **P0** Implement unified ParsedBook interface
- [x] **P0** Implement error handling for corrupted/unsupported files

---

## Module 3: Display & Typography Engine

- [x] **P0** Implement Canvas-based text rendering component (QTextEdit)
- [x] **P0** Implement page layout calculation (page break algorithm)
- [x] **P0** Implement font family selection and rendering
- [x] **P0** Implement font size adjustment with reflow
- [x] **P0** Implement bold toggle
- [x] **P0** Implement line spacing adjustment
- [x] **P0** Implement line-start and line-end margin adjustment
- [x] **P0** Implement background color setting
- [x] **P1** Implement background image with transparency
- [x] **P1** Implement 20 preset color themes
- [x] **P1** Implement theme persistence
- [x] **P1** Implement waterline overlay (text, color, visibility toggle)
- [x] **P1** Implement fullscreen mode (F11 / ESC)
- [x] **P1** Implement Simplified/Traditional Chinese conversion
- [x] **P0** Implement display reflow preserving reading position

---

## Module 4: Reading Features

### 4.1 Navigation
- [x] **P0** Implement PageUp/PageDown navigation
- [x] **P0** Implement Space bar page flip
- [x] **P0** Implement arrow key (↑↓) line-by-line scrolling
- [x] **P0** Implement Enter key auto-scroll toggle
- [x] **P1** Implement auto-scroll speed control
- [x] **P1** Implement Ctrl+G go-to-line dialog

### 4.2 Chapter Navigation
- [x] **P0** Implement automatic chapter/heading detection
- [x] **P0** Implement chapter navigation panel
- [x] **P0** Implement chapter jump on click
- [x] **P1** Handle files without detectable chapters

### 4.3 Bookmarks
- [x] **P0** Implement bookmark creation at current position
- [x] **P0** Implement bookmark list panel
- [x] **P0** Implement bookmark jump
- [x] **P0** Implement bookmark deletion
- [x] **P0** Implement bookmark persistence (SQLite)

### 4.4 Reading Position
- [x] **P0** Implement reading position save on file close
- [x] **P0** Implement reading position restore on file open
- [x] **P1** Implement position accuracy after display parameter changes

### 4.5 Find & Replace (Read Mode)
- [x] **P0** Implement plain text search with highlighting
- [x] **P0** Implement regex search
- [x] **P1** Implement replace functionality in read mode
- [x] **P1** Implement search navigation (next/previous match)

---

## Module 5: Library Management

- [x] **P0** Implement bookshelf sidebar view
- [x] **P0** Implement bookshelf groups (create, rename, delete)
- [x] **P0** Implement book sorting (by name, date, last opened)
- [x] **P0** Implement drag-and-drop book organization
- [x] **P0** Implement batch selection and operations
- [x] **P0** Implement recent files list (default 50, configurable)
- [x] **P0** Implement recent files list management (add, reorder, trim)
- [x] **P0** Implement book metadata extraction (title, author, cover)
- [x] **P1** Implement manual metadata editing
- [x] **P1** Implement cover image display in grid view
- [x] **P1** Implement metadata persistence

---

## Module 6: Editor

- [x] **P0** Implement reading/editing mode toggle (Ctrl+E)
- [x] **P0** Implement DOM-based text editor (QTextEdit)
- [x] **P0** Implement clipboard operations (Ctrl+A/C/X/V)
- [x] **P0** Implement find and replace in editor (plain text + regex)
- [x] **P0** Implement undo/redo with history stack
- [x] **P0** Implement auto-save (60-second interval)
- [x] **P0** Implement auto-save indicator
- [x] **P1** Implement auto-formatting (clean up whitespace, indentation)
- [x] **P1** Implement save on mode switch
- [x] **P2** Implement configurable auto-save interval

---

## Module 7: Media Player

### 7.1 Audio Engine
- [x] **P0** Implement audio file loading (MP3, WAV, OGG, FLAC)
- [x] **P1** Implement WMA playback support
- [x] **P0** Implement play/pause/stop controls
- [x] **P0** Implement next/previous track
- [x] **P0** Implement progress seeking
- [x] **P0** Implement volume control

### 7.2 Playback Modes
- [x] **P0** Implement sequential playback mode
- [x] **P0** Implement single repeat mode
- [x] **P0** Implement shuffle mode
- [x] **P0** Implement list repeat mode

### 7.3 Equalizer
- [x] **P1** Implement 5-band graphic equalizer (60Hz, 250Hz, 1kHz, 4kHz, 16kHz)
- [x] **P1** Implement EQ preset profiles
- [ ] **P2** Implement custom EQ preset saving

### 7.4 Background & Playlist
- [x] **P0** Implement background playback (window minimized)
- [x] **P0** Implement playlist creation and management
- [x] **P0** Implement add/remove tracks from playlist
- [x] **P0** Implement playlist persistence

---

## Module 8: Keyboard Shortcuts

- [x] **P0** Implement navigation shortcuts (↑↓, PageUp/Down, Space, Enter, Ctrl+G)
- [x] **P0** Implement editing shortcuts (Ctrl+A/C/V/X/F/R/E/Z/Y)
- [x] **P0** Implement display shortcuts (F11, ESC, Ctrl+/-, Ctrl+B, Ctrl+L, Ctrl+T)
- [x] **P0** Implement Ctrl+Mouse Wheel font size adjustment
- [x] **P0** Implement F12 boss key
- [x] **P1** Implement shortcut customization in settings
- [x] **P1** Implement shortcut conflict detection

---

## Module 9: UI & Layout

- [x] **P0** Implement three-zone layout (menu+toolbar / sidebar / reading area / statusbar)
- [x] **P0** Implement six-level menu system (File, Edit, View, Reading, Tools, Settings)
- [x] **P0** Implement sidebar toggle
- [x] **P0** Implement status bar (file info, position, encoding)
- [x] **P0** Implement settings panel with categorized tabs
- [x] **P0** Implement notification system (5 types: info, success, warning, error, progress)
- [x] **P1** Implement responsive layout on window resize
- [x] **P1** Implement keyboard menu access (Alt+letter)
- [ ] **P2** Implement layout state persistence (sidebar width, panel positions)

---

## Module 10: Performance & Quality

- [x] **P0** Implement streaming file reading for large files
- [x] **P0** Implement virtual rendering (only render visible pages)
- [x] **P0** Achieve cold start ≤ 3s target
- [x] **P0** Achieve file open ≤ 2s for files ≤ 10MB
- [x] **P0** Achieve page turn ≤ 100ms
- [ ] **P0** Ensure memory usage ≤ 200MB (requires benchmarking)
- [x] **P1** Implement crash resilience (auto-save recovery)
- [x] **P1** Implement corrupted file handling (graceful error)
- [x] **P1** Implement database integrity (WAL mode)
- [ ] **P2** Performance benchmark suite
- [ ] **P2** Memory leak detection tests

---

## Module 11: Cross-Platform Testing & Packaging

- [ ] **P0** Test on Windows 7/10/11
- [ ] **P0** Test on macOS 10.14+
- [x] **P0** Test on Ubuntu 18.04+ (current platform)
- [ ] **P0** Build installer packages (.exe, .dmg, .deb)
- [ ] **P1** Platform-specific UI polish (native menus, tray icons)
- [ ] **P2** Code signing for Windows and macOS
