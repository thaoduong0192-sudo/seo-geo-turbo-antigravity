---
name: autonomous-seo-geo-engine
description: >-
  Hệ thống Kiểm toán Website & Tăng trưởng SEO/GEO (Generative Engine Optimization) 12 Quy trình Khép kín v4.0.
  Bao phủ trọn bộ 12 nghiệp vụ: setup, audit (Technical SEO, robots.txt AI Bots, llms.txt, Sitemap, Canonical,
  Schema JSON-LD, CLS, PageSpeed CWV, lọc link bẩn), keywords (Google Autocomplete & Silo), outline (SERP Gap ★),
  write (E-E-A-T 13 thành phần GEO, lọc 14 mẫu văn máy & Luật Quảng cáo VN), publish (WP REST API & Google Indexing),
  striking (đẩy Top 4-20 lên Top 3 từ GSC), refresh (khôi phục bài suy giảm Content Decay & Cannibalization),
  backlinks (301 cứu link gãy 404), plan (lịch 30-90 ngày), social và report. Kích hoạt khi kiểm toán website,
  nghiên cứu từ khóa, lập dàn ý, viết/tối ưu/đăng bài SEO/GEO, đẩy thứ hạng Search Console hoặc xuất báo cáo SEO.
---

# Autonomous SEO & GEO Growth Engine v4.0 (12-in-1 Native Suite)

Hệ thống tự động hóa toàn diện từ **Kiểm toán Kỹ thuật (`Audit`) → Khắc phục (`Fix`) → Nghiên cứu & Quy hoạch Silo (`Keywords/Plan`) → Dàn ý Đối kháng (`Outline`) → Viết bài Chuẩn 13 Thành phần GEO (`Write`) → Xuất bản & Ép Index (`Publish`) → Đẩy Top 4–20 (`Striking`) & Cứu Bài Tụt Hạng (`Refresh`)**. Chạy độc lập 100% trên máy nội bộ, **0 đồng phí credit trung gian, 0% rò rỉ khóa CMS hay dữ liệu Google Search Console ra bên thứ ba**.

---

## 1. Bản Đồ Định Tuyến Tài Liệu & Công Cụ (`Progressive Disclosure`)

Đọc đúng tài liệu chuyên sâu dưới đây tùy theo nhiệm vụ người dùng yêu cầu:

| Nhiệm vụ thực thi | Tài liệu / Script bắt buộc dùng |
|---|---|
| Quy trình chi tiết của **12 nghiệp vụ** (`setup`, `audit`, `keywords`, `outline`, `write`, `publish`, `striking`, `refresh`, `backlinks`, `plan`, `social`, `report`) | [`references/12-workflows-playbook.md`](references/12-workflows-playbook.md) |
| Chuẩn **E-E-A-T theo mức rủi ro YMYL**, **Chốt chặn Luật Quảng cáo Việt Nam**, **Bộ lọc 14 mẫu văn máy AI** & **13 thành phần bài viết GEO** | [`references/vi-eeat-and-adlaw-rules.md`](references/vi-eeat-and-adlaw-rules.md) |
| Khởi tạo hồ sơ nhận diện thương hiệu chuẩn (`seo-brand-profile.md`) cho website mới | [`references/brand-profile-template.md`](references/brand-profile-template.md) |
| Công cụ CLI thực thi kiểm toán HTML/Sitemap/AI-Bots/PageSpeed, mở rộng từ khóa Google Suggest, phân tích GSC & chấm điểm bài viết | [`scripts/deep_site_auditor.py`](scripts/deep_site_auditor.py) |

---

## 2. Năm Nguyên Tắc Bất Khả Xâm Phạm

