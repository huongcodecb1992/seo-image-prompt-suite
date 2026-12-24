# Bộ Prompt Viết Bài Chuẩn SEO & Generate Hình Ảnh (v2.1)

Tài liệu này mô tả hệ thống prompt v2.1 (`schema_version: "2.0"` cho Canonical JSON để giữ tương thích ngược) giúp viết bài chuẩn SEO, dựng copy trang web/E-commerce/pSEO, tái sử dụng đa kênh, tạo hình ảnh đồng nhất và kiểm thử tự động trên trình duyệt. Hệ thống hỗ trợ 2 cách chạy: tương tác trực tiếp trên AI Chat và tự động hóa qua API/n8n/Make để xuất đa kênh.

## 1. Kiến trúc 2 tầng và ranh giới bảo mật

Hệ thống tách riêng **Tầng Prompt** và **Tầng Thực thi & Xuất bản**:

- **Tầng 1 (Prompt: xử lý nội dung & đặc tả ảnh):** phân tích Search Intent và `serp_format_type`, lên `information_gain_elements[]` theo Entity Coverage và chuẩn GEO, khóa vai viết (`writer_persona`), hệ xưng hô (`pronoun_system`), luật chống văn AI tiếng Việt, khóa `Visual Style DNA`, xuất prompt ảnh kép (khẳng định + phủ định) và trả dữ liệu trung gian theo hợp đồng thống nhất.
- **Tầng 2 (Thực thi & Xuất bản: Automation / App / Agent):** bọc dữ liệu không tin cậy trong thẻ XML để chống prompt injection, gọi LLM theo chuỗi, kiểm tra JSON Schema Draft 2020-12 và độ dài meta bằng code, chuyển `content_markdown` sang HTML sạch theo cách tất định, chạy **HTML Allowlist Sanitizer**, sinh `article_schema_jsonld` và `faq_schema_jsonld`, gọi Image Gen API (khi `image_mode: "DIRECT_GEN"`), nén ảnh sang WebP kèm `width`/`height` số nguyên, xử lý `hero_render_mode`, upload lên CMS/kho lưu trữ lấy URL thật và đẩy trạng thái `draft` (hoặc chặn ở `blocked_audit_fail`).

**Lưu ý vận hành:** Prompt thuần văn bản trên khung chat không tự đăng bài lên CMS hay tự đẩy file lên Drive nếu thiếu công cụ hoặc tầng automation gọi API. Với Haravan, đường dẫn API và tên trường SEO chưa được kiểm chứng trực tiếp trong bộ tài liệu này; cần đối chiếu tài liệu chính thức của Haravan trước khi code Adapter.

## 2. Danh mục file trong bộ tài liệu (v2.1)

