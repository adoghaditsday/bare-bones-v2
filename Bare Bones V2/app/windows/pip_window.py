from __future__ import annotations

import customtkinter as ctk


class PiPWindow(ctk.CTkToplevel):
    def __init__(self, master, on_prev, on_play_pause, on_next, on_restore, on_close):
        super().__init__(master)
        self.withdraw()
        self.title('PiP')
        self.geometry('480x270+200+200')
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self._drag_x = 0
        self._drag_y = 0

        self.video_host = ctk.CTkFrame(self, corner_radius=18, fg_color='black')
        self.video_host.pack(fill='both', expand=True)

        self.overlay = ctk.CTkFrame(self.video_host, fg_color='#111111', corner_radius=18)
        self.overlay.place(relx=0.5, rely=0.90, anchor='s')
        self.overlay.lower()

        self.prev_btn = ctk.CTkButton(self.overlay, text='⏮', width=42, command=on_prev)
        self.play_btn = ctk.CTkButton(self.overlay, text='▶', width=42, command=on_play_pause)
        self.next_btn = ctk.CTkButton(self.overlay, text='⏭', width=42, command=on_next)
        self.restore_btn = ctk.CTkButton(self.overlay, text='▣', width=42, command=on_restore)
        self.close_btn = ctk.CTkButton(self.overlay, text='✕', width=42, command=on_close)
        for widget in [self.prev_btn, self.play_btn, self.next_btn, self.restore_btn, self.close_btn]:
            widget.pack(side='left', padx=4, pady=6)

        for target in [self, self.video_host]:
            target.bind('<Enter>', self._show_overlay)
            target.bind('<Leave>', self._hide_overlay)
            target.bind('<ButtonPress-1>', self._start_drag)
            target.bind('<B1-Motion>', self._drag)

    def _start_drag(self, event):
        self._drag_x = event.x_root - self.winfo_x()
        self._drag_y = event.y_root - self.winfo_y()

    def _drag(self, event):
        self.geometry(f'+{event.x_root - self._drag_x}+{event.y_root - self._drag_y}')

    def _show_overlay(self, _event=None):
        self.overlay.lift()

    def _hide_overlay(self, _event=None):
        self.overlay.lower()

    def set_playing_state(self, is_playing: bool) -> None:
        self.play_btn.configure(text='⏸' if is_playing else '▶')
