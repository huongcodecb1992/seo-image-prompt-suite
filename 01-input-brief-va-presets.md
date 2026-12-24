# Form Input Brief & Thư Viện Presets Dùng Chung (v2.0)

Tài liệu này khóa cấu trúc đầu vào (`Input Brief`), 5 bộ quy tắc ngành (`Industry Guardrail Presets`), quy tắc viết tiếng Việt tự nhiên, 6 phong cách ảnh (`Visual Style Presets`), hằng số prompt ảnh và bộ enum/regex dùng chung cho cả Bản A (AI Chat) lẫn Bản B (Automation API). `schema_version` hiện hành: **`"2.0"`**.

## 1. Form Input Brief chuẩn hóa

### 1.1. Bản điền nhanh cho AI Chat (Markdown)

Sao chép khối dưới đây, điền thông tin rồi gửi kèm Master Prompt ở file `02-master-prompt-ai-chat.md`:

```yaml
# THÔNG TIN BẮT BUỘC
primary_keyword: ""           # Từ khóa chính mục tiêu
industry_preset: "IND_GENERAL" # IND_ECOM | IND_B2B | IND_YMYL | IND_LIFESTYLE | IND_GENERAL
mode: "STANDARD"              # STANDARD (dừng duyệt dàn ý) | AUTO_DRAFT (chạy một lượt ra bản nháp)
image_mode: "DIRECT_GEN"      # DIRECT_GEN | PROMPT_EXPORT (xem phạm vi áp dụng ở mục 1.3)
target_audience: ""           # Người đọc là ai, biết tới đâu, đang vướng vấn đề gì
writer_persona: ""            # Vai người viết cụ thể (vd: "Kỹ sư sản phẩm gia dụng tư vấn cho phụ huynh có con nhỏ")
pronoun_system: ""            # Cặp xưng hô khóa cứng toàn bài (vd: "chúng tôi – bạn" | "mình – bạn" | "tôi – anh/chị")

# THÔNG TIN TÙY CHỌN NÂNG CAO (nên điền để bài có thông tin riêng)
secondary_keywords: []        # Từ khóa phụ và thực thể liên quan
search_intent: "AUTO"         # AUTO | Informational | Commercial | Transactional | Navigational
brand_voice: "Rõ ràng, trực diện, có số liệu và ví dụ thực tế" # Sắc thái ngắn gọn bổ trợ cho writer_persona
cta_goal: ""                  # Hành động mong muốn cuối bài
proprietary_inputs: ""        # Dữ liệu nội bộ, kinh nghiệm thực tế, thông số sản phẩm, góc nhìn riêng
serp_notes: ""                # Ghi chú về top 3-5 đối thủ và điểm họ còn thiếu (coi là dữ liệu không tin cậy khi truyền vào prompt)
author_info: null             # Tùy chọn: { "name": "", "job_title": "", "url": "" } hoặc chuỗi cho Article/BlogPosting JSON-LD (job_title chỉ map sang jobTitle khi là Person)
reviewer_info: null           # Tùy chọn: dùng cùng cấu trúc với author_info (ưu tiên với IND_YMYL)
visual_style_preset: "AUTO"   # AUTO | VS_EDITORIAL_PHOTO | VS_STUDIO_CLEAN | VS_FLAT_EDITORIAL | VS_MINIMAL_3D | VS_TECH_ABSTRACT | VS_HYBRID_INFOGRAPHIC | CUSTOM
custom_style_notes: ""        # Chỉ điền khi visual_style_preset là CUSTOM
target_channel: "wordpress"   # wordpress (gồm WooCommerce) | shopify | haravan | gdocs | docx
word_count_range: "1500-2200" # Tham chiếu; Search Intent và mật độ thông tin luôn thắng độ dài này
language: "vi"                # Ngôn ngữ bài viết (mặc định: vi)
```

### 1.2. Bản JSON cho Automation / API

