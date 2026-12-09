"""Zero-config Google Translate TTS adapter (reliable fallback when Edge TTS throttles)."""

from __future__ import annotations

from pathlib import Path

from gtts import gTTS

from studytok.adapters.tts_base import TTSResult


class GttsAdapter:
    """Lightweight free TTS adapter backed by gTTS (Vietnamese default)."""

    provider_name = "gtts"

    def __init__(self, default_voice: str = "vi") -> None:
        self.default_voice = default_voice

    def synthesize(
        self,
        text: str,
        out_path: Path,
        voice: str | None = None,
        rate: float = 1.0,
    ) -> TTSResult:
        lang = (voice or self.default_voice).split("-")[0].lower() or "vi"
        if len(lang) != 2:
            lang = "vi"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        tts = gTTS(text=text, lang=lang, slow=(rate < 0.85))
        tts.save(str(out_path))
        if not out_path.is_file() or out_path.stat().st_size == 0:
            raise RuntimeError(f"gTTS wrote empty audio file: {out_path}")
        return TTSResult(
            audio_path=out_path,
            provider=self.provider_name,
            voice=lang,
            char_count=len(text),
        )
