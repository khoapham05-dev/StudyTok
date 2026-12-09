"""Google Cloud Text-to-Speech Chirp 3 HD adapter with monthly character quota tracking."""

from __future__ import annotations

import json
import logging
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from studytok.adapters.tts_base import TTSResult

logger = logging.getLogger(__name__)


class GcpCredentialsError(RuntimeError):
    """Raised when Google Cloud credentials are missing or invalid."""


def resolve_gcp_credentials(credentials_path: str | None = None) -> Path:
    """Validate GOOGLE_APPLICATION_CREDENTIALS and return the resolved file path."""
    raw = credentials_path or os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
    if not raw:
        raise GcpCredentialsError(
            "GOOGLE_APPLICATION_CREDENTIALS is not set. "
            "Provide a service account JSON path or use --provider edge."
        )
    cred_path = Path(raw)
    if not cred_path.is_file():
        raise GcpCredentialsError(f"GOOGLE_APPLICATION_CREDENTIALS file not found: {cred_path}")
    return cred_path


def _extract_language_code(voice_name: str) -> str:
    parts = voice_name.split("-")
    if len(parts) >= 2:
        return f"{parts[0]}-{parts[1]}"
    return "vi-VN"


class GcpChirp3Adapter:
    """Google Cloud Chirp 3 HD TTS adapter."""

    provider_name = "gcp_chirp3"

    def __init__(
        self,
        default_voice: str = "vi-VN-Chirp3-HD-Aoede",
        usage_path: Path | None = None,
        warn_chars: int = 800_000,
        limit_chars: int = 1_000_000,
        credentials_path: str | None = None,
    ) -> None:
        self.default_voice = default_voice
        self.usage_path = usage_path
        self.warn_chars = warn_chars
        self.limit_chars = limit_chars
        self.credentials_path = credentials_path
        self._client: Any = None

    def _get_client(self) -> Any:
        cred_path = resolve_gcp_credentials(self.credentials_path)
        os.environ.setdefault("GOOGLE_APPLICATION_CREDENTIALS", str(cred_path))
        if self._client is None:
            from google.cloud import texttospeech

            self._client = texttospeech.TextToSpeechClient()
        return self._client

    def _record_usage(self, char_count: int) -> int:
        if self.usage_path is None:
            return char_count

        month_key = datetime.now(UTC).strftime("%Y-%m")
        data: dict[str, dict[str, int]] = {}
        if self.usage_path.is_file():
            try:
                loaded = json.loads(self.usage_path.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    data = loaded
            except json.JSONDecodeError:
                data = {}

        entry = data.get(month_key, {"chars": 0, "requests": 0})
        entry["chars"] = int(entry.get("chars", 0)) + char_count
        entry["requests"] = int(entry.get("requests", 0)) + 1
        data[month_key] = entry

        self.usage_path.parent.mkdir(parents=True, exist_ok=True)
        self.usage_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        monthly_total = entry["chars"]
        if monthly_total >= self.warn_chars:
            logger.warning(
                "GCP TTS monthly usage for %s reached %d / %d chars (warn threshold: %d).",
                month_key,
                monthly_total,
                self.limit_chars,
                self.warn_chars,
            )
        return monthly_total

    def synthesize(
        self,
        text: str,
        out_path: Path,
        voice: str | None = None,
        rate: float = 1.0,
    ) -> TTSResult:
        from google.cloud import texttospeech

        client = self._get_client()
        selected_voice = voice or self.default_voice
        language_code = _extract_language_code(selected_voice)

        synthesis_input = texttospeech.SynthesisInput(text=text)
        voice_params = texttospeech.VoiceSelectionParams(
            language_code=language_code,
            name=selected_voice,
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=rate,
        )

        response = client.synthesize_speech(
            input=synthesis_input,
            voice=voice_params,
            audio_config=audio_config,
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(response.audio_content)
        self._record_usage(len(text))

        return TTSResult(
            audio_path=out_path,
            provider=self.provider_name,
            voice=selected_voice,
            char_count=len(text),
        )