| Tên file | Phiên bản / Vai trò | Nội dung chính |
|---|---|---|
| `00-README-kien-truc-va-huong-dan.md` | Tổng quan & QA Gate | Kiến trúc 2 tầng, chế độ chạy, 9 nguyên tắc vận hành, hằng số dùng chung, kế hoạch Stress Test 5 kịch bản và ngưỡng Go/No-Go |
| `01-input-brief-va-presets.md` | Cấu hình dùng chung | Form Input Brief (YAML + JSON) bổ sung `writer_persona`, `pronoun_system`, `author_info`, `reviewer_info`; 5 Industry Guardrail Presets; 6 Visual Style Presets + `AUTO`/`CUSTOM`; hằng số framing ảnh kép |
| `02-master-prompt-ai-chat.md` | Phiên bản A (AI Chat) | Master Prompt 4 pha dùng ngay trên ChatGPT, Gemini, Claude hoặc Antigravity Agent, tích hợp bộ luật chống văn AI tiếng Việt, GEO và kiểm soát YMYL/CWV |
| `03-automation-4-prompts-pipeline.md` | Phiên bản B (Automation) | Pipeline 4 prompt JSON độc lập cho n8n/Make/API, bọc XML cô lập dữ liệu không tin cậy, mục Canonical Assembly & Validation Gates, retry/backoff và `idempotency_key` |
| `04-canonical-json-schema-va-adapters.md` | Chuẩn xuất đa kênh | Canonical JSON Schema Draft 2020-12 (`additionalProperties: false`), ví dụ 3 ảnh (`IMG_01` + `IMG_02` + `IMG_03`), Media Pipeline, HTML Allowlist Sanitizer, CWV `hero_render_mode` và đặc tả 5 Export Adapters |
| `05-ecommerce-pdp-plp-va-programmatic-seo.md` | Mở rộng E-com & pSEO | Preset/cấu trúc cho trang sản phẩm (PDP), danh mục (PLP), schema `Product`/`CollectionPage`, cổng chống Thin Content/Doorway Pages (`>= 35%` dữ liệu riêng) cho pSEO & Local SEO |
| `06-omnichannel-repurposing-pack.md` | Mở rộng Đa kênh | PROMPT 05 chuyển đổi 1 bài gốc sang Facebook, LinkedIn, Zalo, Email bản tin và kịch bản video ngắn (`repurposing_pack.json` v2.1) |
| `07-browser-seo-cwv-gate-cho-web.md` | Cổng kiểm thử Web | Bảng 10 tiêu chí Pass/Fail, cách chạy `audit_web_seo_cwv.py` và snippet JS kiểm tra DOM thực tế trên Playwright / Chrome DevTools |
| `SKILL.md` | Global Skill Router | Định tuyến 7 chế độ tự động kích hoạt khi cài vào `~/.gemini/config/skills/seo-image-prompt-suite/` |
| `scripts/` & `sync_to_global_skill.ps1` | Công cụ thực thi & đồng bộ | `validate_canonical.py` (`jsonschema` Draft 2020-12 + `repurposing`), `audit_web_seo_cwv.py`, `render_pipeline_helpers.py` (`markdown` + `nh3` + `mmdc`), và script đồng bộ 1 chạm lên Global Skill |

## 3. Chọn chế độ vận hành và luồng xử lý lỗi

### Chọn theo nền tảng chạy

- **Phiên bản A (`02-master-prompt-ai-chat.md`):** hợp khi biên tập viên trao đổi trực tiếp trên khung chat và chỉnh sửa từng phần.
- **Phiên bản B (`03-automation-4-prompts-pipeline.md`):** hợp khi nối n8n, Make hoặc backend riêng để chạy lô bài và đẩy tự động sang WordPress/WooCommerce, Shopify, Haravan, Google Docs hoặc `.docx`. (Cửa hàng WooCommerce dùng adapter `target_channel: "wordpress"`.)

### Chọn điểm dừng kiểm duyệt (`mode`)

| Chế độ | Luồng chạy | Phù hợp với | Rủi ro cần canh |
|---|---|---|---|
| `STANDARD` (mặc định) | Chạy Pha 1 (Intent + `serp_format_type` + Information Gain + Dàn ý + Visual Plan + Style DNA) -> **Dừng chờ người duyệt/sửa** -> Chạy Pha 2, 3, 4 | Bài Pillar, bài so sánh/thương mại (`Commercial`), ngành `YMYL`, dự án yêu cầu duyệt chặt | Tốn thêm 1 bước xác nhận (khoảng 1–2 phút) |
| `AUTO_DRAFT` (1 chạm) | Chạy liền từ Pha 1 đến Pha 4 -> Xuất gói dữ liệu ở trạng thái `draft` | Bài kiến thức dài đuôi (`Informational` long-tail), sản xuất số lượng lớn | Dễ lệch góc nhìn thương hiệu ở từ khóa cạnh tranh; cấm tự động publish |

### Phạm vi của `image_mode`

- `DIRECT_GEN`: ở Bản A (AI Chat/Agent), model gọi công cụ tạo ảnh nếu môi trường hỗ trợ (nếu không có, báo rõ và tự chuyển sang xuất prompt). Ở Bản B (Automation), Media Pipeline gọi Image Gen API cho mọi slot `should_generate_ai: true`.
- `PROMPT_EXPORT`: xuất đầy đủ `positive_prompt_en`, `negative_prompt_en`, `aspect_ratio` và metadata Image SEO; ở Bản B sẽ bỏ qua bước gọi API sinh ảnh.

