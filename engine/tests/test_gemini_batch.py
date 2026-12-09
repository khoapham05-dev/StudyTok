"""Unit tests for Gemini 1-request batch synthesis & pure-Python PCM silence splitting."""

from __future__ import annotations

import array
import math

from studytok.adapters.tts_gemini import split_pcm_into_cues


def _tone_pcm(duration_sec: float, freq_hz: float = 440.0, amp: int = 12000) -> bytes:
    rate = 24000
    n = int(rate * duration_sec)
    samples = array.array(
        "h",
        (int(amp * math.sin(2.0 * math.pi * freq_hz * i / rate)) for i in range(n)),
    )
    return samples.tobytes()


def _silence_pcm(duration_sec: float) -> bytes:
    return b"\x00\x00" * int(24000 * duration_sec)


def test_split_pcm_into_cues_aligns_on_silence_valleys() -> None:
    # 3 spoken chunks separated by 0.6s pauses
    pcm = (
        _tone_pcm(2.0)
        + _silence_pcm(0.6)
        + _tone_pcm(3.0)
        + _silence_pcm(0.6)
        + _tone_pcm(2.0)
    )
    texts = [
        "Câu một dài vừa phải.",
        "Câu hai dài hơn một chút để kiểm tra tỷ lệ cắt.",
        "Câu ba chốt ngắn gọn.",
    ]
    segments = split_pcm_into_cues(pcm, texts)

    assert len(segments) == 3
    assert sum(len(s) for s in segments) == len(pcm)
    # Segment durations should approximate 2.3s, 3.6s, 2.3s within 0.4s tolerance
    durs = [len(s) / (24000 * 2) for s in segments]
    assert 1.8 <= durs[0] <= 2.8
    assert 2.8 <= durs[1] <= 4.2
    assert 1.8 <= durs[2] <= 2.8


def test_split_pcm_prefers_interline_pauses_over_short_commas() -> None:
    # Cue 1 has a short 0.2s comma pause near expected char boundary, while the real
    # inter-line pause (0.8s) is shifted slightly later (common with acronyms).
    pcm = (
        _tone_pcm(1.5)
        + _silence_pcm(0.2)
        + _tone_pcm(1.2)
        + _silence_pcm(0.8)
        + _tone_pcm(2.5)
    )
    texts = [
        "Ngắn với C P U.",  # shorter char count, longer spoken duration (2.9s)
        "Câu hai dài hơn nhiều về ký tự nhưng đọc nhanh hơn.",  # 2.5s
    ]
    segments = split_pcm_into_cues(pcm, texts)
    assert len(segments) == 2
    assert sum(len(s) for s in segments) == len(pcm)
    durs = [len(s) / (24000 * 2) for s in segments]
    # Must split at the 0.8s inter-line gap (~3.3s), NOT at the 0.2s comma (~1.6s)
    assert 2.9 <= durs[0] <= 3.7
    assert 2.5 <= durs[1] <= 3.3


def test_split_pcm_single_cue_returns_unchanged() -> None:
    pcm = _tone_pcm(1.0)
    assert split_pcm_into_cues(pcm, ["Một câu duy nhất."]) == [pcm]


def test_gemini_adapter_rotates_key_on_daily_quota(tmp_path, monkeypatch) -> None:
    import base64

    import httpx

    from studytok.adapters.tts_gemini import GeminiTTSAdapter

    seen_keys: list[str] = []
    fake_pcm = _tone_pcm(0.5)

    def _fake_post(url, *, headers, json, timeout):
        key = headers["x-goog-api-key"]
        seen_keys.append(key)
        if key == "KEY_EXHAUSTED":
            return httpx.Response(
                429,
                json={"error": {"message": "Generate content requests per day limit exceeded"}},
            )
        return httpx.Response(
            200,
            json={
                "candidates": [
                    {
                        "content": {
                            "parts": [
                                {"inlineData": {"data": base64.b64encode(fake_pcm).decode()}}
                            ]
                        }
                    }
                ]
            },
        )

    monkeypatch.setattr(httpx, "post", _fake_post)
    adapter = GeminiTTSAdapter(api_key=["KEY_EXHAUSTED", "KEY_HEALTHY"])
    out = tmp_path / "cue.wav"
    res = adapter.synthesize("Xin chào", out)
    assert res.audio_path.is_file()
    assert seen_keys == ["KEY_EXHAUSTED", "KEY_HEALTHY"]
