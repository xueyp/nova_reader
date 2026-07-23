# Media Playback Specification

## Overview

This domain covers the integrated audio/music player that allows users to listen to music while reading. The player supports multiple audio formats, playback controls, equalizer, playlist management, and background playback.

## Requirements

### Requirement: Audio Format Support (音频格式支持)
The system shall support playback of the following audio formats: MP3, WAV, WMA, OGG, FLAC.

#### Scenario: Play an MP3 file
- GIVEN an MP3 file exists on the filesystem
- WHEN the user adds it to the playlist and presses play
- THEN the audio plays through the system audio output

#### Scenario: Play a FLAC file
- GIVEN a FLAC (lossless) audio file
- WHEN the user plays it
- THEN the audio decodes and plays without errors

#### Scenario: Unsupported audio format
- GIVEN a file in an unsupported audio format (e.g., AAC)
- WHEN the user attempts to play it
- THEN the system displays an error message indicating the format is not supported

### Requirement: Playback Controls (播放控制)
The system shall provide full playback controls: Play, Pause, Stop, Previous Track, Next Track, Progress Seeking, Volume Control.

#### Scenario: Play/Pause toggle
- GIVEN a track is loaded in the player
- WHEN the user presses Play/Pause
- THEN playback starts; if already playing, playback pauses

#### Scenario: Seek to position
- GIVEN a track is playing
- WHEN the user drags the progress bar to a new position
- THEN playback jumps to the corresponding position in the track

#### Scenario: Volume control
- GIVEN the player is active
- WHEN the user adjusts the volume slider (0-100%)
- THEN the playback volume changes accordingly

#### Scenario: Skip to next/previous track
- GIVEN a playlist with multiple tracks and a track is currently playing
- WHEN the user presses Next Track
- THEN playback switches to the next track in the playlist

### Requirement: Playback Modes (播放模式)
The system shall support 4 playback modes:
1. Sequential (顺序播放)
2. Single Repeat (单曲循环)
3. Shuffle (随机播放)
4. List Repeat (列表循环)

#### Scenario: Shuffle mode
- GIVEN shuffle mode is active with a playlist of 10 tracks
- WHEN the current track ends
- THEN a random track (not the current one) begins playing

#### Scenario: Single repeat mode
- GIVEN single repeat mode is active
- WHEN the current track reaches the end
- THEN the same track restarts from the beginning

#### Scenario: Sequential mode ends
- GIVEN sequential mode is active and the last track in the playlist is playing
- WHEN the last track ends
- THEN playback stops

### Requirement: 5-Band Equalizer (五段均衡器)
The system shall provide a 5-band graphic equalizer for audio frequency adjustment.

#### Scenario: Adjust equalizer bands
- GIVEN the equalizer panel is open
- WHEN the user adjusts one or more of the 5 frequency bands (e.g., 60Hz, 250Hz, 1kHz, 4kHz, 16kHz)
- THEN the audio output is filtered according to the band settings in real-time

#### Scenario: Preset equalizer profiles
- GIVEN the equalizer has preset profiles (e.g., "Rock", "Jazz", "Classical", "Flat")
- WHEN the user selects a preset
- THEN all 5 bands are set to the preset values

### Requirement: Background Playback (后台播放)
The system shall continue audio playback when the application window is minimized or when the user switches to other applications.

#### Scenario: Playback continues when minimized
- GIVEN a track is playing
- WHEN the user minimizes the application window
- THEN audio playback continues without interruption

#### Scenario: Playback continues during other app usage
- GIVEN a track is playing
- WHEN the user switches to another application (e.g., browser)
- THEN audio playback continues in the background

### Requirement: Playlist Management (播放列表管理)
The system shall support creating, editing, and managing multiple playlists.

#### Scenario: Create a new playlist
- GIVEN the media panel is open
- WHEN the user creates a new playlist with a name
- THEN the playlist appears in the playlist list

#### Scenario: Add files to playlist
- GIVEN a playlist is selected
- WHEN the user adds audio files (via file dialog or drag-and-drop)
- THEN the files are appended to the playlist

#### Scenario: Remove a track from playlist
- GIVEN a track is in the playlist
- WHEN the user removes it
- THEN the track is removed from the playlist (file on disk is not affected)

#### Scenario: Playlist persistence
- GIVEN playlists have been created with tracks
- WHEN the application restarts
- THEN all playlists and their track lists are restored from local storage
