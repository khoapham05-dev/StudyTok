"""Typer CLI entrypoint for StudyTok (extract, validate, tts, qa, render, publish, build)."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError

from studytok.config import load_config
from studytok.domain.models import Storyboard
from studytok.services.extract_service import run_extract
from studytok.services.publish_service import run_publish
from studytok.services.qa_service import QAMode, run_qa
from studytok.services.render_service import run_render
from studytok.services.tts_service import run_tts_from_file

app = typer.Typer(
    name="studytok",
    help="StudyTok CLI: extract slides, validate storyboards, synthesize TTS, render & publish.",
    no_args_is_help=True,
)


def _configure_stdio() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def _validate_storyboard_file(storyboard_path: Path) -> Storyboard:
    if not storyboard_path.is_file():
        typer.echo(f"ERROR: File not found: {storyboard_path}", err=True)
        raise typer.Exit(code=1)
    try:
        return Storyboard.model_validate_json(storyboard_path.read_text(encoding="utf-8"))
    except ValidationError as exc:
        typer.echo(f"INVALID storyboard: {storyboard_path}", err=True)
        for err in exc.errors():
            loc = ".".join(str(part) for part in err["loc"])
            typer.echo(f"  - {loc}: {err['msg']}", err=True)
        raise typer.Exit(code=1) from exc


@app.command()
def extract(
    source_path: Annotated[Path, typer.Argument(help="Path to PDF, Markdown, or TXT file.")],
    out: Annotated[Path, typer.Option("--out", help="Output directory for extracted artifacts.")],
    render_slides: Annotated[
        bool,
        typer.Option("--render-slides", help="Render every PDF page as PNG."),
    ] = False,
    pages: Annotated[
        str | None,
        typer.Option("--pages", help="1-indexed page range (e.g. '1-30' or '1,3,5-8')."),
    ] = None,
) -> None:
    """Parse PDF/Markdown into text.md, slides_meta.json, and visual slide PNGs."""
    _configure_stdio()
    try:
        result = run_extract(source_path, out, render_slides=render_slides, pages=pages)
    except (FileNotFoundError, ValueError) as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(
        f"Extracted {result.extracted_pages}/{result.total_pages} page(s) "
        f"[{result.source_type}] -> {result.text_path}"
    )
    typer.echo(f"Rendered {len(result.rendered_images)} slide PNG(s).")


@app.command()
def validate(
    storyboard_path: Annotated[Path, typer.Argument(help="Path to storyboard.json.")],
) -> None:
    """Validate storyboard.json against Pydantic v2 schema and graph constraints."""
    _configure_stdio()
    storyboard = _validate_storyboard_file(storyboard_path)
    total_lines = sum(len(scene.narration_lines) for scene in storyboard.scenes)
    typer.echo(
        f"VALID: topic_id={storyboard.topic_id} | scenes={len(storyboard.scenes)} | "
        f"narration_lines={total_lines}"
    )


@app.command()
def tts(
    storyboard_path: Annotated[Path, typer.Argument(help="Path to storyboard.json.")],
    provider: Annotated[
        str | None,
        typer.Option(
            "--provider",
            help="TTS provider: auto | vieneu | gcp | gemini | edge | gtts.",
        ),
    ] = None,
    voice: Annotated[
        str | None,
        typer.Option("--voice", help="Override TTS voice name."),
    ] = None,
    force: Annotated[
        bool,
        typer.Option("--force", help="Ignore audio hash cache and regenerate all cues."),
    ] = False,
    out_dir: Annotated[
        Path | None,
        typer.Option("--out-dir", help="Output directory (defaults to storyboard parent dir)."),
    ] = None,
) -> None:
    """Synthesize per-cue MP3 audio and generate timeline.json."""
    _configure_stdio()
    config = load_config()
    try:
        summary = run_tts_from_file(
            storyboard_path=storyboard_path,
            config=config,
            out_dir=out_dir,
            provider=provider,
            voice_override=voice,
            force=force,
        )
    except Exception as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(
        f"TTS complete [{summary.provider_used}]: {summary.total_cues} cues "
        f"(synthesized={summary.synthesized_cues}, cached={summary.cache_hits}) | "
        f"duration={summary.timeline.total_duration_sec:.2f}s -> {summary.timeline_path}"
    )


@app.command()
def qa(
    timeline_path: Annotated[Path, typer.Argument(help="Path to timeline.json.")],
    out_dir: Annotated[
        Path | None,
        typer.Option("--out-dir", help="Output directory for QA PNG stills."),
    ] = None,
    mode: Annotated[
        QAMode,
        typer.Option("--mode", help="Keyframe selection mode: per-scene | steps."),
    ] = "steps",
    keep_staging: Annotated[
        bool,
        typer.Option("--keep-staging", help="Keep studio/public/runs/<topic_id> after QA."),
    ] = False,
) -> None:
    """Render representative PNG keyframes for visual QA inspection."""
    _configure_stdio()
    config = load_config()
    try:
        stills = run_qa(
            timeline_path=timeline_path,
            config=config,
            out_dir=out_dir,
            mode=mode,
            keep_staging=keep_staging,
        )
    except Exception as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(f"QA rendered {len(stills)} still(s):")
    for still in stills:
        typer.echo(f"  - {still}")


@app.command()
def render(
    timeline_path: Annotated[Path, typer.Argument(help="Path to timeline.json.")],
    out: Annotated[
        Path | None,
        typer.Option("--out", help="Output MP4 path (defaults to <timeline_dir>/video.mp4)."),
    ] = None,
    crf: Annotated[
        int | None,
        typer.Option("--crf", help="Initial H.264 CRF quality value."),
    ] = None,
    max_mb: Annotated[
        int | None,
        typer.Option("--max-mb", help="Maximum target MP4 size in MB before re-encoding."),
    ] = None,
    keep_staging: Annotated[
        bool,
        typer.Option("--keep-staging", help="Keep studio/public/runs/<topic_id> after render."),
    ] = False,
) -> None:
    """Render 1080x1920 H.264 MP4 video via Remotion 4."""
    _configure_stdio()
    config = load_config()
    try:
        video_path = run_render(
            timeline_path=timeline_path,
            config=config,
            out_path=out,
            crf=crf,
            max_mb=max_mb,
            keep_staging=keep_staging,
        )
    except Exception as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    size_mb = video_path.stat().st_size / (1024 * 1024)
    typer.echo(f"Rendered video ({size_mb:.2f}MB) -> {video_path}")


@app.command()
def publish(
    video_path: Annotated[Path, typer.Argument(help="Path to rendered MP4 video.")],
    timeline: Annotated[Path, typer.Option("--timeline", help="Path to timeline.json.")],
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Validate and preview caption without uploading."),
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", help="Publish even if topic_id + video SHA-256 is in ledger."),
    ] = False,
) -> None:
    """Publish MP4 video to Telegram Channel with idempotency check."""
    _configure_stdio()
    config = load_config()
    try:
        result = run_publish(
            video_path=video_path,
            timeline_path=timeline,
            config=config,
            dry_run=dry_run,
            force=force,
        )
    except Exception as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(
        f"Publish [{result.status}]: topic_id={result.topic_id} | "
        f"size={result.size_mb:.2f}MB | sha256={result.video_sha256[:12]}..."
    )
    if result.message_id is not None:
        typer.echo(f"Telegram message_id={result.message_id}")
    if result.status == "dry_run":
        typer.echo("--- Caption preview ---")
        typer.echo(result.caption)


@app.command()
def build(
    storyboard_path: Annotated[Path, typer.Argument(help="Path to storyboard.json.")],
    provider: Annotated[
        str | None,
        typer.Option(
            "--provider",
            help="TTS provider: auto | vieneu | gcp | gemini | edge | gtts.",
        ),
    ] = None,
    voice: Annotated[
        str | None,
        typer.Option("--voice", help="Override TTS voice name."),
    ] = None,
    force: Annotated[
        bool,
        typer.Option("--force", help="Force regenerate TTS audio and bypass publish ledger."),
    ] = False,
    qa_flag: Annotated[
        bool,
        typer.Option("--qa", help="Also render QA PNG stills before MP4 render."),
    ] = False,
    publish_flag: Annotated[
        bool,
        typer.Option("--publish", help="Publish rendered video to Telegram after render."),
    ] = False,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Run publish step in dry-run mode."),
    ] = False,
    keep_staging: Annotated[
        bool,
        typer.Option("--keep-staging", help="Keep staging directory after render."),
    ] = False,
    out_dir: Annotated[
        Path | None,
        typer.Option("--out-dir", help="Output directory (defaults to storyboard parent dir)."),
    ] = None,
) -> None:
    """Run full pipeline: validate -> tts -> (qa) -> render -> (publish)."""
    _configure_stdio()
    _validate_storyboard_file(storyboard_path)
    config = load_config()
    target_dir = out_dir or storyboard_path.parent

    try:
        tts_summary = run_tts_from_file(
            storyboard_path=storyboard_path,
            config=config,
            out_dir=target_dir,
            provider=provider,
            voice_override=voice,
            force=force,
        )
        typer.echo(
            f"[1/4] TTS done ({tts_summary.provider_used}, "
            f"{tts_summary.timeline.total_duration_sec:.2f}s)"
        )

        if qa_flag:
            stills = run_qa(
                timeline_path=tts_summary.timeline_path,
                config=config,
                keep_staging=True,
            )
            typer.echo(f"[2/4] QA done ({len(stills)} stills)")

        video_path = run_render(
            timeline_path=tts_summary.timeline_path,
            config=config,
            keep_staging=keep_staging,
        )
        typer.echo(f"[3/4] Render done -> {video_path}")

        if publish_flag or dry_run:
            pub_result = run_publish(
                video_path=video_path,
                timeline_path=tts_summary.timeline_path,
                config=config,
                dry_run=dry_run,
                force=force,
            )
            typer.echo(f"[4/4] Publish [{pub_result.status}] (message_id={pub_result.message_id})")
    except Exception as exc:
        typer.echo(f"ERROR: {exc}", err=True)
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    app()
