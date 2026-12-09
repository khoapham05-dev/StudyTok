"""Telegram Bot API client for publishing vertical MP4 videos."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

TELEGRAM_HARD_LIMIT_BYTES = 50 * 1024 * 1024
TELEGRAM_CAPTION_MAX_LEN = 1024


@dataclass(frozen=True)
class TelegramSendResult:
    message_id: int
    chat_id: str
    raw_response: dict[str, Any]


class TelegramClient:
    """Thin httpx wrapper for Telegram Bot API sendVideo."""

    def __init__(
        self,
        bot_token: str,
        chat_id: str,
        timeout_sec: float = 120.0,
        api_base_url: str = "https://api.telegram.org",
    ) -> None:
        if not bot_token or not bot_token.strip():
            raise ValueError("TELEGRAM_BOT_TOKEN is required")
        if not chat_id or not chat_id.strip():
            raise ValueError("TELEGRAM_CHAT_ID is required")
        self.bot_token = bot_token.strip()
        self.chat_id = chat_id.strip()
        self.timeout_sec = timeout_sec
        self.api_base_url = api_base_url.rstrip("/")

    def send_video(
        self,
        video_path: Path,
        caption: str,
        width: int = 1080,
        height: int = 1920,
        duration: int | None = None,
    ) -> TelegramSendResult:
        if not video_path.is_file():
            raise FileNotFoundError(f"Video file not found: {video_path}")

        size_bytes = video_path.stat().st_size
        if size_bytes >= TELEGRAM_HARD_LIMIT_BYTES:
            size_mb = size_bytes / (1024 * 1024)
            raise ValueError(
                f"Video size {size_mb:.2f}MB exceeds Telegram 50MB Bot API limit: {video_path}"
            )

        trimmed_caption = caption[:TELEGRAM_CAPTION_MAX_LEN]
        data: dict[str, str] = {
            "chat_id": self.chat_id,
            "caption": trimmed_caption,
            "supports_streaming": "true",
            "width": str(width),
            "height": str(height),
        }
        if duration is not None:
            data["duration"] = str(max(1, duration))

        url = f"{self.api_base_url}/bot{self.bot_token}/sendVideo"
        try:
            with (
                video_path.open("rb") as video_fp,
                httpx.Client(timeout=self.timeout_sec) as client,
            ):
                files = {"video": (video_path.name, video_fp, "video/mp4")}
                response = client.post(url, data=data, files=files)
        except httpx.HTTPError as exc:
            raise RuntimeError(
                f"Telegram sendVideo network error ({type(exc).__name__})"
            ) from None

        try:
            payload = response.json()
        except ValueError:
            payload = {}

        if response.is_error or not payload.get("ok"):
            description = payload.get("description") or f"HTTP {response.status_code}"
            raise RuntimeError(f"Telegram sendVideo failed: {description}")

        message_id = int(payload["result"]["message_id"])
        return TelegramSendResult(
            message_id=message_id,
            chat_id=self.chat_id,
            raw_response=payload,
        )
