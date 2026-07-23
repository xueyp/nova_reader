"""
Media player module - audio playback with equalizer and playlists.
"""
import random
import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Callable
from enum import Enum


class PlaybackMode(Enum):
    SEQUENTIAL = "sequential"
    REPEAT_ONE = "repeat_one"
    SHUFFLE = "shuffle"
    REPEAT_ALL = "repeat_all"


@dataclass
class Track:
    file_path: str = ""
    title: str = ""
    artist: str = ""
    album: str = ""
    duration: float = 0.0
    track_order: int = 0

    def display_name(self) -> str:
        if self.title:
            return f"{self.artist} - {self.title}" if self.artist else self.title
        return Path(self.file_path).stem


@dataclass
class Playlist:
    id: int = 0
    name: str = "Default"
    tracks: List[Track] = field(default_factory=list)

    def add_track(self, track: Track):
        track.track_order = len(self.tracks)
        self.tracks.append(track)

    def remove_track(self, index: int):
        if 0 <= index < len(self.tracks):
            self.tracks.pop(index)
            for i, t in enumerate(self.tracks):
                t.track_order = i

    def get_track_count(self):
        return len(self.tracks)


class EqualizerPresets:
    FLAT = {"60": 0, "250": 0, "1k": 0, "4k": 0, "16k": 0}
    ROCK = {"60": 4, "250": 2, "1k": -1, "4k": 3, "16k": 5}
    POP = {"60": -1, "250": 1, "1k": 3, "4k": 2, "16k": -1}
    JAZZ = {"60": 3, "250": 1, "1k": -1, "4k": -2, "16k": -3}
    CLASSICAL = {"60": 4, "250": 3, "1k": -2, "4k": 1, "16k": 4}
    VOCAL = {"60": -2, "250": -1, "1k": 0, "4k": 3, "16k": 2}
    BASS = {"60": 6, "250": 4, "1k": -2, "4k": -1, "16k": 0}
    TREBLE = {"60": -2, "250": -1, "1k": 0, "4k": 5, "16k": 6}

    ALL = {
        "flat": FLAT, "rock": ROCK, "pop": POP,
        "jazz": JAZZ, "classical": CLASSICAL,
        "vocal": VOCAL, "bass": BASS, "treble": TREBLE,
    }


