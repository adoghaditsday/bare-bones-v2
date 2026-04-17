from __future__ import annotations

import io
from pathlib import Path
from typing import Optional

from PIL import Image, ImageOps


def _from_mp3(path: Path):
    from mutagen.id3 import ID3

    tags = ID3(path)
    for key in tags.keys():
        if key.startswith('APIC'):
            return tags[key].data
    return None


def _from_flac(path: Path):
    from mutagen.flac import FLAC

    tags = FLAC(path)
    if tags.pictures:
        return tags.pictures[0].data
    return None


def _from_mp4(path: Path):
    from mutagen.mp4 import MP4

    tags = MP4(path)
    covr = tags.tags.get('covr') if tags.tags else None
    if covr:
        return bytes(covr[0])
    return None


def extract_artwork(path_str: str, size: tuple[int, int] = (220, 220)) -> Optional[Image.Image]:
    path = Path(path_str)
    if not path.exists() or path.suffix.lower() not in {'.mp3', '.flac', '.m4a', '.mp4', '.aac'}:
        return None

    raw = None
    try:
        if path.suffix.lower() == '.mp3':
            raw = _from_mp3(path)
        elif path.suffix.lower() == '.flac':
            raw = _from_flac(path)
        else:
            raw = _from_mp4(path)
    except Exception:
        raw = None

    if not raw:
        return None

    try:
        image = Image.open(io.BytesIO(raw)).convert('RGBA')
        return ImageOps.fit(image, size, method=Image.Resampling.LANCZOS)
    except Exception:
        return None
