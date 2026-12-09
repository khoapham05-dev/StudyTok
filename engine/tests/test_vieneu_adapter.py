"""Unit tests for offline VieNeu-TTS adapter."""

from __future__ import annotations

import wave
from pathlib import Path
from typing import Any

from studytok.adapters.tts_vieneu import VieNeuTTSAdapter


class _FakeVieneuClient:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def infer(self, **kwargs: Any) -> bytes:
        self.calls.append(kwargs)
        return b"\x00\x00" * 4800

    def save(self, audio: bytes, out_path: str) -> None:
        with wave.open(out_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(48000)
            wf.writeframes(audio)


def test_vieneu_adapter_default_voice_and_ref_audio(tmp_path: Path) -> None:
    fake = _FakeVieneuClient()
    adapter = VieNeuTTSAdapter(default_voice="default")
    adapter._client = fake  # inject mock client without loading ONNX weights

    out1 = tmp_path / "c1.wav"
    res1 = adapter.synthesize("Xin chào Distributed Systems", out1)
    assert res1.provider == "vieneu_tts"
    assert res1.voice == "default"
    assert out1.is_file()
    assert fake.calls[0] == {"text": "Xin chào Distributed Systems"}

    ref_wav = tmp_path / "ref.wav"
    ref_wav.write_bytes(b"fake-ref")
    out2 = tmp_path / "c2.wav"
    res2 = adapter.synthesize("Câu thứ hai", out2, voice=str(ref_wav))
    assert res2.voice == str(ref_wav)
    assert fake.calls[1] == {"text": "Câu thứ hai", "ref_audio": str(ref_wav)}
