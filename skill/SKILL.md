---
name: content-factory
description: >
  Pipeline sản xuất content SEO end-to-end với orchestration, state tracking,
  artifact validation, dual review gates (self-review + codex debate), và WordPress image URL generation.
  Trigger: "/content-factory", "content factory", "content pipeline", "seo pipeline"
version: 1.1.0
tags: [content, seo, pipeline, article, review-gate, publish]
---

# Content Factory — SEO Content Production Pipeline

End-to-end SEO content pipeline với fail-fast validation, dual review gates (self-review + codex debate), image generation, và artifact tracking.

## Trigger

Use this skill when:
- User nói: `/content-factory`, "content factory", "content pipeline", "seo pipeline"
- Cần chạy SEO content pipeline end-to-end
- Orchestrate content production với state tracking và artifact validation

## Input Format

User **phải** truyền params mỗi lần (không có defaults):

```json
{
  "keyword": "mổ cận thị bao nhiêu tiền",
  "search_intent": "commercial",
  "country": "VN",
  "language": "vi",
  "brand": "DND",
  "domain": "matquoctednd.vn",
  "reference_url": "https://matquoctednd.vn/bai-viet-mau",
  "brand_facts": "15 năm kinh nghiệm, 50,000+ ca phẫu thuật, đội ngũ 20 bác sĩ"
}
```

- `domain`: Domain WordPress của user (không có `https://` và trailing `/`). Dùng để tạo image URL.
- `reference_url` _(optional)_: URL bài viết mẫu của brand. Dùng để phân tích giọng văn/style trước khi viết.
- `brand_facts` _(optional)_: Thông tin thực tế của doanh nghiệp (số năm, số khách, chứng nhận, thành tích). Dùng làm social proof trong bài.

Nếu user không truyền đầy đủ → **hỏi lại** trước khi chạy preflight.

## Pipeline Flow

```
Preflight → Research → Outline → 🔒 Gate 1 → Write + Image Gen → QA → 🔒 Gate 2 → User Approval → Publish → Post-Publish Feedback (D+7, D+30)
```

Each stage produces mandatory artifacts stored under:
```
C:\Users\Admin\.gemini\antigravity\scratch\content-pipeline\<keyword-slug>\
```

---

## Stage 0 — Preflight Check

Validate inputs trước khi bắt đầu pipeline.

```powershell
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\preflight_check.py" --json '{"keyword":"...","search_intent":"...","country":"...","language":"...","brand":"..."}'
```

- ✅ Preflight pass → Tạo thư mục `content-pipeline/<slug>/`, khởi tạo `status.json` với state `research`
- ❌ Preflight fail → **STOP**. Báo user fix inputs.

### Khởi tạo status.json

```json
{
  "keyword": "<keyword>",
  "keyword_slug": "<slug>",
  "state": "research",
  "attempt_count": 0,
  "updated_at": "<ISO-8601>",
  "owner_agent": "antigravity"
}
```

---

## Stage 1 — Research

**Goal**: Thu thập dữ liệu SEO cho keyword.

**Actions**:
1. Dùng `search_web` tool search keyword + related terms
2. Dùng `browser_subagent` để đọc top 5-10 kết quả SERP
3. Phân tích:
   - Search intent xác nhận
   - Top competitors & content gaps
   - Từ khóa liên quan / LSI keywords
   - People Also Ask questions
   - Độ dài content trung bình của top results
4. **(Nếu có `reference_url`)** Dùng `browser_subagent` đọc bài mẫu và phân tích:
   - Tone of voice (thân thiện / formal / chuyên môn)
   - Cách xưng hô (bạn / quý khách / chúng tôi)
   - Độ dài câu, cách dùng heading, CTA style
   - Ghi vào section "## Brand Voice Analysis" trong `research.md`
5. Tổng hợp vào `research.md`

**Output**: `research.md`
**Status update**: state → `outline`

---

## Stage 2 — Outline

**Goal**: Tạo outline chi tiết cho bài viết.

**Actions**:
1. Dựa trên `research.md`, tạo outline gồm:
   - H1 title (SEO-optimized)
   - H2/H3 structure
   - Key points cho mỗi section
   - Target word count
   - Internal linking strategy
   - Image placement suggestions (gợi ý vị trí chèn ảnh)
