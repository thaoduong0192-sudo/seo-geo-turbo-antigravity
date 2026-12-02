# Sổ Tay 12 Quy Trình Tác Chiến SEO & GEO Khép Kín (`12-Workflows Playbook`)

Tài liệu này quy định chi tiết 12 quy trình từ **Khởi tạo Thương hiệu → Kiểm toán Kỹ thuật → Nghiên cứu Từ khóa → Lập Dàn ý SERP → Viết bài Chuẩn GEO → Xuất bản & Ép Index → Đẩy Top 4–20 (`Striking`) → Phục hồi Bài Suy Giảm (`Refresh`) → Cứu Backlink Đứt Gãy → Kế hoạch 30–90 Ngày → Chuyển thể MXH → Báo cáo Điều hành**. Toàn bộ chạy độc lập 100% bằng công cụ nội bộ (`scripts/deep_site_auditor.py` + tìm kiếm web + WordPress REST API + Google Indexing/GSC Service Account), **không phụ thuộc bất kỳ nền tảng bán credit bên thứ ba nào**.

---

## Quy tắc Chống Bịa Số & Đóng Dấu Nguồn (`Source Marks`)
Mọi số liệu đưa vào bảng phân tích bắt buộc gắn nhãn nguồn xác thực:
- `[HTML]` — Đo trực tiếp từ mã nguồn HTML, HTTP Header, `/robots.txt`, `/llms.txt`.
- `[Sitemap]` — Đọc trực tiếp từ XML Sitemap của website.
- `[PageSpeed]` — Đo từ Google PageSpeed Insights v5 API (`LCP`, `CLS`, `INP`, `TBT`).
- `[GSC]` — Trích xuất từ Google Search Console API hoặc file xuất CSV/ZIP của chủ web.
- `[Autocomplete]` — Dữ liệu gợi ý trực tiếp thời gian thực từ Google Suggest.
- `[Estimate]` — Đánh giá ước lượng dựa trên dấu hiệu SERP (bắt buộc nêu rõ lý do; nếu không có số tuyệt đối phải ghi `chưa có số`).

---

## 1. `setup` — Thiết lập Hồ sơ Thương hiệu & Thực thể (`seo-brand-profile.md`)
1. Kiểm tra xem dự án/website đã có hồ sơ thương hiệu (theo mẫu tại `references/brand-profile-template.md`) hoặc cấu hình Silo riêng chưa.
2. **Nguyên tắc Phân tách Thực thể 100%:** Mỗi tên miền có tệp khách hàng, giọng văn, tác giả chuyên môn (E-E-A-T), danh mục sản phẩm/dịch vụ và **Danh sách Điều CẤM nói** hoàn toàn độc lập — tuyệt đối không trộn lẫn giữa các website khác ngành.

## 2. `audit` — Kiểm toán Website Toàn diện (Technical + On-Page + Schema + GEO)
1. Chạy công cụ quét tự động:
   ```bash
   python scripts/deep_site_auditor.py audit https://example.com --max-pages 10 --pagespeed --out reports/audit_example.md
   ```
