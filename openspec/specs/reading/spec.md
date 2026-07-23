# Reading Features Specification

## Overview

This domain covers the core reading experience features including pagination, scrolling, auto-scroll, chapter navigation, bookmarks, reading position memory, and find/replace within text content.

## Requirements

### Requirement: Page Navigation (翻页导航)
The system shall support page-by-page navigation using PageUp/PageDown keys, Space bar, and mouse/trackpad gestures.

#### Scenario: Navigate forward one page
- GIVEN the reader is displaying a page of content
- WHEN the user presses PageDown or Space
- THEN the view advances to the next page of content

#### Scenario: Navigate backward one page
- GIVEN the reader is displaying a page of content
- WHEN the user presses PageUp
- THEN the view moves to the previous page

#### Scenario: Page transition performance
- GIVEN a file is open and loaded
- WHEN the user triggers a page turn
- THEN the new page renders within 100ms

### Requirement: Line-by-Line Scrolling (逐行滚动)
The system shall support smooth line-by-line scrolling using the ↑ and ↓ arrow keys, in addition to page-based navigation.

#### Scenario: Scroll down one line
- GIVEN the reader is in scroll mode or the user presses ↓
- WHEN the user presses the ↓ arrow key
- THEN the content scrolls down by one line height

#### Scenario: Scroll up one line
- GIVEN the reader is displaying content
- WHEN the user presses the ↑ arrow key
- THEN the content scrolls up by one line height

### Requirement: Auto Scroll (自动卷屏)
The system shall support automatic scrolling (auto-read mode) that continuously advances the text at a configurable speed. Toggled via Enter key.

#### Scenario: Start auto-scroll
- GIVEN a file is open in the reader
- WHEN the user presses Enter
- THEN the content begins auto-scrolling at the default speed

#### Scenario: Stop auto-scroll
- GIVEN auto-scroll is active
- WHEN the user presses Enter again
- THEN auto-scroll stops and the current position is maintained

#### Scenario: Auto-scroll speed adjustment
- GIVEN auto-scroll is active
- WHEN the user adjusts the scroll speed
- THEN the scrolling speed changes in real-time without interruption

### Requirement: Chapter Navigation (章节导航)
The system shall automatically extract a table of contents (chapter list) from the opened file and provide a chapter navigation panel for quick jumping.

#### Scenario: Auto-extract chapters
- GIVEN a file with chapter-like headings is opened
- WHEN the file finishes loading
- THEN the system detects heading patterns (e.g., "Chapter 1", "第X章", numbered sections) and builds a chapter list

#### Scenario: Jump to a chapter
- GIVEN the chapter navigation panel is open
- WHEN the user clicks on a chapter entry
- THEN the reader jumps to the beginning of that chapter

#### Scenario: Manual chapter table
- GIVEN a file without detectable chapters (e.g., plain text novel)
- WHEN the user opens the chapter panel
- THEN the system shows a message indicating no chapters were detected and offers to create manual markers

### Requirement: Bookmark System (书签系统)
The system shall allow users to create, manage, and jump to bookmarks at any position in the text.

#### Scenario: Add a bookmark
- GIVEN the reader is displaying content at a specific position
- WHEN the user triggers "Add Bookmark" (via menu or shortcut)
- THEN a bookmark is created at the current position with an auto-generated label (e.g., page number or surrounding text snippet)

#### Scenario: Jump to a bookmark
- GIVEN the bookmark panel is open showing saved bookmarks
- WHEN the user selects a bookmark
- THEN the reader navigates to the bookmarked position

#### Scenario: Delete a bookmark
- GIVEN a bookmark exists in the bookmark list
- WHEN the user deletes it
- THEN the bookmark is removed from the list and persistent storage

#### Scenario: Bookmark persistence
- GIVEN bookmarks have been created for a file
- WHEN the file is closed and reopened
- THEN all bookmarks for that file are restored

### Requirement: Reading Position Memory (阅读位置记忆)
The system shall remember the last reading position for each opened file and automatically restore it when the file is reopened.

#### Scenario: Resume reading
- GIVEN the user was reading a file and closed it at page 42
- WHEN the user reopens the same file
- THEN the reader automatically navigates to page 42 (or the equivalent position)

#### Scenario: Position accuracy after display changes
- GIVEN the reading position is saved
- WHEN the user changes font size or window dimensions before reopening
- THEN the system restores the position as closely as possible based on text offset rather than page number

### Requirement: Find and Replace (查找替换)
The system shall provide text search functionality supporting both plain text search and regular expression search, with optional replace capability.

#### Scenario: Plain text search
- GIVEN a file is open
- WHEN the user opens Find (Ctrl+F) and enters a search term
- THEN all occurrences are highlighted and the first match is navigated to

#### Scenario: Regex search
- GIVEN the user enables regex mode in the Find dialog
- WHEN the user enters a regular expression pattern
- THEN the system searches using the regex engine and highlights all matches

#### Scenario: Replace all occurrences
- GIVEN search results are displayed
- WHEN the user enters replacement text and clicks "Replace All"
- THEN all matched instances are replaced and the display updates
