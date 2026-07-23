# Editor Specification

## Overview

This domain covers the integrated text editing functionality. The reader includes a full-featured text editor that can be toggled via Ctrl+E, allowing users to modify the content of opened text files directly.

## Requirements

### Requirement: Reading/Editing Mode Toggle (阅读/编辑模式切换)
The system shall provide a seamless toggle between reading mode and editing mode via Ctrl+E.

#### Scenario: Switch to editing mode
- GIVEN the reader is in reading/display mode
- WHEN the user presses Ctrl+E
- THEN the interface switches to editing mode with an editable text area, cursor, and editing toolbar

#### Scenario: Switch back to reading mode
- GIVEN the editor is active
- WHEN the user presses Ctrl+E again
- THEN the interface returns to reading mode with the modified content rendered

### Requirement: Clipboard Operations (剪贴板操作)
The system shall support standard clipboard operations: Select All (Ctrl+A), Copy (Ctrl+C), Cut (Ctrl+X), Paste (Ctrl+V).

#### Scenario: Select all and copy
- GIVEN the editor is active with text content
- WHEN the user presses Ctrl+A followed by Ctrl+C
- THEN all text is selected and copied to the system clipboard

#### Scenario: Cut text
- GIVEN text is selected in the editor
- WHEN the user presses Ctrl+X
- THEN the selected text is removed and placed on the clipboard

#### Scenario: Paste from clipboard
- GIVEN the cursor is positioned in the editor
- WHEN the user presses Ctrl+V
- THEN the clipboard content is inserted at the cursor position

### Requirement: Find and Replace in Editor (编辑器查找替换)
The editor shall support find and replace with both plain text and regular expression modes. Unlike read-only search, the editor allows in-place editing of replacement text.

#### Scenario: Find and replace with regex
- GIVEN the editor is active
- WHEN the user opens Find/Replace (Ctrl+F or Ctrl+R), enables regex, and enters a pattern and replacement
- THEN all matches are highlighted and the user can replace individually or all at once

#### Scenario: Iterative replace
- GIVEN search results are highlighted
- WHEN the user clicks "Replace" (not "Replace All")
- THEN only the current match is replaced and focus moves to the next match

### Requirement: Auto-Formatting (自动排版)
The system shall provide an auto-formatting feature that cleans up and normalizes text layout (e.g., removing extra blank lines, normalizing indentation, fixing paragraph breaks).

#### Scenario: Auto-format a messy text file
- GIVEN a text file with inconsistent formatting (mixed indentation, extra blank lines, no paragraph breaks)
- WHEN the user triggers auto-format
- THEN the text is reformatted with consistent indentation, normalized blank lines, and proper paragraph structure

#### Scenario: Auto-format preserves content
- GIVEN any text content
- WHEN auto-format is applied
- THEN no actual text content is lost or altered; only whitespace and formatting structure changes

### Requirement: Undo/Redo (撤销/重做)
The editor shall maintain an undo/redo history stack for all editing operations.

#### Scenario: Undo an edit
- GIVEN the user has made one or more edits in the editor
- WHEN the user presses Ctrl+Z
- THEN the last edit is reversed

#### Scenario: Redo an undone edit
- GIVEN the user has undone one or more edits
- WHEN the user presses Ctrl+Y
- THEN the most recently undone edit is re-applied

#### Scenario: Undo stack limit
- GIVEN the undo history has reached its maximum depth
- WHEN a new edit is made
- THEN the oldest entry in the undo stack is discarded

### Requirement: Auto-Save (自动保存)
The editor shall automatically save changes at a configurable interval (default: 60 seconds) to prevent data loss.

#### Scenario: Auto-save triggers
- GIVEN the user has made unsaved edits in the editor
- WHEN 60 seconds elapse since the last save
- THEN the current content is automatically saved to disk

#### Scenario: Auto-save indicator
- GIVEN auto-save is active
- WHEN the auto-save completes
- THEN a subtle indicator (e.g., status bar text or icon) shows the save status

#### Scenario: Auto-save on mode switch
- GIVEN the user has unsaved edits
- WHEN the user switches from editing mode to reading mode (Ctrl+E)
- THEN any unsaved changes are saved before the mode switch