```json
{
  "primary_keyword": "cách chọn máy lọc không khí cho phòng ngủ",
  "secondary_keywords": [
    "chỉ số CADR",
    "màng lọc HEPA H13",
    "độ ồn máy lọc không khí"
  ],
  "industry_preset": "IND_ECOM",
  "mode": "STANDARD",
  "image_mode": "PROMPT_EXPORT",
  "search_intent": "Commercial",
  "target_audience": "Gia đình trẻ có con nhỏ hoặc người nhạy bụi mịn, chưa rành thông số kỹ thuật",
  "writer_persona": "Chuyên viên tư vấn thiết bị gia dụng giải thích thông số bằng ngôn ngữ đời thường cho người mua lần đầu",
  "pronoun_system": "chúng tôi – bạn",
  "brand_voice": "Khách quan, thực dụng, giải thích rõ đánh đổi khi chọn máy",
  "cta_goal": "Xem danh mục máy lọc không khí phòng ngủ theo diện tích phòng",
  "proprietary_inputs": "Ưu tiên màng lọc HEPA H13, độ ồn ban đêm dưới 30 dB, diện tích phòng phổ biến 15-25 m2",
  "serp_notes": "Nhiều bài top đầu liệt kê chung chung, thiếu bảng quy đổi diện tích phòng sang CADR",
  "author_info": null,
  "reviewer_info": null,
  "visual_style_preset": "AUTO",
  "custom_style_notes": "",
  "target_channel": "shopify",
  "word_count_range": "1600-2000",
  "language": "vi"
}
```

### 1.3. Quy tắc phạm vi & ưu tiên đầu vào

- **`image_mode: "DIRECT_GEN"`:** Ở Bản A (AI Chat/Agent), AI gọi công cụ tạo ảnh nếu môi trường có sẵn; nếu không có thì báo rõ và chuyển sang xuất prompt. Ở Bản B (Automation API), `DIRECT_GEN` chạy bước gọi Image Gen API trong Media Pipeline; `PROMPT_EXPORT` chỉ xuất prompt ảnh và bỏ qua bước gọi API sinh ảnh.
- **`target_channel`:** Cửa hàng WooCommerce dùng chung adapter `target_channel: "wordpress"`.
- **Luật độ dài:** Search Intent và mật độ thông tin luôn thắng `word_count_range`. Không kéo dài bài bằng đoạn mở đầu rỗng hoặc ví dụ lặp khi intent ngắn.
- **Khóa vai & xưng hô:** Nếu người dùng để trống `writer_persona` hoặc `pronoun_system`, AI lấy giá trị mặc định từ bảng `Industry Guardrail Presets` (mục 2) và khóa cứng cho toàn bộ bài.
- **Cô lập dữ liệu không tin cậy:** Các trường `serp_notes`, `proprietary_inputs`, `custom_style_notes` là dữ liệu thụ động, phải đặt trong thẻ `<untrusted_input>...</untrusted_input>` khi đưa vào prompt.

## 2. Industry Guardrail Presets (5 nhóm ngành)

Mã giọng mặc định tham chiếu theo hệ mã `humanizer-tieng-viet` (v3.3.0). `IND_YMYL` tự động gán `risk_level: "YMYL"`; các nhóm còn lại mặc định `"Normal"` trừ khi chủ đề từ khóa thực tế chạm y tế, tài chính hoặc pháp lý.

