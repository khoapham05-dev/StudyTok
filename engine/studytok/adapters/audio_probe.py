"""Pure-Python MP3/WAV duration probing using tinytag & stdlib wave (no ffprobe dependency)."""

from __future__ import annotations

import wave
from pathlib import Path

from tinytag import TinyTag, TinyTagException


def probe_mp3_duration_ms(audio_path: Path) -> int:
    """Return MP3 or WAV duration in milliseconds, rounded to the nearest integer (>= 1ms)."""
    if not audio_path.is_file():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    if audio_path.suffix.lower() == ".wav":
        with wave.open(str(audio_path), "rb") as wav_fp:
            frames = wav_fp.getnframes()
            rate = wav_fp.getframerate()
        if frames <= 0 or rate <= 0:
            raise ValueError(f"WAV file has non-positive duration: {audio_path}")
        return max(1, round((frames / rate) * 1000))

    try:
        tag = TinyTag.get(audio_path)
    except (TinyTagException, OSError) as exc:
        raise ValueError(f"Invalid MP3 file (unable to read audio metadata): {audio_path}") from exc

    length_sec = tag.duration or 0.0
    if length_sec <= 0:
        raise ValueError(f"Audio file has non-positive duration: {audio_path}")

    return max(1, round(length_sec * 1000))
