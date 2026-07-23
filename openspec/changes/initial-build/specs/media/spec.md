## ADDED Requirements

### Requirement: Audio Format Support (音频格式支持)
The system shall play MP3, WAV, WMA, OGG, and FLAC audio formats.

#### Scenario: Play MP3
- GIVEN an MP3 file in the playlist
- WHEN the user presses play
- THEN audio plays through system output

#### Scenario: Unsupported format
- GIVEN an unsupported audio format
- WHEN the user attempts playback
- THEN an error message displays

### Requirement: Playback Controls (播放控制)
The system shall provide Play, Pause, Stop, Previous, Next, Seek, and Volume controls.

#### Scenario: Play/Pause
- GIVEN a track is loaded
- WHEN the user presses Play/Pause
- THEN playback toggles

#### Scenario: Seek
- GIVEN a track is playing
- WHEN the user drags the progress bar
- THEN playback jumps to that position

#### Scenario: Volume
- GIVEN the player is active
- WHEN the user adjusts volume
- THEN playback volume changes

### Requirement: 4 Playback Modes (四种播放模式)
The system shall support Sequential, Single Repeat, Shuffle, and List Repeat modes.

#### Scenario: Shuffle
- GIVEN shuffle mode with 10 tracks
- WHEN a track ends
- THEN a random track plays next

#### Scenario: Single repeat
- GIVEN single repeat mode
- WHEN a track ends
- THEN the same track restarts

### Requirement: 5-Band Equalizer (五段均衡器)
The system shall provide a 5-band graphic equalizer (60Hz, 250Hz, 1kHz, 4kHz, 16kHz).

#### Scenario: Adjust bands
- GIVEN the EQ panel is open
- WHEN the user adjusts bands
- THEN audio output filters in real-time

#### Scenario: Apply preset
- GIVEN EQ presets are available
- WHEN the user selects "Rock"
- THEN all 5 bands update to Rock preset values

### Requirement: Background Playback (后台播放)
The system shall continue playback when minimized or when other apps are focused.

#### Scenario: Minimized playback
- GIVEN a track is playing
- WHEN the window is minimized
- THEN audio continues without interruption

### Requirement: Playlist Management (播放列表管理)
The system shall support creating, editing, and persisting multiple playlists.

#### Scenario: Create playlist
- GIVEN the media panel is open
- WHEN the user creates a named playlist
- THEN it appears in the list

#### Scenario: Persistence
- GIVEN playlists exist
- WHEN the application restarts
- THEN all playlists are restored