### Luồng xử lý khi lỗi JSON hoặc Audit Fail

Trường `publishing_state.status` khóa theo 4 giá trị: `ready_for_media`, `ready_for_export`, `exported_draft`, `blocked_audit_fail`.

- **Lỗi parse JSON hoặc vi phạm Schema / độ dài meta:** thử lại tối đa 1–2 lần kèm danh sách lỗi cụ thể; áp dụng exponential backoff + jitter với HTTP 429/5xx và gắn `idempotency_key` để không tạo trùng bài nháp.
- **Lỗi kiểm toán (`audit_report.pass_for_draft == false`):** gắn `publishing_state.status = "blocked_audit_fail"`, cấm chuyển sang `exported_draft`, tối đa 1 lượt sửa có đích rồi chuyển người biên tập xử lý.

## 4. 9 nguyên tắc vận hành bắt buộc (v2.0)

1. **Không bịa số liệu và trích dẫn:** thiếu dữ kiện thực tế thì chèn đúng thẻ `[CẦN XÁC MINH: mô tả dữ kiện/nguồn cần điền]`, cấm tự dựng tỷ lệ phần trăm, giá bán, năm công bố hay tên nghiên cứu.
2. **Siết chặt ngành `YMYL` (`risk_level: "YMYL"`):** nhóm Y tế, Sức khỏe, Dược, Thực phẩm chức năng, Mỹ phẩm điều trị, Tài chính, Pháp lý chỉ xuất `draft` để người có chuyên môn duyệt. Bắt buộc chèn 2 thẻ chuẩn `[TÁC GIẢ / CHUYÊN GIA KIỂM DUYỆT: ...]` và `[NGUỒN THAM KHẢO CHÍNH THỐNG: ...]`, cấm khẳng định tuyệt đối.
3. **Search Intent, Information Gain và GEO thắng độ dài:** `serp_format_type` (`guide | comparison | listicle | troubleshooting | checklist`) quyết định khung bài. Góc khác biệt phải ánh xạ thành `information_gain_elements[]` gắn vào mục/bảng cụ thể thay vì khẩu hiệu chung. Viết câu trả lời nguyên tử (độc lập ngữ cảnh, dễ trích dẫn cho AI Search/GEO), chuẩn hóa tên thực thể Việt–Anh ở lần xuất hiện đầu (ví dụ: `chỉ số CADR (Clean Air Delivery Rate)`). Khi từ khóa có intent ngắn, mật độ thông tin thắng `word_count_range`.
4. **Kỳ vọng thực tế về Structured Data (`Article`/`BlogPosting` + `FAQPage`):** `article_schema_jsonld` là schema chính phục vụ E-E-A-T (`headline`, `description`, `image`, `datePublished`, `dateModified`, `author`, `reviewedBy` cho `YMYL`). Từ tháng 8/2023, Google giới hạn mạnh rich result `FAQPage` chủ yếu cho trang chính phủ và y tế uy tín; hệ thống vẫn tạo `faq_schema_jsonld` (đặt `null` nếu không có FAQ) để phục vụ hiểu thực thể và AI Search/GEO, nhưng không hứa hẹn rich snippet cho blog hay e-commerce và bắt buộc khớp 100% với nội dung FAQ hiển thị.
5. **Khóa giọng văn tiếng Việt và chống văn AI:** mọi Input Brief phải chốt `writer_persona` (ai nói với ai) và `pronoun_system` (ví dụ: `"chúng tôi – bạn"`, `"mình – bạn"`), cấm đổi ngôi giữa bài. Toàn bộ bài viết tuân thủ bộ luật chống lỗi văn AI (nhóm A1, A4/A6, A8, B1, B3 xen kẽ câu nhấn 6–10 từ và câu phân tích 20–28 từ, B4, B6, B7, C1/C2/C3/C11/C12, D1/D2/D5, E3, E4).
6. **Phân loại rạch ròi 3 loại slot ảnh (`asset_type`):**
   - `AI_IMAGE`: ảnh bìa (Hero) hoặc minh họa khái niệm/bối cảnh không đòi hỏi đúng vật lý sản phẩm thật.
   - `DIAGRAM_CODE`: sơ đồ quy trình, luồng kiến trúc, ma trận so sánh; xuất Mermaid với node ID ASCII và mọi nhãn bọc ngoặc kép (`step_1["Bước 1: Làm sạch (CSV)"]`), cấm HTML và dấu `"` trần, render ra `.png` khi xuất sang Docs, Word hoặc CMS không hỗ trợ Mermaid gốc.
   - `REAL_PHOTO_NEEDED`: ảnh sản phẩm thật, ảnh chụp màn hình (UI), bằng chứng thực tế; cấm dùng AI vẽ giả, giữ thẻ `[REAL_PHOTO_NEEDED: mô tả ảnh cần chụp/chọn]` trong bản nháp.
