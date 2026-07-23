# Design: Initial Build — PaiPai Novel Reader

## Architecture Overview

The application follows a **layered architecture** with clear separation between the main process (backend services) and renderer process (UI), communicating via IPC (Inter-Process Communication).

```
┌─────────────────────────────────────────────────────────────┐
│                    Renderer Process (React)                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────────┐  │
│  │ Reader   │ │ Library  │ │ Editor   │ │ Media Player  │  │
│  │ View     │ │ View     │ │ View     │ │ View          │  │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └──────┬────────┘  │
│       │             │            │               │           │
│  ┌────┴─────────────┴────────────┴───────────────┴────────┐ │
│  │              State Management (Zustand)                  │ │
│  └────────────────────────┬────────────────────────────────┘ │
│                           │ IPC                              │
├───────────────────────────┼─────────────────────────────────┤
│                    Main Process (Node.js / Rust)              │
│  ┌────────────────────────┴────────────────────────────────┐ │
│  │                   IPC Handler Layer                      │ │
│  └──┬──────────┬──────────┬──────────┬──────────┬─────────┘ │
│     │          │          │          │          │            │
│  ┌──┴───┐ ┌───┴───┐ ┌───┴───┐ ┌───┴───┐ ┌───┴────┐       │
│  │File  │ │Encod- │ │DB     │ │Audio  │ │Config  │       │
│  │Parse │ │ing    │ │Service│ │Engine │ │Service │       │
│  │rs    │ │Detect │ │       │ │       │ │        │       │
│  └──────┘ └───────┘ └───────┘ └───────┘ └────────┘       │
└─────────────────────────────────────────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │  Local Storage    │
                    │  (SQLite + JSON)  │
                    └───────────────────┘
```

## Technology Decisions

### Core Framework: Electron (Recommended) vs Tauri

**Recommendation: Electron** for the initial build.

| Criteria | Electron | Tauri |
|----------|----------|-------|
| Maturity | ★★★★★ | ★★★☆☆ |
| Ecosystem/libraries | ★★★★★ | ★★★☆☆ |
| Developer pool | ★★★★★ | ★★★☆☆ |
| Binary size | ★★★☆☆ (larger) | ★★★★★ (small) |
| Memory efficiency | ★★★☆☆ | ★★★★★ |
| Security | ★★★☆☆ | ★★★★★ |

**Rationale**: Electron has the most mature ecosystem for text-heavy desktop apps, widest library support for file parsing, and largest developer community. Tauri is a strong candidate for v2 optimization.

### Frontend: React + TypeScript
- Component-based architecture for complex UI
- TypeScript for type safety across the codebase
- Rich ecosystem for UI components

### State Management: Zustand
- Lightweight (1KB), no boilerplate
- Supports slices pattern for domain separation
- Built-in persistence middleware for settings

### Database: SQLite (better-sqlite3)
- Synchronous API (simpler for main process)
- WAL mode for crash resilience
- Single-file database, easy to backup
- Stores: library metadata, bookmarks, reading positions, playlists, settings

### Audio: Howler.js + Web Audio API
- Cross-format support (MP3, WAV, OGG, FLAC via decoders)
- Web Audio API for equalizer (5-band biquad filters)
- Fallback to native audio for WMA

### Text Rendering: Canvas API (for reading mode)
- High-performance text rendering
- Precise control over typography
- Efficient page layout calculation
- Fallback to DOM-based rendering for editing mode

## Module Design

### 1. File Parser Module (`src/main/file-parser/`)
```
file-parser/
├── index.ts              # Parser registry & factory
├── epub-parser.ts        # EPUB (ZIP + HTML/XML)
├── mobi-parser.ts        # MOBI/PDB/PRC/AZW/AZW3
├── txt-parser.ts         # TXT (encoding detection)
├── rtf-parser.ts         # RTF (control word extraction)
├── doc-parser.ts         # DOC (OLE2 text extraction)
├── umd-parser.ts         # UMD format
├── jar-apk-parser.ts     # JAR/APK (ZIP text extraction)
├── sky-parser.ts         # SKY format
└── types.ts              # ParsedBook interface
```

**Interface**:
```typescript
interface ParsedBook {
  title: string;
  author: string;
  chapters: Chapter[];
  metadata: Record<string, any>;
  coverImage?: Buffer;
  rawText?: string;  // For formats without structure
}

interface Chapter {
  title: string;
  content: string;
  startIndex: number;
}
```

### 2. Encoding Detection Module (`src/main/encoding/`)
```
encoding/
├── detector.ts           # Multi-stage detection pipeline
├── bom-check.ts          # BOM detection
├── priority-try.ts       # Priority-based encoding attempts
├── statistical.ts        # Character frequency analysis
├── converter.ts          # Encoding conversion utilities
└── types.ts              # Encoding enum
```

