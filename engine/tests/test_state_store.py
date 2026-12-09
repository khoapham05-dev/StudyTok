"""Unit tests for PublishedStateStore and publish_service idempotency."""

from __future__ import annotations

from pathlib import Path

import pytest

from studytok.adapters.state_store import PublishedStateStore, compute_file_sha256
from studytok.adapters.telegram_client import TelegramSendResult
from studytok.config import AppConfig, PathsConfig, PronunciationConfig, TTSConfig, VideoConfig
from studytok.domain.models import (
    HookCardProps,
    HookCardTimelineScene,
    Timeline,
    TimelineCue,
)
from studytok.services.publish_service import format_caption, run_publish


class FakeTelegramClient:
    def __init__(self) -> None:
        self.sent: list[tuple[Path, str]] = []

    def send_video(
        self,
        video_path: Path,
        caption: str,
        width: int = 1080,
        height: int = 1920,
        duration: int | None = None,
    ) -> TelegramSendResult:
        self.sent.append((video_path, caption))
        return TelegramSendResult(
            message_id=100 + len(self.sent),
            chat_id="-100123456",
            raw_response={"ok": True},
        )


def _sample_timeline() -> Timeline:
    return Timeline(
        topic_id="db-2pc-blocking",
        course="Distributed Systems",
        module="Transactions",
        title="Two-Phase Commit & Blocking",
        tags=["2PC", "Atomicity", "Distributed Systems"],
        total_duration_frames=120,
        total_duration_sec=4.0,
        tts_provider_used="edge_tts",
        scenes=[
            HookCardTimelineScene(
                id="s1",
                beat="hook",
                start_frame=0,
                duration_frames=120,
                transition_out="none",
                transition_out_frames=0,
                props=HookCardProps(
                    kicker="TEST",
                    headline="Headline",
                    subheadline="Subheadline",
                ),
                cues=[
                    TimelineCue(
                        cue_id="s1_c01",
                        text="Hello",
                        spoken_text="Hello",
                        audio_src="runs/db-2pc-blocking/s1_c01.mp3",
                        duration_ms=1000,
                        start_frame_in_scene=6,
                        audio_duration_frames=30,
                        duration_frames=35,
                    )
                ],
            )
        ],
    )


def _make_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        video=VideoConfig(),
        tts=TTSConfig(),
        paths=PathsConfig(root_dir=tmp_path),
        pronunciation=PronunciationConfig(),
    )


def test_state_store_idempotency_and_hash_change(tmp_path: Path) -> None:
    video = tmp_path / "video.mp4"
    video.write_bytes(b"version-1")
    sha1 = compute_file_sha256(video)

    store = PublishedStateStore(tmp_path / "published.json")
    assert not store.is_already_published("db-2pc-blocking", sha1)

    record = store.record_publish("db-2pc-blocking", sha1, 42, "-100999", video)
    assert record.message_id == 42
    assert store.is_already_published("db-2pc-blocking", sha1)

    video.write_bytes(b"version-2")
    sha2 = compute_file_sha256(video)
    assert sha1 != sha2
    assert not store.is_already_published("db-2pc-blocking", sha2)


def test_publish_service_dry_run_skip_and_force(tmp_path: Path) -> None:
    config = _make_config(tmp_path)
    timeline = _sample_timeline()
    timeline_path = tmp_path / "timeline.json"
    timeline_path.write_text(timeline.model_dump_json(indent=2, by_alias=True), encoding="utf-8")

    video_path = tmp_path / "video.mp4"
    video_path.write_bytes(b"fake-mp4-data")

    store = PublishedStateStore(tmp_path / "published.json")
    client = FakeTelegramClient()

    dry = run_publish(video_path, timeline_path, config, dry_run=True, store=store, client=client)
    assert dry.status == "dry_run"
    assert "#2PC" in dry.caption
    assert "#DistributedSystems" in dry.caption
    assert len(client.sent) == 0

    first = run_publish(video_path, timeline_path, config, store=store, client=client)
    assert first.status == "published"
    assert first.message_id == 101

    skipped = run_publish(video_path, timeline_path, config, store=store, client=client)
    assert skipped.status == "skipped"
    assert skipped.message_id == 101
    assert len(client.sent) == 1

    forced = run_publish(video_path, timeline_path, config, force=True, store=store, client=client)
    assert forced.status == "published"
    assert forced.message_id == 102
    assert len(client.sent) == 2


def test_publish_service_rejects_oversized_video(tmp_path: Path) -> None:
    config = AppConfig(
        video=VideoConfig(telegram_hard_limit_mb=1),
        tts=TTSConfig(),
        paths=PathsConfig(root_dir=tmp_path),
        pronunciation=PronunciationConfig(),
    )
    timeline_path = tmp_path / "timeline.json"
    timeline_path.write_text(
        _sample_timeline().model_dump_json(indent=2, by_alias=True),
        encoding="utf-8",
    )
    big_video = tmp_path / "big.mp4"
    big_video.write_bytes(b"0" * (1024 * 1024 + 10))

    with pytest.raises(ValueError, match="hard limit"):
        run_publish(big_video, timeline_path, config, dry_run=True)


def test_format_caption_sanitizes_hashtags() -> None:
    caption = format_caption(_sample_timeline())
    assert "Two-Phase Commit & Blocking" in caption
    assert "Distributed Systems | Transactions" in caption
    assert "#2PC #Atomicity #DistributedSystems" in caption