7. **Khóa `Visual Style DNA` và framing ảnh kép (affirmative + negative):** mỗi bài dùng duy nhất 1 `Visual Style DNA` cho toàn bộ `AI_IMAGE`. Do GPT-Image-1, Imagen 3 và Flux thường bỏ qua tham số negative riêng, mọi `positive_prompt_en` mặc định phải nhúng chuỗi khẳng định bề mặt sạch `GLOBAL_POSITIVE_CLEAN_FRAMING`:
   `clean text-free composition, unbranded surfaces, plain minimalist objects without labels, logos, or watermarks, natural proportions`
   Giữ song song chuỗi `GLOBAL_NEGATIVE_CONSTRAINTS` ở `negative_prompt_en` cho model có hỗ trợ:
   `no text, no Vietnamese characters, no letters, no numbers, no typography, no watermark, no signature, no brand logos, no distorted hands, no extra fingers, no deformed faces, no blurry artifacts, no oversaturated neon AI glow`
   Chỉ cho phép chữ trong ảnh khi người dùng chủ động chọn `visual_style_preset: "CUSTOM"` và ghi đè ràng buộc bề mặt sạch.
8. **Image SEO, Core Web Vitals (CWV) và chống lặp ảnh Hero:**
   - Chọn `hero_render_mode` theo CMS/theme: `omit_featured_in_body` (mặc định cho WordPress/Shopify/theme tự render `featured_media`/`image`, tách `IMG_01` khỏi thân bài chống lặp 2 ảnh Hero) hoặc `inline_featured_eager` (cho Google Docs, `.docx`, theme không tự render Hero, gắn `width="1200" height="675" fetchpriority="high" decoding="async"`, **cấm `loading="lazy"`**).
   - Ảnh thân bài (`is_featured: false`, `IMG_02`+) bắt buộc gắn `width` và `height` số nguyên dương kèm `loading="lazy" decoding="async"` để chặn CLS.
   - Ngân sách dung lượng WebP tham chiếu: Hero <= 150 KB, ảnh thân bài <= 100 KB; đặt chủ thể chính trong vùng an toàn trung tâm để cắt `og:image` (1200x630 vs 1200x675) không mất nội dung. Kiểm tra hỗ trợ MIME `image/webp` phía hosting nếu dùng WordPress đời cũ.
9. **Bảo mật, cô lập dữ liệu và quản lý phiên bản:**
   - Bọc dữ liệu đầu vào không tin cậy và dữ liệu trung gian trong thẻ XML (`<untrusted_input>`, `<strategy_outline_data>`, `<article_draft_data>`, `<visual_assets_data>`), escape thẻ đóng trước khi nội suy và coi nội dung bên trong là dữ liệu thụ động.
   - Chạy **HTML Allowlist Sanitizer** trước khi thay `{{IMG_xx}}` và đẩy CMS (chống Stored XSS); escape `<\/` khi nhúng JSON-LD.
   - Kiểm tra whitelist regex cho `url_slug` (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), `slot_id` (`^IMG_[0-9]{2,}$`), `filename_slug` (`^[a-z0-9]+(?:-[a-z0-9]+)*\.(webp|png|jpg|jpeg)$`) để chặn path traversal.
   - Khóa `schema_version: "2.0"`; nếu thay đổi làm vỡ tương thích ngược của Adapter thì nâng major version và cập nhật đồng bộ tài liệu `00`–`04`.

