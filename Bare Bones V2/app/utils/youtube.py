from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ResolvedStream:
    playback_url: str
    title: str
    original_url: str


class YoutubeResolver:
    def resolve(self, url: str) -> ResolvedStream:
        try:
            import yt_dlp
        except Exception:
            return ResolvedStream(playback_url=url, title='Online Stream', original_url=url)

        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'noplaylist': True,
            'format': 'bestvideo+bestaudio/best',
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            playback_url = info.get('url')
            if not playback_url:
                raise RuntimeError('No playback URL resolved.')
            title = info.get('title') or 'YouTube Video'
            return ResolvedStream(playback_url=playback_url, title=title, original_url=url)
