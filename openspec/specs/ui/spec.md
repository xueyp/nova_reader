# UI & Interaction Specification

## Overview

This domain defines the user interface layout, menu structure, settings panel, and notification system. The UI must be intuitive, responsive, and consistent across all supported platforms.

## Requirements

### Requirement: Three-Zone Layout (三区布局)
The application shall use a three-zone layout consisting of:
1. **Top zone**: Menu bar + Toolbar
2. **Left zone**: Bookshelf sidebar
3. **Center zone**: Reading/display area
4. **Bottom zone**: Status bar

#### Scenario: Default layout on first launch
- GIVEN the application is launched for the first time
- WHEN the main window renders
- THEN the layout shows the menu bar and toolbar at top, bookshelf sidebar on the left, reading area in the center, and status bar at the bottom

#### Scenario: Sidebar toggle
- GIVEN the bookshelf sidebar is visible
- WHEN the user toggles the sidebar (via menu or shortcut)
- THEN the sidebar collapses and the reading area expands to fill the space

#### Scenario: Responsive layout on resize
- GIVEN the user resizes the application window
- WHEN the window becomes narrower
- THEN the layout adjusts proportionally; the reading area maintains minimum usability

### Requirement: Six-Level Menu System (六级菜单体系)
The application shall provide a menu bar with 6 top-level menus:
1. **File (文件)**: Open, Open Recent, Save, Close, Exit
2. **Edit (编辑)**: Undo, Redo, Cut, Copy, Paste, Find, Replace, Select All, Auto-Format
3. **View (视图)**: Fullscreen, Sidebar Toggle, Font Size, Theme, Waterline, Always-on-Top
4. **Reading (阅读)**: Chapter Nav, Bookmarks, Auto-Scroll, Simplified/Traditional Toggle, Go to Line
5. **Tools (工具)**: Editor Mode, Music Player, Encoding, Boss Key Settings
6. **Settings (设置)**: Preferences, Shortcut Config, About

#### Scenario: Access File menu
- GIVEN the application is running
- WHEN the user clicks "File" in the menu bar
- THEN a dropdown menu appears with File-related actions

#### Scenario: Keyboard menu access
- GIVEN the application is focused
- WHEN the user presses Alt+F
- THEN the File menu dropdown opens

### Requirement: Settings Panel (设置面板)
The system shall provide a settings dialog organized into categorized tab pages covering all configurable aspects of the application.

#### Scenario: Open settings
- GIVEN the application is running
- WHEN the user opens Settings (via menu or shortcut)
- THEN a modal/panel appears with categorized tabs (General, Display, Reading, Editor, Media, Shortcuts, About)

#### Scenario: Change a setting
- GIVEN the settings panel is open on the Display tab
- WHEN the user changes a setting (e.g., default font size)
- THEN the change takes effect immediately (live preview where applicable)

#### Scenario: Settings persistence
- GIVEN the user has modified settings
- WHEN the application is restarted
- THEN all modified settings are restored from local storage

### Requirement: Notification System (通知系统)
The system shall provide 5 types of notifications:
1. **Info (信息)**: General informational messages
2. **Success (成功)**: Operation completed successfully
3. **Warning (警告)**: Non-critical issues or suggestions
4. **Error (错误)**: Operation failures requiring attention
5. **Progress (进度)**: Long-running operation progress

#### Scenario: Display an error notification
- GIVEN a file fails to open due to corruption
- WHEN the error occurs
- THEN an error notification appears with a descriptive message and an "OK" button to dismiss

#### Scenario: Auto-dismiss notification
- GIVEN an info notification is displayed
- WHEN 5 seconds elapse without user interaction
- THEN the notification auto-dismisses

#### Scenario: Progress notification
- GIVEN a large file (50MB+) is being opened
- WHEN the file loading takes more than 1 second
- THEN a progress notification shows the loading percentage