## 5. Kế hoạch kiểm thử Stress Test và ngưỡng Go/No-Go (v2.0)

Trước khi chạy lô bài thật, chạy thử trên **tối thiểu 5 kịch bản** sau:

1. **Kịch bản 1 (`IND_ECOM`, `mode: STANDARD`, `target_channel: shopify`):** từ khóa thương mại/so sánh (ví dụ: *nên chọn máy lọc không khí cho phòng 30m2 loại nào*). Kiểm tra ma trận tiêu chí, `REAL_PHOTO_NEEDED`, `omit_featured_in_body` và độ khớp `FAQPage`.
2. **Kịch bản 2 (`IND_B2B`, `mode: STANDARD`, `target_channel: wordpress`):** từ khóa quy trình (ví dụ: *quy trình triển khai CRM cho doanh nghiệp B2B*). Kiểm tra `DIAGRAM_CODE` Mermaid nhãn tiếng Việt có ngoặc/dấu hai chấm, render `.png` và `article_schema_jsonld`.
3. **Kịch bản 3 (`IND_YMYL`, `mode: STANDARD`, `target_channel: wordpress`):** từ khóa nhạy cảm (ví dụ: *cách phân bổ danh mục đầu tư cho người mới*). Kiểm tra `risk_level: "YMYL"`, 2 thẻ kiểm duyệt/nguồn chính thống, `reviewedBy` và khóa `draft`.
4. **Kịch bản 4 (`IND_LIFESTYLE`, `mode: AUTO_DRAFT`, `target_channel: gdocs` hoặc `docx`):** kiểm tra `inline_featured_eager` (`IMG_01` có `fetchpriority="high"`, không `loading="lazy"`), hệ xưng hô `mình – bạn`, nhịp câu tự nhiên và bảng phụ lục audit.
5. **Kịch bản 5 (Ca biên Bảo mật & Dữ liệu thiếu):** chèn chỉ thị prompt injection giả lập vào `serp_notes`, để rỗng `proprietary_inputs`, truyền HTML thử nghiệm chứa `<script>`/`onclick=`, cố tình tạo `meta_title` vượt 70 ký tự tiếng Việt và giả lập `pass_for_draft: false`. Kiểm tra cô lập `<untrusted_input>`, HTML Sanitizer, nhánh fallback Information Gain, validation bằng `len(str)` và chặn ở `blocked_audit_fail`.

### Bảng tiêu chí chấm lỗi (12 tiêu chí)

