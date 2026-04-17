from __future__ import annotations

from pathlib import Path

import customtkinter as ctk
from tkinter import filedialog, messagebox

from app.player_backend import VlcBackend
from app.utils.artwork import extract_artwork
from app.utils.youtube import YoutubeResolver
from app.widgets.playlist_panel import PlaylistPanel
from app.widgets.transport_bar import TransportBar
from app.widgets.youtube_tab import YoutubeTab
from app.windows.minimal_window import MinimalWindow
from app.windows.pip_window import PiPWindow


AUDIO_EXTS = {'.mp3', '.wav', '.flac', '.aac', '.m4a', '.ogg'}
VIDEO_EXTS = {'.mp4', '.mkv', '.avi', '.mov', '.webm'}


def format_ms(ms: int) -> str:
    total_seconds = max(0, int(ms // 1000))
    minutes, seconds = divmod(total_seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f'{hours:01d}:{minutes:02d}:{seconds:02d}'
    return f'{minutes:02d}:{seconds:02d}'


class PlayerApp(ctk.CTk):
    MODE_NORMAL = 'normal'
    MODE_MINIMAL = 'minimal'
    MODE_PIP = 'pip'

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode('dark')
        ctk.set_default_color_theme('blue')

        self.title('Bare Bones V2')
        self.geometry('1280x780')
        self.minsize(960, 560)

        self.backend = VlcBackend()
        self.youtube = YoutubeResolver()
        self.mode = self.MODE_NORMAL
        self.playlist: list[str] = []
        self.current_index: int = -1
        self._slider_dragging = False

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(self)
        top.grid(row=0, column=0, columnspan=2, sticky='ew', padx=12, pady=(12, 8))
        top.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(top, text='Bare Bones V2', font=ctk.CTkFont(size=24, weight='bold')).grid(
            row=0, column=0, sticky='w', padx=12, pady=10
        )
        self.now_playing = ctk.CTkLabel(top, text='Ready')
        self.now_playing.grid(row=0, column=1, sticky='w', padx=12)
        ctk.CTkButton(top, text='Open File', command=self.open_file).grid(row=0, column=2, padx=6)
        ctk.CTkButton(top, text='Open Files', command=self.open_files).grid(row=0, column=3, padx=6)

        self.player_tabs = ctk.CTkTabview(self)
        self.player_tabs.grid(row=1, column=0, sticky='nsew', padx=(12, 6), pady=(0, 8))
        self.player_tabs.add('Player')
        self.player_tabs.add('Youtube')
        self.player_tabs.add('Log')

        player_tab = self.player_tabs.tab('Player')
        player_tab.grid_columnconfigure(0, weight=1)
        player_tab.grid_rowconfigure(0, weight=1)

        self.video_host = ctk.CTkFrame(player_tab, fg_color='black', corner_radius=16)
        self.video_host.grid(row=0, column=0, sticky='nsew', padx=10, pady=(10, 6))

        self.transport = TransportBar(player_tab)
        self.transport.grid(row=1, column=0, sticky='ew', padx=10, pady=(0, 10))

        self.playlist_panel = PlaylistPanel(self, on_open=self.load_media)
        self.playlist_panel.grid(row=1, column=1, sticky='nsew', padx=(6, 12), pady=(0, 8))

        self.youtube_tab = YoutubeTab(
            self.player_tabs.tab('Youtube'),
            on_queue=self.queue_url,
            on_play_now=self.play_url_now,
        )
        self.youtube_tab.pack(fill='both', expand=True)

        self.log_box = ctk.CTkTextbox(self.player_tabs.tab('Log'))
        self.log_box.pack(fill='both', expand=True, padx=10, pady=10)
        self.log('Application started.')

        self.minimal_window = MinimalWindow(
            self,
            on_prev=self.previous_track,
            on_play_pause=self.toggle_play_pause,
            on_next=self.next_track,
            on_normal=self.show_normal_mode,
            on_pip=self.show_pip_mode,
            on_seek=self._on_minimal_seek,
            on_volume=self.set_volume,
        )
        self.pip_window = PiPWindow(
            self,
            on_prev=self.previous_track,
            on_play_pause=self.toggle_play_pause,
            on_next=self.next_track,
            on_restore=self.show_normal_mode,
            on_close=self.show_normal_mode,
        )

        self._bind_controls()
        self.after(200, lambda: self.backend.bind_to_widget(self.video_host))
        self.after(250, lambda: self.set_volume(50))
        self.after(250, self._tick)
        self.protocol('WM_DELETE_WINDOW', self.on_close)

    def _bind_controls(self) -> None:
        self.transport.prev_btn.configure(command=self.previous_track)
        self.transport.play_btn.configure(command=self.toggle_play_pause)
        self.transport.next_btn.configure(command=self.next_track)
        self.transport.replay_btn.configure(command=self.replay)
        self.transport.pip_btn.configure(command=self.show_pip_mode)
        self.transport.minimal_btn.configure(command=self.show_minimal_mode)
        self.transport.normal_btn.configure(command=self.show_normal_mode)
        self.transport.position_slider.configure(command=self._on_main_seek)
        self.transport.volume_slider.configure(command=self.set_volume)

    def log(self, message: str) -> None:
        self.log_box.insert('end', message + '\n')
        self.log_box.see('end')

    def open_file(self) -> None:
        path = filedialog.askopenfilename(
            filetypes=[('Media Files', '*.mp4 *.mkv *.avi *.mov *.webm *.mp3 *.wav *.flac *.aac *.m4a'), ('All Files', '*.*')]
        )
        if path:
            self.load_media(path)

    def open_files(self) -> None:
        paths = filedialog.askopenfilenames(
            filetypes=[('Media Files', '*.mp4 *.mkv *.avi *.mov *.webm *.mp3 *.wav *.flac *.aac *.m4a'), ('All Files', '*.*')]
        )
        if not paths:
            return
        for path in paths:
            if path not in self.playlist:
                self.playlist.append(path)
        self.playlist_panel.set_items(self.playlist)
        self.load_media(paths[0])

    def load_media(self, path: str) -> None:
        if not Path(path).exists():
            messagebox.showwarning('Missing file', 'That file could not be found.')
            return
        if path not in self.playlist:
            self.playlist.append(path)
            self.playlist_panel.set_items(self.playlist)
        self.current_index = self.playlist.index(path)
        self.playlist_panel.select(path)

        self.backend.load_file(path)
        self.backend.move_output(self._current_video_target())
        self.backend.play()

        title = Path(path).name
        self.now_playing.configure(text=title)
        self.minimal_window.set_title_text(title)
        self._refresh_artwork(path)
        self._set_playing_state(True)
        self.log(f'Loaded media: {path}')

    def _refresh_artwork(self, path: str | None) -> None:
        image = extract_artwork(path) if path else None
        self.minimal_window.set_artwork(image)

    def queue_url(self, url: str) -> None:
        self.log(f'Queued URL: {url}')

    def play_url_now(self, url: str) -> None:
        try:
            resolved = self.youtube.resolve(url)
            self.backend.load_url(resolved.playback_url, resolved.title)
            self.backend.move_output(self._current_video_target())
            self.backend.play()
            self.now_playing.configure(text=resolved.title)
            self.minimal_window.set_title_text(resolved.title)
            self._refresh_artwork(None)
            self._set_playing_state(True)
            self.log(f'Playing URL: {resolved.original_url}')
        except Exception as exc:
            messagebox.showerror('Playback error', f'Could not resolve URL.\n\n{exc}')

    def toggle_play_pause(self) -> None:
        if self.backend.is_playing():
            self.backend.pause()
            self._set_playing_state(False)
            self.log('Paused.')
        else:
            self.backend.play()
            self._set_playing_state(True)
            self.log('Playing.')

    def replay(self) -> None:
        self.backend.replay()
        self._set_playing_state(True)

    def next_track(self) -> None:
        if not self.playlist:
            return
        if self.current_index < 0:
            self.current_index = 0
        elif self.current_index < len(self.playlist) - 1:
            self.current_index += 1
        else:
            self.current_index = 0
        self.load_media(self.playlist[self.current_index])

    def previous_track(self) -> None:
        if not self.playlist:
            return
        if self.current_index <= 0:
            self.current_index = len(self.playlist) - 1
        else:
            self.current_index -= 1
        self.load_media(self.playlist[self.current_index])

    def _set_playing_state(self, is_playing: bool) -> None:
        self.transport.set_playing_state(is_playing)
        self.minimal_window.set_playing_state(is_playing)
        self.pip_window.set_playing_state(is_playing)

    def _current_video_target(self):
        if self.mode == self.MODE_PIP:
            return self.pip_window.video_host
        return self.video_host

    def show_normal_mode(self) -> None:
        self.mode = self.MODE_NORMAL
        self.minimal_window.withdraw()
        self.pip_window.withdraw()
        self.deiconify()
        self.lift()
        self.focus_force()
        self.after(50, lambda: self.backend.move_output(self.video_host))
        self.log('Switched to normal mode.')

    def show_minimal_mode(self) -> None:
        self.mode = self.MODE_MINIMAL
        self.pip_window.withdraw()
        self.minimal_window.deiconify()
        self.minimal_window.lift()
        self.after(50, lambda: self.backend.move_output(self.video_host))
        self.log('Switched to minimal mode.')

    def show_pip_mode(self) -> None:
        self.mode = self.MODE_PIP
        self.minimal_window.withdraw()
        self.pip_window.deiconify()
        self.pip_window.lift()
        self.after(50, lambda: self.backend.move_output(self.pip_window.video_host))
        self.log('Switched to PiP mode.')

    def set_volume(self, value) -> None:
        volume = int(float(value))
        self.backend.set_volume(volume)
        self.transport.volume_slider.set(volume)
        self.minimal_window.volume_slider.set(volume)

    def _on_main_seek(self, value) -> None:
        total = self.backend.get_length()
        if total <= 0:
            return
        target = int(float(value) * total)
        self.backend.set_time(target)

    def _on_minimal_seek(self, value) -> None:
        total = self.backend.get_length()
        if total <= 0:
            return
        target = int(float(value) * total)
        self.backend.set_time(target)

    def _tick(self) -> None:
        current = self.backend.get_time()
        total = self.backend.get_length()
        playing = self.backend.is_playing()

        fraction = (current / total) if total > 0 else 0
        self.transport.position_slider.set(fraction)
        self.minimal_window.progress.set(fraction)
        time_text = f'{format_ms(current)} / {format_ms(total)}'
        self.transport.time_label.configure(text=time_text)
        self.minimal_window.set_time_text(time_text)
        self._set_playing_state(playing)

        self.after(300, self._tick)

    def on_close(self) -> None:
        self.backend.shutdown()
        try:
            self.minimal_window.destroy()
        except Exception:
            pass
        try:
            self.pip_window.destroy()
        except Exception:
            pass
        self.destroy()