2. Ghi vào `outline.md`

**Output**: `outline.md`
**Status update**: state → `gate1_review`

---

## Stage 3 — 🔒 Gate 1 Review (Outline)

**Goal**: Review chất lượng outline — kết hợp self-review + Gemini review + Codex review + Gemini-Codex debate.

### Step 3.1 — Self-Review (Claude)
AI tự review outline dựa trên criteria:
- SEO coverage: keyword placement, intent match
- Content completeness: so sánh với top competitors
- Structure logic: flow hợp lý, H2/H3 hierarchy
- Viết report gồm score X/10 và verdict PASS/FAIL
- Lưu kết quả vào section "## Claude Self-Review" trong `outline-review-report.md`

### Step 3.2 — 🔄 Gemini Review (Switch → Gemini 3.1 Pro High)
**⚡ Switch model sang Gemini 3.1 Pro High** trong Antigravity.

Gemini review outline độc lập theo criteria:
- SEO Coverage: keyword placement, intent match, LSI keywords
- Content Completeness: coverage gaps vs top competitors
- Structure Logic: H2/H3 hierarchy, flow hợp lý
- Competitive Edge: unique value vs existing content
- Viết review gồm phân tích chi tiết + score X/10 + verdict PASS/FAIL
- Lưu kết quả vào `<slug>/gemini-outline-review.md`
- Append vào section "## Gemini Review" trong `outline-review-report.md`

### Step 3.3 — 🔄 Codex Review (Switch → GPT-5.4 qua Codex CLI)
Invoke `codex-think-about` skill để Codex review outline:
```
Đề tài: "Review outline SEO cho keyword '<keyword>'. Outline có đủ comprehensive, 
SEO-optimized, và competitive không? Score bao nhiêu/10?"
```
- Lưu kết quả vào `<slug>/codex-outline-review.md`
- Append vào section "## Codex Review" trong `outline-review-report.md`

### Step 3.4 — 🔄 Gemini-Codex Debate (Switch → Gemini 3.1 Pro High)
**⚡ Switch model sang Gemini 3.1 Pro High** trong Antigravity.

Gemini đọc cả 2 bản review (`gemini-outline-review.md` + `codex-outline-review.md`) và debate:
1. So sánh 2 bản review — tìm điểm đồng ý và bất đồng
2. Phân tích logic từng bên — ai đúng hơn ở điểm nào
3. Đưa ra KẾT LUẬN TỔNG HỢP (không thiên vị)
4. Output format: Điểm Đồng Ý → Điểm Bất Đồng (bảng) → Phân Tích Tổng Hợp → Debate Conclusion (score X/10, verdict PASS/FAIL)
- Lưu kết quả vào `<slug>/outline-debate-result.md`
- Append vào section "## Gemini-Codex Debate Conclusion" trong `outline-review-report.md`

### Step 3.5 — 🔄 Parse Gate Result (Switch → Claude Opus)
**⚡ Switch model về Claude Opus.**

```powershell
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\review_gate_parser.py" --file "<slug>/outline-review-report.md"
```
Parser dùng "last score" pattern → tự động lấy debate conclusion score (ở cuối file).

- ✅ Score ≥ 8.0 + no FAIL → **PASS**, state → `writing`
- ❌ Score < 8.0 or FAIL → Revise outline, retry (max 2 attempts)
- ❌ Max retries exhausted → state → `failed`, notify user

**Output**: `outline-review-report.md`, `gemini-outline-review.md`, `codex-outline-review.md`, `outline-debate-result.md`

---

## Stage 4 — Write + Image Generation

**Goal**: Viết full article HTML + tạo ảnh minh họa.

### Step 4.1 — Writing Brief
1. Tạo `brief.md` từ outline + research:
   - Target keyword & semantic variations
   - Tone of voice (theo brand / `reference_url` analysis)
   - Word count target
   - Schema markup requirements
   - **(Nếu có `brand_facts`)** Social proof points cần xen vào bài
   - **(Nếu `search_intent` = transactional/commercial)** CTA strategy: soft (đầu bài) → medium (sau bảng giá) → hard (cuối bài + FAQ)

