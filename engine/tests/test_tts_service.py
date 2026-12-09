"""Unit tests for TTS service timing formulas, SHA-256 caching, and QA frame selection."""

from __future__ import annotations

import json
from pathlib import Path

from studytok.adapters.tts_base import TTSResult
from studytok.config import AppConfig, PathsConfig, PronunciationConfig, TTSConfig, VideoConfig
from studytok.domain.models import (
    ExamTrapCardProps,
    ExamTrapCardScene,
    NarrationLine,
    Storyboard,
    Timeline,
)
from studytok.services.qa_service import select_qa_frames
from studytok.services.tts_service import synthesize_storyboard

REPO_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_STORYBOARD = REPO_ROOT / "examples" / "2pc_storyboard.json"
EXAM_TRAP_STORYBOARD = REPO_ROOT / "examples" / "exam_trap_demo_storyboard.json"


class FakeTTSAdapter:
    provider_name = "fake_tts"
    default_voice = "fake-voice"

    def __init__(self) -> None:
        self.calls: list[tuple[str, str, float]] = []

    def synthesize(
        self,
        text: str,
        out_path: Path,
        voice: str | None = None,
        rate: float = 1.0,
    ) -> TTSResult:
        selected = voice or self.default_voice
        self.calls.append((text, selected, rate))
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(b"FAKE_MP3_PAYLOAD")
        return TTSResult(
            audio_path=out_path,
            provider=self.provider_name,
            voice=selected,
            char_count=len(text),
        )


def _make_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        video=VideoConfig(
            fps=30,
            transition_frames=10,
            entry_pad_first_frames=6,
            entry_pad_after_transition_frames=4,
            exit_pad_extra_frames=6,
            default_pause_after_ms=150,
        ),
        tts=TTSConfig(),
        paths=PathsConfig(root_dir=tmp_path),
        pronunciation=PronunciationConfig(
            case_sensitive=frozenset({"p99"}),
            replacements={"2PC": "Two-Phase Commit", "DB": "Database", "WAL": "Write-Ahead Log"},
        ),
    )


def test_synthesize_storyboard_timing_and_cache(tmp_path: Path) -> None:
    storyboard = Storyboard.model_validate_json(SAMPLE_STORYBOARD.read_text(encoding="utf-8"))
    config = _make_config(tmp_path)
    adapter = FakeTTSAdapter()

    # Deterministic 1000ms (30 frames at 30fps) for every cue.
    summary1 = synthesize_storyboard(
        storyboard=storyboard,
        out_dir=tmp_path,
        config=config,
        adapter=adapter,
        probe_fn=lambda _p: 1000,
    )

    assert summary1.synthesized_cues == summary1.total_cues == 11
    assert summary1.cache_hits == 0
    assert len(adapter.calls) == 11

    timeline = summary1.timeline
    assert timeline.tags == storyboard.tags
    assert timeline.tts_provider_used == "fake_tts"

    # Scene 1: entry_pad=6, 2 cues: (30 + round(220/1000*30)=7) + (30 + round(200/1000*30)=6) = 73,
    # transition_out_frames=10, exit_pad=10+6=16 => total 95 frames.
    s1 = timeline.scenes[0]
    assert s1.start_frame == 0
    assert s1.transition_out_frames == 10
    assert s1.cues[0].start_frame_in_scene == 6
    assert s1.cues[0].audio_duration_frames == 30
    assert s1.cues[0].duration_frames == 37
    assert s1.cues[1].start_frame_in_scene == 43
    assert s1.duration_frames == 6 + 37 + 36 + 16

    # Scene 2 starts at s1.duration_frames - s1.transition_out_frames; entry_pad = 10 + 4 = 14.
    s2 = timeline.scenes[1]
    assert s2.start_frame == s1.duration_frames - 10
    assert s2.cues[0].start_frame_in_scene == 14

    # Last scene has transition_out="none" => transition_out_frames=0.
    assert timeline.scenes[-1].transition_out_frames == 0

    expected_total = sum(s.duration_frames for s in timeline.scenes) - sum(
        s.transition_out_frames for s in timeline.scenes
    )
    assert timeline.total_duration_frames == expected_total

    # Check serialized timeline.json uses "from" alias in FlowEdge and POSIX audio_src.
    raw_timeline = json.loads(summary1.timeline_path.read_text(encoding="utf-8"))
    flow_edges = raw_timeline["scenes"][1]["props"]["edges"]
    assert flow_edges[0]["from"] == "coord"
    assert "from_node" not in flow_edges[0]
    assert raw_timeline["scenes"][0]["cues"][0]["audio_src"] == "runs/db-2pc-blocking/s1_c01.mp3"
    assert Timeline.model_validate(raw_timeline).topic_id == "db-2pc-blocking"

    # Second run should hit cache for all 11 cues.
    summary2 = synthesize_storyboard(
        storyboard=storyboard,
        out_dir=tmp_path,
        config=config,
        adapter=adapter,
        probe_fn=lambda _p: 1000,
    )
    assert summary2.cache_hits == 11
    assert summary2.synthesized_cues == 0
    assert len(adapter.calls) == 11

    # Force run should regenerate all 11 cues.
    summary3 = synthesize_storyboard(
        storyboard=storyboard,
        out_dir=tmp_path,
        config=config,
        adapter=adapter,
        force=True,
        probe_fn=lambda _p: 1000,
    )
    assert summary3.synthesized_cues == 11
    assert summary3.cache_hits == 0
    assert len(adapter.calls) == 22


