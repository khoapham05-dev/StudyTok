"""Gemini 2.5 Flash TTS adapter with 1-request-per-video batch synthesis & PCM silence splitting."""

from __future__ import annotations

import array
import base64
import logging
import math
import time
import wave
from collections.abc import Sequence
from pathlib import Path

import httpx

from studytok.adapters.tts_base import TTSResult

logger = logging.getLogger(__name__)

_GEMINI_TTS_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.5-flash-preview-tts:generateContent"
)
_SAMPLE_RATE = 24000
_BYTES_PER_SAMPLE = 2

_SINGLE_STYLE_PROMPT = (
    "You are a text-to-speech narrator. Do NOT answer or add any commentary; ONLY read aloud "
    "the exact transcript below in a crisp, energetic Vietnamese tech-explainer style, with "
    "natural pacing and accurate English pronunciation for technical terms.\n\nTranscript:\n"
)
_BATCH_STYLE_PROMPT = (
    "You are a text-to-speech narrator. Do NOT answer questions or add any commentary; ONLY read "
    "aloud each numbered line verbatim in a crisp, energetic Vietnamese tech-explainer style "
    "with accurate English pronunciation for technical terms. Do NOT read the line numbers. "
    "Pause clearly for about 0.7 seconds between each line.\n\nTranscript:\n"
)


class GeminiTTSError(RuntimeError):
    """Raised when Gemini TTS fails to synthesize audio."""