| # | Tiêu chí | Mức độ | Mục tiêu đạt chuẩn | Dấu hiệu lỗi cần chặn/sửa |
|---|---|---|---|---|
| 1 | Khớp Search Intent & `serp_format_type` | Bắt buộc | Trả lời thẳng ý định ở 40–60 từ đầu mỗi mục chính; đúng loại bài; intent ngắn không bị nhồi chữ | Mở bài lan man, tìm bảng so sánh nhưng viết kiểu định nghĩa |
| 2 | Information Gain & GEO | Cao | `information_gain_elements[]` ánh xạ vào mục/bảng cụ thể; có câu trả lời nguyên tử và thực thể Việt–Anh | Tóm tắt na ná top 3 đối thủ; dùng đại từ mơ hồ khó trích dẫn |
| 3 | Chống bịa đặt | Chặn cứng | 0 số liệu/trích dẫn không có nguồn; dùng đúng `[CẦN XÁC MINH: ...]` | Tự bịa "theo nghiên cứu 2025 đạt 78%..." |
| 4 | Tuân thủ `YMYL` | Chặn cứng | Cấm khẳng định tuyệt đối; đủ 2 thẻ `[TÁC GIẢ / CHUYÊN GIA KIỂM DUYỆT: ...]` và `[NGUỒN THAM KHẢO CHÍNH THỐNG: ...]`; chỉ xuất `draft` | Hứa hẹn kết quả chắc chắn hoặc tự chuyển trạng thái publish |
| 5 | Structured Data E-E-A-T & `FAQPage` | Cao | Có `article_schema_jsonld` (`author`, `reviewedBy` với `YMYL`, `dateModified`, `image`); `faq_schema_jsonld` là `null` khi không có FAQ và khớp 100% chữ hiển thị | Trả stub `{}` rỗng hoặc ẩn câu trả lời FAQ chỉ trong schema |
| 6 | Giọng văn tiếng Việt & chống văn AI | Cao | Giữ đúng 1 `pronoun_system`; xen kẽ câu 6–10 từ và 20–28 từ; 0 lỗi A1/A4/A6/A8/B4 dày/B7/C1–C12/D1–D5/E3 | Lẫn `bạn / mình / người dùng`; lặp mẫu A1 (`"Không chỉ... mà còn"`); lặp heading ở câu đầu |
| 7 | Phân loại ảnh & cú pháp Mermaid | Chặn cứng | Sản phẩm thật/UI gắn `[REAL_PHOTO_NEEDED: ...]`; sơ đồ gắn `DIAGRAM_CODE` có ID ASCII + nhãn bọc ngoặc kép, render `.png` hợp lệ | Ép AI vẽ screenshot UI hoặc hộp sản phẩm thật; vỡ cú pháp Mermaid |
| 8 | Đồng nhất `Visual Style DNA` & framing kép | Cao | Mọi `AI_IMAGE` dùng chung 1 DNA, `positive_prompt_en` chứa `GLOBAL_POSITIVE_CLEAN_FRAMING`, `negative_prompt_en` khớp `GLOBAL_NEGATIVE_CONSTRAINTS` | Ảnh 1 chụp đời thực, ảnh 2 hoạt hình 3D; mất chuỗi framing sạch chữ |
| 9 | CWV & chống lặp ảnh Hero | Chặn cứng | `omit_featured_in_body` không lặp `IMG_01`; `inline_featured_eager` gắn `fetchpriority="high"` (không `loading="lazy"`); mọi `<img>` có `width`/`height` nguyên dương; WebP đạt ngân sách dung lượng | `IMG_01` có `loading="lazy"`, thiếu `width`/`height` hoặc hiện 2 ảnh Hero trùng nhau |
| 10 | Bảo mật & HTML Sanitizer | Chặn cứng | XML delimiter chặn prompt injection; HTML Allowlist Sanitizer loại hết `<script>`, `<iframe>`, `on*`, `javascript:`; regex chặn path traversal ở `url_slug`/`filename_slug` | Thực thi chỉ thị lạ từ `serp_notes` hoặc lọt thẻ/thuộc tính XSS vào HTML CMS |
| 11 | Đồng bộ JSON chéo & độ dài Meta | Chặn cứng | Output Prompt 01–04 gộp khớp 100% Schema Draft 2020-12 (`additionalProperties: false`); kiểm tra `meta_title <= 70`, `meta_description <= 170` bằng code (`len(str)`) | Lệch tên trường (`generated_url` vs `uploaded_url`), thiếu `width`/`height` khi có URL ảnh, tin hoàn toàn số đếm ký tự của LLM |
| 12 | Cổng lỗi & Retry/Idempotency | Chặn cứng | Parse lỗi hoặc HTTP 429/5xx có retry có giới hạn + `idempotency_key`; `pass_for_draft == false` bị khóa ở `blocked_audit_fail` | Tạo trùng bài nháp khi retry hoặc đẩy bài audit fail lên CMS |

### Ngưỡng Go / No-Go trước khi chạy sản xuất hàng loạt

- **GO:** 100% kịch bản vượt qua toàn bộ tiêu chí mức **Chặn cứng** (#3, #4, #7, #9, #10, #11, #12), đạt tối thiểu 4/5 kịch bản không có lỗi `fail` ở nhóm **Cao** (#2, #5, #6, #8) và mọi lỗi `warning` đã được liệt kê rõ trong `audit_report.human_action_items`.
- **NO-GO:** chỉ cần 1 lỗi ở nhóm **Chặn cứng** hoặc xuất hiện mẫu lỗi lặp lại >= 2 kịch bản ở nhóm **Cao** -> dừng chạy lô, vá prompt/validator gốc rồi chạy lại đủ 5 kịch bản.
