## ADDED Requirements

### Requirement: Navigation Shortcuts (导航快捷键)
The system shall provide: ↓↑ page nav, PageUp/Down, Space page flip, Enter auto-scroll, Ctrl+G go-to-line.

#### Scenario: Page down with arrow
- GIVEN reader is active
- WHEN the user presses ↓
- THEN the view scrolls down one page

#### Scenario: Go to line
- GIVEN the user presses Ctrl+G
- WHEN a line number is entered
- THEN the reader navigates to that line

### Requirement: Editing Shortcuts (编辑快捷键)
The system shall provide: Ctrl+A/C/V/X/F/R/E/Z/Y for standard editing operations.

#### Scenario: Copy
- GIVEN text is selected
- WHEN Ctrl+C is pressed
- THEN text copies to clipboard

#### Scenario: Toggle edit mode
- GIVEN reading mode
- WHEN Ctrl+E is pressed
- THEN editor activates

### Requirement: Display Shortcuts (显示快捷键)
The system shall provide: F11 fullscreen, ESC exit, Ctrl+/- font size, Ctrl+B bold, Ctrl+L waterline, Ctrl+T always-on-top, Ctrl+Wheel font size.

#### Scenario: Increase font with Ctrl++
- GIVEN content is displayed
- WHEN Ctrl++ is pressed
- THEN font size increases one step

#### Scenario: Always-on-top toggle
- GIVEN normal window
- WHEN Ctrl+T is pressed
- THEN window pins above all others

### Requirement: Boss Key (老板键)
The system shall support F12 to instantly hide the application window.

#### Scenario: Hide window
- GIVEN the app is visible
- WHEN F12 is pressed
- THEN the window hides immediately

#### Scenario: Restore
- GIVEN the app was hidden via F12
- WHEN the tray icon is clicked
- THEN the window reappears

### Requirement: Shortcut Customization (快捷键自定义)
The system shall allow users to customize all keyboard shortcuts.

#### Scenario: Rebind shortcut
- GIVEN shortcut settings are open
- WHEN the user assigns a new key to a command
- THEN the new binding takes effect immediately

#### Scenario: Conflict detection
- GIVEN the user enters an already-bound key combo
- WHEN the binding is submitted
- THEN a conflict warning displays
