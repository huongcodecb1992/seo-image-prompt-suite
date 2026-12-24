# Mở Rộng E-commerce (PDP / PLP) & Programmatic / Local SEO (v2.1)

Tài liệu này mở rộng bộ `seo-image-prompt-suite` (`schema_version: "2.0"`) cho hai nhóm trang tạo doanh thu trực tiếp: trang chi tiết/danh mục sản phẩm bán lẻ (`PDP`, `PLP`) và cụm trang dịch vụ theo khu vực/ngành dọc (`pSEO`, `Local Landing`). Toàn bộ nội dung vẫn tuân thủ quy tắc chống bịa đặt, bộ luật tiếng Việt tự nhiên (A–E tại `01`), framing ảnh kép và chuẩn Core Web Vitals (CWV) của bộ gốc.

## Phần 1. E-commerce Product & Category Copy (PDP / PLP)

Áp dụng khi `industry_preset: "IND_ECOM"` và dựng web hoặc viết nội dung bán hàng cho WordPress/WooCommerce (`target_channel: "wordpress"`), Shopify hoặc Haravan.

### 1.1. Input Brief mở rộng cho PDP và PLP

#### Mẫu YAML cho trang chi tiết sản phẩm (`page_type: "pdp"`)

```yaml
page_type: "pdp"               # pdp | plp
primary_keyword: ""            # Tên dòng sản phẩm + model/nhu cầu chính
target_audience: ""            # Người mua, bối cảnh dùng, rào cản thường gặp
writer_persona: "Chuyên viên kỹ thuật giải thích thông số dễ hiểu cho người mua lần đầu"
pronoun_system: "chúng tôi – bạn"
brand_voice: "Thực dụng, rõ đánh đổi, không thổi phồng"

# DỮ LIỆU THẬT BẮT BUỘC (thiếu thì chèn [CẦN XÁC MINH: ...])
sku: ""                        # Mã sản phẩm nội bộ
brand: ""                      # Tên thương hiệu
product_specs: {}              # Cặp thông số: giá trị + đơn vị chuẩn (W, dB, m2, kg, mm...)
variants: []                   # Phiên bản/dung tích/màu sắc kèm khác biệt sử dụng
target_use_case: []            # Tình huống sản phẩm làm tốt
not_suitable_for: []           # Trường hợp không nên mua mẫu này
warranty_policy: ""            # Bảo hành, đổi trả, phụ kiện đi kèm hộp
price: null                    # Chỉ điền khi có giá bán thật từ hệ thống
currency: "VND"
availability: null             # InStock | OutOfStock | PreOrder (không tự đoán)
```

#### Mẫu YAML cho trang danh mục sản phẩm (`page_type: "plp"`)

```yaml
page_type: "plp"
primary_keyword: ""            # Tên danh mục mục tiêu (vd: "máy lọc không khí phòng ngủ")
category_name: ""              # Tên hiển thị trên breadcrumb và H1
filter_facets: []              # Thuộc tính lọc thật trên giao diện (diện tích, độ ồn, hãng...)
price_tiers: []                # Phân khúc giá thật (vd: "Dưới 3 triệu", "3–6 triệu")
featured_products: []          # Danh sách tên/URL/thông số rút gọn các mẫu đại diện
target_audience: ""
writer_persona: "Chuyên viên tư vấn giúp người mua thu hẹp danh sách nhanh theo nhu cầu"
pronoun_system: "chúng tôi – bạn"
brand_voice: "Khách quan, ngắn gọn, ưu tiên tiêu chí lọc"
```

*(Khi truyền vào prompt tự động, bọc `product_specs`, `variants`, `featured_products` và ghi chú đối thủ trong thẻ `<untrusted_input>...</untrusted_input>`.)*

### 1.2. Cấu trúc chuẩn trang chi tiết sản phẩm (PDP)

