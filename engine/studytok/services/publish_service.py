"""Telegram publishing use case with size validation, idempotent ledger, and dry-run."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from studytok.adapters.state_store import PublishedStateStore, compute_file_sha256
from studytok.adapters.telegram_client import TELEGRAM_CAPTION_MAX_LEN, TelegramClient
from studytok.config import AppConfig
from studytok.domain.models import Timeline

PublishStatus = Literal["published", "skipped", "dry_run"]


@dataclass(frozen=True)
class PublishResult:
    status: PublishStatus
    topic_id: str
    video_sha256: str
    caption: str
    size_mb: float
    message_id: int | None = None


def _to_hashtag(tag: str) -> str:
    cleaned = re.sub(r"[^\w]", "", tag.strip().lstrip("#"))
    return f"#{cleaned}" if cleaned else ""


def format_caption(timeline: Timeline) -> str:
    """Build Telegram video caption with course metadata and sanitized #hashtags."""
    lines = [
        timeline.title,
        f"{timeline.course} | {timeline.module}",
    ]
    hashtags = [ht for tag in timeline.tags if (ht := _to_hashtag(tag))]
    if hashtags:
        lines.append(" ".join(hashtags))
    return "\n".join(lines)[:TELEGRAM_CAPTION_MAX_LEN]


def run_publish(
    video_path: Path,
    timeline_path: Path,
    config: AppConfig,
    dry_run: bool = False,
    force: bool = False,
    store: PublishedStateStore | None = None,
    client: TelegramClient | None = None,
) -> PublishResult:
    """Validate size and ledger, then upload MP4 to Telegram Channel (or simulate in dry-run)."""
    if not video_path.is_file():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    if not timeline_path.is_file():
        raise FileNotFoundError(f"Timeline file not found: {timeline_path}")

    size_bytes = video_path.stat().st_size
    size_mb = size_bytes / (1024 * 1024)
    hard_limit_bytes = config.video.telegram_hard_limit_mb * 1024 * 1024
    if size_bytes >= hard_limit_bytes:
        raise ValueError(
            f"Video size {size_mb:.2f}MB exceeds Telegram "
            f"{config.video.telegram_hard_limit_mb}MB hard limit: {video_path}"
        )

    timeline = Timeline.model_validate_json(timeline_path.read_text(encoding="utf-8"))
    caption = format_caption(timeline)
    video_sha256 = compute_file_sha256(video_path)

    ledger = store or PublishedStateStore(config.paths.published_ledger_path)
    if not force and ledger.is_already_published(timeline.topic_id, video_sha256):
        existing = ledger.get(timeline.topic_id)
        return PublishResult(
            status="skipped",
            topic_id=timeline.topic_id,
            video_sha256=video_sha256,
            caption=caption,
            size_mb=size_mb,
            message_id=existing.message_id if existing else None,
        )

    if dry_run:
        return PublishResult(
            status="dry_run",
            topic_id=timeline.topic_id,
            video_sha256=video_sha256,
            caption=caption,
            size_mb=size_mb,
            message_id=None,
        )

    tg_client = client or TelegramClient(
        bot_token=config.telegram_bot_token or "",
        chat_id=config.telegram_chat_id or "",
    )
    send_result = tg_client.send_video(
        video_path=video_path,
        caption=caption,
        width=timeline.width,
        height=timeline.height,
        duration=round(timeline.total_duration_sec),
    )
    ledger.record_publish(
        topic_id=timeline.topic_id,
        video_sha256=video_sha256,
        message_id=send_result.message_id,
        chat_id=send_result.chat_id,
        video_path=video_path,
    )
    return PublishResult(
        status="published",
        topic_id=timeline.topic_id,
        video_sha256=video_sha256,
        caption=caption,
        size_mb=size_mb,
        message_id=send_result.message_id,
    )