### Step 4.1b — Anti-AI Writing Constraints
Bắt buộc tuân thủ khi viết để bài đọc tự nhiên như người thật:
- ❌ KHÔNG mở đầu bằng câu generic ("Trong thời đại ngày nay...", "Như chúng ta đều biết...")
- ❌ KHÔNG lặp keyword máy móc — keyword phải xuất hiện tự nhiên trong ngữ cảnh
- ❌ KHÔNG dùng câu quá đều đặn (xen câu dài/ngắn, đoạn dài/ngắn tạo rhythm)
- ❌ KHÔNG viết kiểu liệt kê suống — cần có nhận xét, giải thích, so sánh
- ✅ Xen câu hỏi tu từ ("Điều này có nghĩa là gì?") để tạo giọng trò chuyện
- ✅ Dùng ví dụ cụ thể, tình huống thực tế, case study (nếu có `brand_facts`)
- ✅ Đoạn văn tối đa 3-4 câu, xen kẽ bullet/bảng/hình
- ✅ Viết như đang tư vấn cho khách, không viết như bách khoa toàn thư

### Step 4.1c — Content Freshness Signals
Tự động inject vào bài:
- Dòng "Cập nhật tháng {MM}/{YYYY}" ở đầu bài hoặc sau H1
- Bảng giá có timestamp rõ ràng ("Giá áp dụng từ {ngày}")
- Đề cập năm hiện tại trong title và nội dung ("... năm 2026")

### Step 4.2 — Article Writing
1. Viết bài dạng HTML semantic (`article.html`)
2. Tuân thủ:
   - H1 chứa keyword chính
   - H2/H3 theo outline
   - Keyword density tự nhiên (1-2%)
   - Internal links placeholder
   - Meta title + description
   - Schema markup (JSON-LD)
3. Bao gồm:
   - Table of Contents
   - FAQ section (từ People Also Ask)
   - Author bio section

### Step 4.3 — Image URL Generation & Embedding

**KHÔNG dùng `generate_image` tool.** Thay vào đó, tạo image URL theo format WordPress:

```
https://{domain}/wp-content/uploads/{YYYY}/{MM}/{keyword-slug}-{suffix}.jpg
```

**Rules**:
- `{domain}`: Lấy từ input params (user truyền mỗi lần)
- `{YYYY}/{MM}`: Năm/tháng hiện tại (lấy từ system time, ví dụ `2026/04`)
- `{keyword-slug}`: Slug của keyword chính (đã slugify)
- `{suffix}`: Mô tả ngắn nội dung ảnh bằng tiếng Việt không dấu, nối bằng `-` (ví dụ: `bang-gia`, `so-sanh`, `quy-trinh`)
- Số lượng: 3-6 ảnh tùy độ dài bài
- Mỗi ảnh phải có:
  - `alt` text chứa keyword variations (tiếng Việt có dấu)
  - `title` attribute mô tả ảnh
  - `width` và `height` attributes hợp lý (ví dụ: `1024x939`, `800x600`)

**Ví dụ**:
```html
<img src="https://matquoctednd.vn/wp-content/uploads/2026/04/mo-can-thi-bao-nhieu-tien-bang-gia.jpg"
     alt="Bảng giá mổ cận thị 2026 - Chi phí các phương pháp"
     title="Bảng giá mổ cận thị"
     width="1024" height="939" />
```

**Output**: `brief.md`, `article.html` (images embedded as URLs, không có file ảnh thật)
**Status update**: state → `qa`

---

## Stage 5 — QA (Quality Assurance)

**Goal**: Kiểm tra chất lượng bài viết toàn diện.

**Actions**:
1. **Fact Check** — verify các claims, số liệu trong bài:
   - Dùng `search_web` kiểm chứng facts
   - Ghi kết quả vào `fact-ledger.md` (claim | source | verified/unverified)

2. **Content QA** — `qa-report.md` bao gồm:
   - ✅/❌ Keyword in H1
   - ✅/❌ Meta title ≤ 60 chars
   - ✅/❌ Meta description ≤ 160 chars
   - ✅/❌ Word count đạt target
   - ✅/❌ Images có alt text
   - ✅/❌ Internal links present
   - ✅/❌ Schema markup valid
   - ✅/❌ No broken HTML
   - ✅/❌ FAQ section present
   - ✅/❌ CTA present _(chỉ check khi `search_intent` = transactional/commercial)_
   - ✅/❌ Freshness signals (năm/tháng hiện tại trong bài)
   - ✅/❌ Social proof / brand facts được sử dụng _(nếu có `brand_facts`)_

