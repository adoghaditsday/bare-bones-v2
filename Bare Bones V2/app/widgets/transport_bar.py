from __future__ import annotations

import customtkinter as ctk


class TransportBar(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(2, weight=1)

        self.prev_btn = ctk.CTkButton(self, text='⏮', width=52)
        self.play_btn = ctk.CTkButton(self, text='▶', width=52)
        self.next_btn = ctk.CTkButton(self, text='⏭', width=52)
        self.replay_btn = ctk.CTkButton(self, text='↺', width=52)
        self.pip_btn = ctk.CTkButton(self, text='P', width=52)
        self.minimal_btn = ctk.CTkButton(self, text='♫', width=52)
        self.normal_btn = ctk.CTkButton(self, text='▣', width=52)

        self.prev_btn.grid(row=0, column=0, padx=(10, 6), pady=10)
        self.play_btn.grid(row=0, column=1, padx=6, pady=10)
        self.next_btn.grid(row=0, column=2, padx=6, pady=10, sticky='w')
        self.replay_btn.grid(row=0, column=3, padx=6, pady=10)
        self.pip_btn.grid(row=0, column=4, padx=6, pady=10)
        self.minimal_btn.grid(row=0, column=5, padx=6, pady=10)
        self.normal_btn.grid(row=0, column=6, padx=(6, 10), pady=10)

        self.position_slider = ctk.CTkSlider(self, from_=0, to=1, number_of_steps=1000)
        self.position_slider.grid(row=1, column=0, columnspan=6, sticky='ew', padx=12, pady=(0, 8))

        right = ctk.CTkFrame(self, fg_color='transparent')
        right.grid(row=1, column=6, sticky='e', padx=12, pady=(0, 8))

        self.time_label = ctk.CTkLabel(right, text='00:00 / 00:00')
        self.time_label.pack(side='left', padx=(0, 12))

        self.volume_slider = ctk.CTkSlider(right, from_=0, to=100, width=130)
        self.volume_slider.pack(side='left')

    def set_playing_state(self, is_playing: bool) -> None:
        self.play_btn.configure(text='⏸' if is_playing else '▶')
