"""Edge TTS fallback adapter with exponential backoff, jitter, and inter-cue pacing."""

from __future__ import annotations

import asyncio
import logging
import random
import time
from pathlib import Path

import edge_tts

from studytok.adapters.tts_base import TTSResult

logger = logging.getLogger(__name__)

_REQUEST_TIMEOUT_SEC = 30.0
_BASE_BACKOFF_SEC = 1.5


class EdgeTTSError(RuntimeError):
    """Raised when Edge TTS fails after all retry attempts."""


def rate_to_edge_string(rate: float) -> str:
    """Convert numeric speaking rate (e.g. 1.05) to Edge TTS percentage string ('+5%')."""
    delta_pct = round((rate - 1.0) * 100)
    sign = "+" if delta_pct >= 0 else ""
    return f"{sign}{delta_pct}%"


class EdgeTTSAdapter:
    """Edge TTS adapter with retry and polite inter-cue delay."""

    provider_name = "edge_tts"

    def __init__(
        self,
        default_voice: str = "vi-VN-NamMinhNeural",
        max_retries: int = 4,
        inter_cue_delay_sec: float = 0.4,
        timeout_sec: float = _REQUEST_TIMEOUT_SEC,
    ) -> None:
        self.default_voice = default_voice
        self.max_retries = max(1, max_retries)
        self.inter_cue_delay_sec = max(0.0, inter_cue_delay_sec)
        self.timeout_sec = timeout_sec
        self._has_requested = False

    async def _save_audio(self, text: str, out_path: Path, voice: str, rate_str: str) -> None:
        communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate_str)
        await asyncio.wait_for(communicate.save(str(out_path)), timeout=self.timeout_sec)

    def synthesize(
        self,
        text: str,
        out_path: Path,
        voice: str | None = None,
        rate: float = 1.0,
    ) -> TTSResult:
        selected_voice = voice or self.default_voice
        rate_str = rate_to_edge_string(rate)
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if self._has_requested and self.inter_cue_delay_sec > 0:
            time.sleep(self.inter_cue_delay_sec + random.uniform(0.0, 0.2))
        self._has_requested = True

        last_error: Exception | None = None
        for attempt in range(1, self.max_retries + 1):
            try:
                asyncio.run(self._save_audio(text, out_path, selected_voice, rate_str))
                if not out_path.is_file() or out_path.stat().st_size == 0:
                    raise EdgeTTSError(f"Edge TTS wrote empty audio file: {out_path}")
                return TTSResult(
                    audio_path=out_path,
                    provider=self.provider_name,
                    voice=selected_voice,
                    char_count=len(text),
                )
            except Exception as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    break
                delay = _BASE_BACKOFF_SEC * (2 ** (attempt - 1)) + random.uniform(0.0, 0.5)
                logger.warning(
                    "Edge TTS attempt %d/%d failed (%s). Retrying in %.2fs...",
                    attempt,
                    self.max_retries,
                    exc,
                    delay,
                )
                time.sleep(delay)

        raise EdgeTTSError(
            f"Edge TTS failed after {self.max_retries} attempts: {last_error}"
        ) from last_error
