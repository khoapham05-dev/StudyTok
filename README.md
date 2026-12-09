<div align="center">

# StudyTok

**Turn dense technical PDFs & lecture slides into crisp 60-second vertical explainer videos — powered by your Coding Agent and Remotion 4.**

**English** | [Tiếng Việt](README.vi.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](pyproject.toml)
[![Remotion 4](https://img.shields.io/badge/Remotion-4.0-0B84F3.svg)](studio/package.json)
[![Platforms](https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-slate.svg)](#5-minute-free-quickstart)

[Why StudyTok?](#why-studytok) • [Architecture](#how-it-works-brain--muscle) • [Scene Templates](#built-in-scene-templates) • [Quickstart](#5-minute-free-quickstart) • [Agent Skill](#using-the-coding-agent-skill) • [TTS Providers](#supported-tts-providers)

<br />

<img src="docs/assets/hero-banner.png" alt="StudyTok Pipeline — From 80-Page Lecture PDFs to 60s 9:16 Vertical Explainers" width="100%" />

*From dense PDF slides to crisp 1080×1920, 30fps SVG explainer videos — zero external FFmpeg required.*

</div>

---

## Why StudyTok?

### The Problem
Computer science lectures, system design docs, and engineering notes are trapped in **60–100 page PDF slide decks**. Nobody enjoys scrolling tiny 16:9 slides on a phone before an exam or on a commute — yet generic "AI video generators" fall apart on technical content:
- **Garbled diagrams & code:** Diffusion video models hallucinate arrows, distort code syntax, and misspell formulas.
- **Unpredictable layouts:** No safe-zone control, overlapping subtitles, and inconsistent pacing.
- **Expensive & opaque:** Hard to iterate on a single line of script without re-generating the whole video.

### The StudyTok Approach
StudyTok separates **pedagogical thinking** from **pixel-perfect rendering**:
1. **Your Coding Agent is the Brain:** It reads your extracted slides & diagrams, breaks a 60-page deck into atomic 60-second micro-lessons, runs quality & pedagogy gates, and outputs a strict JSON `storyboard.json`.
2. **Python + Remotion 4 is the Muscle:** A deterministic pipeline synthesizes per-cue audio, computes exact frame timings, and renders crisp **React + SVG** scenes (`1080×1920`, `30fps`) with synced subtitles — **zero hallucinated pixels, zero external `ffmpeg` install**.

| Dimension | Generic AI Video Tools | StudyTok |
|---|---|---|
| **Code & Diagrams** | Often distorted or hallucinated | Pure React + SVG + syntax-highlighted code blocks |
| **Editing & Iteration** | Re-roll entire video blindly | Edit 1 line in `storyboard.json`, cached TTS + instant re-render |
| **Technical Pronunciation** | Misreads acronyms (`2PC`, `WAL`, `gRPC`) | Dedicated TTS-only `configs/pronunciation.json` (on-screen text stays intact) |
| **Cost to Start** | Monthly SaaS subscription | **$0** with Edge TTS or offline VieNeu-TTS |
| **Delivery** | Manual download & upload | Optional idempotent publish straight to your private Telegram study channel |

---

## How It Works: Brain + Muscle

```mermaid
flowchart LR
    A["PDF Slides / Markdown"] -->|"studytok extract<br/>(pypdfium2 + Pillow)"| B["text.md + Slide PNGs"]
    B -->|"Brain: Coding Agent<br/>(skills/studytok/)"| C["storyboard.json<br/>(Pydantic v2 + Zod)"]
    C -->|"studytok tts<br/>(VieNeu / Gemini / GCP / Edge)"| D["Cue Audio +<br/>timeline.json"]
    D -->|"studytok qa / render<br/>(Remotion 4 SVG)"| E["1080×1920 MP4"]
    E -.->|"studytok publish<br/>(optional)"| F["Telegram Channel"]
```

- **Dual Data Contract:** [`engine/studytok/domain/models.py`](engine/studytok/domain/models.py) (Pydantic v2) and [`studio/src/schema/timeline.ts`](studio/src/schema/timeline.ts) (Zod) stay 1-to-1 in sync — invalid diagrams, broken edge links, or overflowing code lines fail fast before rendering.
- **Visual QA Before Full Render:** `studytok qa` renders representative keyframes (per-scene or per-step) so you or your agent can inspect visual balance before spending time encoding MP4.

---

## Built-in Scene Templates

<p align="center">
  <img src="docs/assets/frame-anatomy.png" alt="Anatomy of a StudyTok 9:16 Frame" width="100%" />
</p>

Every video is composed from deterministic 9:16 templates built for technical teaching:

| Template | Pedagogical Role |
|---|---|
| `HookCard` | Opens with a sharp question, real-world failure, or curiosity gap |
| `FlowDiagram` | Step-by-step animated architecture/protocol graph with cue-synced highlighting |
| `ConceptCard` | Core intuition, callout bullets, and syntax-highlighted code snippets |
| `TradeOffSplit` | Side-by-side comparison (e.g., *2PC vs Saga*) with a clear engineering verdict |
| `ExamTrapCard` | Highlights common misconceptions / exam traps and flips to the correct mental model |
| `SlideFigureCard` | Crops and spotlights original figures/diagrams directly from your lecture slides |
| `TakeawayCard` | Distills the core rule, *When to use / When to avoid*, and teases the next episode |

---

## 5-Minute Free Quickstart

Run the bundled Two-Phase Commit sample (`examples/2pc_storyboard.json`) with **Edge TTS** — no API keys or paid services needed.

### Prerequisites
- **Python** `>= 3.12`
- **Node.js** `>= 20` and **pnpm**

### 1. Clone & install

**macOS / Linux:**
```bash
git clone https://github.com/khoapham05-dev/StudyTok.git
cd StudyTok
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pnpm --dir studio install
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/khoapham05-dev/StudyTok.git
cd StudyTok
py -3.12 -m venv .venv
.\.venv\Scripts\pip.exe install -e ".[dev]"
pnpm --dir studio install
```

### 2. Validate, synthesize audio, and render

**macOS / Linux:**
```bash
studytok validate examples/2pc_storyboard.json
studytok tts examples/2pc_storyboard.json --provider edge
studytok render outputs/db-2pc-blocking/timeline.json
```

**Windows (PowerShell):**
```powershell
.\.venv\Scripts\studytok.exe validate examples/2pc_storyboard.json
.\.venv\Scripts\studytok.exe tts examples/2pc_storyboard.json --provider edge
.\.venv\Scripts\studytok.exe render outputs/db-2pc-blocking/timeline.json
```

Your rendered 1080×1920 video will be saved under `outputs/db-2pc-blocking/`.

*(Want a one-liner? Run `studytok build examples/2pc_storyboard.json --provider edge`.)*

---

## Using the Coding Agent Skill

StudyTok ships with a portable agent workflow in [`skills/studytok/`](skills/studytok/) (works with **Claude Code**, **Codex**, **Cursor**, **Antigravity**, etc.):

1. **Extract your course PDF or Markdown notes:**
   ```bash
   studytok extract path/to/lecture.pdf --out outputs/my-course/extracted
   ```
   Pages containing images or vector diagrams are automatically rendered to PNG so your agent can *see* the diagrams, not just raw text.
2. **Invoke the skill:** Point your Coding Agent to [`skills/studytok/SKILL.md`](skills/studytok/SKILL.md) and `outputs/my-course/extracted`. The agent will:
   - Propose atomic micro-lesson topics (**Checkpoint 1**),
   - Draft & self-review scripts against pedagogical rubrics (**Checkpoint 2**),
   - Emit validated `storyboard.json` files.
3. **Render & publish:** Run `studytok build <storyboard.json>` to generate audio, run visual QA stills, encode MP4, and optionally publish to Telegram.

---

## Supported TTS Providers

Configure keys in `.env` (copy from [`.env.example`](.env.example)):

| Provider | CLI Flag | Cost / Mode | Best For |
|---|---|---|---|
| **Edge TTS** | `--provider edge` | Free, no API key | Instant quickstart & testing |
| **VieNeu-TTS** | `--provider vieneu` | Free, 100% local offline | Natural Vietnamese neural voice (`pip install -e ".[vieneu]"`) |
| **Gemini 2.5 Flash TTS** | `--provider gemini` | Free tier / API key | Expressive tech-explainer voice; supports multi-key rotation (`GEMINI_API_KEYS`) |
| **GCP Chirp 3 HD** | `--provider gcp` | GCP free tier / billing | High-clarity multilingual studio voices |
| **gTTS** | `--provider gtts` | Free | Minimal zero-config fallback |

> **Tip:** Customize [`configs/pronunciation.json`](configs/pronunciation.json) so TTS reads acronyms (`2PC`, `WAL`, `ACID`, `gRPC`) naturally without altering on-screen captions.

---

## CLI Reference

| Command | Description |
|---|---|
| `studytok extract <source>` | Parse PDF/Markdown into `text.md`, `slides_meta.json`, and slide PNGs |
| `studytok validate <storyboard>` | Validate `storyboard.json` against Pydantic v2 & diagram graph rules |
| `studytok tts <storyboard>` | Synthesize per-cue audio (with caching) and compute `timeline.json` |
| `studytok qa <timeline>` | Render PNG keyframes (`--mode per-scene` or `steps`) for visual inspection |
| `studytok render <timeline>` | Render 1080×1920 H.264 MP4 via Remotion 4 |
| `studytok publish <video>` | Publish MP4 to a Telegram Channel with idempotency ledger |
| `studytok build <storyboard>` | Run the full pipeline end-to-end: `validate -> tts -> qa -> render -> (publish)` |

---

## Development & Verification

```bash
# Python unit tests
pytest engine/tests -v

# Python lint
ruff check engine

# Remotion Studio TypeScript check
pnpm --dir studio exec tsc --noEmit
```

---

## License & Third-Party Notices

StudyTok's source code is released under the **[MIT License](LICENSE)**.

### Important Third-Party Licenses
- **Remotion 4 (`studio/`):** Licensed under the [Remotion License](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) — free for individuals, non-profits, and for-profit organizations with up to 3 employees. Larger for-profit organizations require a Remotion Company License.
- **PDF & Audio:** `pypdfium2` (Apache-2.0 / BSD-3-Clause), `Pillow` (MIT-CMU), and `tinytag` (MIT).
- **TTS Adapters:** `edge-tts` (LGPL-3.0); `vieneu` (Apache-2.0 — downloaded model weights from Hugging Face may carry their own license terms).