3. **Readability QA** — kiểm tra độ dễ đọc:
   - ✅/❌ Không có đoạn văn > 4 câu liên tục ("wall of text")
   - ✅/❌ Xen kẽ: text → bullet → bảng → hình → text (không đơn điệu)
   - ✅/❌ Câu ngắn (mobile-friendly), heading đủ dày (để scan nhanh)
   - ✅/❌ Không có câu mở đầu generic kiểu AI
   - ✅/❌ Keyword xuất hiện tự nhiên, không lặp máy móc

3. Nếu có issues → fix trực tiếp trong `article.html`

**Output**: `qa-report.md`, `fact-ledger.md`
**Status update**: state → `gate2_review`

---

## Stage 6 — 🔒 Gate 2 Review (Article)

**Goal**: Final review chất lượng article — kết hợp self-review + Gemini review + Codex review + Gemini-Codex debate.

### Step 6.1 — Self-Review (Claude)
AI tự review article dựa trên criteria:
- Content quality: depth, accuracy, readability
- SEO optimization: keyword usage, structure, schema
- User experience: formatting, images, CTA
- Viết report gồm score X/10 và verdict PASS/FAIL
- Lưu kết quả vào section "## Claude Self-Review" trong `review-report.md`

### Step 6.2 — 🔄 Gemini Review (Switch → Gemini 3.1 Pro High)
**⚡ Switch model sang Gemini 3.1 Pro High** trong Antigravity.

Gemini review article độc lập theo criteria:
- Content Quality: depth, accuracy, readability, originality
- SEO Optimization: keyword usage, meta tags, heading structure, schema markup
- User Experience: formatting, images, CTA placement
- Technical SEO: internal links, structured data
- E-E-A-T Signals: expertise, experience, authoritativeness, trustworthiness
- Viết review gồm phân tích chi tiết + score X/10 + verdict PASS/FAIL
- Lưu kết quả vào `<slug>/gemini-article-review.md`
- Append vào section "## Gemini Review" trong `review-report.md`

### Step 6.3 — 🔄 Codex Review (Switch → GPT-5.4 qua Codex CLI)
Invoke `codex-think-about` skill:
```
Đề tài: "Review bài SEO cho keyword '<keyword>'. Article có đủ chất lượng 
để publish không? Score bao nhiêu/10?"
```
- Lưu kết quả vào `<slug>/codex-article-review.md`
- Append vào section "## Codex Review" trong `review-report.md`

### Step 6.4 — 🔄 Gemini-Codex Debate (Switch → Gemini 3.1 Pro High)
**⚡ Switch model sang Gemini 3.1 Pro High** trong Antigravity.

Gemini đọc cả 2 bản review (`gemini-article-review.md` + `codex-article-review.md`) và debate:
1. So sánh 2 bản review — tìm điểm đồng ý và bất đồng
2. Phân tích logic từng bên — ai đúng hơn ở điểm nào
3. Đưa ra KẾT LUẬN TỔNG HỢP (không thiên vị)
4. Output format: Điểm Đồng Ý → Điểm Bất Đồng (bảng) → Phân Tích Tổng Hợp → Debate Conclusion (score X/10, verdict PASS/FAIL)
- Lưu kết quả vào `<slug>/article-debate-result.md`
- Append vào section "## Gemini-Codex Debate Conclusion" trong `review-report.md`

### Step 6.5 — 🔄 Parse Gate Result (Switch → Claude Opus)
**⚡ Switch model về Claude Opus.**

```powershell
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\review_gate_parser.py" --file "<slug>/review-report.md"
```
Parser dùng "last score" pattern → tự động lấy debate conclusion score (ở cuối file).

- ✅ Score ≥ 8.0 + no FAIL → **PASS**, state → `approved`
- ❌ Score < 8.0 or FAIL → Revise article, retry (max 2 attempts)
- ❌ Max retries exhausted → state → `failed`, notify user

**Output**: `review-report.md`, `gemini-article-review.md`, `codex-article-review.md`, `article-debate-result.md`

