## ADDED Requirements

### Requirement: Bookshelf Organization (书架管理)
The system shall provide bookshelf with groups, sorting, and batch operations.

#### Scenario: Create a group
- GIVEN the library view is active
- WHEN the user creates a new group
- THEN it appears in the sidebar

#### Scenario: Sort books
- GIVEN a group has books
- WHEN the user selects a sort criterion
- THEN books reorder accordingly

#### Scenario: Batch operations
- GIVEN multiple books are selected
- WHEN the user triggers batch delete or move
- THEN the operation applies to all selected books

### Requirement: Recent Files List (最近打开文件清单)
The system shall maintain a configurable recent files list (default 50).

#### Scenario: File added to recent list
- GIVEN the list is below capacity
- WHEN a file is opened
- THEN it appears at the top of the list

#### Scenario: Capacity management
- GIVEN the list is at maximum (50)
- WHEN a new file is opened
- THEN the oldest entry is removed

#### Scenario: Configure limit
- GIVEN the user changes the limit in settings
- WHEN applied
- THEN the list adjusts to the new limit

### Requirement: Book Metadata Management (图书元数据管理)
The system shall extract and allow editing of book metadata (title, author, cover, category).

#### Scenario: Auto-extract metadata
- GIVEN a file with embedded metadata is opened
- WHEN added to library
- THEN title, author, and cover are extracted

#### Scenario: Manual edit
- GIVEN a book in the library
- WHEN the user edits metadata
- THEN changes are saved and displayed

#### Scenario: Metadata persistence
- GIVEN metadata is set
- WHEN the application restarts
- THEN all metadata is restored