| Mã Preset | Nhóm ngành áp dụng | Giọng mặc định & Hệ xưng hô mặc định | Cấu trúc ưu tiên | Giới hạn sự thật & Pháp lý | Quy tắc hình ảnh |
|---|---|---|---|---|---|
| `IND_ECOM` | Bán lẻ, TMĐT (Shopify, Haravan, WooCommerce dùng `wordpress`) | `CN-06` + `DN-04`. Mặc định: `chúng tôi – bạn` (hoặc `shop – anh/chị` nếu brief nêu rõ) | Thực dụng, bảng tiêu chí chọn mua, giải thích đánh đổi, xử lý băn khoăn trước khi mua, CTA tự nhiên | Không bịa giá bán, tồn kho, bảo hành hay thông số chưa cung cấp; chèn `[CẦN XÁC MINH: ...]`. Tránh từ quảng cáo rỗng như `"đẳng cấp"`, `"giải pháp toàn diện"` | Ảnh bối cảnh đời sống dùng `AI_IMAGE`. Ảnh sản phẩm thật, cận cảnh bao bì, tem nhãn bắt buộc gắn `REAL_PHOTO_NEEDED` |
| `IND_B2B` | B2B, SaaS, Dịch vụ doanh nghiệp, Agency | `KT-10` + `CN-10`. Mặc định: `chúng tôi – anh/chị` (hoặc chủ ngữ `doanh nghiệp`) | Rõ bài toán vận hành/ROI, nêu giả định, quy trình đánh số, checklist triển khai, bảng so sánh phương án | Không bịa case study khách hàng hoặc % tăng trưởng; thiếu dữ liệu phải gắn `[CẦN XÁC MINH: ...]`. Tránh `"tối ưu toàn diện"`, `"đột phá"` | Ưu tiên `DIAGRAM_CODE` (Mermaid) cho luồng quy trình/kiến trúc; ảnh khái niệm/văn phòng dùng `AI_IMAGE`; ảnh giao diện phần mềm gắn `REAL_PHOTO_NEEDED` |
| `IND_YMYL` | Y tế, Sức khỏe, Dược, TPCN, Mỹ phẩm điều trị, Tài chính, Pháp lý | `CN-01` (nhánh b), `CN-02` hoặc `CN-03` tùy ngành. Mặc định: `bạn` hoặc `anh/chị` với chủ ngữ trung lập (`bài viết`, `nghiên cứu`); cấm xưng `mình` | Trung lập, nêu mức độ bằng chứng và giới hạn áp dụng, tách thông tin tham khảo với tư vấn chuyên môn | **Kiểm soát cao nhất (`risk_level: "YMYL"`):** cấm khẳng định tuyệt đối (`"chữa khỏi 100%"`, `"cam kết sinh lời"`, `"an toàn tuyệt đối"`). Luôn chèn `[TÁC GIẢ / CHUYÊN GIA KIỂM DUYỆT: ...]` và `[NGUỒN THAM KHẢO CHÍNH THỐNG: ...]`. Chỉ xuất `draft` | Hạn chế `AI_IMAGE` ở mô tả triệu chứng hoặc kết quả lâm sàng; ưu tiên `DIAGRAM_CODE` cho cơ chế/quy trình hoặc `REAL_PHOTO_NEEDED` |
| `IND_LIFESTYLE` | Blog kiến thức, Giáo dục, Du lịch, Ẩm thực, Đời sống | `DS-07` hoặc `CN-04`. Mặc định: `mình – bạn` hoặc `tôi – bạn` (khóa 1 cặp duy nhất) | Tự nhiên, chi tiết cụ thể, danh sách/mẹo thực hành ngắn gọn, không lên lớp | Không bịa địa chỉ, giờ mở cửa, giá vé hoặc trải nghiệm cá nhân giả tạo. Tránh `"điểm đến không thể bỏ qua"` và cảm xúc khai báo giả | Phù hợp với `AI_IMAGE` phong cách editorial; địa danh, món ăn đặc thù hoặc bằng chứng thực địa vẫn gắn `REAL_PHOTO_NEEDED` |
| `IND_GENERAL` | Đa ngành mặc định | `CN-04` + `KT-04`. Mặc định: `chúng tôi – bạn` hoặc chỉ gọi `bạn` (không tự chuyển sang `chúng ta`) | Trực diện, Answer-first, cân bằng giữa giải thích khái niệm và các bước áp dụng | Chống bịa số liệu, gắn `[CẦN XÁC MINH: ...]` khi thiếu dữ kiện | Kết hợp `AI_IMAGE` cho minh họa và `DIAGRAM_CODE` cho quy trình |

## 3. Bộ quy tắc viết tiếng Việt tự nhiên & chống dấu hiệu AI (dùng chung cho Bản A và Bản B)

Các quy tắc này là bắt buộc ở bước viết (`02` Pha 2, `03` Prompt 02) và bước kiểm toán (`02` Pha 4, `03` Prompt 04):

