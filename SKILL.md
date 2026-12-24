---
name: seo-image-prompt-suite
description: >-
  Hệ thống chuẩn SEO, nội dung tiếng Việt tự nhiên, E-commerce PDP/PLP, Programmatic
  & Local SEO, tái sử dụng đa kênh, hình ảnh đồng nhất phong cách, pipeline xuất bản
  đa kênh và kiểm thử SEO/CWV trên trình duyệt (v2.1). Kích hoạt khi: (1) làm web, dựng
  landing page, trang dịch vụ, giới thiệu, blog template hoặc tạo seed content thật thay
  Lorem ipsum (cần copy đúng Search Intent, <title>, <meta description>, og:image, JSON-LD
  và thẻ <img> chuẩn CWV LCP/CLS); (2) viết mô tả trang sản phẩm (PDP), trang danh mục (PLP)
  kèm schema Product/CollectionPage; (3) xây trang dịch vụ theo khu vực/ngành dọc (Programmatic
  & Local SEO) chống Thin Content/Doorway Pages; (4) lập dàn ý, viết bài SEO/GEO/E-E-A-T, khóa
  vai viết và hệ xưng hô chống văn AI tiếng Việt, quy hoạch slot ảnh (AI_IMAGE, DIAGRAM_CODE
  Mermaid, REAL_PHOTO_NEEDED) và sinh prompt ảnh khóa Visual Style DNA; (5) chuyển đổi 1 bài gốc
  sang Facebook, LinkedIn, Zalo, Email bản tin hoặc kịch bản video ngắn; (6) thiết kế pipeline
  4 prompt JSON (n8n/Make/API), HTML Allowlist Sanitizer, render Mermaid PNG và xuất nháp
  WordPress/WooCommerce, Shopify, Haravan, Google Docs hoặc .docx; (7) audit SEO, CWV và giọng
  văn tự nhiên cho web/bài viết cũ. Không dùng cho tác vụ thuần sửa lỗi backend/DB, hạ tầng/DevOps
  hay chỉnh CSS/JS không đụng tới nội dung, metadata SEO hoặc tài nguyên hình ảnh.
metadata:
  version: "2.1.0"
---

# SEO Image Prompt Suite (v2.1)

Skill dùng chung cho mọi workspace khi làm web có nội dung, viết copy E-commerce/pSEO, viết bài SEO kèm hình ảnh, chuyển đổi nội dung đa kênh, dựng pipeline tự động hóa hoặc kiểm thử SEO/CWV trên trình duyệt. Canonical JSON giữ `schema_version: "2.0"` để tương thích ngược; `repurposing_pack.json` dùng `schema_version: "2.1"`.

## 1. Bảng định tuyến 7 chế độ theo tác vụ

Chọn đúng chế độ khi nhận yêu cầu và chỉ mở các file `references/` tương ứng:

