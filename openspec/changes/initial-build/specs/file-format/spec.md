## ADDED Requirements

### Requirement: E-book Format Support (电子书格式支持)
The system shall support opening and parsing 7 e-book formats: EPUB, MOBI, PRC, AZW3, AZW, EBK2, MEB.

#### Scenario: Open a valid EPUB file
- GIVEN an EPUB file exists on the local filesystem
- WHEN the user opens the file via File menu or drag-and-drop
- THEN the system parses the EPUB container, extracts chapter structure, and renders the text content

#### Scenario: Open a valid MOBI/AZW3 file
- GIVEN a MOBI or AZW3 file exists on the local filesystem
- WHEN the user opens the file
- THEN the system decodes the MOBI/PDB container and renders the text content

#### Scenario: Handle corrupted file gracefully
- GIVEN a corrupted or truncated e-book file
- WHEN the user attempts to open it
- THEN the system displays an error notification and does not crash

### Requirement: Document Format Support (文档格式支持)
The system shall support opening TXT, PDB, UMD, RTF, and DOC document formats.

#### Scenario: Open a plain text file with automatic encoding detection
- GIVEN a TXT file in any supported encoding
- WHEN the user opens the file
- THEN the system detects encoding, normalizes line endings, and renders the text

#### Scenario: Open an RTF document
- GIVEN a valid RTF file
- WHEN the user opens the file
- THEN the system extracts plain text from RTF control sequences and renders it

### Requirement: Other Format Support (其他格式支持)
The system shall support JAR, APK, and SKY file formats.

#### Scenario: Open a JAR/APK file
- GIVEN a JAR or APK file
- WHEN the user opens the file
- THEN the system extracts readable text resources from the ZIP container

### Requirement: Character Encoding Auto-Detection (字符编码自动检测)
The system shall auto-detect file encoding using a 4-stage pipeline: BOM → priority attempt → statistical analysis → UTF-8 fallback.

Supported encodings: UTF-8, UTF-7, UTF-16 LE/BE, GBK, GB2312, Big5, Shift-JIS, EUC-KR, ISO-8859-1.

#### Scenario: File with BOM marker
- GIVEN a file with UTF-8 BOM (EF BB BF)
- WHEN the system reads the file
- THEN encoding is immediately determined from the BOM

#### Scenario: Statistical analysis resolves ambiguity
- GIVEN a file without BOM where multiple encodings are valid
- WHEN statistical analysis is performed
- THEN the system selects the encoding with highest character frequency confidence

#### Scenario: Fallback to UTF-8
- GIVEN all detection strategies fail
- WHEN encoding detection completes
- THEN the system falls back to UTF-8 and notifies the user

### Requirement: Cross-Platform Line Ending Normalization (跨平台换行符处理)
The system shall normalize Windows CRLF, DOS CRLF, Unix LF, Mac CR, and Mac OS X LF line endings.

#### Scenario: Open a file with Windows line endings
- GIVEN a text file using CRLF line endings
- WHEN the file is loaded
- THEN line endings are normalized to LF internally without display artifacts

### Requirement: Manual Encoding Override (手动编码切换)
The user shall be able to manually select an encoding and re-read the file.

#### Scenario: User switches encoding
- GIVEN a file is open and displayed
- WHEN the user selects a different encoding
- THEN the system re-reads and re-renders with the selected encoding
