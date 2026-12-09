"""Unit tests for SlideFigureCard schema, staging, and QA keyframe selection."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from studytok.adapters.remotion_runner import stage_run_assets
from studytok.domain.models import Storyboard, Timeline
from studytok.services.qa_service import select_qa_frames


def _sample_storyboard_dict() -> dict:
    return {
        "schema_version": "1.0",
        "topic_id": "ge2035-test-slide-figure",
        "course": "GE2035",
        "module": "Ch01 Stress & Strain",
        "title": "Test Slide Figure",
        "target_duration_sec": 90,
        "scenes": [
            {
                "id": "s1",
                "beat": "core",
                "template": "SlideFigureCard",
                "props": {
                    "title": "3 loại ứng suất",
                    "badge": "SLIDE TR.4",
                    "image_src": "assets/p04_stress.png",
                    "caption": "Extensional, Compressional, Shear",
                    "regions": [
                        {
                            "id": "ext",
                            "label": "Extensional — kéo tách",
                            "x": 5,
                            "y": 10,
                            "w": 30,
                            "h": 80,
                            "zoom": 1.6,
                            "color": "cyan",
                        },
                        {
                            "id": "comp",
                            "label": "Compressional — nén ép",
                            "x": 35,
                            "y": 10,
                            "w": 30,
                            "h": 80,
                            "zoom": 1.6,
                            "color": "amber",
                        },
                    ],
                },
                "narration_lines": [
                    {"text": "Tổng quan 3 loại ứng suất.", "focus_target": "overview"},
                    {"text": "Đầu tiên là ứng suất kéo.", "focus_target": "region:ext"},
                    {"text": "Tiếp theo là ứng suất nén.", "focus_target": "region:comp"},
                ],
            }
        ],
    }


def test_slide_figure_card_validates() -> None:
    sb = Storyboard.model_validate(_sample_storyboard_dict())
    assert sb.scenes[0].template == "SlideFigureCard"
    assert len(sb.scenes[0].props.regions) == 2


def test_slide_figure_card_rejects_unknown_region_focus() -> None:
    data = _sample_storyboard_dict()
    data["scenes"][0]["narration_lines"][1]["focus_target"] = "region:missing"
    with pytest.raises(ValidationError, match="focus_target"):
        Storyboard.model_validate(data)


def test_slide_figure_card_rejects_windows_image_path() -> None:
    data = _sample_storyboard_dict()
    data["scenes"][0]["props"]["image_src"] = "assets\\p04_stress.png"
    with pytest.raises(ValidationError, match="POSIX relative path"):
        Storyboard.model_validate(data)


def test_stage_run_assets_copies_images(tmp_path: Path) -> None:
    run_dir = tmp_path / "run"
    audio_dir = run_dir / "audio"
    assets_dir = run_dir / "assets"
    audio_dir.mkdir(parents=True)
    assets_dir.mkdir(parents=True)

    timeline_path = run_dir / "timeline.json"
    timeline_path.write_text("{}", encoding="utf-8")
    (audio_dir / "s1_01.wav").write_bytes(b"RIFF")
    (assets_dir / "p04_stress.png").write_bytes(b"\x89PNG")

    stage_dir = tmp_path / "stage"
    stage_run_assets(timeline_path, audio_dir, stage_dir)

    assert (stage_dir / "timeline.json").is_file()
    assert (stage_dir / "s1_01.wav").is_file()
    assert (stage_dir / "assets" / "p04_stress.png").is_file()


def test_select_qa_frames_covers_slide_figure_targets() -> None:
    timeline = Timeline.model_validate(
        {
            "schema_version": "1.0",
            "topic_id": "ge2035-test-slide-figure",
            "course": "GE2035",
            "module": "Ch01",
            "title": "Test",
            "fps": 30,
            "width": 1080,
            "height": 1920,
            "total_duration_frames": 300,
            "total_duration_sec": 10.0,
            "tts_provider_used": "vieneu_tts",
            "scenes": [
                {
                    "id": "s1",
                    "beat": "core",
                    "template": "SlideFigureCard",
                    "start_frame": 0,
                    "duration_frames": 300,
                    "transition_out": "none",
                    "transition_out_frames": 0,
                    "props": {
                        "title": "3 loại ứng suất",
                        "image_src": "runs/ge2035-test-slide-figure/assets/p04_stress.png",
                        "regions": [
                            {
                                "id": "ext",
                                "label": "Extensional",
                                "x": 5,
                                "y": 10,
                                "w": 30,
                                "h": 80,
                            }
                        ],
                    },
                    "cues": [
                        {
                            "cue_id": "s1_01",
                            "text": "Tổng quan",
                            "spoken_text": "Tổng quan",
                            "audio_src": "runs/ge2035-test-slide-figure/s1_01.wav",
                            "duration_ms": 2000,
                            "start_frame_in_scene": 0,
                            "audio_duration_frames": 60,
                            "duration_frames": 70,
                            "focus_target": "overview",
                        },
                        {
                            "cue_id": "s1_02",
                            "text": "Kéo tách",
                            "spoken_text": "Kéo tách",
                            "audio_src": "runs/ge2035-test-slide-figure/s1_02.wav",
                            "duration_ms": 2000,
                            "start_frame_in_scene": 70,
                            "audio_duration_frames": 60,
                            "duration_frames": 70,
                            "focus_target": "region:ext",
                        },
                    ],
                }
            ],
        }
    )
    frames = select_qa_frames(timeline, mode="steps")
    assert frames == [30, 100]
