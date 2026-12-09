"""Windows-safe Remotion 4 CLI runner and asset staging helper."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


def _link_or_copy(src: Path, dst: Path) -> None:
    """Stage a file using hardlink when possible, falling back to shutil.copy2 (never symlink)."""
    if dst.exists():
        dst.unlink()
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".svg"}


def stage_run_assets(timeline_path: Path, audio_dir: Path, stage_dir: Path) -> Path:
    """Copy/hardlink cue audio, optional figure images, and timeline.json into staging."""
    if not timeline_path.is_file():
        raise FileNotFoundError(f"Timeline file not found: {timeline_path}")

    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True, exist_ok=True)

    if audio_dir.is_dir():
        for audio_file in sorted(audio_dir.iterdir()):
            if audio_file.is_file() and audio_file.suffix.lower() in {".mp3", ".wav"}:
                _link_or_copy(audio_file, stage_dir / audio_file.name)

    assets_dir = timeline_path.parent / "assets"
    if assets_dir.is_dir():
        staged_assets = stage_dir / "assets"
        staged_assets.mkdir(parents=True, exist_ok=True)
        for asset_file in sorted(assets_dir.iterdir()):
            if asset_file.is_file() and asset_file.suffix.lower() in _IMAGE_EXTENSIONS:
                _link_or_copy(asset_file, staged_assets / asset_file.name)

    staged_timeline = stage_dir / "timeline.json"
    shutil.copy2(timeline_path, staged_timeline)
    return staged_timeline


def cleanup_stage_dir(stage_dir: Path) -> None:
    """Remove staged assets directory if present."""
    if stage_dir.exists():
        shutil.rmtree(stage_dir, ignore_errors=True)


def resolve_pnpm_executable() -> str:
    """Resolve pnpm executable path safely on Windows without shell=True."""
    pnpm = shutil.which("pnpm.cmd") or shutil.which("pnpm")
    if not pnpm:
        raise FileNotFoundError("pnpm executable not found in PATH")
    return pnpm


class RemotionRunner:
    """Subprocess wrapper around `pnpm --dir studio exec remotion ...` (shell=False)."""

    def __init__(
        self,
        studio_dir: Path,
        staging_root: Path,
        composition_id: str = "StudyTokVideo",
    ) -> None:
        self.studio_dir = studio_dir.resolve()
        self.staging_root = staging_root.resolve()
        self.composition_id = composition_id

    def stage_dir_for(self, topic_id: str) -> Path:
        candidate = (self.staging_root / topic_id).resolve()
        if candidate == self.staging_root or not candidate.is_relative_to(self.staging_root):
            raise ValueError(f"Unsafe topic_id outside staging root: {topic_id!r}")
        return candidate

    def stage_assets(self, topic_id: str, timeline_path: Path, audio_dir: Path) -> Path:
        return stage_run_assets(timeline_path, audio_dir, self.stage_dir_for(topic_id))

    def cleanup(self, topic_id: str) -> None:
        cleanup_stage_dir(self.stage_dir_for(topic_id))

    def _run(self, remotion_args: list[str]) -> subprocess.CompletedProcess[str]:
        pnpm_bin = resolve_pnpm_executable()
        cmd = [pnpm_bin, "--dir", str(self.studio_dir), "exec", "remotion", *remotion_args]
        result = subprocess.run(
            cmd,
            shell=False,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            details = (result.stderr or result.stdout or "").strip()
            raise RuntimeError(
                f"Remotion command failed (exit={result.returncode}): {details}"
            )
        return result

    def render_video(
        self,
        props_path: Path,
        output_path: Path,
        crf: int = 24,
        scale: float | None = None,
    ) -> Path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        args = [
            "render",
            self.composition_id,
            str(output_path.resolve()),
            f"--props={props_path.resolve()}",
            "--codec=h264",
            f"--crf={crf}",
        ]
        if scale is not None:
            args.append(f"--scale={scale}")
        self._run(args)
        if not output_path.is_file():
            raise RuntimeError(f"Remotion finished without creating output video: {output_path}")
        return output_path

    def render_stills(
        self,
        props_path: Path,
        out_dir: Path,
        frames: list[int],
    ) -> list[Path]:
        out_dir.mkdir(parents=True, exist_ok=True)
        rendered: list[Path] = []
        for frame in frames:
            still_path = out_dir / f"frame-{frame:04d}.png"
            args = [
                "still",
                self.composition_id,
                str(still_path.resolve()),
                f"--frame={frame}",
                f"--props={props_path.resolve()}",
                "--image-format=png",
            ]
            self._run(args)
            rendered.append(still_path)
        return rendered
