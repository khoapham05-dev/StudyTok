"""Unit tests for pure TTS text normalization."""

from __future__ import annotations

from studytok.domain.text_normalizer import normalize_spoken_text

SAMPLE_REPLACEMENTS = {
    "2PC": "Two-Phase Commit",
    "WAL": "Write-Ahead Log",
    "SQL": "S Q L",
    "NoSQL": "No S Q L",
    "CAP": "C A P",
    "REST": "Rest",
    "DB": "Database",
    "CI/CD": "C I C D",
    "p99": "P 99",
}


def test_replaces_technical_acronyms_with_boundaries() -> None:
    text = "Coordinator của 2PC ghi WAL xuống DB trước khi commit."
    result = normalize_spoken_text(text, SAMPLE_REPLACEMENTS, case_sensitive=["p99"])
    assert result == (
        "Coordinator của Two-Phase Commit ghi Write-Ahead Log xuống Database trước khi commit."
    )


def test_case_sensitive_rule_only_matches_exact_case() -> None:
    text = "Endpoint cần latency p99 thấp, không phải P99."
    result = normalize_spoken_text(text, SAMPLE_REPLACEMENTS, case_sensitive=["p99"])
    assert result == "Endpoint cần latency P 99 thấp, không phải P99."


def test_longer_term_wins_without_double_replacement() -> None:
    text = "So sánh NoSQL và sql trong hệ thống phân tán."
    result = normalize_spoken_text(text, SAMPLE_REPLACEMENTS)
    assert result == "So sánh No S Q L và S Q L trong hệ thống phân tán."


def test_does_not_corrupt_substrings_inside_words() -> None:
    text = "Capital restructure dbms workflow."
    result = normalize_spoken_text(text, SAMPLE_REPLACEMENTS)
    assert result == text


def test_preserves_urls_and_inline_backtick_code() -> None:
    text = "Xem https://api.example.com/sql và chạy `SELECT * FROM db` bằng SQL."
    result = normalize_spoken_text(text, SAMPLE_REPLACEMENTS)
    assert result == (
        "Xem https://api.example.com/sql và chạy `SELECT * FROM db` bằng S Q L."
    )


def test_handles_slash_terms_and_adjacent_punctuation() -> None:
    text = "Pipeline CI/CD và (2PC), rất ổn định."
    result = normalize_spoken_text(text, SAMPLE_REPLACEMENTS)
    assert result == "Pipeline C I C D và (Two-Phase Commit), rất ổn định."