1. **Chống Bịa Số Tuyệt Đối (`Zero Hallucinated Metrics`):** Mọi con số đưa ra bắt buộc gắn nhãn nguồn đo thực tế (`[HTML]`, `[Sitemap]`, `[PageSpeed]`, `[GSC]`, `[Autocomplete]`, `[Estimate]`). Dữ liệu chưa đo được phải ghi rõ `chưa có số` — nghiêm cấm tự đoán Search Volume, DR hay thứ hạng.
2. **Phân Tách Thực Thể Thương Hiệu 100%:** Mỗi website có tệp độc giả, giọng văn, tác giả chuyên môn, Silo sản phẩm và quy tắc cấm riêng biệt; tuyệt đối không trộn lẫn chéo giữa các website khác phân khúc.
3. **Tuân Thủ Luật Quảng Cáo Việt Nam & Khử Văn Máy:** Cấm dùng các từ tuyệt đối (`số 1`, `tốt nhất`, `duy nhất`, `100% khỏi`, `chữa khỏi`, `cam kết tuyệt đối`) khi không trích dẫn chứng nhận hợp pháp ngay cạnh; bắt buộc lọc sạch 14 mẫu câu sáo rỗng AI trước khi bàn giao.
4. **Bảo Toàn Giao Diện & An Toàn Zero-Secret:** Chỉ thao tác đăng/cập nhật bài qua biến môi trường hoặc file cấu hình cục bộ được `.gitignore` bảo vệ; luôn kiểm tra Trang chủ trả về `HTTP 200 OK` sau xuất bản; chặn mọi truy vấn SSRF vào IP nội bộ.
5. **Kiểm Soát Nhịp Đăng Đa Kênh:** Khi chạy bước `publish` hoặc `social` theo lệnh tương tác trong chat, luôn hiển thị bản xem trước (`Preview`) chờ xác nhận; bài chia sẻ lên Fanpage Facebook bắt buộc cách nhau tối thiểu **8–12 tiếng/bài/Page**.

---

## 3. Danh Mục Lệnh CLI Thực Chiến (`scripts/deep_site_auditor.py`)

Sử dụng đường dẫn tuyệt đối tới `scripts/deep_site_auditor.py` trong thư mục của skill này:

### A. Kiểm toán toàn diện Website (Technical SEO + On-Page + Schema + AI Bots + PageSpeed CWV)
```bash
python "<SKILL_DIR>/scripts/deep_site_auditor.py" audit https://example.com --max-pages 10 --pagespeed --out reports/audit_example.md --json reports/audit_example.json
```
- Kiểm tra `/robots.txt` (quyền truy cập của `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`), `/llms.txt`, XML Sitemap, mã HTTP & chuỗi Redirect, thẻ `<title>` / `meta description` / `canonical` / `noindex`, phân cấp `H1–H3`, thuộc tính `width/height` chống nhảy `CLS`, JSON-LD Schema, phát hiện link bẩn cờ bạc ẩn, lập bảng cứu link gãy `404 → 301`, và đo `LCP / CLS / TBT` thật từ Google PageSpeed API.

### B. Mở rộng Từ khóa Thực tế qua Google Autocomplete & Phân tầng Silo
```bash
python "<SKILL_DIR>/scripts/deep_site_auditor.py" keywords "từ khóa gốc 1, từ khóa gốc 2" --lang vi --country vn --out reports/keywords_plan.md
```

### C. Phân tích Google Search Console: Đẩy Top 4–20 (`Striking`) & Cứu Bài Sụt Giảm (`Refresh`)
```bash
python "<SKILL_DIR>/scripts/deep_site_auditor.py" gsc-analyze --csv gsc_current_28d.zip --prev-csv gsc_previous_28d.zip --out reports/gsc_action_plan.md
```
- Tính điểm cơ hội đẩy Top 3 theo công thức `Impressions × (21 - Position) / 20`, bắt lỗi tự ăn thịt từ khóa (`Keyword Cannibalization`) và lọc các URL sụt giảm `>= 25%` lượt nhấp.

### D. Kiểm định Chất lượng Bài viết Trước Xuất bản (`Pre-Publish Gate`)
```bash
python "<SKILL_DIR>/scripts/deep_site_auditor.py" lint-article path/to/draft.html --keyword "từ khóa mục tiêu"
```
- Chấm điểm thang `100` (`SHIP` khi `>= 80/100`): kiểm tra Answer-First, bảng dữ liệu GEO, Schema `FAQPage`, kích thước vật lý thẻ `<img>`, Luật Quảng cáo VN và 14 lỗi văn máy tiếng Việt.

---

## 4. Tích Hợp Với Hệ Thống Xuất Bản Tự Động Đa Website

Trên hệ thống có cài đặt bộ engine xuất bản tự động (`autonomous-seo-geo-engine/`), kết hợp thêm các lệnh điều phối chu kỳ:
- Quét cấu trúc chuyên mục WordPress & sinh kế hoạch Silo 30 ngày: `python core/site_scanner.py`
- Chạy chu kỳ viết bài E-E-A-T 13 thành phần (2.500–3.500 từ) + ảnh Pexels + đăng WordPress REST API: `python run_cycle.py --site <site_key> --count 1`