def test_select_qa_frames_steps_and_per_scene(tmp_path: Path) -> None:
    storyboard = Storyboard.model_validate_json(SAMPLE_STORYBOARD.read_text(encoding="utf-8"))
    config = _make_config(tmp_path)
    summary = synthesize_storyboard(
        storyboard=storyboard,
        out_dir=tmp_path,
        config=config,
        adapter=FakeTTSAdapter(),
        probe_fn=lambda _p: 1000,
    )

    per_scene = select_qa_frames(summary.timeline, mode="per-scene")
    steps = select_qa_frames(summary.timeline, mode="steps")

    # 5 scenes -> 5 per-scene frames; FlowDiagram has 3 distinct steps -> 4 + 3 = 7 frames.
    assert len(per_scene) == 5
    assert len(steps) == 7
    assert steps == sorted(steps)


def test_synthesize_exam_trap_propagates_focus_target_and_selects_qa_phases(
    tmp_path: Path,
) -> None:
    storyboard = Storyboard.model_validate_json(EXAM_TRAP_STORYBOARD.read_text(encoding="utf-8"))
    config = _make_config(tmp_path)
    summary = synthesize_storyboard(
        storyboard=storyboard,
        out_dir=tmp_path,
        config=config,
        adapter=FakeTTSAdapter(),
        probe_fn=lambda _p: 1000,
    )

    exam_scene = summary.timeline.scenes[1]
    assert exam_scene.template == "ExamTrapCard"
    assert [cue.focus_target for cue in exam_scene.cues] == ["myth", "why", "truth"]

    concept_scene = summary.timeline.scenes[2]
    assert [cue.focus_target for cue in concept_scene.cues] == ["summary", "bullet:0", "bullet:1"]

    per_scene = select_qa_frames(summary.timeline, mode="per-scene")
    steps = select_qa_frames(summary.timeline, mode="steps")

    # 4 scenes -> 4 per-scene frames; ExamTrapCard adds myth + truth -> 3 + 2 = 5 frames.
    assert len(per_scene) == 4
    assert len(steps) == 5
    myth_mid = (
        exam_scene.start_frame
        + exam_scene.cues[0].start_frame_in_scene
        + exam_scene.cues[0].audio_duration_frames // 2
    )
    truth_mid = (
        exam_scene.start_frame
        + exam_scene.cues[2].start_frame_in_scene
        + exam_scene.cues[2].audio_duration_frames // 2
    )
    assert myth_mid in steps
    assert truth_mid in steps


def test_select_qa_frames_exam_trap_fallback_without_focus_target(tmp_path: Path) -> None:
    storyboard = Storyboard(
        topic_id="exam-trap-fallback",
        course="Distributed Systems",
        module="Consistency",
        title="Exam Trap Fallback Test",
        scenes=[
            ExamTrapCardScene(
                id="s1",
                beat="core",
                transition_out="none",
                narration_lines=[
                    NarrationLine(text="First cue without focus target"),
                    NarrationLine(text="Middle cue without focus target"),
                    NarrationLine(text="Last cue without focus target"),
                ],
                props=ExamTrapCardProps(
                    title="Trap",
                    myth="Myth text",
                    truth="Truth text",
                    why_it_breaks="Why it breaks",
                ),
            )
        ],
    )
    summary = synthesize_storyboard(
        storyboard=storyboard,
        out_dir=tmp_path,
        config=_make_config(tmp_path),
        adapter=FakeTTSAdapter(),
        probe_fn=lambda _p: 1000,
    )

    scene = summary.timeline.scenes[0]
    steps = select_qa_frames(summary.timeline, mode="steps")
    first_mid = (
        scene.start_frame
        + scene.cues[0].start_frame_in_scene
        + scene.cues[0].audio_duration_frames // 2
    )
    last_mid = (
        scene.start_frame
        + scene.cues[-1].start_frame_in_scene
        + scene.cues[-1].audio_duration_frames // 2
    )
    assert steps == [first_mid, last_mid]
