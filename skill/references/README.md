# Content Factory — Pipeline Reference

## Overview

The Content Factory pipeline produces SEO-optimized articles through a structured, multi-stage workflow with automated quality gates and AI-generated images.

## Pipeline Flow

```
0. Preflight      → validate inputs
1. Research        → research.md
2. Outline         → outline.md
3. 🔒 Gate 1 Review → outline-review-report.md  (self-review + codex debate)
4. Write + Images  → brief.md, article.html, images/*.webp
5. QA              → qa-report.md, fact-ledger.md
6. 🔒 Gate 2 Review → review-report.md           (self-review + codex debate)
7. User Approval   → status.json state → "approved"
8. Publish         → Push to GitHub
```

## Review Gates

Both gates use **self-review + codex-think-about debate**. A gate passes when:

- Score ≥ **8.0/10** AND
- No explicit **FAIL** verdict in the report

### Retry Policy

| Parameter      | Value |
|----------------|-------|
| Max retries    | 2 per gate |
| Tracking field | `attempt_count` in `status.json` |
| On max retries | `state` → `"failed"` |

Each retry increments `attempt_count` and re-triggers the failed stage.

## Required Artifacts (9+ files)

Every completed pipeline directory must contain:

| # | File | Stage |
|---|------|-------|
| 1 | `research.md` | Research |
| 2 | `outline.md` | Outline |
| 3 | `outline-review-report.md` | Gate 1 |
| 4 | `brief.md` | Write |
| 5 | `article.html` | Write |
| 6 | `qa-report.md` | QA |
| 7 | `fact-ledger.md` | QA |
| 8 | `review-report.md` | Gate 2 |
| 9 | `status.json` | All stages |
| 10+ | `images/*.webp` | Write (generated) |

### `status.json` Schema

```json
{
  "keyword": "string",
  "keyword_slug": "string",
  "state": "research|outline|gate1_review|writing|qa|gate2_review|approved|published|failed",
  "attempt_count": 0,
  "updated_at": "ISO 8601 timestamp",
  "owner_agent": "antigravity"
}
```

## Storage Path

All pipeline artifacts are stored under:
```
C:\Users\Admin\.gemini\antigravity\scratch\content-pipeline\<keyword-slug>\
```

## Trigger

The pipeline is triggered by providing a keyword with metadata:

```json
{
  "keyword": "mổ cận thị bao nhiêu tiền",
  "search_intent": "commercial",
  "country": "VN",
  "language": "vi",
  "brand": "DND"
}
```

Run preflight check before starting:

```powershell
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\preflight_check.py" --json '<above JSON>'
```

## Validation

Verify pipeline completion:

```powershell
# Single keyword
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\validate_pipeline_artifacts.py" --slug <keyword-slug>

# All keywords
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\validate_pipeline_artifacts.py" --dir "C:\Users\Admin\.gemini\antigravity\scratch\content-pipeline" --batch
```

## Publish Target

GitHub repo: `minhtranquang1993/seo-content-openclaw`
URL pattern: `https://github.com/minhtranquang1993/seo-content-openclaw/blob/main/<slug>.html`