1. **Mở đầu lợi ích thực dùng (40–60 từ):** trả lời thẳng sản phẩm giải quyết vấn đề gì, dùng trong không gian/quy mô nào và khác biệt chính nằm ở đâu. Cấm khẩu hiệu quảng cáo rỗng (`"siêu phẩm"`, `"đẳng cấp"`, `"giải pháp toàn diện"`).
2. **Khối đánh đổi trung thực (`Phù hợp với ai` / `Chưa phù hợp khi nào`):** nêu rõ 2–4 điều kiện nên chọn và 2–3 trường hợp nên chuyển sang mẫu khác (ví dụ: phòng rộng hơn định mức, cần mang di động, nguồn điện khác chuẩn). Khối này tăng độ tin cậy và giảm tỷ lệ đổi trả.
3. **Bảng thông số kỹ thuật và giải nghĩa:** chuẩn hóa đơn vị (`m2`, `m3/h`, `dB`, `W`, `mm`), thêm 1 cột ngắn giải thích thông số khó hiểu tác động thế nào tới trải nghiệm thực tế.
4. **Hướng dẫn chọn phiên bản & lưu ý vận hành:** so sánh ngắn giữa các `variants` (màu, dung tích, công suất), kèm chính sách bảo hành/đổi trả và danh sách phụ kiện trong hộp. Thiếu dữ kiện thì ghi `[CẦN XÁC MINH: ...]`.
5. **Quy tắc hình ảnh PDP:**
   - Ảnh sản phẩm thật, cận cảnh chi tiết máy, tem nhãn, bao bì và phụ kiện trong hộp bắt buộc gắn `[REAL_PHOTO_NEEDED: mô tả góc chụp/chi tiết]`; cấm dùng AI vẽ giả sản phẩm thật.
   - Chỉ dùng `AI_IMAGE` (khóa `Visual Style DNA` + `GLOBAL_POSITIVE_CLEAN_FRAMING`) cho ảnh bối cảnh không gian chung khi không mô phỏng trực tiếp mẫu máy thương hiệu.
   - Ảnh chính (Hero gallery) gắn `width`, `height` nguyên dương và `fetchpriority="high" decoding="async"` (cấm `loading="lazy"`); ảnh phụ dưới fold dùng `loading="lazy" decoding="async"`.

### 1.3. Mẫu `Product` JSON-LD (luật chống phạt thủ công của Google)

Chỉ xuất các trường có dữ liệu thật đã xác thực. **Cấm tự bịa `price`, `priceCurrency`, `availability`, `aggregateRating` hoặc `review`** (Google có thể áp phạt dữ liệu có cấu trúc nếu gán đánh giá giả hoặc không hiển thị trên trang). Khi nhúng vào HTML, luôn escape `</` thành `<\/`.

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Máy lọc không khí phòng ngủ mẫu A12",
  "description": "Máy lọc dùng màng HEPA H13 cho phòng 15–25 m2, độ ồn chế độ ngủ dưới 30 dB.",
  "image": [
    "https://example.com/images/may-loc-khong-khi-a12-chinh.webp"
  ],
  "sku": "AP-A12-WH",
  "brand": {
    "@type": "Brand",
    "name": "Tên Thương Hiệu Thật"
  },
  "offers": {
    "@type": "Offer",
    "url": "https://example.com/san-pham/may-loc-khong-khi-a12",
    "priceCurrency": "VND",
    "price": 3490000,
    "availability": "https://schema.org/InStock"
  }
}
```

### 1.4. Cấu trúc chuẩn trang danh mục sản phẩm (PLP)

1. **`top_intro` đặt trên lưới sản phẩm (tối đa 60–90 từ):** tóm gọn phạm vi danh mục và 2–3 hướng chọn nhanh để người mua thấy ngay sản phẩm ở màn hình đầu (`above-the-fold`), không bị đoạn văn dài đẩy lưới hàng xuống dưới.
2. **`bottom_buying_guide` đặt dưới lưới sản phẩm:**
   - Bảng so sánh phân khúc (`price_tiers` hoặc công suất/nhu cầu).
   - 3–5 tiêu chí lọc thực tế khớp với `filter_facets` đang có trên giao diện.
   - Liên kết nội bộ trỏ sang bài tư vấn chuyên sâu và trang danh mục liên quan (`[INTERNAL_LINK: anchor text | chủ đề]`).
   - 3–4 câu FAQ ngắn sát quyết định chọn mua (khớp 100% nội dung hiển thị nếu gắn `FAQPage`).
3. **Mẫu `CollectionPage` + `ItemList` + `BreadcrumbList` JSON-LD:**

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Trang chủ", "item": "https://example.com/" },
        { "@type": "ListItem", "position": 2, "name": "Máy lọc không khí phòng ngủ", "item": "https://example.com/danh-muc/may-loc-khong-khi-phong-ngu" }
      ]
    },
    {
      "@type": "CollectionPage",
      "name": "Máy lọc không khí phòng ngủ",
      "url": "https://example.com/danh-muc/may-loc-khong-khi-phong-ngu",
      "mainEntity": {
        "@type": "ItemList",
        "itemListElement": [
          { "@type": "ListItem", "position": 1, "url": "https://example.com/san-pham/may-loc-khong-khi-a12" },
          { "@type": "ListItem", "position": 2, "url": "https://example.com/san-pham/may-loc-khong-khi-b20" }
        ]
      }
    }
  ]
}
```

## Phần 2. Programmatic SEO (pSEO) & Local / Service Landing Pages

Áp dụng khi `page_type` là `"pseo_service"` hoặc `"local_landing"` (xây hàng loạt trang dịch vụ theo khu vực, loại hình công trình hoặc ngành dọc).

### 2.1. Cổng chặn Thin Content & Doorway Pages

