## ADDED Requirements

### Requirement: Three-Zone Layout (三区布局)
The application shall use a layout with menu bar + toolbar (top), bookshelf sidebar (left), reading area (center), and status bar (bottom).

#### Scenario: Default layout
- GIVEN first launch
- WHEN the window renders
- THEN all zones are visible in their default positions

#### Scenario: Sidebar toggle
- GIVEN sidebar is visible
- WHEN toggled off
- THEN sidebar collapses and reading area expands

### Requirement: Six-Level Menu System (六级菜单)
The application shall provide 6 menus: File, Edit, View, Reading, Tools, Settings.

#### Scenario: Open File menu
- GIVEN the app is running
- WHEN the user clicks "File"
- THEN the File dropdown appears with relevant actions

#### Scenario: Keyboard menu access
- GIVEN the app is focused
- WHEN Alt+F is pressed
- THEN the File menu opens

### Requirement: Settings Panel (设置面板)
The system shall provide a categorized tab-based settings dialog.

#### Scenario: Open settings
- GIVEN the app is running
- WHEN settings are opened
- THEN a panel with tabs (General, Display, Reading, Editor, Media, Shortcuts, About) appears

#### Scenario: Live preview
- GIVEN settings panel is open
- WHEN a display setting changes
- THEN the change is visible immediately

### Requirement: Notification System (通知系统)
The system shall provide 5 notification types: Info, Success, Warning, Error, Progress.

#### Scenario: Error notification
- GIVEN a file fails to open
- WHEN the error occurs
- THEN an error notification with message displays

#### Scenario: Auto-dismiss
- GIVEN an info notification is shown
- WHEN 5 seconds pass
- THEN it auto-dismisses

#### Scenario: Progress notification
- GIVEN a large file is loading
- WHEN loading takes >1 second
- THEN a progress notification shows percentage