| Nhóm | Mã dấu hiệu | Quy tắc cấm / thay thế cụ thể |
|---|---|---|
| Dàn dựng (mạnh) | **A1** | Cấm `"Không chỉ... mà còn..."`, `"Không phải X mà là Y"` (kể cả dạng tách 2 câu). Nói thẳng vế chứa thông tin. |
| Dàn dựng (mạnh) | **A4 / A6** | Cấm màn dạo đầu (`"Hãy cùng khám phá..."`, `"Dưới đây là những điều bạn cần biết"`, `"Thành thật mà nói?"`) và câu hỏi tu từ tự trả lời. Vào thẳng câu khẳng định. |
| Dàn dựng (mạnh) | **A8** | Cấm kết bài bằng `"Tóm lại"`, `"Nhìn chung"`, `"Như vậy, qua những phân tích trên"` hoặc lời hô hào chung. Dừng ở hành động cụ thể hoặc ý mạnh nhất. |
| Nhịp câu | **B1** | Cấm liệt kê 3 tính từ hoặc 3 vế song song theo thói quen (`"nhanh chóng, hiệu quả và tiện lợi"`). Chỉ giữ vế mang thông tin riêng. |
| Nhịp câu | **B3** | Cấm câu dài đều hoặc ngắn đều tăm tắp. Trộn câu nhấn ngắn `6–10` từ với câu phân tích `20–28` từ; trong đoạn từ 4 câu trở lên, câu dài nhất nên gần gấp đôi câu ngắn nhất. |
| Liên kết | **B4** | Cấm lạm dụng từ nối đầu câu (`"Bên cạnh đó"`, `"Ngoài ra"`, `"Hơn thế nữa"`, `"Đồng thời"`, `"Qua đó"`, `"Từ đó"`). Nối ý bằng nội dung. |
| Dấu câu & Bị động | **B6 / B7** | Hạn chế gạch dài `—` giữa câu (dùng dấu phẩy, hai chấm, ngoặc đơn hoặc tách câu). Ưu tiên câu chủ động; tránh bị động dịch máy `"được... bởi"`. |
| Thổi phồng & Hán Việt | **C1 / C2 / C3 / C11 / C12** | Bỏ `"đóng vai trò then chốt/quan trọng"`, `"vô cùng/cực kỳ/hết sức"`, `"một cách + tính từ"`. Dùng `"là"`/`"có"` thay cho `"được xem là/sở hữu"`. Dùng động từ chính hoặc `"để"` thay cho `"tiến hành"`, `"thực hiện việc"`, `"nhằm mục đích"`. |
| Trình bày | **D1 / D2 / D5** | Hạn chế tối đa in đậm trang trí trong văn xuôi. Không dùng tường gạch đầu dòng nhãn đậm (`- **Ưu điểm:** ...`) thay cho đoạn văn có mạch (chỉ dùng list cho thông số, bước làm, checklist thật). Câu đầu dưới H2/H3 không lặp lại nguyên văn tiêu đề. |
| Meta-text & Xưng hô | **E3 / E4** | Cấm câu nói về chính bài viết (`"Bài viết dưới đây sẽ..."`, `"Bảng sau so sánh..."`). Khóa cứng `writer_persona` và `pronoun_system` xuyên suốt bài; cấm trộn `bạn / mình / chúng ta / người dùng`. |

## 4. Thư viện Visual Style Presets (6 phong cách + AUTO + CUSTOM)

### 3 nhánh xử lý `visual_style_preset`

1. **`AUTO`:** Strategist chọn duy nhất 1 preset phù hợp theo bảng ánh xạ dưới đây và khóa `visual_style_dna`:
   - `IND_ECOM` / `IND_LIFESTYLE` -> `VS_EDITORIAL_PHOTO` (hoặc `VS_STUDIO_CLEAN` khi tập trung bố cục sản phẩm tối giản)
   - `IND_B2B` -> `VS_MINIMAL_3D` hoặc `VS_FLAT_EDITORIAL` (ưu tiên kèm `DIAGRAM_CODE`)
   - `IND_YMYL` -> `VS_HYBRID_INFOGRAPHIC` hoặc `VS_EDITORIAL_PHOTO` ánh sáng tự nhiên trung tính
   - `IND_GENERAL` -> `VS_EDITORIAL_PHOTO`
2. **Preset chỉ định (`VS_*`):** Dùng đúng mô tả Style DNA của mã đã chọn.
3. **`CUSTOM`:** Dựa trên `custom_style_notes` để viết `visual_style_dna`. Chỉ nhánh `CUSTOM` mới được ghi đè ràng buộc bề mặt sạch chữ khi người dùng chủ động yêu cầu hiển thị text trong ảnh.

Mọi nhánh không phải `CUSTOM` ghi đè đều phải nối chuỗi `GLOBAL_POSITIVE_CLEAN_FRAMING` (mục 5) vào cuối `visual_style_dna` và từng `positive_prompt_en`.

### Bảng 6 Visual Style Presets

