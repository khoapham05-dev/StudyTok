"""Audio-first TTS synthesis, SHA-256 cue caching, and frame timeline computation."""

from __future__ import annotations

import hashlib
import json
import logging
import math
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from studytok.adapters.audio_probe import probe_mp3_duration_ms
from studytok.adapters.tts_base import TTSAdapter
from studytok.adapters.tts_edge import EdgeTTSAdapter, EdgeTTSError
from studytok.adapters.tts_gcp import GcpChirp3Adapter, GcpCredentialsError, resolve_gcp_credentials
from studytok.adapters.tts_gemini import GeminiTTSAdapter
from studytok.adapters.tts_gtts import GttsAdapter
from studytok.adapters.tts_vieneu import VieNeuTTSAdapter
from studytok.config import AppConfig
from studytok.domain.models import (
    ConceptCardScene,
    ConceptCardTimelineScene,
    ExamTrapCardScene,
    ExamTrapCardTimelineScene,
    FlowDiagramScene,
    FlowDiagramTimelineScene,
    HookCardScene,
    HookCardTimelineScene,
    SlideFigureCardScene,
    SlideFigureCardTimelineScene,
    Storyboard,
    StoryboardScene,
    TakeawayCardScene,
    TakeawayCardTimelineScene,
    Timeline,
    TimelineCue,
    TimelineScene,
    TradeOffSplitScene,
    TradeOffSplitTimelineScene,
)
from studytok.domain.text_normalizer import normalize_spoken_text

logger = logging.getLogger(__name__)

_CACHE_FILENAME = ".tts_cache.json"


@dataclass(frozen=True)
class TTSSynthesisSummary:
    timeline: Timeline
    timeline_path: Path
    audio_dir: Path
    provider_used: str
    total_cues: int
    cache_hits: int
    synthesized_cues: int


def compute_cue_cache_key(provider: str, voice: str, rate: float, spoken_text: str) -> str:
    """Compute deterministic SHA-256 hash for cue audio caching."""
    payload = f"{provider}|{voice}|{rate:.3f}|{spoken_text}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def create_tts_adapter(provider: str, config: AppConfig) -> TTSAdapter:
    """Instantiate a TTS adapter for 'gcp', 'edge', or 'auto' (GCP with Edge fallback)."""
    normalized = provider.strip().lower()
    if normalized == "gcp":
        resolve_gcp_credentials(config.google_application_credentials)
        return GcpChirp3Adapter(
            default_voice=config.tts.gcp_voice,
            usage_path=config.paths.tts_usage_path,
            warn_chars=config.tts.gcp_monthly_warn_chars,
            limit_chars=config.tts.gcp_monthly_limit_chars,
            credentials_path=config.google_application_credentials,
        )

    if normalized == "vieneu":
        return VieNeuTTSAdapter(default_voice=config.tts.vieneu_voice)

    if normalized == "gemini":
        keys = config.gemini_api_keys or ((config.gemini_api_key,) if config.gemini_api_key else ())
        if not keys:
            raise ValueError("GEMINI_API_KEYS / GEMINI_API_KEY is not configured in .env")
        return GeminiTTSAdapter(
            api_key=keys,
            default_voice=config.tts.gemini_voice,
        )

    if normalized == "edge":
        return EdgeTTSAdapter(
            default_voice=config.tts.edge_voice,
            max_retries=config.tts.edge_max_retries,
            inter_cue_delay_sec=config.tts.edge_inter_cue_delay_sec,
        )

    if normalized == "gtts":
        return GttsAdapter()

    if normalized == "auto":
        try:
            resolve_gcp_credentials(config.google_application_credentials)
            return GcpChirp3Adapter(
                default_voice=config.tts.gcp_voice,
                usage_path=config.paths.tts_usage_path,
                warn_chars=config.tts.gcp_monthly_warn_chars,
                limit_chars=config.tts.gcp_monthly_limit_chars,
                credentials_path=config.google_application_credentials,
            )
        except GcpCredentialsError as exc:
            keys = config.gemini_api_keys or (
                (config.gemini_api_key,) if config.gemini_api_key else ()
            )
            if keys:
                logger.info("GCP credentials not set; using Gemini Flash TTS.")
                return GeminiTTSAdapter(
                    api_key=keys,
                    default_voice=config.tts.gemini_voice,
                )
            logger.warning("GCP TTS unavailable (%s). Falling back to Edge TTS.", exc)
            return EdgeTTSAdapter(
                default_voice=config.tts.edge_voice,
                max_retries=config.tts.edge_max_retries,
                inter_cue_delay_sec=config.tts.edge_inter_cue_delay_sec,
            )

    raise ValueError(
        f"Unsupported TTS provider '{provider}'. Choose auto, vieneu, gcp, gemini, edge, or gtts."
    )


