import logging
import os
import re
import time
from threading import RLock

from mpd import MPDClient, CommandError, ConnectionError

from SpotBox.Events import post_event, subscribe


class MPD:
    AUDIO_EXTENSIONS = (".mp3", ".flac", ".wav", ".ogg", ".m4a", ".opus", ".aac", ".wma")

    def __init__(self, config):
        self.config = config
        self.socket_path = os.path.expanduser(config.getMpdSocketPath())
        self.music_directory = os.path.abspath(os.path.expanduser(config.getMusicDirectory()))
        self.mpd = None
        self._lock = RLock()

        subscribe('play_new_song', self.eventNewSong)
        subscribe('status_bluetooth', self.eventStatusBluetoothChanged)

        self.connect()

    def connect(self, max_retries=10, retry_delay=0.5):
        for attempt in range(max_retries):
            client = MPDClient()
            try:
                client.connect(self.socket_path)
                client.ping()
                self.mpd = client
                return
            except (ConnectionError, CommandError):
                if attempt == max_retries - 1:
                    raise
                time.sleep(retry_delay)

    def eventStatusBluetoothChanged(self, type, data, data2=None):
        if data == False:
            self.pause()

    def eventNewSong(self, type, data, data2=None):
        self.playSomethingNew(data)

    @staticmethod
    def _natural_key(name):
        return [int(part) if part.isdigit() else part.lower()
                for part in re.split(r"(\d+)", name)]

    def _tracks(self, playlist):
        folder = os.path.abspath(os.path.join(self.music_directory, playlist))
        if os.path.commonpath((self.music_directory, folder)) != self.music_directory:
            logging.error("Playlist is outside the music directory: " + playlist)
            return []
        if not os.path.isdir(folder):
            logging.error("Playlist directory not found: " + folder)
            return []

        tracks = []
        for root, directories, files in os.walk(folder):
            directories.sort(key=self._natural_key)
            for filename in files:
                if filename.lower().endswith(self.AUDIO_EXTENSIONS):
                    tracks.append(os.path.join(root, filename))

        return sorted(tracks, key=lambda path: self._natural_key(os.path.relpath(path, folder)))

    def convertToPlaylist(self, value):
        if value is None:
            return False

        value = str(value).strip()
        if value.startswith("mpd:"):
            value = value[4:]

        if not value or value.startswith("spotify:") or "://" in value:
            logging.error("Invalid MPD playlist: " + value)
            return False
        return value

    def playSomethingNew(self, playlist):
        playlist = self.convertToPlaylist(playlist)
        if playlist == False:
            return False

        tracks = self._tracks(playlist)
        if not tracks:
            logging.error("No audio files found for playlist: " + playlist)
            return False

        print("Playing: " + playlist, flush=True)
        with self._lock:
            self.mpd.clear()
            for track in tracks:
                self.mpd.add(os.path.relpath(track, self.music_directory))
            self.mpd.play(0)
        post_event("status_playing", True)
        return True

    def shuffle(self, shuffle):
        with self._lock:
            self.mpd.random(int(shuffle))

    def isPlaying(self):
        with self._lock:
            return self.mpd.status().get("state") == "play"

    def playPause(self):
        if self.isPlaying():
            self.pause()
        else:
            self.play()

    def play(self):
        with self._lock:
            self.mpd.play()
        post_event("status_playing", True)

    def pause(self):
        with self._lock:
            self.mpd.pause(1)
        post_event("status_playing", False)

    def next(self):
        with self._lock:
            self.mpd.next()

    def previous(self):
        with self._lock:
            self.mpd.previous()
