#!/usr/bin/env python3
"""Validate pipeline artifacts — checks required files & status.json schema.

Usage:
    python validate_pipeline_artifacts.py --slug my-keyword
    python validate_pipeline_artifacts.py --dir "C:\\path\\to\\content-pipeline\\my-keyword"
    python validate_pipeline_artifacts.py --dir "C:\\path\\to\\content-pipeline" --batch

CLI contract:
    --dir  <path>   Direct path to pipeline directory (preferred)
    --slug <slug>   Resolves to PIPELINE_BASE/<slug>/ 
    --batch         When used with --dir, validates all subdirectories
    Precedence: --dir takes priority if both --dir and --slug given
    Error: exit 1 if neither --dir nor --slug provided; exit 1 if path missing

Exit codes:
    0  All validations passed
    1  Validation failed
"""

import argparse
import json
import os
import re
import sys

# Default base path for Antigravity content pipeline
PIPELINE_BASE = os.path.join(
    os.path.expanduser("~"),
    ".gemini", "antigravity", "scratch", "content-pipeline"
)

REQUIRED_FILES = (
    "research.md",
    "outline.md",
    "outline-review-report.md",
    "brief.md",
    "article.html",
    "qa-report.md",
    "fact-ledger.md",
    "review-report.md",
    "status.json",
)

STATUS_REQUIRED_KEYS = (
    "keyword",
    "keyword_slug",
    "state",
    "attempt_count",
    "updated_at",
    "owner_agent",
)

VALID_STATES = frozenset(
    {
        "research",
        "outline",
        "gate1_review",
        "writing",
        "qa",
        "gate2_review",
        "approved",
        "published",
        "failed",
    }
)


def validate_directory(pipeline_dir: str) -> tuple[bool, list[str]]:
    """Validate a single pipeline directory.

    Returns:
        (passed: bool, messages: list[str])
    """
    messages: list[str] = []
    passed = True

    # --- check required files ---
    missing_files = [
        f for f in REQUIRED_FILES if not os.path.isfile(os.path.join(pipeline_dir, f))
    ]
    if missing_files:
        passed = False
        messages.append(f"Missing files: {', '.join(missing_files)}")

    # --- validate status.json ---
    status_path = os.path.join(pipeline_dir, "status.json")
    if os.path.isfile(status_path):
        try:
            with open(status_path, encoding="utf-8") as fh:
                status = json.load(fh)
        except (json.JSONDecodeError, OSError) as exc:
            passed = False
            messages.append(f"status.json parse error: {exc}")
            return passed, messages

        if not isinstance(status, dict):
            passed = False
            messages.append("status.json root must be an object")
            return passed, messages

        # Check required keys
        missing_keys = [k for k in STATUS_REQUIRED_KEYS if k not in status]
        if missing_keys:
            passed = False
            messages.append(
                f"status.json missing keys: {', '.join(missing_keys)}"
            )

        # Validate state enum
        state = status.get("state")
        if state is not None and state not in VALID_STATES:
            passed = False
            messages.append(
                f"status.json invalid state '{state}'; "
                f"expected one of: {', '.join(sorted(VALID_STATES))}"
            )

    # --- check images directory (optional but recommended) ---
    images_dir = os.path.join(pipeline_dir, "images")
    if os.path.isdir(images_dir):
        image_files = [
            f for f in os.listdir(images_dir)
            if f.lower().endswith((".webp", ".png", ".jpg", ".jpeg"))
        ]
        if not image_files:
            messages.append("Warning: images/ directory exists but contains no image files")

    return passed, messages


SLUG_RE = re.compile(r"^[a-zA-Z0-9_][a-zA-Z0-9_-]*$")


def resolve_dir(args: argparse.Namespace) -> str | None:
    """Resolve pipeline directory from CLI args."""
    # --dir takes priority
    if args.dir:
        return args.dir
    if args.slug:
        if not SLUG_RE.match(args.slug):
            print(
                f"ERROR: Invalid slug '{args.slug}'; "
                "must match [a-zA-Z0-9][a-zA-Z0-9_-]*.",
                file=sys.stderr,
            )
            sys.exit(1)
        resolved = os.path.join(PIPELINE_BASE, args.slug)
        # Guard against path traversal
        base = os.path.realpath(PIPELINE_BASE)
        real = os.path.realpath(resolved)
        if not real.startswith(base + os.sep) and real != base:
            print(
                f"ERROR: Slug resolves outside content-pipeline: {resolved}",
                file=sys.stderr,
            )
            sys.exit(1)
        return resolved
    return None


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate required pipeline artifacts."
    )
    parser.add_argument("--dir", help="Direct path to pipeline directory.")
    parser.add_argument(
        "--slug",
        help=f"Keyword slug; resolves to {PIPELINE_BASE}/<slug>/.",
    )
    parser.add_argument(
        "--batch",
        action="store_true",
        help="Validate all subdirectories under --dir.",
    )
    args = parser.parse_args()

    target = resolve_dir(args)
    if target is None:
        print("ERROR: Provide --dir or --slug.", file=sys.stderr)
        sys.exit(1)

    if not os.path.isdir(target):
        print(f"ERROR: Directory not found: {target}", file=sys.stderr)
        sys.exit(1)

    # Collect directories to validate
    if args.batch:
        dirs = sorted(
            os.path.join(target, d)
            for d in os.listdir(target)
            if os.path.isdir(os.path.join(target, d))
        )
        if not dirs:
            print(f"WARNING: No subdirectories found in {target}", file=sys.stderr)
            sys.exit(1)
    else:
        dirs = [target]

    all_passed = True
    for d in dirs:
        label = os.path.basename(d)
        passed, messages = validate_directory(d)
        status = "PASS ✅" if passed else "FAIL ❌"
        print(f"[{label}] {status}")
        for msg in messages:
            print(f"  → {msg}")
        if not passed:
            all_passed = False

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
