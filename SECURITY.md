# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in StudyTok, please **do not open a public GitHub issue**.

Instead, report it privately using **GitHub Private Vulnerability Reporting** (under the repository's **Security** tab -> **Advisories** -> **Report a vulnerability**).

Please include:
- A clear description of the issue and affected files.
- Minimal reproduction steps or proof of concept.
- Potential impact.

## Scope & Threat Model

StudyTok is designed as a **local CLI and rendering pipeline** for trusted course materials (PDF/Markdown) and storyboards authored or reviewed by the user.

- **Local execution:** If you wrap StudyTok into a multi-tenant web service that accepts untrusted PDFs or storyboards from external users, you must isolate execution inside a sandboxed container (Remotion invokes headless Chromium, and PDF parsing handles complex binary inputs).
- **Secrets:** Never commit `.env`, API keys (`GEMINI_API_KEY`, `GEMINI_API_KEYS`), GCP service account JSON files, or `TELEGRAM_BOT_TOKEN`. Keep them in `.env` (gitignored) or environment variables.
