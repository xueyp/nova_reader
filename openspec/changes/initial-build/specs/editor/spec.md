## ADDED Requirements

### Requirement: Reading/Editing Mode Toggle (阅读/编辑模式切换)
The system shall toggle between reading and editing modes via Ctrl+E.

#### Scenario: Switch to editing
- GIVEN reading mode is active
- WHEN the user presses Ctrl+E
- THEN the editor activates with editable content

#### Scenario: Switch to reading
- GIVEN editor is active
- WHEN the user presses Ctrl+E again
- THEN reading mode restores with modified content

### Requirement: Clipboard Operations (剪贴板操作)
The system shall support Ctrl+A/C/X/V for select all, copy, cut, and paste.

#### Scenario: Copy
- GIVEN text is selected in editor
- WHEN the user presses Ctrl+C
- THEN text is copied to clipboard

#### Scenario: Paste
- GIVEN cursor is in editor
- WHEN the user presses Ctrl+V
- THEN clipboard content inserts at cursor

### Requirement: Find and Replace in Editor (编辑器查找替换)
The editor shall support find/replace with plain text and regex, allowing in-place editing.

#### Scenario: Regex replace
- GIVEN editor is active
- WHEN the user enters regex pattern and replacement
- THEN matches are found and replaceable individually or all at once

### Requirement: Auto-Formatting (自动排版)
The system shall provide text auto-formatting to normalize whitespace and structure.

#### Scenario: Auto-format
- GIVEN messy text with inconsistent formatting
- WHEN auto-format is triggered
- THEN text is reformatted without content loss

### Requirement: Undo/Redo (撤销/重做)
The editor shall maintain undo/redo history.

#### Scenario: Undo
- GIVEN edits have been made
- WHEN the user presses Ctrl+Z
- THEN the last edit reverses

#### Scenario: Redo
- GIVEN edits have been undone
- WHEN the user presses Ctrl+Y
- THEN the undone edit re-applies

### Requirement: Auto-Save (自动保存)
The editor shall auto-save every 60 seconds (configurable).

#### Scenario: Auto-save triggers
- GIVEN unsaved edits exist
- WHEN 60 seconds elapse
- THEN content is automatically saved

#### Scenario: Save on mode switch
- GIVEN unsaved edits exist
- WHEN the user switches to reading mode
- THEN changes save before mode switch
