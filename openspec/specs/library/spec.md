# Library Management Specification

## Overview

This domain covers bookshelf organization, recent file tracking, and book metadata management. The library system provides users with an organized view of their reading collection.

## Requirements

### Requirement: Bookshelf Organization (书架管理)
The system shall provide a bookshelf view where users can organize books into groups, sort them by various criteria, and perform batch operations.

#### Scenario: Create a bookshelf group
- GIVEN the user is in the library view
- WHEN the user creates a new group (e.g., "Sci-Fi Novels")
- THEN the group appears in the sidebar and books can be dragged into it

#### Scenario: Sort books in a group
- GIVEN a bookshelf group contains multiple books
- WHEN the user selects a sort criterion (e.g., by name, by last opened, by date added)
- THEN the books in the group are reordered accordingly

#### Scenario: Batch delete books
- GIVEN multiple books are selected in the bookshelf
- WHEN the user triggers "Remove from Shelf"
- THEN all selected books are removed from the shelf (files on disk are not deleted unless explicitly confirmed)

#### Scenario: Batch move books
- GIVEN multiple books are selected
- WHEN the user drags them to a different group
- THEN all selected books are moved to the target group

### Requirement: Recent Files List (最近打开文件清单)
The system shall maintain a list of recently opened files, defaulting to 50 entries, configurable by the user.

#### Scenario: File appears in recent list
- GIVEN the recent files list is below its maximum capacity
- WHEN the user opens a file
- THEN the file is added to the top of the recent files list

#### Scenario: Duplicate handling
- GIVEN a file is already in the recent files list
- WHEN the user opens the same file again
- THEN the file moves to the top of the list (no duplicate entry)

#### Scenario: Maximum capacity reached
- GIVEN the recent files list has reached the configured maximum (default 50)
- WHEN a new file is opened
- THEN the oldest entry is removed and the new file is added to the top

#### Scenario: Configure recent files limit
- GIVEN the user accesses settings
- WHEN the user changes the recent files limit (e.g., to 100)
- THEN the system applies the new limit; if the current list exceeds it, excess entries are trimmed

### Requirement: Book Metadata Management (图书元数据管理)
The system shall extract and allow editing of book metadata including: title (书名), author (作者), cover image (封面), category/genre (分类), and description.

#### Scenario: Auto-extract metadata
- GIVEN a file with embedded metadata (e.g., EPUB with OPF data) is opened
- WHEN the file is added to the library
- THEN the system extracts title, author, and cover image from the file metadata

#### Scenario: Manual metadata editing
- GIVEN a book in the library
- WHEN the user edits the book's metadata (title, author, category)
- THEN the changes are saved and reflected in the library view

#### Scenario: Cover image display
- GIVEN books with cover images are displayed in the bookshelf
- WHEN the bookshelf is in grid/cover view mode
- THEN each book displays its cover image as the primary visual element

#### Scenario: Metadata persistence
- GIVEN metadata has been set or edited for a book
- WHEN the application restarts
- THEN all metadata is restored from the local database