2. Kiểm tra đầy đủ 6 trụ cột:
   - **Lập chỉ mục (`Indexing`):** Mã HTTP (`200/301/404/5xx`), thẻ `noindex` (`meta` & `X-Robots-Tag`), chuỗi chuyển hướng (`redirect chains`), thẻ `canonical`, tính toàn vẹn Sitemap XML.
   - **Sẵn sàng cho AI Search (`GEO Readiness`):** `/robots.txt` không chặn nhầm `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, `Google-Extended`; sự hiện diện của `/llms.txt`; đoạn trả lời trực diện 40–60 chữ đầu trang; bảng dữ liệu dễ trích dẫn.
   - **On-Page & Cấu trúc:** `<title>` (50–65 ký tự, không trùng lặp giữa các trang), `meta description` (140–160 ký tự), duy nhất `1` thẻ `<h1>`, phân cấp `H2/H3`, không có bài mỏng (`< 300` từ).
   - **Core Web Vitals & Hình ảnh:** Đủ thuộc tính vật lý `width` và `height` chống nhảy bố cục `CLS`, có `alt` mô tả, điểm Mobile `LCP ≤ 2.5s`, `CLS ≤ 0.1`, `INP ≤ 200ms`.
   - **Schema JSON-LD & An ninh SEO:** Khớp đúng loại trang (`Organization`/`WebSite`, `BlogPosting` + `FAQPage`, `Product`), quét sạch link ẩn `display:none` hoặc anchor spam/cờ bạc.
   - **Tuân thủ Pháp lý & Văn phong:** Rà từ tuyệt đối vi phạm Luật Quảng cáo VN và 14 mẫu văn máy AI.
3. Xuất bảng việc cần làm sắp xếp cứng theo mức ưu tiên: **`Critical → High → Medium → Quick win`**, mỗi dòng có cột **Cách kiểm chứng (`How to verify`)**.

## 3. `keywords` — Nghiên cứu Từ khóa, Phân loại Intent & Quy hoạch Silo
1. Chạy mở rộng tự động qua Google Autocomplete:
   ```bash
   python scripts/deep_site_auditor.py keywords "từ khóa 1, từ khóa 2" --lang vi --country vn --out reports/keywords.md
   ```
2. Quy tắc **1 Nhóm = 1 URL duy nhất**: Các từ khóa biến thể cùng ý định tìm kiếm gom vào chung 1 URL để dồn sức mạnh; khác Intent (`Informational` vs `Commercial` vs `Transactional`) bắt buộc tách URL riêng.
3. Chấm điểm ưu tiên theo 4 tiêu chí (`Nhu cầu + Giá trị chuyển đổi + Độ dễ trên SERP + Độ khớp sản phẩm`), chọn Top 5–10 cụm gắn nhãn **`Làm ngay (Do now)`**.

## 4. `outline` — Lập Dàn ý Đối kháng từ Top 10 Google Thực tế & Khoảng trống Nội dung (`★ Gap`)
1. Dùng công cụ tìm kiếm đọc trực tiếp 5–8 kết quả đang đứng đầu Google cho từ khóa chính + các câu hỏi *People Also Ask (PAA)*.
2. Lập **Bảng Độ Phủ & Khoảng Trống (`Coverage & Gaps`)**:
   - Ý nào đa số Top 5 đều có → **Bắt buộc có (`Must-have`)**.
   - Ý nào chưa đối thủ nào viết sâu nhưng người đọc rất cần (bảng chi phí thật, công thức định lượng, checklist kiểm tra, case study thực tế, góc nhìn bản địa) → Đánh dấu **`★ Content Gap`** (bắt buộc có ít nhất **2 điểm `★`** để bài viết vượt trội hoàn toàn).
3. Xuất dàn ý chi tiết: `2` phương án Meta Title, Meta Description, Slug không dấu ngắn gọn (3–6 từ), mở bài Answer-First, cấu trúc `H1 → H2 → H3` kèm ghi chú số liệu cần dẫn nguồn, 4–6 câu FAQ không lặp lại thân bài và danh sách 3–5 Internal Link nội bộ.

## 5. `write` — Viết Bài Chuẩn E-E-A-T & 13 Thành phần GEO
1. Tuân thủ nghiêm ngặt `references/vi-eeat-and-adlaw-rules.md` (Answer-First 40–60 từ đầu bài và đầu mỗi `H2`, Bảng so sánh trực quan chống vỡ mobile, Quy trình từng bước, Hộp cảnh báo sai lầm, Trích dẫn chuyên gia/tác giả thật, Schema `BlogPosting` + `FAQPage` JSON-LD).
2. Không bao giờ tự bịa số liệu thống kê, giá bán, chứng nhận hay đánh giá khách hàng; chỗ thiếu dữ kiện nội bộ phải đánh dấu `[CẦN BỔ SUNG: ...]` để người dùng điền hoặc xác nhận.
3. Chạy kiểm định tự động trước khi bàn giao/đăng bài:
   ```bash
   python scripts/deep_site_auditor.py lint-article draft_article.html --keyword "từ khóa chính"
   ```
   Chỉ xuất bản khi đạt **`>= 80/100 [SHIP]`** và **0 lỗi văn máy / Luật Quảng cáo**.

## 6. `publish` — Xuất bản Lên CMS & Ép Lập Chỉ Mục (`Google Indexing`)
1. Khi chạy thủ công theo yêu cầu trong chat: luôn hiển thị **Bản xem trước (`Preview Block`: Website, Tiêu đề, Slug, Chuyên mục, Ảnh đại diện, Điểm Audit)** trước khi đẩy lên live.
2. Giao tiếp trực tiếp qua **WordPress REST API** (Application Password ở biến môi trường / file cấu hình cục bộ nằm trong `.gitignore`) và gọi thẳng **Google Indexing API** bằng `google_service_account.json` nội bộ.
3. Ngay sau khi đăng, kiểm tra lại URL bài mới + Trang chủ trả về `HTTP 200 OK` (bảo toàn 100% giao diện gốc).

## 7. `striking` — Đẩy Từ khóa Vị trí 4–20 Lên Top 3 (`Quickest ROI`)
1. Xuất file CSV/ZIP từ Google Search Console (hoặc đọc qua GSC API) và chạy:
   ```bash
   python scripts/deep_site_auditor.py gsc-analyze --csv gsc_current.zip --out reports/striking_plan.md
   ```
2. Công thức xếp hạng mỏ vàng: **`Điểm Cơ Hội = Impressions × (21 - Position) / 20`**.
3. Với Top 5 trang điểm cao nhất, xuất bản sửa đổi cụ thể dùng ngay (`Copy-ready Diff`):
   - Đưa đúng cụm truy vấn có hiển thị cao nhất lên đầu `<title>` và `<h1>`.
   - Viết lại 2 câu mở đầu trả lời trực diện truy vấn đó để chiếm Featured Snippet / AI Overview.
   - Bổ sung `1` thẻ `<h2>` giải quyết truy vấn phụ đang đứng hạng 8–15 của cùng trang.
   - Chọn 2–3 bài viết có uy tín cao cùng Silo trỏ thêm Internal Link với anchor text tự nhiên về trang này.

## 8. `refresh` — Khôi phục Bài Viết Suy Giảm Traffic (`Content Decay`)
1. Chạy so sánh 2 kỳ GSC (ví dụ 28 ngày gần nhất so với 28 ngày trước đó):
   ```bash
   python scripts/deep_site_auditor.py gsc-analyze --csv gsc_last28d.zip --prev-csv gsc_prev28d.zip --out reports/decay_plan.md
   ```
2. Chẩn đoán từng bài bị `CRITICAL_DECAY` hoặc `MODERATE_DECAY` theo đúng **5 nguyên nhân gốc**:
   - **Outdated (Lỗi thời):** Giá, năm, quy định pháp luật, giao diện cũ, link ngoài bị chết.
   - **Intent Shift (Đổi ý định SERP):** Google đổi từ bài khái niệm sang bài bảng giá / so sánh / video.
   - **Competition (Đối thủ sâu hơn):** Đối thủ mới có bảng dữ liệu, công cụ tính hoặc mục chuyên sâu mà bài mình thiếu.
   - **Cannibalization (Tự ăn thịt từ khóa):** Có 2+ URL trên cùng web tranh nhau 1 từ khóa → Gộp nội dung vào URL mạnh hơn và Redirect `301` URL yếu.
   - **Technical (Lỗi kỹ thuật):** Vô tình dính `noindex`, mất Schema, hỏng ảnh hoặc tụt tốc độ.
3. **Luật bất biến khi Refresh:** Giữ nguyên URL cũ (tuyệt đối không đổi slug bài đang có tuổi đời/backlink), và chỉ cập nhật ngày `dateModified` khi nội dung thực sự được nâng cấp có giá trị.

## 9. `backlinks` — Kiểm tra Sức khỏe Liên kết, Khôi phục Broken Links (`301`) & Kế hoạch Outreach
1. Quét toàn bộ link hỏng `404 / 410` từ báo cáo `audit` để lập bảng **`URL Hỏng → URL Đích Tương Đương → Lệnh Redirect 301`** nhằm thu hồi 100% sức mạnh liên kết bị rơi rụng.
2. Kiểm tra tỷ lệ phân bổ Anchor Text (tránh nhồi nhét Exact-Match quá 25–30% gây rủi ro Penguin) và xây dựng danh sách 10–15 nguồn đặt bài PR / chuyên trang cùng ngành kèm góc tiếp cận giá trị thực (dữ liệu nghiên cứu độc quyền, cẩm nang chuyên gia, thay thế link gãy).

## 10. `plan` — Lập Chiến lược Nội dung 30–90 Ngày & Bản đồ Liên kết Nội bộ (`Silo Map`)
1. Xây dựng lịch xuất bản quanh **1 Bài Trụ Cột (`Pillar Page`)** + chuỗi **Bài Vệ Tinh (`Cluster Pages`)** phủ kín hành trình khách hàng (`Nhận thức → So sánh → Chuyển đổi`).
2. Kiểm tra đối chiếu với danh sách bài hiện có trên website và GSC trước khi lên lịch để **không viết mới trùng đề tài đã có** (nếu đã có URL thì gắn trạng thái `Nâng cấp URL cũ` thay vì `Tạo mới`).
3. Vẽ rõ bản đồ liên kết hai chiều: Bài trụ cột trỏ xuống toàn bộ bài vệ tinh; mỗi bài vệ tinh trỏ ngược về bài trụ cột + 1–2 bài anh em cùng cụm + trang sản phẩm/dịch vụ chuyển đổi.

## 11. `social` — Chuyển thể Đa Kênh Mạng Xã Hội Từ Bài Viết Chuẩn SEO
1. Từ bài viết gốc, tách các luận điểm sắc bén nhất (chỉ giữ số liệu có nguồn) để biên tập bản đăng phù hợp từng nền tảng:
   - **Facebook Fanpage:** Dòng đầu đánh trúng nỗi đau hoặc nghịch lý thực tế, 3–5 ý ngắn thoáng mắt, đặt link bài chi tiết dưới bình luận đầu tiên để không bị bóp hiển thị. **Bắt buộc tuân thủ giãn cách tối thiểu `8–12 tiếng` giữa 2 bài trên cùng 1 Fanpage.**
   - **LinkedIn / Cộng đồng Chuyên môn:** Góc nhìn chiến lược, đúc kết thực chiến hoặc con số nghiên cứu, tối đa 3 hashtag.
   - **Threads / Zalo OA / Telegram:** Tóm tắt cô đọng 1 thông điệp cốt lõi + lời kêu gọi hành động rõ ràng.

## 12. `report` — Xuất Báo cáo Tổng hợp SEO & GEO Cấp Điều Hành (`30-Day Executive Report`)
1. Kết hợp kết quả từ `audit`, `striking`, `refresh` và tiến độ xuất bản để tạo báo cáo súc tích gồm:
   - **Tóm tắt Điều hành (tối đa 5 dòng):** Hiện trạng tổng thể, điểm thắng lớn nhất, rủi ro kỹ thuật số 1 và 3 việc ưu tiên nhất tháng tới.
   - **Hiệu suất Tìm kiếm `[GSC]`:** Tổng Click, Hiển thị, CTR, Top 10 trang kéo traffic và Top cơ hội vị trí 4–20.
   - **Sức khỏe Kỹ thuật & GEO `[HTML] / [PageSpeed]`:** Điểm sức khỏe, trạng thái AI Bots, tiến độ xử lý lỗi kỳ trước.
   - **Kế hoạch Hành động 30 Ngày (`Tuần 1 → Tuần 4`):** Nêu rõ đầu việc, URL đích và kết quả định tính kỳ vọng (tuyệt đối không hứa hẹn cam kết thứ hạng ảo).