def _load_cache_index(audio_dir: Path) -> dict[str, str]:
    cache_path = audio_dir / _CACHE_FILENAME
    if not cache_path.is_file():
        return {}
    try:
        raw = json.loads(cache_path.read_text(encoding="utf-8"))
        return {str(k): str(v) for k, v in raw.items()} if isinstance(raw, dict) else {}
    except json.JSONDecodeError:
        return {}


def _save_cache_index(audio_dir: Path, cache_index: dict[str, str]) -> None:
    cache_path = audio_dir / _CACHE_FILENAME
    cache_path.write_text(json.dumps(cache_index, indent=2), encoding="utf-8")


def _build_timeline_scene(
    scene: StoryboardScene,
    start_frame: int,
    duration_frames: int,
    transition_out_frames: int,
    cues: list[TimelineCue],
    topic_id: str,
) -> TimelineScene:
    common = {
        "id": scene.id,
        "beat": scene.beat,
        "start_frame": start_frame,
        "duration_frames": duration_frames,
        "transition_out": scene.transition_out,
        "transition_out_frames": transition_out_frames,
        "cues": cues,
    }
    if isinstance(scene, HookCardScene):
        return HookCardTimelineScene(**common, props=scene.props)
    if isinstance(scene, FlowDiagramScene):
        return FlowDiagramTimelineScene(**common, props=scene.props)
    if isinstance(scene, TradeOffSplitScene):
        return TradeOffSplitTimelineScene(**common, props=scene.props)
    if isinstance(scene, ConceptCardScene):
        return ConceptCardTimelineScene(**common, props=scene.props)
    if isinstance(scene, TakeawayCardScene):
        return TakeawayCardTimelineScene(**common, props=scene.props)
    if isinstance(scene, ExamTrapCardScene):
        return ExamTrapCardTimelineScene(**common, props=scene.props)
    if isinstance(scene, SlideFigureCardScene):
        resolved_src = scene.props.image_src
        if not resolved_src.startswith("runs/"):
            resolved_src = f"runs/{topic_id}/{resolved_src.lstrip('/')}"
        resolved_props = scene.props.model_copy(update={"image_src": resolved_src})
        return SlideFigureCardTimelineScene(**common, props=resolved_props)
    raise TypeError(f"Unsupported storyboard scene type: {type(scene).__name__}")


def _resolve_effective_voice(
    adapter: TTSAdapter,
    voice_override: str | None,
    storyboard_voice: str | None,
) -> str:
    """Choose a compatible voice for the active provider, ignoring mismatched provider overrides."""
    if voice_override:
        return voice_override
    if storyboard_voice:
        if adapter.provider_name == "edge_tts" and "Chirp" in storyboard_voice:
            logger.warning(
                "Ignoring GCP voice override '%s' for Edge TTS; using '%s'.",
                storyboard_voice,
                adapter.default_voice,
            )
            return adapter.default_voice
        if adapter.provider_name == "gcp_chirp3" and storyboard_voice.endswith("Neural"):
            logger.warning(
                "Ignoring Edge voice override '%s' for GCP TTS; using '%s'.",
                storyboard_voice,
                adapter.default_voice,
            )
            return adapter.default_voice
        if adapter.provider_name == "vieneu_tts" and (
            "Chirp" in storyboard_voice
            or storyboard_voice.endswith("Neural")
            or storyboard_voice in {"Puck", "Kore", "Aoede", "Fenrir", "Charon", "Zephyr", "Leda"}
        ):
            logger.warning(
                "Ignoring cloud voice override '%s' for VieNeu TTS; using '%s'.",
                storyboard_voice,
                adapter.default_voice,
            )
            return adapter.default_voice
        return storyboard_voice
    return adapter.default_voice


