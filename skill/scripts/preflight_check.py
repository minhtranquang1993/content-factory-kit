#!/usr/bin/env python3
"""Preflight check — validates required pipeline inputs before execution.

Usage:
    python preflight_check.py --json '{"keyword":"test","search_intent":"informational","country":"VN","language":"vi","brand":"DND"}'

Exit codes:
    0  All checks passed
    1  Validation failed (missing fields or invalid values)
"""

import argparse
import json
import re
import sys

REQUIRED_FIELDS = ("keyword", "search_intent", "country", "language", "brand")

VALID_INTENTS = frozenset(
    {"informational", "commercial", "transactional", "navigational"}
)

LANGUAGE_RE = re.compile(r"^[a-z]{2}$")


def slugify(keyword: str) -> str:
    """Convert keyword to URL-safe slug."""
    slug = keyword.lower().strip()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


def validate(data: dict) -> dict:
    """Return ``{"ok": bool, "missing": [...], "errors": [...], "slug": str|None}``."""
    missing: list[str] = []
    errors: list[str] = []

    # --- required-field presence ---
    for field in REQUIRED_FIELDS:
        value = data.get(field)
        if value is None or (isinstance(value, str) and value.strip() == ""):
            missing.append(field)

    # --- value constraints (only check when field is present) ---
    intent = data.get("search_intent")
    if intent is not None and intent not in VALID_INTENTS:
        errors.append(
            f"search_intent must be one of {sorted(VALID_INTENTS)}; got '{intent}'"
        )

    lang = data.get("language")
    if lang is not None and not LANGUAGE_RE.match(str(lang)):
        errors.append(
            f"language must be a 2-letter lowercase code (e.g. 'vi'); got '{lang}'"
        )

    ok = len(missing) == 0 and len(errors) == 0
    slug = slugify(data["keyword"]) if "keyword" in data and data["keyword"] else None
    return {"ok": ok, "missing": missing, "errors": errors, "slug": slug}


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Preflight check for content-factory pipeline inputs."
    )
    parser.add_argument(
        "--json",
        required=True,
        help="JSON string with pipeline input fields.",
    )
    args = parser.parse_args()

    try:
        data = json.loads(args.json)
    except json.JSONDecodeError as exc:
        result = {"ok": False, "missing": [], "errors": [f"Invalid JSON: {exc}"], "slug": None}
        print(json.dumps(result, indent=2))
        sys.exit(1)

    if not isinstance(data, dict):
        result = {"ok": False, "missing": [], "errors": ["JSON root must be an object"], "slug": None}
        print(json.dumps(result, indent=2))
        sys.exit(1)

    result = validate(data)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
