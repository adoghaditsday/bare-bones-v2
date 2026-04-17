from __future__ import annotations

import customtkinter as ctk


class YoutubeTab(ctk.CTkFrame):
    def __init__(self, master, on_queue, on_play_now, **kwargs):
        super().__init__(master, **kwargs)
        self.on_queue = on_queue
        self.on_play_now = on_play_now
        self.queue: list[str] = []

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(self, text='YouTube / URL Queue', font=ctk.CTkFont(size=20, weight='bold')).grid(
            row=0, column=0, sticky='w', padx=12, pady=(12, 8)
        )

        row = ctk.CTkFrame(self, fg_color='transparent')
        row.grid(row=1, column=0, sticky='ew', padx=12, pady=(0, 8))
        row.grid_columnconfigure(0, weight=1)

        self.url_entry = ctk.CTkEntry(row, placeholder_text='Paste YouTube or media URL')
        self.url_entry.grid(row=0, column=0, sticky='ew', padx=(0, 8))
        ctk.CTkButton(row, text='Queue', command=self._queue).grid(row=0, column=1, padx=4)
        ctk.CTkButton(row, text='Play Now', command=self._play_now).grid(row=0, column=2, padx=4)

        self.scroll = ctk.CTkScrollableFrame(self)
        self.scroll.grid(row=2, column=0, sticky='nsew', padx=12, pady=(0, 8))
        self.scroll.grid_columnconfigure(0, weight=1)

        self.status = ctk.CTkTextbox(self, height=100)
        self.status.grid(row=3, column=0, sticky='ew', padx=12, pady=(0, 12))
        self.status.insert('1.0', 'Ready.')
        self.status.configure(state='disabled')

        self._queue_buttons: list[ctk.CTkButton] = []

    def _set_status(self, text: str) -> None:
        self.status.configure(state='normal')
        self.status.delete('1.0', 'end')
        self.status.insert('1.0', text)
        self.status.configure(state='disabled')

    def _queue(self) -> None:
        url = self.url_entry.get().strip()
        if not url:
            return
        self.on_queue(url)
        self.queue.append(url)
        self.url_entry.delete(0, 'end')
        self._rerender_queue()
        self._set_status(f'Queued URL.\nQueue size: {len(self.queue)}')

    def _play_now(self) -> None:
        url = self.url_entry.get().strip()
        if not url:
            return
        self.on_play_now(url)
        self._set_status('Resolving and playing URL...')

    def _rerender_queue(self) -> None:
        for button in self._queue_buttons:
            button.destroy()
        self._queue_buttons.clear()
        for idx, url in enumerate(self.queue):
            button = ctk.CTkButton(self.scroll, text=url, anchor='w', command=lambda u=url: self.on_play_now(u))
            button.grid(row=idx, column=0, sticky='ew', pady=3)
            self._queue_buttons.append(button)

    def pop_first(self) -> str | None:
        if not self.queue:
            return None
        value = self.queue.pop(0)
        self._rerender_queue()
        return value