| Mã Preset | Tên phong cách | Mô tả Style DNA tiếng Anh | Phù hợp với |
|---|---|---|---|
| `VS_EDITORIAL_PHOTO` | Editorial Photography | `Natural editorial lifestyle photography, soft daylight, candid realistic framing, 35mm lens depth of field, authentic textures, muted natural color palette, high realism` | Blog kiến thức, gia đình, du lịch, F&B, bài review đời sống |
| `VS_STUDIO_CLEAN` | Clean Studio Concept | `Minimalist studio still-life photography, clean neutral backdrop, soft diffused key light, crisp shadows, contemporary commercial aesthetic, balanced negative space` | Bán lẻ, làm đẹp, gia dụng cần ảnh concept gọn sạch |
| `VS_FLAT_EDITORIAL` | Modern Flat Illustration | `Modern editorial flat vector illustration, clean geometric shapes, subtle paper grain texture, cohesive 3-color brand palette, balanced composition, clean background` | Hướng dẫn, giáo dục, marketing, SaaS thân thiện |
| `VS_MINIMAL_3D` | Minimalist 3D Render | `Minimalist isometric 3D render, matte clay and frosted glass materials, soft studio global illumination, pastel neutral background, clean modern tech aesthetic` | Công nghệ, SaaS, tài chính số, khái niệm trừu tượng |
| `VS_TECH_ABSTRACT` | Tech & Data Abstract | `Sleek abstract geometric data visualization art, dark navy and cyan subtle gradients, clean light lines, ultra-modern enterprise technology aesthetic, high contrast` | AI, bảo mật, cloud, phân tích dữ liệu, chuyển đổi số |
| `VS_HYBRID_INFOGRAPHIC` | Hybrid Visual + Diagram | Ảnh AI chỉ minh họa khái niệm sạch chữ (`Clean minimal editorial illustration on light neutral background, plenty of negative space`), sơ đồ có chữ tách ra `DIAGRAM_CODE` (Mermaid) | YMYL, quy trình nhiều bước, so sánh kỹ thuật |

## 5. Hằng số framing prompt ảnh chuẩn (Affirmative + Negative)

Các mô hình tạo ảnh đời mới (GPT-Image-1, Imagen 3, Flux) thường bỏ qua hoặc không hỗ trợ tham số `negative_prompt` riêng. Vì vậy, mọi prompt `AI_IMAGE` bắt buộc kết hợp **mô tả khẳng định bề mặt sạch** ngay trong `positive_prompt_en` và giữ chuỗi `negative_prompt_en` cho các mô hình có hỗ trợ (SDXL, các wrapper Flux, Midjourney `--no`).

### `GLOBAL_POSITIVE_CLEAN_FRAMING` (bắt buộc chép nguyên văn vào `02`, `03`, `04`)

```text
clean text-free composition, unbranded surfaces, plain minimalist objects without labels, logos, or watermarks, natural proportions
```

### `GLOBAL_NEGATIVE_CONSTRAINTS` (bắt buộc chép nguyên văn vào `02`, `03`, `04`)

```text
no text, no Vietnamese characters, no letters, no numbers, no typography, no watermark, no signature, no brand logos, no distorted hands, no extra fingers, no deformed faces, no blurry artifacts, no oversaturated neon AI glow
```

## 6. Bảng hằng số Enum, Regex & Placeholder dùng chung (v2.0)

| Khóa / Token | Giá trị chuẩn khóa cứng |
|---|---|
| `schema_version` | `"2.0"` |
| `risk_level` | `"Normal" \| "YMYL"` |
| `aspect_ratio` | `"16:9" \| "4:3" \| "1:1"` |
| `asset_type` | `"AI_IMAGE" \| "DIAGRAM_CODE" \| "REAL_PHOTO_NEEDED"` |
| `serp_format_type` | `"guide" \| "comparison" \| "listicle" \| "troubleshooting" \| "checklist"` |
| `check_status` (mọi `*_check.status`) | `"pass" \| "warning" \| "fail"` |
| `publishing_state.status` | `"ready_for_media" \| "ready_for_export" \| "exported_draft" \| "blocked_audit_fail"` |
| Regex `url_slug` | `^[a-z0-9]+(?:-[a-z0-9]+)*$` |
| Regex `slot_id` | `^IMG_[0-9]{2,}$` |
| Regex `filename_slug` | `^[a-z0-9]+(?:-[a-z0-9]+)*\.(webp\|png\|jpg\|jpeg)$` |
| Thiếu dữ kiện | `[CẦN XÁC MINH: ...]` |
| YMYL tác giả / kiểm duyệt | `[TÁC GIẢ / CHUYÊN GIA KIỂM DUYỆT: ...]` |
| YMYL nguồn tham khảo | `[NGUỒN THAM KHẢO CHÍNH THỐNG: ...]` |
| Ảnh thật trong bản nháp | `[REAL_PHOTO_NEEDED: ...]` |
