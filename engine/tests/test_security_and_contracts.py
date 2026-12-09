"""Security, path-traversal guard, Telegram redaction, and cross-schema contract tests."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from studytok.adapters.remotion_runner import RemotionRunner
from studytok.adapters.telegram_client import TelegramClient
from studytok.domain.models import NarrationLine, Timeline

_FIXTURE_PATH = (
    Path(__file__).resolve().parents[2]
    / "studio"
    / "src"
    / "fixtures"
    / "sample_timeline.json"
)


def test_timeline_rejects_path_traversal_topic_id(tmp_path: Path) -> None:
    timeline = Timeline.model_validate_json(_FIXTURE_PATH.read_text(encoding="utf-8"))
    payload = timeline.model_dump(by_alias=True)
    payload["topic_id"] = "../escape"

    with pytest.raises(ValidationError):
        Timeline.model_validate(payload)


def test_remotion_runner_blocks_path_traversal(tmp_path: Path) -> None:
    runner = RemotionRunner(studio_dir=tmp_path / "studio", staging_root=tmp_path / "runs")
    for unsafe_id in ("..", "../outside", "a/../../b", "."):
        with pytest.raises(ValueError, match="Unsafe topic_id"):
            runner.stage_dir_for(unsafe_id)


def test_narration_line_rejects_empty_spoken_text() -> None:
    with pytest.raises(ValidationError):
        NarrationLine(text="Valid display text", spoken_text="")


def test_sample_timeline_fixture_matches_pydantic_contract() -> None:
    timeline = Timeline.model_validate_json(_FIXTURE_PATH.read_text(encoding="utf-8"))
    assert timeline.topic_id == "db-2pc-blocking"
    assert len(timeline.scenes) == 5


def test_telegram_client_never_leaks_bot_token_on_http_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    video = tmp_path / "video.mp4"
    video.write_bytes(b"fake-mp4-data")
    secret_token = "123456:SUPER_SECRET_BOT_TOKEN"

    def _mock_transport(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status_code=401,
            json={"ok": False, "description": "Unauthorized"},
        )

    real_client = httpx.Client

    def _patched_client(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(_mock_transport)
        return real_client(*args, **kwargs)

    monkeypatch.setattr(httpx, "Client", _patched_client)

    client = TelegramClient(bot_token=secret_token, chat_id="-100123456")
    with pytest.raises(RuntimeError) as exc_info:
        client.send_video(video_path=video, caption="Test")

    message = str(exc_info.value)
    assert "Unauthorized" in message
    assert secret_token not in message
