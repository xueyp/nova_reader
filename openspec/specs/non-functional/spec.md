# Non-Functional Requirements Specification

## Overview

This domain defines the performance, compatibility, resource, and quality requirements that constrain the system implementation.

## Requirements

### Requirement: Startup Performance (启动性能)
The system shall meet the following startup time targets:
- Cold start: ≤ 3 seconds (from launch to usable UI)
- Hot start: ≤ 1 second (from taskbar/dock click to usable UI when already in memory)

#### Scenario: Cold start on modest hardware
- GIVEN the application is not running
- WHEN the user launches it on a machine with 4GB RAM and HDD
- THEN the main window with usable UI appears within 3 seconds

#### Scenario: Hot start
- GIVEN the application is minimized to the taskbar
- WHEN the user clicks the taskbar icon
- THEN the window restores to a usable state within 1 second

### Requirement: File Opening Performance (文件打开性能)
The system shall open files within the following time limits:
- Files ≤ 10MB: ≤ 2 seconds from open command to content displayed
- Files up to 200MB: must complete without exceeding 200MB memory usage

#### Scenario: Open a 5MB text file
- GIVEN a 5MB plain text file
- WHEN the user opens it
- THEN the content is fully rendered and readable within 2 seconds

#### Scenario: Open a 150MB file
- GIVEN a 150MB text file
- WHEN the user opens it
- THEN the system loads the file using streaming/chunked reading, displays content progressively, and total memory usage stays below 200MB

### Requirement: Page Turn Latency (翻页响应时间)
The system shall render page transitions within 100ms.

#### Scenario: Page turn latency measurement
- GIVEN a file is open and loaded
- WHEN the user triggers a page turn (keyboard or mouse)
- THEN the new page content is visually rendered within 100 milliseconds

### Requirement: Memory Usage (内存占用)
The system shall not exceed 200MB of RAM under normal operation, including when handling large files.

#### Scenario: Memory usage with large file
- GIVEN a 200MB file is open
- WHEN the user is reading and turning pages
- THEN the application's total memory usage remains at or below 200MB

#### Scenario: Memory usage with multiple features active
- GIVEN a file is open, music is playing, and the editor has been used
- WHEN the system is in steady state
- THEN total memory usage remains below 200MB

### Requirement: Platform Compatibility (平台兼容性)
The system shall run on the following platforms:
- Windows 7 and above (64-bit)
- macOS 10.14 (Mojave) and above
- Linux: Ubuntu 18.04 and above (64-bit)

#### Scenario: Run on Windows 10
- GIVEN a Windows 10 (64-bit) machine
- WHEN the application is installed and launched
- THEN all features function correctly

#### Scenario: Run on macOS 12
- GIVEN a macOS 12 (Monterey) machine
- WHEN the application is installed and launched
- THEN all features function correctly, including native menu bar integration

#### Scenario: Run on Ubuntu 20.04
- GIVEN an Ubuntu 20.04 desktop
- WHEN the application is installed (deb package) and launched
- THEN all features function correctly

### Requirement: Local Data Storage (数据本地化存储)
All user data shall be stored locally using JSON files and SQLite database. No network connectivity shall be required for core functionality.

#### Scenario: Data stored locally
- GIVEN the user has created bookmarks, settings, and playlists
- WHEN no network connection is available
- THEN all data is accessible and functional

#### Scenario: Database integrity
- GIVEN the SQLite database contains library and bookmark data
- WHEN the application crashes unexpectedly
- THEN on next launch, the database is intact and all data is recoverable (WAL mode or equivalent)

### Requirement: Crash Resilience (崩溃恢复)
The system shall handle unexpected errors gracefully without data loss.

#### Scenario: Auto-save prevents data loss
- GIVEN the user is editing a file
- WHEN the application crashes
- THEN the auto-saved version (at most 60 seconds old) is available on next launch

#### Scenario: Corrupted file handling
- GIVEN a corrupted input file
- WHEN the user attempts to open it
- THEN the system displays an error and remains stable (no crash)
