"""Offline Vietnamese-English TTS adapter backed by VieNeu-TTS v3 Turbo (ONNX, 48kHz)."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from studytok.adapters.tts_base import TTSResult


class VieNeuTTSError(RuntimeError):
    """Raised when VieNeu-TTS fails to initialize or synthesize audio."""


class VieNeuTTSAdapter:
    """Local zero-quota VieNeu-TTS adapter (lazy-loads ONNX model once per process)."""

    provider_name = "vieneu_tts"
    audio_extension = ".wav"

    def __init__(
        self,
        default_voice: str = "default",
        mode: str = "v3turbo",
        precision: str = "fp32",
    ) -> None:
        self.default_voice = default_voice or "default"
        self.mode = mode
        self.precision = precision
        self._client: Any | None = None

    def _get_client(self) -> Any:
        if self._client is None:
            os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
            try:
                from vieneu import Vieneu
            except ImportError as exc:
                raise VieNeuTTSError(
                    "Package 'vieneu' is not installed. Run: pip install vieneu"
                ) from exc
            self._client = Vieneu(mode=self.mode, precision=self.precision)
        return self._client

    def synthesize(
        self,
        text: str,
        out_path: Path,
        voice: str | None = None,
        rate: float = 1.0,
    ) -> TTSResult:
        del rate  # v3 Turbo handles natural prosody automatically
        selected_voice = (voice or self.default_voice).strip() or "default"
        out_path.parent.mkdir(parents=True, exist_ok=True)

        client = self._get_client()
        kwargs: dict[str, Any] = {"text": text}
        if selected_voice.lower() != "default":
            candidate = Path(selected_voice)
            if candidate.is_file():
                kwargs["ref_audio"] = str(candidate)
            else:
                kwargs["voice"] = selected_voice

        try:
            audio = client.infer(**kwargs)
            client.save(audio, str(out_path))
        except Exception as exc:
            raise VieNeuTTSError(f"VieNeu-TTS synthesis failed: {exc}") from exc

        if not out_path.is_file() or out_path.stat().st_size <= 44:
            raise VieNeuTTSError(f"VieNeu-TTS wrote empty WAV file: {out_path}")

        return TTSResult(
            audio_path=out_path,
            provider=self.provider_name,
            voice=selected_voice,
            char_count=len(text),
        )
