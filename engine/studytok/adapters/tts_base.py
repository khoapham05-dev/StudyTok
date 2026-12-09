"""Protocol and result contract for pluggable TTS providers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class TTSResult:
    audio_path: Path
    provider: str
    voice: str
    char_count: int
    cached: bool = False


class TTSAdapter(Protocol):
    provider_name: str
    default_voice: str

    def synthesize(
        self,
        text: str,
        out_path: Path,
        voice: str | None = None,
        rate: float = 1.0,
    ) -> TTSResult:
        """Synthesize spoken text into an MP3 file at out_path."""
        ...
