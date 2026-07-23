# Display & Typography Specification

## Overview

This domain covers the visual rendering engine for text content, including theming, typography controls, background customization, waterline annotations, and display modes. The display system must provide a comfortable, customizable reading experience.

## Requirements

### Requirement: Background Customization (背景自定义)
The system shall support configurable background color, background image, and background image transparency/opacity.

#### Scenario: Set a solid background color
- GIVEN the reader is in reading mode
- WHEN the user selects a solid color from the theme picker
- THEN the reading area background updates to the selected color immediately

#### Scenario: Set a background image with transparency
- GIVEN the user selects a background image
- WHEN the user adjusts the transparency slider (0-100%)
- THEN the background image is rendered behind the text at the specified opacity level

### Requirement: Typography Controls (排版控制)
The system shall provide controls for font family, font size, and bold toggle.

#### Scenario: Change font family
- GIVEN the reader is displaying text content
- WHEN the user selects a different font family from the settings
- THEN all text content re-renders with the new font family within 100ms

#### Scenario: Adjust font size
- GIVEN the reader is displaying text content
- WHEN the user increases or decreases font size (via Ctrl+/- or settings)
- THEN the text reflows and re-renders at the new size, maintaining the current reading position

#### Scenario: Toggle bold
- GIVEN the reader is displaying text
- WHEN the user toggles bold (Ctrl+B)
- THEN all text switches between normal and bold weight

### Requirement: Color Theme System (配色方案系统)
The system shall provide 20 curated color schemes (配色方案) that combine foreground, background, and accent colors into cohesive themes.

#### Scenario: Apply a preset theme
- GIVEN the user opens the theme selector
- WHEN the user selects one of the 20 preset themes
- THEN the reading area, text color, and accent colors all update to match the theme

#### Scenario: Theme persistence
- GIVEN the user has selected a custom theme
- WHEN the application is restarted
- THEN the previously selected theme is restored

### Requirement: Line Spacing & Margins (行间距与边距)
The system shall provide adjustable line spacing, line-start whitespace width, and line-end whitespace width.

#### Scenario: Adjust line spacing
- GIVEN the reader is in reading mode
- WHEN the user changes line spacing (e.g., 1.0, 1.5, 2.0, custom)
- THEN the text reflows with the new line spacing applied

#### Scenario: Adjust start/end margins
- GIVEN the reader is displaying content
- WHEN the user adjusts the line-start or line-end whitespace width
- THEN the text area narrows or widens accordingly, and content reflows

### Requirement: Waterline Annotation (水线功能)
The system shall support a waterline feature that overlays custom text (watermark-style) on the reading area. The waterline content, color, and visibility are all configurable.

#### Scenario: Enable waterline with custom text
- GIVEN the waterline is currently hidden
- WHEN the user enables waterline and sets custom text (e.g., "Draft — Do Not Distribute")
- THEN the specified text appears as a semi-transparent overlay across the reading area

#### Scenario: Change waterline color
- GIVEN the waterline is visible
- WHEN the user changes the waterline color
- THEN the waterline text updates to the new color immediately

#### Scenario: Toggle waterline visibility
- GIVEN the waterline is visible
- WHEN the user toggles waterline off (via Ctrl+L or menu)
- THEN the waterline overlay is hidden; text content remains unchanged

### Requirement: Fullscreen Mode (全屏显示)
The system shall support fullscreen display mode that hides all chrome (menu bar, toolbars, status bar) to maximize the reading area.

#### Scenario: Enter fullscreen
- GIVEN the application window is in normal mode
- WHEN the user presses F11 or selects View → Fullscreen
- THEN all UI chrome is hidden and the reading area expands to fill the entire screen

#### Scenario: Exit fullscreen
- GIVEN the application is in fullscreen mode
- WHEN the user presses ESC or F11
- THEN the application returns to normal windowed mode with all UI elements visible

### Requirement: Simplified/Traditional Chinese Toggle (简繁一键切换)
The system shall provide a one-click toggle to convert displayed text between Simplified Chinese (简体中文) and Traditional Chinese (繁體中文).

#### Scenario: Toggle from Simplified to Traditional
- GIVEN the reader is displaying Simplified Chinese text
- WHEN the user activates the Simplified/Traditional toggle
- THEN all displayed Chinese characters are converted to their Traditional Chinese equivalents in real-time

#### Scenario: Toggle back to Simplified
- GIVEN the reader is displaying Traditional Chinese text (after toggle)
- WHEN the user activates the toggle again
- THEN all characters revert to Simplified Chinese

### Requirement: Display Refresh & Reflow (显示刷新与重排)
The system shall efficiently reflow text content when any display parameter changes, maintaining the user's current reading position.

#### Scenario: Reflow after multiple parameter changes
- GIVEN the user changes font size, line spacing, and theme in quick succession
- WHEN each change is applied
- THEN the display updates smoothly without flickering, and the reading position is preserved