| Chế độ | Khi nào kích hoạt | Tài liệu đọc kèm | Quy trình bắt buộc |
|---|---|---|---|
| **A. `WEB_PAGE_CONTENT_SEO`** | Dựng website, landing page, trang dịch vụ/giới thiệu, blog template hoặc tạo seed data thật | `01`, `00` (Mục 4), `07` | Cấm `Lorem ipsum`; viết copy khớp Search Intent, Answer-first, khóa 1 `writer_persona` + `pronoun_system`. Đủ `<title>` (`<= 60`, trần `70`), `<meta name="description">` (`140–155`, trần `170`), slug sạch, `og:image` safe-zone, JSON-LD (escape `</` thành `<\/`), thẻ `<img>` đủ `width`/`height` nguyên dương (Hero `fetchpriority="high"`, cấm `loading="lazy"`; ảnh dưới fold `loading="lazy" decoding="async"`). Phối hợp `/ui-architect`, `cta-banner-block`, rồi chạy kiểm tra Chế độ G. |
| **B. `ECOM_PDP_PLP_COPY`** | Viết/dựng trang chi tiết sản phẩm (`PDP`) hoặc trang danh mục sản phẩm (`PLP`) cho WooCommerce/Shopify/Haravan | `05` (Phần 1), `01` | PDP có lợi ích 40–60 từ, khối `Phù hợp với ai / Chưa phù hợp khi nào`, bảng thông số có giải nghĩa, ảnh thật gắn `[REAL_PHOTO_NEEDED: ...]`, `Product` JSON-LD (**cấm bịa giá hay đánh giá**). PLP giữ `top_intro <= 90` từ trên lưới hàng, đặt `bottom_buying_guide` bên dưới kèm `CollectionPage`/`ItemList` JSON-LD. |
| **C. `PROGRAMMATIC_AND_LOCAL_SEO`** | Dựng nhiều trang dịch vụ theo khu vực/ngành dọc (`pseo_service`, `local_landing`) | `05` (Phần 2), `01` | Ép ngưỡng `>= 35%` nội dung biến thiên từ `>= 3` nhóm dữ liệu thật; gộp URL nếu không có khác biệt thực chất; khóa URL thiếu dữ liệu ở `hold_thin_content`. Chỉ dùng `LocalBusiness` khi có địa chỉ chi nhánh vật lý thật, ngược lại dùng `Service` + `areaServed`. |
| **D. `SEO_ARTICLE_AND_VISUALS`** | Viết bài SEO/GEO/E-E-A-T hoàn chỉnh (blog, pillar, so sánh, B2B guide, YMYL) kèm bộ ảnh/sơ đồ | `01`, `02` | Lập Input Brief (bổ sung `writer_persona`, `pronoun_system`; lấy mặc định theo `industry_preset` nếu trống). Chạy 4 pha của `02` (`STANDARD` dừng duyệt Pha 1; `AUTO_DRAFT` xuất trọn gói bản nháp + Self-Audit). Gọi `image-generator` nếu `DIRECT_GEN`; xuất Mermaid chuẩn cho `DIAGRAM_CODE` và `[REAL_PHOTO_NEEDED: ...]` cho ảnh thật. Cần giọng đặc thù ngoài 5 ngành thì đọc thêm `humanizer-tieng-viet`. |
| **E. `OMNICHANNEL_REPURPOSING`** | Tái sử dụng 1 bài viết gốc sang Facebook, LinkedIn, Zalo, Email bản tin hoặc kịch bản video ngắn | `06` | Chạy PROMPT 05 cô lập `<canonical_source_data>`, đổi nhịp viết thật theo từng nền tảng (không cắt dán blog), giữ nguyên sự thật/giới hạn `YMYL`/`Visual Style DNA`. Kiểm tra file `repurposing_pack.json` bằng `validate_canonical.py --repurposing`. |
| **F. `AUTOMATION_PIPELINE_CMS`** | Làm pipeline n8n/Make/API, backend tạo bài tự động, HTML sanitizer, render Mermaid PNG hoặc xuất đa kênh | `03`, `04` | Cô lập `<untrusted_input>` và payload trung gian; dùng `render_pipeline_helpers.py` chuyển Markdown sang HTML sạch qua `nh3` và render Mermaid PNG qua `mmdc`; dựng JSON-LD tất định; kiểm tra bằng `validate_canonical.py`; khóa `blocked_audit_fail` nếu `pass_for_draft == false`. Đồng bộ Google Docs/Drive thì phối hợp `gdocs`/`gdrive`. |
| **G. `BROWSER_AND_CONTENT_AUDIT`** | Audit trang/bài viết cũ hoặc kiểm thử SEO/CWV ngay sau khi code trang web | `00` (Mục 5), `01` (Mục 3), `07` | Chạy `audit_web_seo_cwv.py` cho HTML/thư mục build/URL local và chạy snippet JS DOM tại `07` trên Playwright / Chrome DevTools MCP để kiểm tra `naturalWidth`, ảnh trên fold bị `loading="lazy"`, JSON-LD và placeholder sót. |

## 2. Danh mục tài liệu tham chiếu (`references/`)

- [00-README-kien-truc-va-huong-dan.md](./references/00-README-kien-truc-va-huong-dan.md): kiến trúc 2 tầng, 9 nguyên tắc vận hành, bảng 12 tiêu chí Stress Test và ngưỡng Go/No-Go.
- [01-input-brief-va-presets.md](./references/01-input-brief-va-presets.md): Form Input Brief (YAML + JSON), 5 Industry Guardrail Presets, bộ quy tắc tiếng Việt tự nhiên & chống dấu hiệu AI, 6 Visual Style Presets (`AUTO`/`CUSTOM`), hằng số framing ảnh kép.
- [02-master-prompt-ai-chat.md](./references/02-master-prompt-ai-chat.md): Master Prompt 4 pha cho AI Chat/Agent.
- [03-automation-4-prompts-pipeline.md](./references/03-automation-4-prompts-pipeline.md): 4 Prompt JSON tách rời cho n8n/Make/API, XML delimiter, Canonical Assembly, retry/backoff và `idempotency_key`.
- [04-canonical-json-schema-va-adapters.md](./references/04-canonical-json-schema-va-adapters.md): JSON Schema Draft 2020-12 (`additionalProperties: false`), ví dụ 3 ảnh, Media Pipeline, HTML Allowlist Sanitizer và đặc tả 5 Export Adapters.
- [05-ecommerce-pdp-plp-va-programmatic-seo.md](./references/05-ecommerce-pdp-plp-va-programmatic-seo.md): Copy & Schema cho PDP, PLP, Programmatic SEO và Local/Service Landing Pages.
- [06-omnichannel-repurposing-pack.md](./references/06-omnichannel-repurposing-pack.md): PROMPT 05 chuyển đổi 1 bài gốc sang 5 kênh phân phối + JSON Schema `repurposing_pack.json` (v2.1).
- [07-browser-seo-cwv-gate-cho-web.md](./references/07-browser-seo-cwv-gate-cho-web.md): Bảng 10 tiêu chí Pass/Fail, hướng dẫn chạy `audit_web_seo_cwv.py` và snippet JS kiểm tra DOM trên trình duyệt.