---

## Stage 7 — User Approval

**Goal**: User review bài viết trước khi publish.

1. Thông báo user qua `notify_user`:
   - Summary: keyword, word count, score
   - Link đến `article.html` để review
   - Options: ✅ Approve / ❌ Request changes / 🚫 Reject
2. Nếu user request changes → fix và re-run Gate 2
3. Nếu user approve → state → `approved`

---

## Stage 8 — Publish (GitHub)

**Goal**: Push article lên GitHub repo.

### Step 8.1 — Push to GitHub
```powershell
$SLUG = "<keyword-slug>"
$TMP_DIR = New-TemporaryFile | ForEach-Object { Remove-Item $_; mkdir $_ }
git clone https://github.com/minhtranquang1993/seo-content-openclaw.git "$TMP_DIR"

# Copy article + images
Copy-Item "C:\Users\Admin\.gemini\antigravity\scratch\content-pipeline\$SLUG\article.html" "$TMP_DIR\$SLUG.html"

Set-Location $TMP_DIR
git add .
git commit -m "chore: Add SEO article - $SLUG"
git push origin main

Remove-Item -Recurse -Force $TMP_DIR
```

### Step 8.2 — Update status.json
```json
{
  "state": "published",
  "github_url": "https://github.com/minhtranquang1993/seo-content-openclaw/blob/main/<slug>.html",
  "published_at": "<ISO-8601>"
}
```

### Publish Fail Handling
- Git push fails → state stays `approved`, log error, notify user
- Git auth issues → guide user to set up credentials

---

## Stage 9 — Post-Publish Feedback

**Goal**: Theo dõi hiệu quả sau publish để phát hiện query drift và kích hoạt refresh đúng lúc.

**Cadence**:
- **D+7**: check sớm query/CTR/impressions
- **D+30**: đánh giá xu hướng ổn định và quyết định refresh

**Metrics bắt buộc**:
- Top queries đang kéo traffic
- Impressions / Clicks / CTR
- Query drift: query thực tế lệch ý định ban đầu
- URL position trend (nếu có dữ liệu)

**Refresh triggers** (bất kỳ điều kiện nào đủ → kích hoạt refresh):
- CTR giảm rõ rệt so với mốc trước
- Query drift mạnh so với intent mục tiêu
- Xuất hiện nhiều câu hỏi mới chưa cover trong bài

**Refresh action**: Khi trigger được kích hoạt → quay lại Stage 1 (Research) với dữ liệu mới, giữ nguyên slug, cập nhật `article.html` và re-publish.

**Output**: `post-publish-feedback.md`
**Status update**: state → `monitoring` (D+7) hoặc `stable` / `refresh_needed` (D+30)

---

## Fail-fast Rules

1. **Preflight failure** → Pipeline does NOT start. Fix inputs and re-trigger.
2. **Gate failure** → Retry up to `max_attempts` (default 2). After exhausting retries, state → `failed`.
3. **Artifact validation failure** → Pipeline is NOT marked done. Missing files must be generated.

---

## Execution Helpers

### 1. Preflight Check
```powershell
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\preflight_check.py" --json '<JSON>'
```

### 2. Review Gate Parser
```powershell
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\review_gate_parser.py" --file "<path-to-review-report>"
```


### 3. Pipeline Artifact Validator
```powershell
# Single keyword
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\validate_pipeline_artifacts.py" --slug <keyword-slug>

# Batch validation
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\validate_pipeline_artifacts.py" --dir "C:\Users\Admin\.gemini\antigravity\scratch\content-pipeline" --batch
```

---

## Definition of Done

A keyword pipeline is complete when:

1. All required artifacts exist in `content-pipeline/<slug>/`
2. WordPress image URLs embedded in `article.html` (no actual image files)
3. `status.json` has state `approved` or `published`
4. `validate_pipeline_artifacts.py --slug <slug>` exits with code 0
5. Article pushed to GitHub repo
6. Post-publish feedback scheduled (D+7, D+30)

```powershell
python "C:\Users\Admin\.gemini\antigravity\skills\content-factory\scripts\validate_pipeline_artifacts.py" --slug <keyword-slug>
# Expected: exit 0, [<slug>] PASS ✅
```

## Category
content-seo
