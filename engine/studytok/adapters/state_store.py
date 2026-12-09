"""JSON ledger for idempotent Telegram publishing (keyed by topic_id + video SHA-256)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def compute_file_sha256(path: Path) -> str:
    """Compute hex SHA-256 digest of a file in streaming 64KB chunks."""
    if not path.is_file():
        raise FileNotFoundError(f"File not found for hashing: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


@dataclass(frozen=True)
class PublishedRecord:
    topic_id: str
    video_sha256: str
    message_id: int
    chat_id: str
    published_at: str
    video_path: str


class PublishedStateStore:
    """Reads and updates outputs/published.json."""

    def __init__(self, ledger_path: Path) -> None:
        self.ledger_path = ledger_path

    def _load(self) -> dict[str, dict[str, Any]]:
        if not self.ledger_path.is_file():
            return {}
        raw = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}

    def _save(self, data: dict[str, dict[str, Any]]) -> None:
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        self.ledger_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def get(self, topic_id: str) -> PublishedRecord | None:
        data = self._load()
        entry = data.get(topic_id)
        if not isinstance(entry, dict):
            return None
        return PublishedRecord(
            topic_id=topic_id,
            video_sha256=str(entry["video_sha256"]),
            message_id=int(entry["message_id"]),
            chat_id=str(entry["chat_id"]),
            published_at=str(entry["published_at"]),
            video_path=str(entry["video_path"]),
        )

    def is_already_published(self, topic_id: str, video_sha256: str) -> bool:
        record = self.get(topic_id)
        return record is not None and record.video_sha256 == video_sha256

    def record_publish(
        self,
        topic_id: str,
        video_sha256: str,
        message_id: int,
        chat_id: str,
        video_path: Path,
    ) -> PublishedRecord:
        record = PublishedRecord(
            topic_id=topic_id,
            video_sha256=video_sha256,
            message_id=message_id,
            chat_id=chat_id,
            published_at=datetime.now(UTC).isoformat(),
            video_path=str(video_path),
        )
        data = self._load()
        data[topic_id] = asdict(record)
        self._save(data)
        return record
