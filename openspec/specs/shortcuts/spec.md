# Keyboard Shortcuts Specification

## Overview

This domain defines the complete keyboard shortcut system for the application, covering navigation, editing, display control, and special function keys. All shortcuts must be configurable and conflict-free.

## Requirements

### Requirement: Navigation Shortcuts (导航快捷键)
The system shall provide the following navigation keyboard shortcuts:
- ↓ / ↑: Page down / Page up
- PageDown / PageUp: Navigate by page
- Space: Page down (flip forward)
- Enter: Toggle auto-scroll
- Ctrl+G: Go to specific line number

#### Scenario: Page down with arrow key
- GIVEN the reader is active and displaying content
- WHEN the user presses ↓
- THEN the view scrolls down by one page

#### Scenario: Go to line
- GIVEN the user presses Ctrl+G
- WHEN a line number dialog appears and the user enters a line number
- THEN the reader navigates to the specified line

#### Scenario: Space bar page flip
- GIVEN the reader is active
- WHEN the user presses Space
- THEN the view advances to the next page

### Requirement: Editing Shortcuts (编辑快捷键)
The system shall provide the following editing shortcuts (active in editor mode):
- Ctrl+A: Select all
- Ctrl+C: Copy
- Ctrl+V: Paste
- Ctrl+X: Cut
- Ctrl+F: Find
- Ctrl+R: Replace
- Ctrl+E: Toggle reading/editing mode
- Ctrl+Z: Undo
- Ctrl+Y: Redo

#### Scenario: Copy selected text
- GIVEN text is selected in the editor
- WHEN the user presses Ctrl+C
- THEN the selected text is copied to the clipboard

#### Scenario: Toggle edit mode
- GIVEN the reader is in reading mode
- WHEN the user presses Ctrl+E
- THEN the editor activates with the current content editable

### Requirement: Display Shortcuts (显示快捷键)
The system shall provide the following display control shortcuts:
- F11: Toggle fullscreen
- ESC: Exit fullscreen / close overlay
- Ctrl++ / Ctrl+-: Increase / decrease font size
- Ctrl+B: Toggle bold
- Ctrl+L: Toggle waterline
- Ctrl+T: Toggle always-on-top (window)
- Ctrl+Mouse Wheel: Increase / decrease font size

#### Scenario: Increase font size with keyboard
- GIVEN the reader is displaying content
- WHEN the user presses Ctrl++
- THEN the font size increases by one step

#### Scenario: Increase font size with mouse wheel
- GIVEN the reader is displaying content
- WHEN the user holds Ctrl and scrolls the mouse wheel up
- THEN the font size increases proportionally to scroll amount

#### Scenario: Toggle always-on-top
- GIVEN the window is in normal mode
- WHEN the user presses Ctrl+T
- THEN the window pins to the top of all other windows

#### Scenario: Toggle always-on-top off
- GIVEN the window is pinned on top
- WHEN the user presses Ctrl+T again
- THEN the window returns to normal stacking order

### Requirement: Special Function Keys (特殊功能键)
The system shall support special function keys:
- F12: Boss key (老板键) — instantly hide the application window

#### Scenario: Boss key activation
- GIVEN the application is visible
- WHEN the user presses F12
- THEN the application window is immediately hidden (minimized to tray or hidden)

#### Scenario: Restore after boss key
- GIVEN the application was hidden via F12
- WHEN the user clicks the tray icon or presses the restore shortcut
- THEN the application window reappears in its previous state

### Requirement: Shortcut Customization (快捷键自定义)
The system shall allow users to customize keyboard shortcuts through the settings panel.

#### Scenario: Rebind a shortcut
- GIVEN the user opens the shortcut settings
- WHEN the user selects a command and presses a new key combination
- THEN the new key binding is saved and takes effect immediately

#### Scenario: Detect shortcut conflict
- GIVEN the user attempts to bind a key combination already in use
- WHEN the new binding is entered
- THEN the system warns the user of the conflict and asks for confirmation
