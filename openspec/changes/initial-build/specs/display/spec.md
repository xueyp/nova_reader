## ADDED Requirements

### Requirement: Background Customization (背景自定义)
The system shall support background color, background image, and image transparency adjustment.

#### Scenario: Set solid background color
- GIVEN the reader is in reading mode
- WHEN the user selects a solid color
- THEN the reading area background updates immediately

#### Scenario: Set background image with transparency
- GIVEN the user selects a background image
- WHEN the user adjusts transparency (0-100%)
- THEN the image renders behind text at the specified opacity

### Requirement: Typography Controls (排版控制)
The system shall provide font family, font size, and bold toggle controls.

#### Scenario: Change font family
- GIVEN text is displayed
- WHEN the user selects a new font family
- THEN all text re-renders with the new font within 100ms

#### Scenario: Adjust font size
- GIVEN text is displayed
- WHEN font size changes via Ctrl+/- or settings
- THEN text reflows maintaining reading position

#### Scenario: Toggle bold
- GIVEN text is displayed
- WHEN the user presses Ctrl+B
- THEN all text switches between normal and bold weight

### Requirement: 20 Preset Color Themes (20套精选配色方案)
The system shall provide 20 curated color schemes combining foreground, background, and accent colors.

#### Scenario: Apply a preset theme
- GIVEN the theme selector is open
- WHEN the user selects one of 20 presets
- THEN reading area, text color, and accents update to match

#### Scenario: Theme persists across sessions
- GIVEN a theme is selected
- WHEN the application restarts
- THEN the theme is restored

### Requirement: Line Spacing & Margins (行间距与边距)
The system shall provide adjustable line spacing, line-start and line-end whitespace widths.

#### Scenario: Adjust line spacing
- GIVEN the reader is active
- WHEN the user changes line spacing
- THEN text reflows with new spacing

### Requirement: Waterline Annotation (水线功能)
The system shall support configurable watermark-style text overlay with custom content, color, and visibility.

#### Scenario: Enable waterline
- GIVEN waterline is hidden
- WHEN the user enables it with custom text
- THEN the text appears as semi-transparent overlay

#### Scenario: Toggle waterline
- GIVEN waterline is visible
- WHEN the user toggles it off (Ctrl+L)
- THEN the overlay is hidden

### Requirement: Fullscreen Mode (全屏显示)
The system shall support fullscreen mode hiding all UI chrome (F11 to toggle).

#### Scenario: Enter fullscreen
- GIVEN normal window mode
- WHEN the user presses F11
- THEN all chrome hides and reading area fills the screen

### Requirement: Simplified/Traditional Chinese Toggle (简繁一键切换)
The system shall provide one-click conversion between Simplified and Traditional Chinese.

#### Scenario: Toggle to Traditional Chinese
- GIVEN Simplified Chinese text is displayed
- WHEN the user activates the toggle
- THEN all characters convert to Traditional Chinese in real-time

### Requirement: Display Reflow (显示重排)
The system shall efficiently reflow text when display parameters change, preserving reading position.

#### Scenario: Reflow after multiple changes
- GIVEN the user changes font, spacing, and theme
- WHEN changes are applied
- THEN display updates without flicker, position preserved
