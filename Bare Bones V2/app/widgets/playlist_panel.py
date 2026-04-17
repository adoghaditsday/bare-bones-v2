from __future__ import annotations

import customtkinter as ctk


class PlaylistPanel(ctk.CTkFrame):
    def __init__(self, master, on_open, **kwargs):
        super().__init__(master, **kwargs)
        self.on_open = on_open
        self.items: list[str] = []
        self.selected_index: int = -1

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text='Playlist', font=ctk.CTkFont(size=18, weight='bold')).grid(
            row=0, column=0, sticky='w', padx=12, pady=(12, 8)
        )

        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.grid(row=1, column=0, sticky='nsew', padx=12, pady=(0, 8))
        self.scroll.grid_columnconfigure(0, weight=1)

        controls = ctk.CTkFrame(self, fg_color='transparent')
        controls.grid(row=2, column=0, sticky='ew', padx=12, pady=(0, 12))
        controls.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkButton(controls, text='Up', command=self.move_up).grid(row=0, column=0, padx=4, sticky='ew')
        ctk.CTkButton(controls, text='Down', command=self.move_down).grid(row=0, column=1, padx=4, sticky='ew')
        ctk.CTkButton(controls, text='Remove', command=self.remove_selected).grid(row=0, column=2, padx=4, sticky='ew')
        ctk.CTkButton(controls, text='Clear', command=self.clear).grid(row=0, column=3, padx=4, sticky='ew')

        self._buttons: list[ctk.CTkButton] = []

    def _rerender(self) -> None:
        for btn in self._buttons:
            btn.destroy()
        self._buttons.clear()

        for idx, item in enumerate(self.items):
            text = item.split('/')[-1].split('\\')[-1]
            fg = ('#335caa' if idx == self.selected_index else ('#2b2b2b', '#1f1f1f'))
            btn = ctk.CTkButton(
                self.scroll,
                text=text,
                fg_color=fg,
                anchor='w',
                command=lambda p=item, i=idx: self._select_and_open(i, p),
            )
            btn.grid(row=idx, column=0, sticky='ew', pady=3)
            self._buttons.append(btn)

    def _select_and_open(self, index: int, path: str) -> None:
        self.selected_index = index
        self._rerender()
        self.on_open(path)

    def add(self, path: str) -> None:
        if path not in self.items:
            self.items.append(path)
        self.selected_index = self.items.index(path)
        self._rerender()

    def set_items(self, items: list[str]) -> None:
        self.items = list(items)
        if self.selected_index >= len(self.items):
            self.selected_index = -1
        self._rerender()

    def select(self, path: str) -> None:
        if path in self.items:
            self.selected_index = self.items.index(path)
            self._rerender()

    def remove_selected(self) -> None:
        if 0 <= self.selected_index < len(self.items):
            self.items.pop(self.selected_index)
            if self.selected_index >= len(self.items):
                self.selected_index = len(self.items) - 1
            self._rerender()

    def clear(self) -> None:
        self.items.clear()
        self.selected_index = -1
        self._rerender()

    def move_up(self) -> None:
        idx = self.selected_index
        if idx > 0:
            self.items[idx - 1], self.items[idx] = self.items[idx], self.items[idx - 1]
            self.selected_index -= 1
            self._rerender()

    def move_down(self) -> None:
        idx = self.selected_index
        if 0 <= idx < len(self.items) - 1:
            self.items[idx + 1], self.items[idx] = self.items[idx], self.items[idx + 1]
            self.selected_index += 1
            self._rerender()