class MediaPlayer:
    """Audio player with playlist management and equalizer."""

    SUPPORTED_FORMATS = {'.mp3', '.wav', '.ogg', '.flac', '.wma'}
    EQ_BANDS = ["60", "250", "1k", "4k", "16k"]

    def __init__(self):
        self._playlists: List[Playlist] = []
        self._current_playlist: Optional[Playlist] = None
        self._current_track_index: int = -1
        self._is_playing: bool = False
        self._is_paused: bool = False
        self._volume: float = 0.7
        self._position: float = 0.0
        self._duration: float = 0.0
        self._playback_mode: PlaybackMode = PlaybackMode.SEQUENTIAL
        self._equalizer_enabled: bool = False
        self._eq_bands: Dict[str, float] = {band: 0 for band in self.EQ_BANDS}
        self._eq_preset: str = "flat"

        self._on_track_end: Optional[Callable] = None
        self._on_state_change: Optional[Callable] = None

        # Create default playlist
        self._playlists.append(Playlist(id=1, name="Default"))

    def get_supported_formats(self):
        return self.SUPPORTED_FORMATS

    def is_format_supported(self, file_path):
        return Path(file_path).suffix.lower() in self.SUPPORTED_FORMATS

    # Playback Controls
    def play(self, playlist_id=None, track_index=None):
        if playlist_id is not None:
            self.set_current_playlist(playlist_id)
        if track_index is not None:
            self._current_track_index = track_index

        if not self._current_playlist or not self._current_playlist.tracks:
            return False

        if self._current_track_index < 0:
            self._current_track_index = 0

        self._is_playing = True
        self._is_paused = False
        self._position = 0.0

        if self._on_state_change:
            self._on_state_change("playing")
        return True

    def pause(self):
        self._is_paused = not self._is_paused
        if self._on_state_change:
            self._on_state_change("paused" if self._is_paused else "playing")

    def stop(self):
        self._is_playing = False
        self._is_paused = False
        self._position = 0.0
        if self._on_state_change:
            self._on_state_change("stopped")

    def next_track(self):
        if not self._current_playlist or not self._current_playlist.tracks:
            return False

        if self._playback_mode == PlaybackMode.REPEAT_ONE:
            self._position = 0.0
        elif self._playback_mode == PlaybackMode.SHUFFLE:
            self._current_track_index = random.randint(0, len(self._current_playlist.tracks) - 1)
            self._position = 0.0
        else:
            self._current_track_index += 1
            if self._current_track_index >= len(self._current_playlist.tracks):
                if self._playback_mode == PlaybackMode.REPEAT_ALL:
                    self._current_track_index = 0
                else:
                    self.stop()
                    return False
            self._position = 0.0
        return True

    def previous_track(self):
        if not self._current_playlist or not self._current_playlist.tracks:
            return False

        if self._playback_mode == PlaybackMode.SHUFFLE:
            self._current_track_index = random.randint(0, len(self._current_playlist.tracks) - 1)
        else:
            self._current_track_index -= 1
            if self._current_track_index < 0:
                self._current_track_index = len(self._current_playlist.tracks) - 1
        self._position = 0.0
        return True

    def seek(self, position):
        self._position = max(0.0, position)

    def set_volume(self, volume):
        self._volume = max(0.0, min(1.0, volume))

    def get_volume(self):
        return self._volume

    def mute(self):
        self._volume = 0.0

    # Playback Mode
    def set_playback_mode(self, mode):
        if isinstance(mode, str):
            mode = PlaybackMode(mode)
        self._playback_mode = mode

    def cycle_mode(self):
        modes = list(PlaybackMode)
        idx = modes.index(self._playback_mode)
        self._playback_mode = modes[(idx + 1) % len(modes)]

    # Equalizer
    def set_equalizer(self, enabled):
        self._equalizer_enabled = enabled

    def set_eq_band(self, band, value):
        if band in self.EQ_BANDS:
            self._eq_bands[band] = max(-12, min(12, value))

    def get_eq_bands(self):
        return dict(self._eq_bands)

    def apply_eq_preset(self, preset_name):
        preset_name = preset_name.lower()
        if preset_name in EqualizerPresets.ALL:
            preset = EqualizerPresets.ALL[preset_name]
            self._eq_bands = dict(preset)
            self._eq_preset = preset_name
            return True
        return False

    def get_eq_presets(self):
        return list(EqualizerPresets.ALL.keys())

    def get_current_eq_preset(self):
        return self._eq_preset

    # Playlist Management
    def create_playlist(self, name):
        pl = Playlist(id=len(self._playlists) + 1, name=name)
        self._playlists.append(pl)
        return pl

    def delete_playlist(self, playlist_id):
        self._playlists = [p for p in self._playlists if p.id != playlist_id]
        if self._current_playlist and self._current_playlist.id == playlist_id:
            self._current_playlist = self._playlists[0] if self._playlists else None

    def get_playlists(self):
        return self._playlists

    def get_playlist(self, playlist_id):
        for p in self._playlists:
            if p.id == playlist_id:
                return p
        return None

    def set_current_playlist(self, playlist_id):
        for p in self._playlists:
            if p.id == playlist_id:
                self._current_playlist = p
                return True
        return False

    def add_track(self, file_path, title="", artist="", album="", playlist_id=None):
        if playlist_id is None:
            if not self._current_playlist:
                return None
            playlist_id = self._current_playlist.id

        pl = self.get_playlist(playlist_id)
        if not pl:
            return None

        track = Track(
            file_path=file_path,
            title=title or Path(file_path).stem,
            artist=artist,
            album=album,
            track_order=len(pl.tracks)
        )
        pl.add_track(track)
        return track

    def remove_track(self, playlist_id, track_index):
        pl = self.get_playlist(playlist_id)
        if pl:
            pl.remove_track(track_index)

    def get_current_track(self):
        if self._current_playlist and 0 <= self._current_track_index < len(self._current_playlist.tracks):
            return self._current_playlist.tracks[self._current_track_index]
        return None

    def get_track_count(self):
        if self._current_playlist:
            return len(self._current_playlist.tracks)
        return 0

    def set_callbacks(self, on_track_end=None, on_state_change=None):
        self._on_track_end = on_track_end
        self._on_state_change = on_state_change

    def get_state(self):
        return {
            "playing": self._is_playing,
            "paused": self._is_paused,
            "volume": self._volume,
            "position": self._position,
            "mode": self._playback_mode.value,
            "current_track": self._current_track_index,
            "eq_enabled": self._equalizer_enabled,
            "eq_preset": self._eq_preset,
        }
