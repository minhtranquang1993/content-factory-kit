#!/usr/bin/env python3
"""Review gate parser — extracts score & verdict from review reports.

Usage:
    python review_gate_parser.py --file outline-review-report.md

Exit codes:
    0  Gate passed (score >= 8.0 and no explicit FAIL verdict)
    1  Gate failed or parse error

Edge-case decision matrix:
    - No score found        → exit 1, score: null, pass_gate: false
    - Multiple scores       → use **last** score (final verdict pattern)
    - Score + explicit FAIL  → pass_gate: false (verdict overrides)
    - Score < 8 + explicit PASS → pass_gate: false (score takes precedence)
"""

import argparse
import json
import re
import sys

# Matches patterns like "8.5/10", "Score: 9/10", "9.0 / 10"
SCORE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*/\s*10")

# Lines considered as score context (case-insensitive)
SCORE_CONTEXT_RE = re.compile(
    r"score|overall|rating|verdict|đánh\s*giá|tổng\s*điểm|final",
    re.IGNORECASE,
)

# Matches explicit verdict keywords (case-insensitive, whole word)
VERDICT_PASS_RE = re.compile(r"\bPASS\b", re.IGNORECASE)
VERDICT_FAIL_RE = re.compile(r"\bFAIL\b", re.IGNORECASE)

PASS_THRESHOLD = 8.0


def parse_report(text: str) -> dict:
    """Parse score and verdict from review report text.

    Returns:
        dict with keys: score (float|None), pass_gate (bool), verdict_text (str)
    """
    # --- extract scores from score-context lines first (0–10 range) ---
    scores: list[float] = []
    for line in text.splitlines():
        if not SCORE_CONTEXT_RE.search(line):
            continue
        for m in SCORE_RE.finditer(line):
            val = float(m.group(1))
            if 0.0 <= val <= 10.0:
                scores.append(val)

    # Fallback: if no context-line scores, scan all lines (standalone "8.5/10")
    if not scores:
        for m in SCORE_RE.finditer(text):
            val = float(m.group(1))
            if 0.0 <= val <= 10.0:
                scores.append(val)

    # --- extract verdict ---
    has_pass = bool(VERDICT_PASS_RE.search(text))
    has_fail = bool(VERDICT_FAIL_RE.search(text))

    # --- decision matrix ---
    if not scores:
        return {
            "score": None,
            "pass_gate": False,
            "verdict_text": "No score found in report",
        }

    # Use last score (final verdict pattern)
    score = scores[-1]

    # Determine gate result
    if has_fail:
        # Explicit FAIL verdict overrides score
        pass_gate = False
        verdict_text = f"Score {score}/10 with explicit FAIL verdict"
    elif score >= PASS_THRESHOLD:
        pass_gate = True
        verdict_text = f"Score {score}/10 — PASS"
    else:
        # Score < threshold; explicit PASS does NOT override (score takes precedence)
        pass_gate = False
        verdict_text = f"Score {score}/10 — below threshold ({PASS_THRESHOLD})"

    return {"score": score, "pass_gate": pass_gate, "verdict_text": verdict_text}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Parse review gate score from a report file."
    )
    parser.add_argument(
        "--file",
        required=True,
        help="Path to review report markdown file.",
    )
    args = parser.parse_args()

    try:
        with open(args.file, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        result = {
            "score": None,
            "pass_gate": False,
            "verdict_text": f"Cannot read file: {exc}",
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)

    result = parse_report(text)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["pass_gate"] else 1)


if __name__ == "__main__":
    main()
