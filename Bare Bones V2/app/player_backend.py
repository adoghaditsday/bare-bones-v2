from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import vlc


class VlcBackend:
    def __init__(self) -> None:
        self.instance = vlc.Instance()
        self.player = self.instance.media_player_new()
        self.current_source: Optional[str] = None
        self.current_title: str = 'Ready'
        self.is_network_source: bool = False
        self._bound_widget = None

    def bind_to_widget(self, widget) -> None:
        widget.update_idletasks()
        handle = int(widget.winfo_id())
        self._bound_widget = widget

        if sys.platform.startswith('win'):
            self.player.set_hwnd(handle)
        elif sys.platform.startswith('linux'):
            self.player.set_xwindow(handle)
        elif sys.platform == 'darwin':
            self.player.set_nsobject(handle)

    def _load_media(self, source: str, title: str, network: bool) -> None:
        media = self.instance.media_new(source)
        self.player.set_media(media)
        self.current_source = source
        self.current_title = title
        self.is_network_source = network

    def load_file(self, path: str) -> None:
        src = str(Path(path))
        self._load_media(src, Path(path).name, network=False)

    def load_url(self, url: str, title: str | None = None) -> None:
        self._load_media(url, title or 'Online Video', network=True)

    def play(self) -> None:
        self.player.play()

    def pause(self) -> None:
        self.player.pause()

    def stop(self) -> None:
        self.player.stop()

    def is_playing(self) -> bool:
        return bool(self.player.is_playing())

    def set_volume(self, volume: int) -> None:
        self.player.audio_set_volume(max(0, min(int(volume), 100)))

    def get_volume(self) -> int:
        value = self.player.audio_get_volume()
        return 50 if value < 0 else value

    def get_time(self) -> int:
        value = self.player.get_time()
        return 0 if value < 0 else value

    def get_length(self) -> int:
        value = self.player.get_length()
        return 0 if value < 0 else value

    def set_time(self, ms: int) -> None:
        self.player.set_time(max(0, int(ms)))

    def set_position_from_slider(self, value: int, maximum: int) -> None:
        if maximum <= 0:
            return
        self.set_time(value)

    def replay(self) -> None:
        self.set_time(0)
        self.play()

    def move_output(self, widget) -> None:
        """Rebind the VLC video surface without intentionally reloading media."""
        current_time = self.get_time()
        was_playing = self.is_playing()
        self.bind_to_widget(widget)
        if current_time > 0:
            try:
                self.set_time(current_time)
            except Exception:
                pass
        if was_playing:
            try:
                self.play()
            except Exception:
                pass

    def shutdown(self) -> None:
        try:
            self.stop()
        except Exception:
            pass
        try:
            self.player.set_media(None)
        except Exception:
            pass