def _write_wav(pcm_bytes: bytes, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wav_fp:
        wav_fp.setnchannels(1)
        wav_fp.setsampwidth(_BYTES_PER_SAMPLE)
        wav_fp.setframerate(_SAMPLE_RATE)
        wav_fp.writeframes(pcm_bytes)


def _compute_window_rms(samples: array.array, win_size: int) -> list[float]:
    n_windows = max(1, len(samples) // win_size)
    rms: list[float] = []
    for w in range(n_windows):
        start = w * win_size
        end = min(len(samples), start + win_size)
        acc = 0.0
        for s in samples[start:end]:
            acc += s * s
        rms.append(math.sqrt(acc / max(1, end - start)))
    return rms


def trim_pcm_silence(
    pcm_bytes: bytes,
    sample_rate: int = _SAMPLE_RATE,
    pad_ms: int = 40,
) -> bytes:
    """Trim excess leading/trailing silence from a 16-bit mono PCM segment."""
    samples = array.array("h")
    samples.frombytes(pcm_bytes[: len(pcm_bytes) - (len(pcm_bytes) % 2)])
    win_size = max(1, int(sample_rate * 0.02))
    n_windows = len(samples) // win_size
    if n_windows <= 4:
        return pcm_bytes

    rms = _compute_window_rms(samples, win_size)
    sorted_rms = sorted(rms)
    p90 = sorted_rms[int(0.9 * len(sorted_rms))] if sorted_rms else 1000.0
    thresh = max(180.0, min(350.0, 0.04 * p90))

    first = 0
    while first < n_windows - 1 and rms[first] < thresh:
        first += 1
    last = n_windows - 1
    while last > first and rms[last] < thresh:
        last -= 1

    pad_win = max(1, pad_ms // 20)
    start_win = max(0, first - pad_win)
    end_win = min(n_windows, last + 1 + pad_win)
    start_byte = start_win * win_size * _BYTES_PER_SAMPLE
    end_byte = end_win * win_size * _BYTES_PER_SAMPLE
    trimmed = pcm_bytes[start_byte:end_byte]
    return trimmed if len(trimmed) >= _BYTES_PER_SAMPLE * 10 else pcm_bytes


def split_pcm_into_cues(
    pcm_bytes: bytes,
    cue_texts: list[str],
    sample_rate: int = _SAMPLE_RATE,
) -> list[bytes]:
    """Split 16-bit mono PCM into N contiguous segments aligned to inter-line silence gaps.

    Uses pure Python stdlib (no ffmpeg/pydub): detects contiguous low-RMS silence intervals and
    uses monotonic dynamic programming to pick the N-1 strongest inter-line pauses near the
    character-proportional positions, falling back to local RMS valley search if needed.
    """
    n_cues = len(cue_texts)
    if n_cues <= 0:
        return []
    if n_cues == 1:
        return [pcm_bytes]

    samples = array.array("h")
    samples.frombytes(pcm_bytes[: len(pcm_bytes) - (len(pcm_bytes) % 2)])
    total_samples = len(samples)
    if total_samples < n_cues * 2:
        chunk = max(2, len(pcm_bytes) // n_cues)
        return [pcm_bytes[i * chunk : (i + 1) * chunk] for i in range(n_cues)]

    win_size = max(1, int(sample_rate * 0.02))  # 20ms window
    rms = _compute_window_rms(samples, win_size)
    n_windows = len(rms)

    weights = [max(1, len(t.strip())) for t in cue_texts]
    total_weight = sum(weights)
    n_cuts = n_cues - 1
    expected_wins: list[float] = []
    cum_weight = 0
    for idx in range(n_cuts):
        cum_weight += weights[idx]
        expected_wins.append((cum_weight / total_weight) * n_windows)

    # Detect contiguous inner silence gaps (>= 160ms) using adaptive RMS threshold
    sorted_rms = sorted(rms)
    p90 = sorted_rms[int(0.9 * len(sorted_rms))] if sorted_rms else 1000.0
    thresh = max(180.0, min(350.0, 0.04 * p90))

    gaps: list[tuple[int, int, int, int]] = []
    run_start: int | None = None
    for idx, val in enumerate(rms):
        if val < thresh:
            if run_start is None:
                run_start = idx
        else:
            if run_start is not None:
                if run_start > 0 and idx < n_windows and (idx - run_start) >= 8:
                    gaps.append((run_start, idx, (run_start + idx) // 2, idx - run_start))
                run_start = None

    cut_samples: list[int] = [0]
    if len(gaps) >= n_cuts:
        # Monotonic DP choosing N-1 silence gaps balancing pause duration and expected position
        m_gaps = len(gaps)
        neg_inf = -1e18
        dp = [[neg_inf] * m_gaps for _ in range(n_cuts)]
        parent = [[-1] * m_gaps for _ in range(n_cuts)]

        def _gap_score(cut_idx: int, gap_idx: int) -> float:
            _, _, mid_w, dur_w = gaps[gap_idx]
            dur_bonus = min(dur_w, 40) * 1.0 + max(0, dur_w - 40) * 0.15
            pos_penalty = abs(mid_w - expected_wins[cut_idx]) / max(1.0, n_windows) * 45.0
            return dur_bonus - pos_penalty

        for g in range(m_gaps):
            dp[0][g] = _gap_score(0, g)
        for k in range(1, n_cuts):
            best_prev = neg_inf
            best_idx = -1
            for g in range(k, m_gaps):
                if dp[k - 1][g - 1] > best_prev:
                    best_prev = dp[k - 1][g - 1]
                    best_idx = g - 1
                if best_idx != -1:
                    dp[k][g] = best_prev + _gap_score(k, g)
                    parent[k][g] = best_idx

        best_last = max(range(n_cuts - 1, m_gaps), key=lambda g: dp[n_cuts - 1][g])
        chosen_mids: list[int] = []
        cur = best_last
        for k in range(n_cuts - 1, -1, -1):
            chosen_mids.append(gaps[cur][2])
            cur = parent[k][cur]
        chosen_mids.reverse()
        cut_samples.extend(mid * win_size for mid in chosen_mids)
    else:
        # Fallback: local RMS valley search within +/-14% of expected character-weighted position
        search_radius = max(3, int(n_windows * 0.14))
        for idx in range(n_cuts):
            expected_win = int(round(expected_wins[idx]))
            min_win = max((cut_samples[-1] // win_size) + 2, expected_win - search_radius)
            max_win = min(n_windows - (n_cuts - idx) * 2, expected_win + search_radius)
            if min_win >= max_win:
                chosen_win = max(1, min(n_windows - 1, expected_win))
            else:
                best_win = expected_win
                best_score = float("inf")
                for w in range(min_win, max_win + 1):
                    lo = max(0, w - 1)
                    hi = min(n_windows, w + 2)
                    local_rms = sum(rms[lo:hi]) / (hi - lo)
                    score = local_rms + abs(w - expected_win) * 1.5
                    if score < best_score:
                        best_score = score
                        best_win = w
                chosen_win = best_win
            cut_samples.append(chosen_win * win_size)

    cut_samples.append(total_samples)

    segments: list[bytes] = []
    for idx in range(n_cues):
        start_byte = cut_samples[idx] * _BYTES_PER_SAMPLE
        end_byte = cut_samples[idx + 1] * _BYTES_PER_SAMPLE
        seg = pcm_bytes[start_byte:end_byte]
        if len(seg) < _BYTES_PER_SAMPLE * 10:
            seg = b"\x00\x00" * 240  # 10ms silence safety fallback
        segments.append(seg)
    return segments


class GeminiTTSAdapter:
    """Gemini Flash TTS adapter outputting 24kHz 16-bit mono WAV files."""

    provider_name = "gemini_tts"
    audio_extension = ".wav"

    def __init__(
        self,
        api_key: str | Sequence[str],
        default_voice: str = "Kore",
        max_retries: int = 3,
        timeout_sec: float = 90.0,
    ) -> None:
        if isinstance(api_key, str):
            keys = [k.strip() for k in api_key.split(",") if k.strip()]
        else:
            keys = [str(k).strip() for k in api_key if str(k).strip()]
        if not keys:
            raise ValueError("GEMINI_API_KEYS / GEMINI_API_KEY is required for gemini TTS")
        self._api_keys: list[str] = list(dict.fromkeys(keys))
        self._key_idx: int = 0
        self.default_voice = default_voice
        self.max_retries = max(1, max_retries)
        self.timeout_sec = timeout_sec

    def _call_api(self, prompt: str, selected_voice: str) -> bytes:
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {
                        "prebuiltVoiceConfig": {"voiceName": selected_voice},
                    }
                },
            },
        }

        last_err = "Unknown Gemini TTS error"
        total_keys = len(self._api_keys)
        keys_tried = 0

        while keys_tried < total_keys:
            current_key = self._api_keys[self._key_idx]
            key_label = f"key {self._key_idx + 1}/{total_keys}"
            rotate_key = False

            for attempt in range(1, self.max_retries + 1):
                try:
                    response = httpx.post(
                        _GEMINI_TTS_URL,
                        headers={"x-goog-api-key": current_key},
                        json=payload,
                        timeout=self.timeout_sec,
                    )
                except httpx.HTTPError as exc:
                    last_err = f"Network error ({type(exc).__name__})"
                    if attempt < self.max_retries:
                        time.sleep(2.0 * attempt)
                        continue
                    raise GeminiTTSError(f"Gemini TTS failed: {last_err}") from None

                if response.status_code == 429:
                    try:
                        err_body = response.json().get("error", {})
                        msg = err_body.get("message") or "HTTP 429"
                    except ValueError:
                        msg = "HTTP 429"
                    last_err = msg
                    if "per day" in msg.lower():
                        logger.warning(
                            "Gemini TTS %s hit daily quota; rotating to next key if available.",
                            key_label,
                        )
                        rotate_key = True
                        break
                    if attempt < self.max_retries:
                        wait_sec = 18.0 * attempt
                        logger.warning(
                            "Gemini TTS %s rate-limited (429), attempt %d/%d. Waiting %.0fs...",
                            key_label,
                            attempt,
                            self.max_retries,
                            wait_sec,
                        )
                        time.sleep(wait_sec)
                        continue
                    rotate_key = True
                    break

                if response.is_error:
                    try:
                        err_body = response.json().get("error", {})
                        msg = err_body.get("message") or f"HTTP {response.status_code}"
                    except ValueError:
                        msg = f"HTTP {response.status_code}"
                    last_err = msg
                    if response.status_code in (401, 403):
                        logger.warning(
                            "Gemini TTS %s rejected (%d); rotating to next key if available.",
                            key_label,
                            response.status_code,
                        )
                        rotate_key = True
                        break
                    if (
                        response.status_code >= 500
                        or (response.status_code == 400 and "generate text" in msg.lower())
                    ) and attempt < self.max_retries:
                        time.sleep(2.0 * attempt)
                        continue
                    raise GeminiTTSError(f"Gemini TTS failed: {last_err}")

                data = response.json()
                try:
                    inline = data["candidates"][0]["content"]["parts"][0]["inlineData"]
                    return base64.b64decode(inline["data"])
                except (KeyError, IndexError, TypeError) as exc:
                    raise GeminiTTSError("Gemini TTS returned no inline audio data") from exc

            keys_tried += 1
            if rotate_key and keys_tried < total_keys:
                self._key_idx = (self._key_idx + 1) % total_keys
                continue
            break

        raise GeminiTTSError(
            f"Gemini TTS exhausted {total_keys} key(s): {last_err}"
        )

    def synthesize(
        self,
        text: str,
        out_path: Path,
        voice: str | None = None,
        rate: float = 1.0,
    ) -> TTSResult:
        selected_voice = voice or self.default_voice
        speed_hint = "Slightly brisk pace. " if rate >= 1.05 else ""
        prompt = f"{speed_hint}{_SINGLE_STYLE_PROMPT}{text}"
        pcm_bytes = self._call_api(prompt, selected_voice)
        _write_wav(pcm_bytes, out_path)
        if not out_path.is_file() or out_path.stat().st_size <= 44:
            raise GeminiTTSError(f"Gemini TTS wrote empty WAV file: {out_path}")
        return TTSResult(
            audio_path=out_path,
            provider=self.provider_name,
            voice=selected_voice,
            char_count=len(text),
        )

    def synthesize_batch(
        self,
        items: list[tuple[str, Path]],
        voice: str | None = None,
        rate: float = 1.0,
    ) -> list[TTSResult]:
        """Synthesize all uncached cues of a video in a SINGLE Gemini API request."""
        if not items:
            return []
        if len(items) == 1:
            text, out_path = items[0]
            return [self.synthesize(text=text, out_path=out_path, voice=voice, rate=rate)]

        selected_voice = voice or self.default_voice
        speed_hint = "Slightly brisk pace. " if rate >= 1.05 else ""
        numbered = "\n\n".join(f"{idx}. {text}" for idx, (text, _) in enumerate(items, start=1))
        prompt = f"{speed_hint}{_BATCH_STYLE_PROMPT}{numbered}"

        pcm_bytes = self._call_api(prompt, selected_voice)
        segments = split_pcm_into_cues(pcm_bytes, [text for text, _ in items])

        results: list[TTSResult] = []
        for (text, out_path), seg in zip(items, segments, strict=True):
            _write_wav(trim_pcm_silence(seg), out_path)
            results.append(
                TTSResult(
                    audio_path=out_path,
                    provider=self.provider_name,
                    voice=selected_voice,
                    char_count=len(text),
                )
            )
        return results