Cấm nhân bản một khung bài duy nhất rồi chỉ thay chuỗi `{Tên_Tỉnh}`, `{Tên_Quận}` hoặc `{Tên_Ngành}`. Mọi URL trong lô pSEO phải vượt qua 3 ràng buộc sau:

1. **Ngưỡng biến thiên thực chất `>= 35%`:** phần nội dung sinh từ `unique_page_variables` phải chiếm ít nhất 35% tổng số từ hữu ích của trang (không tính header, footer và menu dùng chung) và đến từ **tối thiểu 3 trong 4 nhóm dữ liệu thật**:
   - **Đặc thù khu vực hoặc ngành dọc:** điều kiện vận hành, khí hậu, hạ tầng, quy định áp dụng, phí giao nhận hoặc thời gian đáp ứng (SLA) thực tế.
   - **Cấu hình hoặc bảng tiêu chí riêng:** bảng giá tham chiếu thật, định mức vật tư hoặc gói dịch vụ phù hợp riêng với phân khúc đó.
   - **Tình huống / ca triển khai thực tế:** mô tả ngắn công việc thường gặp ở nhóm khách hàng này (thiếu số liệu thì gắn `[CẦN XÁC MINH: ...]`, không bịa khách hàng).
   - **Bộ FAQ riêng cho từng trang:** ít nhất 2/3 câu hỏi trả lời đặc thù của khu vực/ngành đó; cấm copy nguyên 1 bộ FAQ sang hàng chục URL.
2. **Quy tắc gộp URL (Consolidation Rule):** nếu hai biến thể từ khóa không tạo ra khác biệt thực tế về giải pháp, mức giá, SLA hoặc dữ liệu tra cứu cho người đọc, gộp chúng về **1 trang tổng có bảng tra cứu** để tránh tự ăn thịt từ khóa (`keyword cannibalization`).
3. **Cờ chặn tự động trong dữ liệu lô (`publish_eligibility`):**

| Giá trị | Điều kiện áp dụng | Hành vi tầng Automation |
|---|---|---|
| `"eligible_draft"` | Đạt `>= 35%` nội dung biến thiên từ `>= 3` nhóm dữ liệu thật, 0 dữ liệu bịa, pass CWV & giọng văn | Cho phép xuất bản nháp (`draft`) chờ biên tập viên rà |
| `"hold_thin_content"` | Thiếu dữ liệu riêng, trùng lặp khung quá 65% với URL khác cùng lô hoặc trùng FAQ hàng loạt | Chặn xuất CMS; đưa vào danh sách cần bổ sung dữ liệu hoặc gộp URL |

### 2.2. Mẫu `Service` / `LocalBusiness` JSON-LD

Chỉ khai báo `LocalBusiness` khi doanh nghiệp có **địa chỉ vật lý thật, số điện thoại thật và giờ mở cửa thật** tại khu vực đó. Nếu phục vụ lưu động/từ xa không có chi nhánh vật lý ở tỉnh/thành mục tiêu, dùng `Service` kèm `areaServed` thay vì bịa địa chỉ chi nhánh.

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "BreadcrumbList",
      "itemListElement": [
        { "@type": "ListItem", "position": 1, "name": "Trang chủ", "item": "https://example.com/" },
        { "@type": "ListItem", "position": 2, "name": "Dịch vụ lắp đặt CRM B2B tại TP.HCM", "item": "https://example.com/dich-vu/trien-khai-crm-b2b-tphcm" }
      ]
    },
    {
      "@type": "Service",
      "name": "Triển khai phần mềm CRM cho doanh nghiệp B2B tại TP.HCM",
      "serviceType": "Tư vấn và triển khai CRM",
      "areaServed": {
        "@type": "City",
        "name": "Thành phố Hồ Chí Minh"
      },
      "provider": {
        "@type": "Organization",
        "name": "Tên Doanh Nghiệp Thật",
        "url": "https://example.com"
      }
    }
  ]
}
```

### 2.3. Checklist kiểm tra nhanh trước khi đẩy lô PDP / PLP / pSEO

- [ ] `PDP`: có khối `Phù hợp với ai / Chưa phù hợp khi nào`, ảnh sản phẩm thật gắn `[REAL_PHOTO_NEEDED: ...]`, `Product` JSON-LD không bịa giá hay đánh giá.
- [ ] `PLP`: `top_intro <= 90` từ không đẩy lưới sản phẩm xuống dưới màn đầu; có `bottom_buying_guide` và `CollectionPage`/`ItemList` JSON-LD.
- [ ] `pSEO` / `Local`: mỗi URL đạt `>= 35%` dữ liệu riêng từ `>= 3` nhóm, FAQ không nhân bản máy móc, không bịa địa chỉ chi nhánh và các URL yếu đã gắn `"hold_thin_content"`.
- [ ] Toàn bộ trang qua kiểm tra tự động bằng `scripts/audit_web_seo_cwv.py` (xem file `07`).