## 3. Các bất biến v2.1 (áp dụng mọi chế độ)

1. **Không bịa số liệu, giá bán, đánh giá hay địa chỉ:** thiếu dữ kiện thì gắn `[CẦN XÁC MINH: ...]`. Ngành `YMYL` (`risk_level: "YMYL"`) chỉ xuất `draft` kèm `[TÁC GIẢ / CHUYÊN GIA KIỂM DUYỆT: ...]` và `[NGUỒN THAM KHẢO CHÍNH THỐNG: ...]`, cấm khẳng định tuyệt đối.
2. **Search Intent và mật độ thông tin thắng độ dài:** `serp_format_type` quyết định cấu trúc bài; `information_gain_elements[]` ánh xạ vào mục/bảng cụ thể. Từ khóa intent ngắn không bị ép nhồi theo `word_count_range`.
3. **Kỳ vọng thực tế về Structured Data:** `article_schema_jsonld` (`Article`/`BlogPosting`) phục vụ E-E-A-T (`jobTitle` chỉ điền khi `@type == "Person"`). Từ tháng 8/2023 Google giới hạn mạnh rich result `FAQPage` chủ yếu cho trang chính phủ và y tế uy tín; giữ `FAQPage` khi có FAQ hiển thị khớp 100%, đặt `null` nếu không có FAQ.
4. **Khóa giọng tiếng Việt tự nhiên & chống văn AI:** giữ 1 `pronoun_system` xuyên suốt (cấm trộn `bạn / mình / chúng ta / người dùng`). Cấm A1 (`"Không chỉ... mà còn..."`, `"Không phải X mà là Y"`), A4/A6 (dạo đầu, hỏi tu từ tự trả lời), A8 (`"Tóm lại"`, `"Nhìn chung"`), B1 (liệt kê 3 vế máy móc), B4 (lạm dụng `"Bên cạnh đó"`, `"Ngoài ra"`, `"Hơn thế nữa"`, `"Đồng thời"`), B6/B7 (gạch dài `—`, `"được... bởi"`), C1/C2/C3/C11/C12 (thổi phồng, tránh `"là"`/`"có"`, Hán Việt nặng), D1/D2/D5 (in đậm trang trí, tường gạch đầu dòng nhãn đậm, lặp tiêu đề H2/H3 ở câu đầu) và E3 (meta-text). Xen kẽ câu nhấn `6–10` từ với câu phân tích `20–28` từ.
5. **Khóa `Visual Style DNA` và framing ảnh kép:** mọi `AI_IMAGE` trong cùng bài/trang dùng chung 1 DNA. Trừ khi người dùng chọn `CUSTOM` ghi đè, luôn nối nguyên văn:
   - `GLOBAL_POSITIVE_CLEAN_FRAMING`: `clean text-free composition, unbranded surfaces, plain minimalist objects without labels, logos, or watermarks, natural proportions`
   - `GLOBAL_NEGATIVE_CONSTRAINTS`: `no text, no Vietnamese characters, no letters, no numbers, no typography, no watermark, no signature, no brand logos, no distorted hands, no extra fingers, no deformed faces, no blurry artifacts, no oversaturated neon AI glow`
6. **Trung thực với API Haravan:** endpoint, cơ chế upload ảnh và tên trường metafield SEO của Haravan chưa được kiểm chứng trực tiếp trong bộ tài liệu này; phải đối chiếu tài liệu Haravan Developer API của cửa hàng trước khi viết code Adapter.

## 4. 3 công cụ CLI đi kèm (`scripts/`)

```powershell
$SCRIPTS = "C:\Users\Admin\.gemini\config\skills\seo-image-prompt-suite\scripts"

# 1. Kiểm tra Canonical JSON v2.0 (dùng jsonschema Draft 2020-12 chính thức + domain rules) hoặc gói đa kênh v2.1
C:\Python314\python.exe "$SCRIPTS\validate_canonical.py" "<canonical.json>"
C:\Python314\python.exe "$SCRIPTS\validate_canonical.py" --repurposing "<repurposing_pack.json>"
C:\Python314\python.exe "$SCRIPTS\validate_canonical.py" --self-test

# 2. Kiểm tra SEO, JSON-LD, CWV <img> và copy hygiene cho file HTML / thư mục build / URL local
C:\Python314\python.exe "$SCRIPTS\audit_web_seo_cwv.py" "<file-or-dir-or-url>"
C:\Python314\python.exe "$SCRIPTS\audit_web_seo_cwv.py" --self-test

# 3. Chuyển Markdown -> HTML sạch bằng nh3, sanitize HTML và render Mermaid -> PNG bằng mmdc + Chrome
C:\Python314\python.exe "$SCRIPTS\render_pipeline_helpers.py" md-to-safe-html "<bai-viet.md>"
C:\Python314\python.exe "$SCRIPTS\render_pipeline_helpers.py" render-mermaid "<so-do.mmd>" "<so-do.png>"
C:\Python314\python.exe "$SCRIPTS\render_pipeline_helpers.py" --self-test
```
