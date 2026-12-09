"""Configuration loading for StudyTok (.env, YAML defaults, pronunciation map)."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


@dataclass(frozen=True)
class VideoConfig:
    fps: int = 30
    width: int = 1080
    height: int = 1920
    crf: int = 24
    fallback_crf: int = 28
    max_video_mb: int = 48
    telegram_hard_limit_mb: int = 50
    transition_frames: int = 10
    entry_pad_first_frames: int = 6
    entry_pad_after_transition_frames: int = 4
    exit_pad_extra_frames: int = 6
    default_pause_after_ms: int = 150


@dataclass(frozen=True)
class TTSConfig:
    provider: str = "auto"
    vieneu_voice: str = "default"
    gcp_voice: str = "vi-VN-Chirp3-HD-Aoede"
    gemini_voice: str = "Puck"
    edge_voice: str = "vi-VN-NamMinhNeural"
    speaking_rate: float = 1.0
    gcp_monthly_warn_chars: int = 800_000
    gcp_monthly_limit_chars: int = 1_000_000
    edge_inter_cue_delay_sec: float = 0.4
    edge_max_retries: int = 4


@dataclass(frozen=True)
class PathsConfig:
    root_dir: Path
    outputs_dir: str = "outputs"
    studio_dir: str = "studio"
    staging_subdir: str = "public/runs"
    pronunciation_file: str = "configs/pronunciation.json"
    theme_file: str = "configs/theme.json"

    @property
    def outputs_path(self) -> Path:
        return (self.root_dir / self.outputs_dir).resolve()

    @property
    def studio_path(self) -> Path:
        return (self.root_dir / self.studio_dir).resolve()

    @property
    def staging_root(self) -> Path:
        return (self.studio_path / self.staging_subdir).resolve()

    @property
    def pronunciation_path(self) -> Path:
        return (self.root_dir / self.pronunciation_file).resolve()

    @property
    def theme_path(self) -> Path:
        return (self.root_dir / self.theme_file).resolve()

    @property
    def published_ledger_path(self) -> Path:
        return self.outputs_path / "published.json"

    @property
    def tts_usage_path(self) -> Path:
        return self.outputs_path / "tts_usage.json"


@dataclass(frozen=True)
class PronunciationConfig:
    case_sensitive: frozenset[str] = field(default_factory=frozenset)
    replacements: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class AppConfig:
    video: VideoConfig
    tts: TTSConfig
    paths: PathsConfig
    pronunciation: PronunciationConfig
    telegram_bot_token: str | None = None
    telegram_chat_id: str | None = None
    google_application_credentials: str | None = None
    gemini_api_key: str | None = None
    gemini_api_keys: tuple[str, ...] = ()


def find_project_root(start: Path | None = None) -> Path:
    """Locate the repository root containing configs/studytok.yaml."""
    candidates = [start.resolve()] if start is not None else [
        Path.cwd().resolve(),
        Path(__file__).resolve().parent,
    ]
    for base in candidates:
        for directory in (base, *base.parents):
            if (directory / "configs" / "studytok.yaml").is_file():
                return directory
    return Path.cwd().resolve()


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return raw if isinstance(raw, dict) else {}


def load_pronunciation(path: Path) -> PronunciationConfig:
    """Load TTS pronunciation overrides from configs/pronunciation.json."""
    if not path.is_file():
        return PronunciationConfig()
    data = json.loads(path.read_text(encoding="utf-8"))
    case_sensitive = frozenset(data.get("case_sensitive", []))
    replacements = {str(k): str(v) for k, v in data.get("replacements", {}).items()}
    return PronunciationConfig(case_sensitive=case_sensitive, replacements=replacements)


def _clean_env(name: str) -> str | None:
    value = os.environ.get(name, "").strip()
    return value or None


def load_config(root_dir: Path | None = None) -> AppConfig:
    """Load full application config from .env, configs/studytok.yaml, and pronunciation.json."""
    resolved_root = find_project_root(root_dir)
    env_file = resolved_root / ".env"
    if env_file.is_file():
        load_dotenv(env_file, override=False)

    raw_yaml = _load_yaml(resolved_root / "configs" / "studytok.yaml")
    video_raw = raw_yaml.get("video", {}) or {}
    tts_raw = dict(raw_yaml.get("tts", {}) or {})
    paths_raw = raw_yaml.get("paths", {}) or {}

    if env_provider := _clean_env("STUDYTOK_TTS_PROVIDER"):
        tts_raw["provider"] = env_provider
    if env_vieneu_voice := _clean_env("STUDYTOK_VIENEU_VOICE"):
        tts_raw["vieneu_voice"] = env_vieneu_voice
    if env_gcp_voice := _clean_env("STUDYTOK_GCP_VOICE"):
        tts_raw["gcp_voice"] = env_gcp_voice
    if env_gemini_voice := _clean_env("STUDYTOK_GEMINI_VOICE"):
        tts_raw["gemini_voice"] = env_gemini_voice
    if env_edge_voice := _clean_env("STUDYTOK_EDGE_VOICE"):
        tts_raw["edge_voice"] = env_edge_voice

    paths_cfg = PathsConfig(root_dir=resolved_root, **paths_raw)
    pronunciation_cfg = load_pronunciation(paths_cfg.pronunciation_path)

    raw_keys: list[str] = []
    if multi_keys := _clean_env("GEMINI_API_KEYS"):
        raw_keys.extend(k.strip() for k in multi_keys.split(",") if k.strip())
    for single_env in ("GEMINI_API_KEY", "GOOGLE_CLOUD_API_KEY"):
        if val := _clean_env(single_env):
            if val not in raw_keys:
                raw_keys.append(val)
    gemini_keys = tuple(raw_keys)

    return AppConfig(
        video=VideoConfig(**video_raw),
        tts=TTSConfig(**tts_raw),
        paths=paths_cfg,
        pronunciation=pronunciation_cfg,
        telegram_bot_token=_clean_env("TELEGRAM_BOT_TOKEN"),
        telegram_chat_id=_clean_env("TELEGRAM_CHAT_ID"),
        google_application_credentials=_clean_env("GOOGLE_APPLICATION_CREDENTIALS"),
        gemini_api_key=gemini_keys[0] if gemini_keys else None,
        gemini_api_keys=gemini_keys,
    )
