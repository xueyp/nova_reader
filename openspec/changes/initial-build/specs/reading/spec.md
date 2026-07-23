## ADDED Requirements

### Requirement: Page Navigation (翻页导航)
The system shall support page-by-page navigation via PageUp/PageDown, Space, and arrow keys.

#### Scenario: Navigate forward
- GIVEN content is displayed
- WHEN the user presses PageDown or Space
- THEN the view advances one page

#### Scenario: Page turn latency
- GIVEN a file is open
- WHEN a page turn is triggered
- THEN the new page renders within 100ms

### Requirement: Line-by-Line Scrolling (逐行滚动)
The system shall support ↑↓ arrow key scrolling by line height.

#### Scenario: Scroll down one line
- GIVEN content is displayed
- WHEN the user presses ↓
- THEN content scrolls down by one line

### Requirement: Auto Scroll (自动卷屏)
The system shall support auto-scrolling toggled via Enter key.

#### Scenario: Start auto-scroll
- GIVEN a file is open
- WHEN the user presses Enter
- THEN content begins auto-scrolling at default speed

#### Scenario: Stop auto-scroll
- GIVEN auto-scroll is active
- WHEN the user presses Enter again
- THEN scrolling stops, position maintained

### Requirement: Chapter Navigation (章节导航)
The system shall auto-extract chapter structure and provide a chapter navigation panel.

#### Scenario: Auto-extract chapters
- GIVEN a file with heading patterns is opened
- WHEN loading completes
- THEN a chapter list is built from detected headings

#### Scenario: Jump to chapter
- GIVEN the chapter panel is open
- WHEN the user clicks a chapter
- THEN the reader jumps to that chapter's start

### Requirement: Bookmark System (书签系统)
The system shall support creating, managing, and jumping to bookmarks.

#### Scenario: Add bookmark
- GIVEN the reader is at a position
- WHEN the user triggers "Add Bookmark"
- THEN a bookmark is created and persisted

#### Scenario: Jump to bookmark
- GIVEN bookmarks exist
- WHEN the user selects one
- THEN the reader navigates to that position

#### Scenario: Delete bookmark
- GIVEN a bookmark exists
- WHEN deleted
- THEN it is removed from list and storage

### Requirement: Reading Position Memory (阅读位置记忆)
The system shall remember and restore the last reading position per file.

#### Scenario: Resume reading
- GIVEN the user closed a file at page 42
- WHEN the file is reopened
- THEN the reader restores to page 42

### Requirement: Find and Replace (查找替换)
The system shall support plain text and regex search with replace capability.

#### Scenario: Plain text search
- GIVEN a file is open
- WHEN the user searches for text (Ctrl+F)
- THEN all occurrences are highlighted

#### Scenario: Regex search
- GIVEN regex mode is enabled
- WHEN the user enters a regex pattern
- THEN matches are found using the regex engine

#### Scenario: Replace all
- GIVEN search results are shown
- WHEN the user clicks "Replace All"
- THEN all matches are replaced
