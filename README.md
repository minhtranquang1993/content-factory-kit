# 🏭 Content Factory Kit

SEO Content Pipeline cho [Antigravity](https://antigravity.dev) — tự động tạo bài viết SEO chất lượng cao với multi-model review (Claude + Gemini + Codex).

## ⚡ Cài đặt nhanh

```powershell
git clone https://github.com/minhtranquang1993/content-factory-kit.git
cd content-factory-kit
.\install.ps1
```

## 🔄 Cập nhật

```powershell
cd content-factory-kit
git pull
.\install.ps1
```

## 📋 Pipeline Flow

```
Preflight → Research → Outline → 🔒 Gate 1 → Write → QA → 🔒 Gate 2 → Publish → Feedback (D+7, D+30)
```

### Review Gate (3-model review)
```
Claude Opus (self-review) → Gemini 3.1 Pro High (review) → Codex GPT-5.4 (review) → Gemini-Codex Debate → Score ≥ 8.0 = PASS
```

## 🚀 Sử dụng

Trong Antigravity, gọi skill:

```
/content-factory keyword="Dịch vụ chuyển nhà trọn gói Đồng Nai" search_intent="transactional" country="VN" language="vi" brand="Thành Hưng" domain="chuyennhathanhhung.com" hotline="1800.9097"
```

### Optional params
| Param | Mô tả |
|-------|--------|
| `reference_url` | URL bài mẫu để học giọng văn brand |
| `brand_facts` | Social proof: "15 năm, 50K khách..." |
| `pricing_table` | Bảng giá dịch vụ |
| `target_audience` | Đối tượng mục tiêu |
| `images` | Số lượng image URLs cần tạo |

## 📁 Cấu trúc

```
content-factory-kit/
├── install.ps1              # Installer / Updater
├── README.md
└── skill/
    ├── SKILL.md             # Pipeline instructions
    ├── scripts/
    │   ├── preflight_check.py
    │   ├── review_gate_parser.py
    │   └── validate_pipeline_artifacts.py
    ├── tests/
    │   └── smoke_test.py
    └── references/
        └── README.md
```

## 🔧 Yêu cầu

- **Antigravity** (đã đăng nhập Google account)
- **Python 3.10+**
- **Git**
- Models: Claude Opus, Gemini 3.1 Pro High, Codex GPT-5.4

## 📝 License

Private — Internal use only.
