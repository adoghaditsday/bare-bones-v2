from __future__ import annotations

import customtkinter as ctk
from PIL import Image, ImageTk


class MinimalWindow(ctk.CTkToplevel):
    def __init__(self, master, on_prev, on_play_pause, on_next, on_normal, on_pip, on_seek, on_volume):
        super().__init__(master)
        self.withdraw()
        self.overrideredirect(True)
        self.geometry('840x320+160+160')
        self.attributes('-topmost', True)
        self.title('Minimal Mode')
        self._art_ref = None
        self._drag_x = 0
        self._drag_y = 0

        self.configure(fg_color='#7db8ff')
        self.bind('<ButtonPress-1>', self._start_drag)
        self.bind('<B1-Motion>', self._drag)

        outer = ctk.CTkFrame(self, fg_color='transparent')
        outer.pack(fill='both', expand=True, padx=18, pady=18)

        card = ctk.CTkFrame(outer, corner_radius=32, fg_color=('#dcecff', '#7daee6'), border_width=1)
        card.pack(fill='both', expand=True)

        left = ctk.CTkFrame(card, fg_color='transparent')
        left.pack(side='left', fill='y', padx=(24, 16), pady=24)

        self.art_label = ctk.CTkLabel(left, text='♫', width=180, height=180, corner_radius=18, font=ctk.CTkFont(size=70, weight='bold'))
        self.art_label.pack()

        center = ctk.CTkFrame(card, fg_color='transparent')
        center.pack(side='left', fill='both', expand=True, padx=8, pady=24)

        self.title_label = ctk.CTkLabel(center, text='No media loaded', font=ctk.CTkFont(size=26, weight='bold'))
        self.title_label.pack(pady=(6, 18))

        self.progress = ctk.CTkSlider(center, from_=0, to=1, number_of_steps=1000, command=on_seek)
        self.progress.pack(fill='x', padx=12, pady=(8, 18))

        controls = ctk.CTkFrame(center, fg_color='transparent')
        controls.pack(pady=10)
        self.prev_btn = ctk.CTkButton(controls, text='⏮', width=52, command=on_prev)
        self.play_btn = ctk.CTkButton(controls, text='▶', width=52, command=on_play_pause)
        self.next_btn = ctk.CTkButton(controls, text='⏭', width=52, command=on_next)
        self.normal_btn = ctk.CTkButton(controls, text='▣', width=52, command=on_normal)
        self.pip_btn = ctk.CTkButton(controls, text='P', width=52, command=on_pip)
        for widget in [self.prev_btn, self.play_btn, self.next_btn, self.normal_btn, self.pip_btn]:
            widget.pack(side='left', padx=6)

        self.time_label = ctk.CTkLabel(center, text='00:00 / 00:00')
        self.time_label.pack(pady=(12, 0))

        right = ctk.CTkFrame(card, fg_color='transparent')
        right.pack(side='right', fill='y', padx=(10, 24), pady=24)
        self.volume_slider = ctk.CTkSlider(right, from_=100, to=0, orientation='vertical', height=180, command=on_volume)
        self.volume_slider.pack(pady=(10, 8))
        ctk.CTkLabel(right, text='🔊').pack()

    def _start_drag(self, event):
        self._drag_x = event.x_root - self.winfo_x()
        self._drag_y = event.y_root - self.winfo_y()

    def _drag(self, event):
        self.geometry(f'+{event.x_root - self._drag_x}+{event.y_root - self._drag_y}')

    def set_artwork(self, image: Image.Image | None) -> None:
        if image is None:
            self._art_ref = None
            self.art_label.configure(text='♫', image=None)
            return
        photo = ImageTk.PhotoImage(image)
        self._art_ref = photo
        self.art_label.configure(text='', image=photo)

    def set_title_text(self, text: str) -> None:
        self.title_label.configure(text=text)

    def set_time_text(self, text: str) -> None:
        self.time_label.configure(text=text)

    def set_playing_state(self, is_playing: bool) -> None:
        self.play_btn.configure(text='⏸' if is_playing else '▶')
