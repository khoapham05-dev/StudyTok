"""Visual QA service: select representative keyframes and render PNG stills via Remotion."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from studytok.adapters.remotion_runner import RemotionRunner
from studytok.config import AppConfig
from studytok.domain.models import (
    ExamTrapCardTimelineScene,
    FlowDiagramTimelineScene,
    SlideFigureCardTimelineScene,
    Timeline,
    TimelineCue,
)

QAMode = Literal["per-scene", "steps"]


def _cue_mid_frame(scene_start: int, cue: TimelineCue, max_frame: int) -> int:
    mid = scene_start + cue.start_frame_in_scene + cue.audio_duration_frames // 2
    return min(max_frame, max(0, mid))


def select_qa_frames(timeline: Timeline, mode: QAMode = "steps") -> list[int]:
    """Select representative global frame indices for visual QA inspection."""
    max_frame = max(0, timeline.total_duration_frames - 1)
    selected: set[int] = set()

    for scene in timeline.scenes:
        if mode == "steps" and isinstance(scene, FlowDiagramTimelineScene):
            seen_steps: set[int] = set()
            for cue in scene.cues:
                step = cue.highlight_step
                if step is not None and step not in seen_steps:
                    seen_steps.add(step)
                    selected.add(_cue_mid_frame(scene.start_frame, cue, max_frame))
            if seen_steps:
                continue

        if mode == "steps" and isinstance(scene, ExamTrapCardTimelineScene):
            phase_cues: dict[str, TimelineCue] = {}
            for cue in scene.cues:
                if cue.focus_target in {"myth", "truth"} and cue.focus_target not in phase_cues:
                    phase_cues[cue.focus_target] = cue
            if phase_cues:
                for cue in phase_cues.values():
                    selected.add(_cue_mid_frame(scene.start_frame, cue, max_frame))
                continue
            if len(scene.cues) >= 2:
                selected.add(_cue_mid_frame(scene.start_frame, scene.cues[0], max_frame))
                selected.add(_cue_mid_frame(scene.start_frame, scene.cues[-1], max_frame))
                continue

        if mode == "steps" and isinstance(scene, SlideFigureCardTimelineScene):
            seen_targets: set[str] = set()
            for cue in scene.cues:
                target = cue.focus_target or "overview"
                if target not in seen_targets:
                    seen_targets.add(target)
                    selected.add(_cue_mid_frame(scene.start_frame, cue, max_frame))
            if seen_targets:
                continue

        selected.add(_cue_mid_frame(scene.start_frame, scene.cues[-1], max_frame))

    return sorted(selected)


def run_qa(
    timeline_path: Path,
    config: AppConfig,
    out_dir: Path | None = None,
    mode: QAMode = "steps",
    keep_staging: bool = False,
    runner: RemotionRunner | None = None,
) -> list[Path]:
    """Stage assets, render QA keyframe PNGs, and clean up staging."""
    if not timeline_path.is_file():
        raise FileNotFoundError(f"Timeline file not found: {timeline_path}")

    timeline = Timeline.model_validate_json(timeline_path.read_text(encoding="utf-8"))
    frames = select_qa_frames(timeline, mode=mode)
    target_dir = out_dir or (timeline_path.parent / "qa")
    audio_dir = timeline_path.parent / "audio"

    remotion = runner or RemotionRunner(
        studio_dir=config.paths.studio_path,
        staging_root=config.paths.staging_root,
    )
    staged_props = remotion.stage_assets(timeline.topic_id, timeline_path, audio_dir)
    try:
        return remotion.render_stills(staged_props, target_dir, frames)
    finally:
        if not keep_staging:
            remotion.cleanup(timeline.topic_id)
