"""Video render service with automatic CRF fallback to stay under Telegram size limits."""

from __future__ import annotations

import logging
from pathlib import Path

from studytok.adapters.remotion_runner import RemotionRunner
from studytok.config import AppConfig
from studytok.domain.models import Timeline

logger = logging.getLogger(__name__)

_FALLBACK_SCALE = 0.85


def run_render(
    timeline_path: Path,
    config: AppConfig,
    out_path: Path | None = None,
    crf: int | None = None,
    max_mb: int | None = None,
    keep_staging: bool = False,
    runner: RemotionRunner | None = None,
) -> Path:
    """Stage assets, render H.264 MP4 via Remotion, and auto re-encode if over max_mb."""
    if not timeline_path.is_file():
        raise FileNotFoundError(f"Timeline file not found: {timeline_path}")

    timeline = Timeline.model_validate_json(timeline_path.read_text(encoding="utf-8"))
    target_video = out_path or (timeline_path.parent / "video.mp4")
    audio_dir = timeline_path.parent / "audio"
    initial_crf = crf if crf is not None else config.video.crf
    max_bytes = (max_mb if max_mb is not None else config.video.max_video_mb) * 1024 * 1024

    remotion = runner or RemotionRunner(
        studio_dir=config.paths.studio_path,
        staging_root=config.paths.staging_root,
    )
    staged_props = remotion.stage_assets(timeline.topic_id, timeline_path, audio_dir)
    try:
        remotion.render_video(staged_props, target_video, crf=initial_crf)
        size_bytes = target_video.stat().st_size

        if size_bytes > max_bytes:
            fallback_crf = max(config.video.fallback_crf, initial_crf + 4)
            logger.warning(
                "Rendered video is %.2fMB (> %dMB). Re-rendering with CRF=%d...",
                size_bytes / (1024 * 1024),
                max_bytes // (1024 * 1024),
                fallback_crf,
            )
            remotion.render_video(staged_props, target_video, crf=fallback_crf)
            size_bytes = target_video.stat().st_size

            if size_bytes > max_bytes:
                logger.warning(
                    "Rendered video is still %.2fMB. Re-rendering with CRF=%d and scale=%.2f...",
                    size_bytes / (1024 * 1024),
                    fallback_crf,
                    _FALLBACK_SCALE,
                )
                remotion.render_video(
                    staged_props,
                    target_video,
                    crf=fallback_crf,
                    scale=_FALLBACK_SCALE,
                )

        return target_video
    finally:
        if not keep_staging:
            remotion.cleanup(timeline.topic_id)