**Detection Pipeline**:
1. **BOM Check**: Look for UTF-8 BOM (EF BB BF), UTF-16 LE BOM (FF FE), UTF-16 BE BOM (FE FF)
2. **Priority Try**: Attempt UTF-8 → GBK → GB2312 → Big5 → Shift-JIS → EUC-KR → ISO-8859-1
3. **Statistical Analysis**: Character frequency distribution for ambiguous cases
4. **Fallback**: Default to UTF-8

### 3. Display Engine (`src/renderer/components/reader/`)
```
reader/
├── ReaderView.tsx         # Main reading container
├── TextCanvas.tsx         # Canvas-based text renderer
├── PageLayout.ts          # Page break calculation
├── ThemeEngine.ts         # Theme management
├── WaterlineOverlay.tsx   # Waterline rendering
├── useReadingPosition.ts  # Position tracking hook
└── usePagination.ts       # Pagination logic hook
```

### 4. Library Service (`src/main/database/`)
```
database/
├── schema.ts              # SQLite schema definitions
├── library-db.ts          # Book metadata CRUD
├── bookmark-db.ts         # Bookmark CRUD
├── reading-position-db.ts # Reading position persistence
├── playlist-db.ts         # Playlist CRUD
├── settings-db.ts         # Settings storage
└── migrations/            # Schema migrations
```

### 5. Media Engine (`src/main/media/` + `src/renderer/components/media/`)
```
Main process:
media/
├── audio-engine.ts        # Audio file decoding & playback
├── equalizer.ts           # 5-band EQ (Web Audio API biquads)
├── playlist-manager.ts    # Playlist operations

Renderer:
media/
├── MediaPlayer.tsx        # Player UI
├── EqualizerPanel.tsx     # EQ controls
├── PlaylistView.tsx       # Playlist management
└── useAudioPlayer.ts      # Player state hook
```

### 6. Editor Module (`src/renderer/components/editor/`)
```
editor/
├── EditorView.tsx         # Main editor container
├── TextEditor.tsx         # Editable text area (DOM-based)
├── useEditorState.ts      # Editor state (undo/redo, dirty flag)
├── auto-save.ts           # Auto-save logic
├── auto-format.ts         # Text formatting algorithms
└── find-replace.ts        # Search & replace logic
```

### 7. Shortcut Manager (`src/main/` + `src/renderer/`)
```
src/main/shortcut/
├── shortcut-manager.ts    # GlobalShortcut registration
├── default-bindings.ts    # Default key mappings
└── types.ts

src/renderer/
├── hooks/useKeyboard.ts   # Component-level keyboard handling
└── stores/shortcut-store.ts  # Shortcut configuration state
```

## Data Flow

### File Open Flow
```
User opens file
  → IPC: file:open(path)
  → FileParser detects format by extension/magic bytes
  → Parser extracts text + metadata + chapters
  → EncodingDetector determines charset
  → Text is normalized (line endings, encoding)
  → IPC: file:loaded(bookData)
  → Renderer receives data
  → DisplayEngine renders first page
  → LibraryService records in recent files
  → ReadingPosition restored if available
```

### Auto-Save Flow
```
Editor detects change
  → Dirty flag set
  → 60-second timer starts/restarts
  → Timer fires
  → IPC: file:autosave(content)
  → Main process writes to disk
  → IPC: file:saved(status)
  → Status indicator updates
```

## Performance Strategy

### Large File Handling
- **Streaming reads**: Read files in chunks (64KB blocks)
- **Virtual rendering**: Only render visible pages + 1 page buffer
- **Lazy chapter loading**: Load chapter content on demand
- **Memory-mapped text**: For files > 50MB, use memory-mapped file access

### Startup Optimization
- **Lazy module loading**: Only load parsers for needed formats
- **Preload cache**: Cache recently used files' metadata
- **Deferred initialization**: Audio engine initializes on first use
- **Code splitting**: Split renderer bundle by route

### Rendering Performance
- **Canvas rendering**: Use Canvas API for reading mode (faster than DOM for large text)
- **Offscreen computation**: Calculate page breaks in Web Worker
- **requestAnimationFrame**: Batch display updates
- **Debounced reflow**: Debounce reflow on window resize (16ms)

## Security Considerations
- **Content Security Policy**: Strict CSP in renderer
- **Node integration**: Disabled in renderer; use contextBridge
- **File access**: Only user-initiated file opens; no arbitrary filesystem access
- **Input sanitization**: Sanitize all text before rendering (prevent XSS in HTML-based formats like EPUB)
- **SQLite**: Use parameterized queries; enable WAL mode

## Testing Strategy
- **Unit tests**: Parsers, encoding detection, page layout calculation, DB operations
- **Integration tests**: IPC handlers, file open flow, auto-save flow
- **E2E tests**: Open file → read → bookmark → search → close → reopen → verify position
- **Performance tests**: Large file benchmarks, memory leak detection, startup time measurement
- **Cross-platform tests**: CI matrix (Win/Mac/Linux)
