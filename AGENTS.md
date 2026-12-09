# StudyTok — Agent & Developer Guide

## Overview
StudyTok turns course materials (PDF, Markdown, slides) into 9:16 vertical technical explainer videos (1080×1920, 30fps, 35–90s) and publishes them to a private Telegram Channel.

Architecture follows a **Hybrid Brain + Muscle** split:
- **Brain (`skills/studytok/`):** Coding Agent reads extracted text & slide PNGs, runs Checkpoint 1 (Atomic Topics) & Checkpoint 2 (4-beat batch scripts), and emits validated `storyboard.json`.
- **Muscle — Python (`engine/studytok/`):** Extract PDF/MD (`pypdfium2` + `pillow`), normalize spoken text (`pronunciation.json`), synthesize per-cue TTS (VieNeu / Gemini / GCP Chirp 3 HD / Edge TTS), probe MP3/WAV duration with `tinytag` & stdlib `wave`, compute frame timings (`timeline.json`), run Remotion QA/render, and publish to Telegram.
- **Muscle — Remotion 4 (`studio/`):** Pure deterministic React + TypeScript + SVG renderer with 5 Scene Templates (`HookCard`, `FlowDiagram`, `TradeOffSplit`, `ConceptCard`, `TakeawayCard`), `SafeFrame`, `ProgressHeader`, and `SubtitleBar`.

## Repository Structure
```text
StudyTok/
├── AGENTS.md
├── pyproject.toml
├── .env.example
├── .gitignore
├── configs/
│   ├── studytok.yaml          # Video, TTS, timing, and path defaults
│   ├── pronunciation.json     # TTS-only pronunciation map for technical terms
│   └── theme.json             # Dark tech palette & 9:16 safe-zone tokens
├── engine/
│   ├── studytok/
│   │   ├── domain/            # Pure Pydantic v2 models & text normalizer (no I/O)
│   │   ├── adapters/          # pypdfium2, TTS (VieNeu/Gemini/GCP/Edge), tinytag, Remotion, Telegram, ledger
│   │   ├── services/          # Use cases: extract, tts, qa, render, publish
│   │   ├── config.py
│   │   └── cli.py             # Typer CLI entrypoint (`studytok`)
│   └── tests/                 # Pytest unit tests
├── studio/                    # Remotion 4 + React + TypeScript visual engine
│   └── src/
│       ├── schema/timeline.ts # Zod schema mirroring `engine/studytok/domain/models.py`
│       ├── theme/
│       ├── components/
│       ├── scenes/
│       └── fixtures/
├── skills/studytok/           # Coding Agent skill & reference docs
├── examples/                  # Sample valid storyboards (e.g. 2pc_storyboard.json)
└── outputs/                   # Runtime artifacts (gitignored)
```

## Conventions & Hard Constraints
1. **Language:** Code, identifiers, schemas, and inline comments in **English**. Docs, reports, and commit messages in **Vietnamese** (keeping technical terms in English).
2. **Dual Data Contract:** `engine/studytok/domain/models.py` (Pydantic v2) and `studio/src/schema/timeline.ts` (Zod) must stay 1-to-1 in sync. Any schema change must update both.
3. **No external `ffmpeg`/`ffprobe` in Python:** Target Windows environment does not assume `ffmpeg` in `PATH`. Use `tinytag` + stdlib `wave` in Python for MP3/WAV duration; let Remotion 4's bundled FFmpeg handle audio muxing and MP4 encoding.
4. **Windows-safe I/O:**
   - Never use `os.symlink` (avoids `WinError 1314`). Stage files into `studio/public/runs/<topic_id>/` via `os.link` with fallback to `shutil.copy2`.
   - Always serialize `audio_src` in `timeline.json` as POSIX relative paths (`/`).
   - Always pass `encoding="utf-8"` when reading/writing text or JSON files.
5. **Subprocess safety:** Always invoke `pnpm`/`remotion` with `shell=False` and explicit argument lists.

## Build, Test & Lint Commands

### Python Engine (`.venv`)
```powershell
# Initial setup
py -3.12 -m venv .venv
.\.venv\Scripts\pip.exe install -e ".[dev]"

# Run unit tests
.\.venv\Scripts\pytest.exe engine/tests -v

# Lint & format check
.\.venv\Scripts\ruff.exe check engine

# CLI entrypoint
.\.venv\Scripts\studytok.exe --help
.\.venv\Scripts\studytok.exe validate examples/2pc_storyboard.json
```

### Remotion Studio (`studio/`)
```powershell
# Install Node dependencies
pnpm --dir studio install

# TypeScript typecheck
pnpm --dir studio exec tsc --noEmit

# List registered Remotion compositions
pnpm --dir studio exec remotion compositions
```
