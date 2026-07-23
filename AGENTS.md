# PaiPai Novel Reader — AI Agent Guide

## Key Facts

- **Framework**: Python application (not Electron)
- **Entry point**: `src/main/main.py` (defined in package.json)
- **Build command**: `npm run build` (copies source to dist directory)
- **Run command**: `npm start` (uses python3)
- **Project structure**: Standard Python structure with main directory

## Important Constraints

- **Performance**: Cold start ≤ 3s, hot start ≤ 1s, file open ≤ 2s (files ≤ 10MB)
- **Memory**: Must not exceed 200MB even with 200MB files
- **Platform support**: Windows 7+, macOS 10.14+, Linux (Ubuntu 18.04+)
- **Data privacy**: All user data stored locally (JSON + SQLite), no cloud sync required

## Architecture Notes

- Main process: `src/main/` directory
- File format parsers: `src/main/file-parser/`
- Encoding detection: `src/main/encoding/`
- Database operations: `src/main/database/`
- Media playback: `src/main/media/`
- IPC handlers: `src/main/ipc/`

## Development Commands

- Run app: `npm start`
- Build app: `npm run build`
- Tests: No test scripts defined in package.json (likely in openspec or elsewhere)

## Project Details

- This is a novel reader application built with Python
- The project uses OpenSpec for specifications and change management
- All source code is in the root directory (no src/ folder)
- The application is designed to read novels with various formats
- Key features include file parsing, encoding detection, database storage, and media playback