def synthesize_storyboard(
    storyboard: Storyboard,
    out_dir: Path,
    config: AppConfig,
    adapter: TTSAdapter | None = None,
    provider: str | None = None,
    voice_override: str | None = None,
    force: bool = False,
    probe_fn: Callable[[Path], int] = probe_mp3_duration_ms,
) -> TTSSynthesisSummary:
    """Synthesize per-cue audio with SHA-256 caching and emit timeline.json."""
    tts_adapter = adapter or create_tts_adapter(provider or config.tts.provider, config)
    audio_dir = out_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    cache_index = _load_cache_index(audio_dir)

    override = storyboard.tts_override
    effective_voice = _resolve_effective_voice(
        tts_adapter,
        voice_override,
        override.voice if override else None,
    )
    effective_rate = override.speaking_rate if override else config.tts.speaking_rate

    fps = config.video.fps
    timeline_scenes: list[TimelineScene] = []
    prev_transition_frames = 0
    current_start_frame = 0
    cache_hits = 0
    synthesized_cues = 0
    total_cues = 0
    providers_used: list[str] = []

    audio_ext = getattr(tts_adapter, "audio_extension", ".mp3")
    batched_cue_ids: set[str] = set()

    # Pre-synthesize all uncached cues in 1 single API call when adapter supports batching (Gemini)
    if isinstance(tts_adapter, GeminiTTSAdapter):
        pending_batch: list[tuple[str, str, Path]] = []
        for scene in storyboard.scenes:
            for cue_idx, line in enumerate(scene.narration_lines, start=1):
                cue_id = f"{scene.id}_c{cue_idx:02d}"
                spoken_text = (
                    line.spoken_text
                    if line.spoken_text is not None
                    else normalize_spoken_text(
                        line.text,
                        config.pronunciation.replacements,
                        config.pronunciation.case_sensitive,
                    )
                )
                cache_key = compute_cue_cache_key(
                    tts_adapter.provider_name,
                    effective_voice,
                    effective_rate,
                    spoken_text,
                )
                audio_path = audio_dir / f"{cue_id}{audio_ext}"
                if (
                    force
                    or not audio_path.is_file()
                    or audio_path.stat().st_size == 0
                    or cache_index.get(cue_id) != cache_key
                ):
                    pending_batch.append((cue_id, spoken_text, audio_path))
        if pending_batch:
            batch_results = tts_adapter.synthesize_batch(
                items=[(txt, p) for _, txt, p in pending_batch],
                voice=effective_voice,
                rate=effective_rate,
            )
            for (cue_id, spoken_text, _), res in zip(pending_batch, batch_results, strict=True):
                cache_index[cue_id] = compute_cue_cache_key(
                    res.provider,
                    res.voice,
                    effective_rate,
                    spoken_text,
                )
                batched_cue_ids.add(cue_id)
                synthesized_cues += 1
                if res.provider not in providers_used:
                    providers_used.append(res.provider)

    for scene_idx, scene in enumerate(storyboard.scenes):
        is_last = scene_idx == len(storyboard.scenes) - 1
        transition_out_frames = (
            config.video.transition_frames
            if (scene.transition_out != "none" and not is_last)
            else 0
        )
        entry_pad_frames = (
            config.video.entry_pad_first_frames
            if scene_idx == 0
            else prev_transition_frames + config.video.entry_pad_after_transition_frames
        )

        cursor_frame = entry_pad_frames
        cues: list[TimelineCue] = []

        for cue_idx, line in enumerate(scene.narration_lines, start=1):
            total_cues += 1
            cue_id = f"{scene.id}_c{cue_idx:02d}"
            spoken_text = (
                line.spoken_text
                if line.spoken_text is not None
                else normalize_spoken_text(
                    line.text,
                    config.pronunciation.replacements,
                    config.pronunciation.case_sensitive,
                )
            )
            cache_key = compute_cue_cache_key(
                tts_adapter.provider_name,
                effective_voice,
                effective_rate,
                spoken_text,
            )
            audio_ext = getattr(tts_adapter, "audio_extension", ".mp3")
            audio_filename = f"{cue_id}{audio_ext}"
            mp3_path = audio_dir / audio_filename

            is_cache_hit = (
                not force
                and mp3_path.is_file()
                and mp3_path.stat().st_size > 0
                and cache_index.get(cue_id) == cache_key
            )
            if cue_id in batched_cue_ids:
                actual_provider = tts_adapter.provider_name
            elif is_cache_hit:
                cache_hits += 1
                actual_provider = tts_adapter.provider_name
            else:
                try:
                    result = tts_adapter.synthesize(
                        text=spoken_text,
                        out_path=mp3_path,
                        voice=effective_voice,
                        rate=effective_rate,
                    )
                except EdgeTTSError as exc:
                    logger.warning(
                        "Edge TTS rejected cue %s (%s). Falling back to gTTS for this cue.",
                        cue_id,
                        exc,
                    )
                    mp3_path = audio_dir / f"{cue_id}.mp3"
                    audio_filename = mp3_path.name
                    result = GttsAdapter().synthesize(
                        text=spoken_text,
                        out_path=mp3_path,
                        voice="vi",
                        rate=effective_rate,
                    )
                actual_provider = result.provider
                cache_index[cue_id] = compute_cue_cache_key(
                    result.provider,
                    result.voice,
                    effective_rate,
                    spoken_text,
                )
                synthesized_cues += 1
            if actual_provider not in providers_used:
                providers_used.append(actual_provider)

            duration_ms = probe_fn(mp3_path)
            audio_duration_frames = math.ceil(duration_ms / 1000 * fps)
            pause_ms = (
                line.pause_after_ms
                if line.pause_after_ms is not None
                else config.video.default_pause_after_ms
            )
            pause_frames = round(pause_ms / 1000 * fps)
            cue_duration_frames = audio_duration_frames + pause_frames

            cues.append(
                TimelineCue(
                    cue_id=cue_id,
                    text=line.text,
                    spoken_text=spoken_text,
                    audio_src=f"runs/{storyboard.topic_id}/{audio_filename}",
                    duration_ms=duration_ms,
                    start_frame_in_scene=cursor_frame,
                    audio_duration_frames=audio_duration_frames,
                    duration_frames=cue_duration_frames,
                    highlight_step=line.highlight_step,
                    focus_target=line.focus_target,
                )
            )
            cursor_frame += cue_duration_frames

        exit_pad_frames = transition_out_frames + config.video.exit_pad_extra_frames
        scene_duration_frames = cursor_frame + exit_pad_frames

        timeline_scenes.append(
            _build_timeline_scene(
                scene=scene,
                start_frame=current_start_frame,
                duration_frames=scene_duration_frames,
                transition_out_frames=transition_out_frames,
                cues=cues,
                topic_id=storyboard.topic_id,
            )
        )
        current_start_frame += scene_duration_frames - transition_out_frames
        prev_transition_frames = transition_out_frames

    _save_cache_index(audio_dir, cache_index)

    total_duration_frames = sum(s.duration_frames for s in timeline_scenes) - sum(
        s.transition_out_frames for s in timeline_scenes
    )
    total_duration_sec = round(total_duration_frames / fps, 3)

    provider_label = "+".join(providers_used) if providers_used else tts_adapter.provider_name

    timeline = Timeline(
        schema_version=storyboard.schema_version,
        topic_id=storyboard.topic_id,
        course=storyboard.course,
        module=storyboard.module,
        title=storyboard.title,
        tags=list(storyboard.tags),
        fps=fps,
        width=config.video.width,
        height=config.video.height,
        total_duration_frames=total_duration_frames,
        total_duration_sec=total_duration_sec,
        tts_provider_used=provider_label,
        scenes=timeline_scenes,
    )

    timeline_path = out_dir / "timeline.json"
    timeline_path.write_text(
        timeline.model_dump_json(indent=2, by_alias=True),
        encoding="utf-8",
    )

    return TTSSynthesisSummary(
        timeline=timeline,
        timeline_path=timeline_path,
        audio_dir=audio_dir,
        provider_used=provider_label,
        total_cues=total_cues,
        cache_hits=cache_hits,
        synthesized_cues=synthesized_cues,
    )


def run_tts_from_file(
    storyboard_path: Path,
    config: AppConfig,
    out_dir: Path | None = None,
    provider: str | None = None,
    voice_override: str | None = None,
    force: bool = False,
) -> TTSSynthesisSummary:
    """Load storyboard.json, validate with Pydantic, and run TTS synthesis."""
    if not storyboard_path.is_file():
        raise FileNotFoundError(f"Storyboard file not found: {storyboard_path}")
    storyboard = Storyboard.model_validate_json(storyboard_path.read_text(encoding="utf-8"))
    target_dir = out_dir or storyboard_path.parent
    return synthesize_storyboard(
        storyboard=storyboard,
        out_dir=target_dir,
        config=config,
        provider=provider,
        voice_override=voice_override,
        force=force,
    )
