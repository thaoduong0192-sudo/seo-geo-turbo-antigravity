# Autonomous SEO & GEO Growth Engine v4.0 (12-in-1 Native Skill Suite)

Bộ **Agent Skill & Công cụ CLI Python Độc lập** dành cho **Google Antigravity, Claude Code, Codex và Cursor** — bao phủ trọn vẹn **12 quy trình SEO & GEO (Generative Engine Optimization)** từ kiểm toán kỹ thuật đến xuất bản và phục hồi thứ hạng **mà không phụ thuộc bất kỳ nền tảng bán credit hay MCP trung gian bên thứ ba nào** (`0đ` phí API trung gian, `0%` rò rỉ dữ liệu CMS / Google Search Console).

---

## 12 Quy Trình Khép Kín Tích Hợp Sẵn

| # | Quy trình | Chức năng cốt lõi |
|---:|---|---|
| 1 | **`setup`** | Khởi tạo Hồ sơ Thương hiệu chuẩn (`seo-brand-profile.md`) & phân tách thực thể 100% giữa các tên miền |
| 2 | **`audit`** | Quét trực tiếp `/robots.txt` (kiểm tra quyền của `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`), `/llms.txt`, XML Sitemap, mã HTTP & chuỗi Redirect, `<title>` / `meta description` / `canonical` / `noindex`, phân cấp `H1–H3`, kích thước ảnh chống nhảy `CLS`, JSON-LD Schema, lọc link ẩn spam/cờ bạc và đo Core Web Vitals (`LCP`, `CLS`, `TBT`) từ Google PageSpeed API |
| 3 | **`keywords`** | Mở rộng từ khóa thời gian thực từ Google Autocomplete (`suggestqueries.google.com`), phân loại Search Intent, gán loại trang & gom cụm Silo (`1 nhóm = 1 URL`) |
| 4 | **`outline`** | Phân tích Top 10 Google thực tế + *People Also Ask* để tìm tối thiểu `2` khoảng trống nội dung độc quyền (`★ Content Gap`) |
| 5 | **`write`** | Viết bài chuyên sâu 2.500–3.500 từ theo **13 thành phần GEO** (Answer-First 40–60 chữ đầu, Bảng dữ liệu so sánh, Quy trình từng bước, FAQ JSON-LD), tích hợp **Chốt chặn Luật Quảng cáo Việt Nam** & **Bộ lọc 14 mẫu văn máy AI** |
| 6 | **`publish`** | Đẩy bài qua WordPress REST API (Application Password cục bộ) & gửi tín hiệu lập chỉ mục trực tiếp qua Google Indexing API |
| 7 | **`striking`** | Trích xuất mỏ vàng từ khóa vị trí `4–20` trong Google Search Console theo công thức `Impressions × (21 - Position) / 20` để đẩy nhanh lên Top 3 |
| 8 | **`refresh`** | So sánh 2 kỳ GSC để phát hiện bài sụt giảm traffic (`Content Decay >= 25%`) và bắt lỗi tự ăn thịt từ khóa (`Keyword Cannibalization`) |
| 9 | **`backlinks`** | Quét link hỏng `404/410` lập bảng khôi phục `301 Redirect` và xây dựng kế hoạch Outreach an toàn |
| 10 | **`plan`** | Lập chiến lược nội dung `30–90 ngày` xoay quanh Bài Trụ Cột (`Pillar`) + Bản đồ Liên kết Nội bộ 2 chiều |
| 11 | **`social`** | Chuyển thể bài viết ra đa kênh (Facebook, LinkedIn, Threads, Zalo/Telegram) kèm quy tắc giãn cách `8–12 tiếng/bài/Fanpage` |
| 12 | **`report`** | Xuất báo cáo điều hành 30 ngày có đóng dấu nguồn xác thực (`[HTML]`, `[Sitemap]`, `[PageSpeed]`, `[GSC]`, `[Autocomplete]`) |

---

## Cài Đặt / Cập Nhật 1-Click Cho Antigravity (Windows PowerShell)

Chạy lệnh sau trong PowerShell trên máy cần cài hoặc cập nhật skill (an toàn 100% với Windows Directory Junctions, không bật ngầm bất kỳ Cron/Daemon nào):

```powershell
$tmp = Join-Path $env:TEMP "seo_geo_skill_update"
if (Test-Path $tmp) { Remove-Item -Recurse -Force $tmp }
git clone --depth 1 https://github.com/thaoduong0192-sudo/seo-geo-turbo-antigravity.git $tmp
powershell -ExecutionPolicy Bypass -File "$tmp\install_skill.ps1"
Remove-Item -Recurse -Force $tmp
```

### Cài đặt trên macOS / Linux (Claude Code / Codex / Antigravity)
```bash
git clone --depth 1 https://github.com/thaoduong0192-sudo/seo-geo-turbo-antigravity.git /tmp/seo-geo-skill
bash /tmp/seo-geo-skill/install_skill.sh
rm -rf /tmp/seo-geo-skill
```

---

## Chạy Kiểm Toán Nhanh Bằng CLI (`Python 3.9+`, không cần cài thư viện ngoài)

```bash
# 1. Kiểm toán toàn diện kỹ thuật SEO + GEO + PageSpeed cho 1 website
python skills/autonomous-seo-geo-engine/scripts/deep_site_auditor.py audit https://example.com --max-pages 10 --pagespeed --out audit_report.md

# 2. Mở rộng từ khóa trực tiếp từ Google Suggest & phân loại Intent/Silo
python skills/autonomous-seo-geo-engine/scripts/deep_site_auditor.py keywords "dinh dưỡng chó mèo, men vi sinh thú cưng" --lang vi --country vn

# 3. Phân tích Google Search Console (Striking Top 4-20, Cannibalization & Content Decay)
python skills/autonomous-seo-geo-engine/scripts/deep_site_auditor.py gsc-analyze --csv gsc_current.zip --prev-csv gsc_previous.zip

# 4. Kiểm định bài viết trước xuất bản (13 thành phần GEO + Luật Quảng cáo VN + 14 mẫu văn máy)
python skills/autonomous-seo-geo-engine/scripts/deep_site_auditor.py lint-article draft.html --keyword "men vi sinh cho chó"
```

---

## Cấu Trúc Thư Mục

```text
seo-geo-turbo-antigravity/
├── README.md
├── LICENSE
├── install_skill.ps1                         # Trình cài đặt/cập nhật 1-Click cho Windows (Antigravity / Codex / Claude)
├── install_skill.sh                          # Trình cài đặt cho macOS / Linux
└── skills/
    └── autonomous-seo-geo-engine/
        ├── SKILL.md                          # Định nghĩa Skill chính (Progressive Disclosure)
        ├── scripts/
        │   └── deep_site_auditor.py          # Công cụ CLI 4-trong-1 (SSRF-safe, Zero external pip dependency)
        └── references/
            ├── 12-workflows-playbook.md      # Sổ tay chi tiết 12 quy trình SEO & GEO
            ├── vi-eeat-and-adlaw-rules.md    # Chuẩn YMYL E-E-A-T, Luật Quảng cáo VN & 14 mẫu lọc văn máy
            └── brand-profile-template.md     # Mẫu hồ sơ thương hiệu seo-brand-profile.md
```

## Giấy Phép
Phát hành theo giấy phép [MIT](LICENSE).
