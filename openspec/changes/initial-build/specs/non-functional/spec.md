## ADDED Requirements

### Requirement: Startup Performance (启动性能)
Cold start ≤ 3s, hot start ≤ 1s.

#### Scenario: Cold start
- GIVEN the app is not running
- WHEN launched on 4GB RAM / HDD machine
- THEN usable UI appears within 3 seconds

#### Scenario: Hot start
- GIVEN the app is minimized
- WHEN the taskbar icon is clicked
- THEN window restores within 1 second

### Requirement: File Opening Performance (文件打开性能)
Files ≤ 10MB open within 2s; files up to 200MB supported within 200MB memory.

#### Scenario: Open 5MB file
- GIVEN a 5MB text file
- WHEN opened
- THEN content renders within 2 seconds

#### Scenario: Open 150MB file
- GIVEN a 150MB text file
- WHEN opened
- THEN content loads progressively, memory stays ≤ 200MB

### Requirement: Page Turn Latency (翻页响应)
Page turns render within 100ms.

#### Scenario: Measure latency
- GIVEN a file is open
- WHEN a page turn is triggered
- THEN the new page renders within 100ms

### Requirement: Memory Usage (内存占用)
Total memory ≤ 200MB under normal operation.

#### Scenario: Large file + all features
- GIVEN a 200MB file open, music playing, editor used
- WHEN in steady state
- THEN memory ≤ 200MB

### Requirement: Platform Compatibility (平台兼容性)
Support Windows 7+, macOS 10.14+, Ubuntu 18.04+.

#### Scenario: Windows 10
- GIVEN Windows 10 64-bit
- WHEN installed and launched
- THEN all features work correctly

#### Scenario: macOS 12
- GIVEN macOS 12
- WHEN installed and launched
- THEN all features work including native menu integration

#### Scenario: Ubuntu 20.04
- GIVEN Ubuntu 20.04
- WHEN installed via .deb
- THEN all features work correctly

### Requirement: Local Data Storage (数据本地化存储)
All data stored locally via JSON + SQLite; no network required.

#### Scenario: Offline operation
- GIVEN no network connection
- WHEN using bookmarks, settings, playlists
- THEN all data is accessible

#### Scenario: Crash recovery
- GIVEN SQLite database has data
- WHEN the app crashes
- THEN on restart, data is intact (WAL mode)

### Requirement: Crash Resilience (崩溃恢复)
The system shall handle errors gracefully without data loss.

#### Scenario: Auto-save recovery
- GIVEN the user is editing
- WHEN the app crashes
- THEN auto-saved version (≤60s old) is available on restart
