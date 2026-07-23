# File Format Specification

## Overview

This domain covers all file format support, character encoding detection and conversion, and cross-platform line-ending normalization. The system must handle 15 distinct file formats and multiple character encodings with reliable auto-detection.

## Requirements

### Requirement: E-book Format Support (电子书格式支持)
The system shall support opening and parsing the following e-book formats: EPUB, MOBI, PRC, AZW3, AZW, EBK2, MEB.

#### Scenario: Open a valid EPUB file
- GIVEN an EPUB file exists on the local filesystem
- WHEN the user opens the file via File menu or drag-and-drop
- THEN the system parses the EPUB container, extracts chapter structure, and renders the text content in the reading view

#### Scenario: Open a valid MOBI/AZW3 file
- GIVEN a MOBI or AZW3 file exists on the local filesystem
- WHEN the user opens the file
- THEN the system decodes the MOBI/PDB container format and renders the text content

#### Scenario: Open an unsupported or corrupted file
- GIVEN a file with an unrecognized or corrupted format
- WHEN the user attempts to open it
- THEN the system displays an error notification with the specific failure reason and does not crash

### Requirement: Document Format Support (文档格式支持)
The system shall support opening the following document formats: TXT, PDB, UMD, RTF, DOC.

#### Scenario: Open a plain text file
- GIVEN a TXT file encoded in any supported charset
- WHEN the user opens the file
- THEN the system detects the encoding, normalizes line endings, and renders the text

#### Scenario: Open an RTF document
- GIVEN a valid RTF file
- WHEN the user opens the file
- THEN the system parses RTF control words, extracts plain text content, and renders it

#### Scenario: Open a DOC file
- GIVEN a legacy .doc (binary Word) file
- WHEN the user opens the file
- THEN the system extracts the text content from the OLE2 compound document and renders it

### Requirement: Other Format Support (其他格式支持)
The system shall support JAR, APK, and SKY file formats.

#### Scenario: Open a JAR/APK file
- GIVEN a JAR or APK file (Java/Android archive)
- WHEN the user opens the file
- THEN the system treats it as a ZIP container, extracts readable text resources, and presents them

#### Scenario: Open a SKY file
- GIVEN a SKY format file
- WHEN the user opens the file
- THEN the system parses the SKY container and renders the text content

### Requirement: Character Encoding Auto-Detection (字符编码自动检测)
The system shall automatically detect the character encoding of opened files using a multi-stage detection pipeline: BOM check → priority-based attempt → statistical analysis → UTF-8 fallback.

Supported encodings:
- UTF-8
- UTF-7
- Unicode (UTF-16 LE/BE)
- ANSI variants: GBK, GB2312, Big5, Shift-JIS, EUC-KR, ISO-8859-1

#### Scenario: File with BOM marker
- GIVEN a file begins with a UTF-8 BOM (EF BB BF) or UTF-16 BOM (FF FE / FE FF)
- WHEN the system reads the file
- THEN the encoding is immediately determined from the BOM and the file is decoded accordingly

#### Scenario: File without BOM, known high-priority encoding
- GIVEN a file without BOM, encoded in GBK
- WHEN the system performs encoding detection
- THEN the system tries encodings in priority order (UTF-8 → GBK → GB2312 → Big5 → ...) and selects the first encoding that produces valid decoded text

#### Scenario: File with ambiguous encoding resolved by statistical analysis
- GIVEN a file without BOM where multiple encodings produce valid output
- WHEN statistical analysis is performed
- THEN the system uses character frequency analysis (e.g., CJK character distribution) to select the most probable encoding

#### Scenario: Fallback to UTF-8
- GIVEN a file where all detection strategies fail or produce low confidence
- WHEN encoding detection completes
- THEN the system falls back to UTF-8 decoding and displays a notification informing the user of the fallback

### Requirement: Cross-Platform Line Ending Normalization (跨平台换行符处理)
The system shall normalize all line ending formats to an internal representation.

Supported line endings:
- Windows CRLF (`\r\n`)
- DOS CRLF (`\r\n`)
- Unix LF (`\n`)
- Classic Mac CR (`\r`)
- Mac OS X+ LF (`\n`)

#### Scenario: Open a file with Windows line endings
- GIVEN a text file using CRLF line endings
- WHEN the file is loaded into the reader
- THEN line endings are normalized to LF internally and the text is displayed correctly without blank line artifacts

#### Scenario: Open a file with mixed line endings
- GIVEN a file containing a mix of CR, LF, and CRLF line endings
- WHEN the file is loaded
- THEN all line endings are normalized consistently and the text displays correctly

### Requirement: Manual Encoding Override (手动编码切换)
The user shall be able to manually override the detected encoding and re-read the file with the selected encoding.

#### Scenario: User switches encoding from the menu
- GIVEN a file is currently open and displayed
- WHEN the user selects a different encoding from the encoding menu
- THEN the system re-reads the file with the selected encoding and refreshes the display
