# Canonical Output JSON Schema & Đặc Tả Export Adapters Đa Kênh (v2.0)

Toàn bộ hệ thống xuất về **1 Canonical Output JSON (v2.0)** duy nhất thay vì viết prompt riêng cho WordPress, Shopify, Haravan, Google Docs hay Word. Tầng Automation chỉ cần triển khai các bộ chuyển đổi (Adapter) đọc đúng cấu trúc chuẩn này.

## 0. Hằng số & quy ước dùng chung (v2.0)

Mọi tầng xử lý và adapter dùng nguyên văn các hằng số sau (định nghĩa gốc tại `01-input-brief-va-presets.md`):

- **`schema_version`:** `"2.0"`
- **`GLOBAL_POSITIVE_CLEAN_FRAMING`:** `clean text-free composition, unbranded surfaces, plain minimalist objects without labels, logos, or watermarks, natural proportions`
- **`GLOBAL_NEGATIVE_CONSTRAINTS`:** `no text, no Vietnamese characters, no letters, no numbers, no typography, no watermark, no signature, no brand logos, no distorted hands, no extra fingers, no deformed faces, no blurry artifacts, no oversaturated neon AI glow`
- **Placeholder chuẩn:**
  - Thiếu dữ kiện: `[CẦN XÁC MINH: ...]`
  - Tác giả/kiểm duyệt YMYL: `[TÁC GIẢ / CHUYÊN GIA KIỂM DUYỆT: ...]`
  - Nguồn tham khảo YMYL: `[NGUỒN THAM KHẢO CHÍNH THỐNG: ...]`
  - Ảnh thật trong bản nháp: `[REAL_PHOTO_NEEDED: ...]`
- **Ghi chú về `FAQPage` và `Article`/`BlogPosting`:** Từ tháng 8/2023, Google giới hạn mạnh rich result `FAQPage` chủ yếu cho trang chính phủ và y tế uy tín. Schema `FAQPage` vẫn được xuất để hỗ trợ thực thể và AI Search/GEO (khi bài có FAQ, phải khớp 100% nội dung hiển thị), và không cam kết hiển thị rich snippet cho blog hay thương mại điện tử. `article_schema_jsonld` (`Article`/`BlogPosting`) là schema cấp bài chính phục vụ E-E-A-T (`author`, `reviewedBy` cho `YMYL`, `datePublished`, `dateModified`, `image`, `publisher`). Riêng `jobTitle` theo Schema.org chỉ điền khi `@type == "Person"`; đặt `null` (hoặc lược bỏ) khi `@type == "Organization"`.
- **Ghi chú validator Draft 2020-12:** Trong JSON Schema Draft 2020-12, từ khóa `format` (`date-time`, `uri`) mặc định chỉ là annotation. Khi validate trong runtime (Ajv, `jsonschema` Python...), cần bật **format assertion** để chặn chuỗi ngày giờ hoặc URL sai định dạng.

## 1. Canonical Output JSON Schema (v2.0)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "SEOArticleWithVisualsCanonical",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "meta",
    "input_context",
    "seo_meta",
    "article",
    "images",
    "audit_report",
    "publishing_state"
  ],
  "properties": {
    "meta": {
      "type": "object",
      "additionalProperties": false,
      "required": ["schema_version", "generated_at", "mode"],
      "properties": {
        "schema_version": { "type": "string", "const": "2.0" },
        "generated_at": { "type": "string", "format": "date-time" },
        "mode": { "type": "string", "enum": ["STANDARD", "AUTO_DRAFT"] },
        "model_text": { "type": "string", "minLength": 1 },
        "model_image": { "type": "string", "minLength": 1 },
        "trace_id": { "type": "string", "minLength": 1 },
        "idempotency_key": { "type": "string", "minLength": 1 }
      }
    },
    "input_context": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "primary_keyword",
        "secondary_keywords",
        "industry_preset",
        "risk_level",
        "search_intent",
        "serp_format_type",
        "information_gain_angle",
        "target_entities",
        "writer_persona",
        "pronoun_system",
        "brand_voice",
        "visual_style_preset_selected",
        "visual_style_dna",
        "target_channel",
        "language"
      ],
      "properties": {
        "primary_keyword": { "type": "string", "minLength": 1 },
        "secondary_keywords": { "type": "array", "items": { "type": "string", "minLength": 1 } },
        "industry_preset": {
          "type": "string",
          "enum": ["IND_ECOM", "IND_B2B", "IND_YMYL", "IND_LIFESTYLE", "IND_GENERAL"]
        },
        "risk_level": { "type": "string", "enum": ["Normal", "YMYL"] },
        "search_intent": {
          "type": "string",
          "enum": ["Informational", "Commercial", "Transactional", "Navigational"]
        },
        "serp_format_type": {
          "type": "string",
          "enum": ["guide", "comparison", "listicle", "troubleshooting", "checklist"]
        },
        "information_gain_angle": { "type": "string", "minLength": 1 },
        "target_entities": { "type": "array", "items": { "type": "string", "minLength": 1 } },
        "writer_persona": { "type": "string", "minLength": 1 },
        "pronoun_system": { "type": "string", "minLength": 1 },
        "brand_voice": { "type": "string", "minLength": 1 },
        "visual_style_preset_selected": {
          "type": "string",
          "enum": [
            "VS_EDITORIAL_PHOTO",
            "VS_STUDIO_CLEAN",
            "VS_FLAT_EDITORIAL",
            "VS_MINIMAL_3D",
            "VS_TECH_ABSTRACT",
            "VS_HYBRID_INFOGRAPHIC",
            "CUSTOM"
          ]
        },
        "visual_style_dna": { "type": "string", "minLength": 1 },
        "target_channel": {
          "type": "string",
          "enum": ["wordpress", "shopify", "haravan", "gdocs", "docx"]
        },
        "language": { "type": "string", "minLength": 2 },
        "author_info": {
          "oneOf": [
            { "type": "null" },
            { "type": "string", "minLength": 1 },
            {
              "type": "object",
              "additionalProperties": false,
              "required": ["name"],
              "properties": {
                "name": { "type": "string", "minLength": 1 },
                "job_title": { "type": ["string", "null"] },
                "url": { "type": ["string", "null"], "format": "uri" }
              }
            }
          ]
        },
        "reviewer_info": {
          "oneOf": [
            { "type": "null" },
            { "type": "string", "minLength": 1 },
            {
              "type": "object",
              "additionalProperties": false,
              "required": ["name"],
              "properties": {
                "name": { "type": "string", "minLength": 1 },
                "job_title": { "type": ["string", "null"] },
                "url": { "type": ["string", "null"], "format": "uri" }
              }
            }
          ]
        }
      }
    },
    "seo_meta": {
      "type": "object",
      "additionalProperties": false,
      "required": ["meta_title", "meta_description", "url_slug"],
      "properties": {
        "meta_title": { "type": "string", "minLength": 1, "maxLength": 70 },
        "meta_description": { "type": "string", "minLength": 1, "maxLength": 170 },
        "url_slug": { "type": "string", "pattern": "^[a-z0-9]+(?:-[a-z0-9]+)*$" },
        "excerpt": { "type": "string" },
        "suggested_tags": { "type": "array", "items": { "type": "string", "minLength": 1 } }
      }
    },
    "article": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "h1_title",
        "content_markdown",
        "content_html_clean",
        "internal_link_suggestions",
        "faq_items",
        "faq_schema_jsonld",
        "article_schema_jsonld",
        "verification_placeholders"
      ],
      "properties": {
        "h1_title": { "type": "string", "minLength": 1 },
        "content_markdown": { "type": "string", "minLength": 1 },
        "content_html_clean": { "type": "string", "minLength": 1 },
        "content_html_resolved": { "type": ["string", "null"] },
        "word_count_estimate": { "type": "integer", "minimum": 0 },
        "internal_link_suggestions": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["anchor_text", "target_topic", "placement_section"],
            "properties": {
              "anchor_text": { "type": "string", "minLength": 1 },
              "target_topic": { "type": "string", "minLength": 1 },
              "placement_section": { "type": "string", "minLength": 1 }
            }
          }
        },
        "faq_items": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["question", "answer"],
            "properties": {
              "question": { "type": "string", "minLength": 1 },
              "answer": { "type": "string", "minLength": 1 }
            }
          }
        },
        "faq_schema_jsonld": {
          "oneOf": [
            { "type": "null" },
            {
              "type": "object",
              "additionalProperties": false,
              "required": ["@context", "@type", "mainEntity"],
              "properties": {
                "@context": { "type": "string", "const": "https://schema.org" },
                "@type": { "type": "string", "const": "FAQPage" },
                "mainEntity": {
                  "type": "array",
                  "minItems": 1,
                  "items": {
                    "type": "object",
                    "additionalProperties": false,
                    "required": ["@type", "name", "acceptedAnswer"],
                    "properties": {
                      "@type": { "type": "string", "const": "Question" },
                      "name": { "type": "string", "minLength": 1 },
                      "acceptedAnswer": {
                        "type": "object",
                        "additionalProperties": false,
                        "required": ["@type", "text"],
                        "properties": {
                          "@type": { "type": "string", "const": "Answer" },
                          "text": { "type": "string", "minLength": 1 }
                        }
                      }
                    }
                  }
                }
              }
            }
          ]
        },
        "article_schema_jsonld": {
          "oneOf": [
            { "type": "null" },
            {
              "type": "object",
              "additionalProperties": false,
              "required": [
                "@context",
                "@type",
                "headline",
                "description",
                "image",
                "datePublished",
                "dateModified",
                "author",
                "reviewedBy",
                "publisher"
              ],
              "properties": {
                "@context": { "type": "string", "const": "https://schema.org" },
                "@type": { "type": "string", "enum": ["Article", "BlogPosting"] },
                "headline": { "type": "string", "minLength": 1 },
                "description": { "type": "string", "minLength": 1 },
                "image": {
                  "type": "array",
                  "items": { "type": "string", "format": "uri" }
                },
                "datePublished": { "type": ["string", "null"], "format": "date-time" },
                "dateModified": { "type": ["string", "null"], "format": "date-time" },
                "mainEntityOfPage": { "type": ["string", "null"], "format": "uri" },
                "author": {
                  "type": "object",
                  "additionalProperties": false,
                  "required": ["@type", "name"],
                  "properties": {
                    "@type": { "type": "string", "enum": ["Person", "Organization"] },
                    "name": { "type": "string", "minLength": 1 },
                    "jobTitle": { "type": ["string", "null"] },
                    "url": { "type": ["string", "null"], "format": "uri" }
                  }
                },
                "reviewedBy": {
                  "oneOf": [
                    { "type": "null" },
                    {
                      "type": "object",
                      "additionalProperties": false,
                      "required": ["@type", "name"],
                      "properties": {
                        "@type": { "type": "string", "enum": ["Person", "Organization"] },
                        "name": { "type": "string", "minLength": 1 },
                        "jobTitle": { "type": ["string", "null"] },
                        "url": { "type": ["string", "null"], "format": "uri" }
                      }
                    }
                  ]
                },
                "publisher": {
                  "type": "object",
                  "additionalProperties": false,
                  "required": ["@type", "name"],
                  "properties": {
                    "@type": { "type": "string", "const": "Organization" },
                    "name": { "type": "string", "minLength": 1 },
                    "url": { "type": ["string", "null"], "format": "uri" }
                  }
                }
              }
            }
          ]
        },
        "verification_placeholders": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["placeholder_text", "section_id", "reason"],
            "properties": {
              "placeholder_text": { "type": "string", "minLength": 1 },
              "section_id": { "type": "string", "minLength": 1 },
              "reason": { "type": "string", "minLength": 1 }
            }
          }
        }
      }
    },
    "images": {
      "type": "array",
      "minItems": 1,
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": [
          "slot_id",
          "is_featured",
          "placement",
          "asset_type",
          "should_generate_ai",
          "aspect_ratio",
          "recommended_dimensions",
          "width",
          "height",
          "positive_prompt_en",
          "negative_prompt_en",
          "diagram_mermaid",
          "real_photo_brief",
          "filename_slug",
          "alt_text",
          "caption",
          "local_file_path",
          "uploaded_url",
          "cms_media_id"
        ],
        "properties": {
          "slot_id": { "type": "string", "pattern": "^IMG_[0-9]{2,}$" },
          "is_featured": { "type": "boolean" },
          "placement": { "type": "string", "minLength": 1 },
          "asset_type": {
            "type": "string",
            "enum": ["AI_IMAGE", "DIAGRAM_CODE", "REAL_PHOTO_NEEDED"]
          },
          "should_generate_ai": { "type": "boolean" },
          "aspect_ratio": { "type": "string", "enum": ["16:9", "4:3", "1:1"] },
          "recommended_dimensions": { "type": "string", "pattern": "^[0-9]+x[0-9]+$" },
          "width": { "type": ["integer", "null"], "minimum": 1 },
          "height": { "type": ["integer", "null"], "minimum": 1 },
          "positive_prompt_en": { "type": ["string", "null"] },
          "negative_prompt_en": { "type": ["string", "null"] },
          "diagram_mermaid": { "type": ["string", "null"] },
          "real_photo_brief": { "type": ["string", "null"] },
          "filename_slug": {
            "type": "string",
            "pattern": "^[a-z0-9]+(?:-[a-z0-9]+)*\\.(webp|png|jpg|jpeg)$"
          },
          "alt_text": { "type": "string", "minLength": 1 },
          "caption": { "type": "string" },
          "local_file_path": { "type": ["string", "null"] },
          "uploaded_url": { "type": ["string", "null"], "format": "uri" },
          "cms_media_id": { "type": ["string", "number", "null"] }
        },
        "if": {
          "properties": {
            "uploaded_url": { "type": "string" }
          },
          "required": ["uploaded_url"]
        },
        "then": {
          "properties": {
            "width": { "type": "integer", "minimum": 1 },
            "height": { "type": "integer", "minimum": 1 }
          }
        }
      }
    },
    "audit_report": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "pass_for_draft",
        "recommended_cms_status",
        "intent_alignment_check",
        "voice_and_tone_check",
        "missing_or_mismatched_image_slots",
        "unverified_claims_detected",
        "ymyl_compliance_flags",
        "visual_consistency_check",
        "human_action_items"
      ],
      "properties": {
        "pass_for_draft": { "type": "boolean" },
        "recommended_cms_status": { "type": "string", "const": "draft" },
        "intent_alignment_check": {
          "type": "object",
          "additionalProperties": false,
          "required": ["status", "notes"],
          "properties": {
            "status": { "type": "string", "enum": ["pass", "warning", "fail"] },
            "notes": { "type": "string" }
          }
        },
        "voice_and_tone_check": {
          "type": "object",
          "additionalProperties": false,
          "required": ["status", "pronoun_drift_detected", "ai_patterns_detected", "notes"],
          "properties": {
            "status": { "type": "string", "enum": ["pass", "warning", "fail"] },
            "pronoun_drift_detected": { "type": "boolean" },
            "ai_patterns_detected": { "type": "array", "items": { "type": "string" } },
            "notes": { "type": "string" }
          }
        },
        "missing_or_mismatched_image_slots": { "type": "array", "items": { "type": "string" } },
        "unverified_claims_detected": { "type": "array", "items": { "type": "string" } },
        "ymyl_compliance_flags": { "type": "array", "items": { "type": "string" } },
        "visual_consistency_check": {
          "type": "object",
          "additionalProperties": false,
          "required": ["status", "notes"],
          "properties": {
            "status": { "type": "string", "enum": ["pass", "warning", "fail"] },
            "notes": { "type": "string" }
          }
        },
        "human_action_items": { "type": "array", "items": { "type": "string" } }
      }
    },
    "publishing_state": {
      "type": "object",
      "additionalProperties": false,
      "required": ["status", "destination_url", "destination_id"],
      "properties": {
        "status": {
          "type": "string",
          "enum": [
            "ready_for_media",
            "ready_for_export",
            "exported_draft",
            "blocked_audit_fail"
          ]
        },
        "destination_url": { "type": ["string", "null"], "format": "uri" },
        "destination_id": { "type": ["string", "number", "null"] },
        "hero_render_mode": {
          "type": "string",
          "enum": ["omit_featured_in_body", "inline_featured_eager"]
        }
      }
    }
  },
  "if": {
    "properties": {
      "audit_report": {
        "properties": {
          "pass_for_draft": { "const": false }
        },
        "required": ["pass_for_draft"]
      }
    },
    "required": ["audit_report"]
  },
  "then": {
    "properties": {
      "publishing_state": {
        "properties": {
          "status": { "const": "blocked_audit_fail" }
        },
        "required": ["status"]
      }
    }
  }
}
```

**Lưu ý độ dài `meta_title` và `meta_description`:**
- Ngưỡng mềm trong prompt (tiếng Việt): `meta_title` tối đa **60 ký tự** (~9–13 từ), `meta_description` **140–155 ký tự** (~24–32 từ).
- Ngưỡng cứng trong JSON Schema (`maxLength: 70` và `maxLength: 170`) được tầng Automation kiểm tra bằng `len(str)` để tránh lỗi LLM đếm sai ký tự tiếng Việt mà không làm gãy luồng vì lệch 2–5 ký tự.

## 2. Ví dụ Canonical JSON hoàn chỉnh (v2.0)

Ví dụ dưới đây minh họa 2 ảnh (`IMG_01` hero + `IMG_02` thân bài) và 1 sơ đồ Mermaid (`IMG_03` xuất `.png`), ở chế độ `inline_featured_eager` (dành cho theme không tự render Hero, Google Docs hoặc `.docx`).

```json
{
  "meta": {
    "schema_version": "2.0",
    "generated_at": "2026-12-24T15:30:00+07:00",
    "mode": "STANDARD",
    "model_text": "llm-writer-v2",
    "model_image": "image-gen-v2",
    "trace_id": "tr_20261224_air_purifier_001",
    "idempotency_key": "idem_cach-chon-may-loc-khong-khi_v2"
  },
  "input_context": {
    "primary_keyword": "cách chọn máy lọc không khí cho phòng ngủ",
    "secondary_keywords": ["chỉ số CADR", "màng lọc HEPA H13", "độ ồn ban đêm"],
    "industry_preset": "IND_ECOM",
    "risk_level": "Normal",
    "search_intent": "Commercial",
    "serp_format_type": "comparison",
    "information_gain_angle": "Bảng quy đổi trực tiếp diện tích phòng ngủ (15-25m2) sang ngưỡng CADR và độ ồn dưới 30dB thay vì chỉ liệt kê công suất quảng cáo.",
    "target_entities": [
      "chỉ số CADR (Clean Air Delivery Rate)",
      "màng lọc HEPA H13",
      "độ ồn dB ban đêm",
      "tốc độ trao đổi không khí ACH"
    ],
    "writer_persona": "Chuyên viên tư vấn thiết bị gia dụng thực dụng, quen kiểm tra thông số kỹ thuật trước khi mua",
    "pronoun_system": "chúng tôi – bạn",
    "brand_voice": "Trực diện, rõ ràng, giải thích thông số dễ hiểu, không quảng cáo quá lời",
    "visual_style_preset_selected": "VS_EDITORIAL_PHOTO",
    "visual_style_dna": "Natural editorial lifestyle photography, soft daylight, candid realistic framing, 35mm lens depth of field, authentic textures, muted natural color palette, high realism, clean text-free composition, unbranded surfaces, plain minimalist objects without labels, logos, or watermarks, natural proportions",
    "target_channel": "wordpress",
    "language": "vi",
    "author_info": {
      "name": "Ban biên tập Thiết bị Gia dụng",
      "job_title": null,
      "url": "https://example.com/tac-gia/ban-bien-tap"
    },
    "reviewer_info": null
  },
  "seo_meta": {
    "meta_title": "Cách chọn máy lọc không khí cho phòng ngủ đúng diện tích",
    "meta_description": "Hướng dẫn chọn máy lọc không khí cho phòng ngủ theo chỉ số CADR, màng lọc HEPA H13 và độ ồn ban đêm dưới 30dB kèm bảng quy đổi diện tích phòng.",
    "url_slug": "cach-chon-may-loc-khong-khi-cho-phong-ngu",
    "excerpt": "Chọn máy lọc không khí cho phòng ngủ dựa vào 3 thông số chính thay vì chỉ nhìn vào công suất quảng cáo.",
    "suggested_tags": ["máy lọc không khí", "phòng ngủ", "chỉ số CADR"]
  },
  "article": {
    "h1_title": "Cách chọn máy lọc không khí cho phòng ngủ đúng thông số, ít ồn",
    "content_markdown": "Để chọn máy lọc không khí cho phòng ngủ, bạn cần đối chiếu 3 thông số chính: chỉ số CADR theo diện tích, cấp màng lọc HEPA và độ ồn ở chế độ ngủ.\n\n{{IMG_01}}\n\n## 1. Quy đổi diện tích phòng sang chỉ số CADR\n\nPhòng ngủ 15-25m2 thường cần chỉ số CADR (Clean Air Delivery Rate) từ 180 đến 280 m3/h để lọc đủ 3-4 vòng khí mỗi giờ. Nếu chọn máy thấp hơn ngưỡng này, quạt phải chạy tốc độ cao liên tục và gây ồn.\n\n{{IMG_02}}\n\n{{IMG_03}}\n\n[CẦN XÁC MINH: đối chiếu bảng công suất và giá bán các mẫu máy đang kinh doanh tại cửa hàng]",
    "content_html_clean": "<p>Để chọn máy lọc không khí cho phòng ngủ, bạn cần đối chiếu 3 thông số chính: chỉ số CADR theo diện tích, cấp màng lọc HEPA và độ ồn ở chế độ ngủ.</p>\n{{IMG_01}}\n<h2>1. Quy đổi diện tích phòng sang chỉ số CADR</h2>\n<p>Phòng ngủ 15-25m2 thường cần chỉ số CADR (Clean Air Delivery Rate) từ 180 đến 280 m3/h để lọc đủ 3-4 vòng khí mỗi giờ. Nếu chọn máy thấp hơn ngưỡng này, quạt phải chạy tốc độ cao liên tục và gây ồn.</p>\n{{IMG_02}}\n{{IMG_03}}\n<p>[CẦN XÁC MINH: đối chiếu bảng công suất và giá bán các mẫu máy đang kinh doanh tại cửa hàng]</p>",
    "content_html_resolved": "<p>Để chọn máy lọc không khí cho phòng ngủ, bạn cần đối chiếu 3 thông số chính: chỉ số CADR theo diện tích, cấp màng lọc HEPA và độ ồn ở chế độ ngủ.</p>\n<figure><img src=\"https://example.com/wp-content/uploads/cach-chon-may-loc-khong-khi-phong-ngu-hero.webp\" alt=\"Phòng ngủ sáng thoáng với ánh nắng sớm tự nhiên\" width=\"1200\" height=\"675\" fetchpriority=\"high\" decoding=\"async\" /><figcaption>Phòng ngủ thông thoáng giúp máy lọc bụi mịn hiệu quả hơn vào ban đêm.</figcaption></figure>\n<h2>1. Quy đổi diện tích phòng sang chỉ số CADR</h2>\n<p>Phòng ngủ 15-25m2 thường cần chỉ số CADR (Clean Air Delivery Rate) từ 180 đến 280 m3/h để lọc đủ 3-4 vòng khí mỗi giờ. Nếu chọn máy thấp hơn ngưỡng này, quạt phải chạy tốc độ cao liên tục và gây ồn.</p>\n<figure><img src=\"https://example.com/wp-content/uploads/bo-loc-khong-khi-phong-ngu-toi-gian.webp\" alt=\"Góc phòng ngủ tối giản với không khí thoáng sạch và cây xanh nhỏ cạnh cửa sổ\" width=\"1000\" height=\"750\" loading=\"lazy\" decoding=\"async\" /><figcaption>Đặt máy cách tường tối thiểu 30cm để luồng gió lưu thông đều.</figcaption></figure>\n<figure><img src=\"https://example.com/wp-content/uploads/so-do-quy-doi-cadr-phong-ngu.png\" alt=\"Sơ đồ 3 bước quy đổi diện tích phòng ngủ sang chỉ số CADR\" width=\"1000\" height=\"560\" loading=\"lazy\" decoding=\"async\" /><figcaption>Quy trình 3 bước tính nhanh chỉ số CADR cần thiết trước khi chọn máy.</figcaption></figure>\n<p>[CẦN XÁC MINH: đối chiếu bảng công suất và giá bán các mẫu máy đang kinh doanh tại cửa hàng]</p>",
    "word_count_estimate": 1650,
    "internal_link_suggestions": [
      {
        "anchor_text": "so sánh màng lọc HEPA H13 và HEPA thông thường",
        "target_topic": "phân biệt các cấp màng lọc HEPA",
        "placement_section": "sec_02"
      }
    ],
    "faq_items": [
      {
        "question": "Phòng ngủ 20m2 nên chọn chỉ số CADR bao nhiêu?",
        "answer": "Với trần cao tiêu chuẩn 2,8m, phòng ngủ 20m2 phù hợp máy có chỉ số CADR khoảng 220-250 m3/h để giữ tốc độ trao đổi khí ổn định khi chạy êm."
      },
      {
        "question": "Độ ồn bao nhiêu dB thì không ảnh hưởng giấc ngủ?",
        "answer": "Ở chế độ ngủ (Sleep Mode), máy nên vận hành dưới 30dB, tương đương tiếng thì thầm nhẹ trong phòng kín."
      }
    ],
    "faq_schema_jsonld": {
      "@context": "https://schema.org",
      "@type": "FAQPage",
      "mainEntity": [
        {
          "@type": "Question",
          "name": "Phòng ngủ 20m2 nên chọn chỉ số CADR bao nhiêu?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Với trần cao tiêu chuẩn 2,8m, phòng ngủ 20m2 phù hợp máy có chỉ số CADR khoảng 220-250 m3/h để giữ tốc độ trao đổi khí ổn định khi chạy êm."
          }
        },
        {
          "@type": "Question",
          "name": "Độ ồn bao nhiêu dB thì không ảnh hưởng giấc ngủ?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Ở chế độ ngủ (Sleep Mode), máy nên vận hành dưới 30dB, tương đương tiếng thì thầm nhẹ trong phòng kín."
          }
        }
      ]
    },
    "article_schema_jsonld": {
      "@context": "https://schema.org",
      "@type": "BlogPosting",
      "headline": "Cách chọn máy lọc không khí cho phòng ngủ đúng thông số, ít ồn",
      "description": "Hướng dẫn chọn máy lọc không khí cho phòng ngủ theo chỉ số CADR, màng lọc HEPA H13 và độ ồn ban đêm dưới 30dB kèm bảng quy đổi diện tích phòng.",
      "image": [
        "https://example.com/wp-content/uploads/cach-chon-may-loc-khong-khi-phong-ngu-hero.webp"
      ],
      "datePublished": null,
      "dateModified": null,
      "mainEntityOfPage": "https://example.com/cach-chon-may-loc-khong-khi-cho-phong-ngu",
      "author": {
        "@type": "Organization",
        "name": "Ban biên tập Thiết bị Gia dụng",
        "jobTitle": null,
        "url": "https://example.com/tac-gia/ban-bien-tap"
      },
      "reviewedBy": null,
      "publisher": {
        "@type": "Organization",
        "name": "Example Home",
        "url": "https://example.com"
      }
    },
    "verification_placeholders": [
      {
        "placeholder_text": "[CẦN XÁC MINH: đối chiếu bảng công suất và giá bán các mẫu máy đang kinh doanh tại cửa hàng]",
        "section_id": "sec_01",
        "reason": "Input Brief chưa cung cấp bảng giá và SKU cụ thể đang còn hàng."
      }
    ]
  },
  "images": [
    {
      "slot_id": "IMG_01",
      "is_featured": true,
      "placement": "featured_image",
      "asset_type": "AI_IMAGE",
      "should_generate_ai": true,
      "aspect_ratio": "16:9",
      "recommended_dimensions": "1200x675",
      "width": 1200,
      "height": 675,
      "positive_prompt_en": "Modern minimalist bedroom bathed in soft morning daylight, clean linen bedding, calm airy atmosphere, indoor plant near window, Natural editorial lifestyle photography, soft daylight, candid realistic framing, 35mm lens depth of field, authentic textures, muted natural color palette, high realism, clean text-free composition, unbranded surfaces, plain minimalist objects without labels, logos, or watermarks, natural proportions",
      "negative_prompt_en": "no text, no Vietnamese characters, no letters, no numbers, no typography, no watermark, no signature, no brand logos, no distorted hands, no extra fingers, no deformed faces, no blurry artifacts, no oversaturated neon AI glow",
      "diagram_mermaid": null,
      "real_photo_brief": null,
      "filename_slug": "cach-chon-may-loc-khong-khi-phong-ngu-hero.webp",
      "alt_text": "Phòng ngủ sáng thoáng với ánh nắng sớm tự nhiên",
      "caption": "Phòng ngủ thông thoáng giúp máy lọc bụi mịn hiệu quả hơn vào ban đêm.",
      "local_file_path": "./output/cach-chon-may-loc-khong-khi-phong-ngu-hero.webp",
      "uploaded_url": "https://example.com/wp-content/uploads/cach-chon-may-loc-khong-khi-phong-ngu-hero.webp",
      "cms_media_id": 4821
    },
    {
      "slot_id": "IMG_02",
      "is_featured": false,
      "placement": "after_sec_01",
      "asset_type": "AI_IMAGE",
      "should_generate_ai": true,
      "aspect_ratio": "4:3",
      "recommended_dimensions": "1000x750",
      "width": 1000,
      "height": 750,
      "positive_prompt_en": "Quiet corner of a contemporary bedroom with wooden floor, clear open wall clearance space beside a plain window curtain and small potted plant, Natural editorial lifestyle photography, soft daylight, candid realistic framing, 35mm lens depth of field, authentic textures, muted natural color palette, high realism, clean text-free composition, unbranded surfaces, plain minimalist objects without labels, logos, or watermarks, natural proportions",
      "negative_prompt_en": "no text, no Vietnamese characters, no letters, no numbers, no typography, no watermark, no signature, no brand logos, no distorted hands, no extra fingers, no deformed faces, no blurry artifacts, no oversaturated neon AI glow",
      "diagram_mermaid": null,
      "real_photo_brief": null,
      "filename_slug": "bo-loc-khong-khi-phong-ngu-toi-gian.webp",
      "alt_text": "Góc phòng ngủ tối giản với không khí thoáng sạch và cây xanh nhỏ cạnh cửa sổ",
      "caption": "Đặt máy cách tường tối thiểu 30cm để luồng gió lưu thông đều.",
      "local_file_path": "./output/bo-loc-khong-khi-phong-ngu-toi-gian.webp",
      "uploaded_url": "https://example.com/wp-content/uploads/bo-loc-khong-khi-phong-ngu-toi-gian.webp",
      "cms_media_id": 4822
    },
    {
      "slot_id": "IMG_03",
      "is_featured": false,
      "placement": "after_sec_01",
      "asset_type": "DIAGRAM_CODE",
      "should_generate_ai": false,
      "aspect_ratio": "16:9",
      "recommended_dimensions": "1000x560",
      "width": 1000,
      "height": 560,
      "positive_prompt_en": null,
      "negative_prompt_en": null,
      "diagram_mermaid": "flowchart LR\n  step_1[\"Đo diện tích phòng (m2)\"] --> step_2[\"Nhân chiều cao trần (m3)\"]\n  step_2 --> step_3[\"Chọn CADR = thể tích x 4\"]",
      "real_photo_brief": null,
      "filename_slug": "so-do-quy-doi-cadr-phong-ngu.png",
      "alt_text": "Sơ đồ 3 bước quy đổi diện tích phòng ngủ sang chỉ số CADR",
      "caption": "Quy trình 3 bước tính nhanh chỉ số CADR cần thiết trước khi chọn máy.",
      "local_file_path": "./output/so-do-quy-doi-cadr-phong-ngu.png",
      "uploaded_url": "https://example.com/wp-content/uploads/so-do-quy-doi-cadr-phong-ngu.png",
      "cms_media_id": 4823
    }
  ],
  "audit_report": {
    "pass_for_draft": true,
    "recommended_cms_status": "draft",
    "intent_alignment_check": {
      "status": "pass",
      "notes": "Khớp Commercial Intent; trả lời thẳng ngưỡng CADR và độ ồn ngay dưới H2."
    },
    "voice_and_tone_check": {
      "status": "pass",
      "pronoun_drift_detected": false,
      "ai_patterns_detected": [],
      "notes": "Giữ đúng cặp xưng hô chúng tôi – bạn; không phát hiện cấu trúc A1 hoặc tường gạch đầu dòng."
    },
    "missing_or_mismatched_image_slots": [],
    "unverified_claims_detected": [],
    "ymyl_compliance_flags": [],
    "visual_consistency_check": {
      "status": "pass",
      "notes": "Cả IMG_01 và IMG_02 kế thừa đúng VS_EDITORIAL_PHOTO kèm cụm bề mặt sạch không chữ."
    },
    "human_action_items": [
      "Điền bảng công suất và giá bán thực tế tại thẻ [CẦN XÁC MINH] trong mục 1",
      "Kiểm tra lại link nội bộ về bài phân biệt cấp màng lọc HEPA trước khi xuất bản"
    ]
  },
  "publishing_state": {
    "status": "exported_draft",
    "destination_url": "https://example.com/?p=9012&preview=true",
    "destination_id": 9012,
    "hero_render_mode": "inline_featured_eager"
  }
}
```

**Mẫu `content_html_resolved` khi dùng `omit_featured_in_body` (mặc định cho WordPress, Shopify, Haravan tự render ảnh đại diện):**
```html
<p>Để chọn máy lọc không khí cho phòng ngủ, bạn cần đối chiếu 3 thông số chính: chỉ số CADR theo diện tích, cấp màng lọc HEPA và độ ồn ở chế độ ngủ.</p>
<h2>1. Quy đổi diện tích phòng sang chỉ số CADR</h2>
<p>Phòng ngủ 15-25m2 thường cần chỉ số CADR (Clean Air Delivery Rate) từ 180 đến 280 m3/h để lọc đủ 3-4 vòng khí mỗi giờ. Nếu chọn máy thấp hơn ngưỡng này, quạt phải chạy tốc độ cao liên tục và gây ồn.</p>
<figure><img src="https://example.com/wp-content/uploads/bo-loc-khong-khi-phong-ngu-toi-gian.webp" alt="Góc phòng ngủ tối giản với không khí thoáng sạch và cây xanh nhỏ cạnh cửa sổ" width="1000" height="750" loading="lazy" decoding="async" /><figcaption>Đặt máy cách tường tối thiểu 30cm để luồng gió lưu thông đều.</figcaption></figure>
<figure><img src="https://example.com/wp-content/uploads/so-do-quy-doi-cadr-phong-ngu.png" alt="Sơ đồ 3 bước quy đổi diện tích phòng ngủ sang chỉ số CADR" width="1000" height="560" loading="lazy" decoding="async" /><figcaption>Quy trình 3 bước tính nhanh chỉ số CADR cần thiết trước khi chọn máy.</figcaption></figure>
<p>[CẦN XÁC MINH: đối chiếu bảng công suất và giá bán các mẫu máy đang kinh doanh tại cửa hàng]</p>
```
*(Trong chế độ này, `IMG_01` vẫn gán vào `featured_media` của WordPress hoặc `image` của Shopify, còn thẻ `{{IMG_01}}` bị loại khỏi thân bài để tránh hiển thị 2 ảnh hero trùng nhau.)*

## 3. Media Pipeline, CWV & Bảo mật HTML (bắt buộc chạy trước khi xuất CMS)

Trước khi chạy bất kỳ Export Adapter nào, tầng Automation chạy lần lượt 6 bước sau:

1. **Làm sạch HTML bằng Allowlist Sanitizer (chống Stored XSS):**
   - Áp dụng trên `content_html_clean` **trước** khi thay placeholder `{{IMG_xx}}` và đẩy lên CMS API (dùng thư viện chuẩn như DOMPurify, `sanitize-html`, hoặc `nh3`).
   - **Thẻ được phép:** `h2`, `h3`, `h4`, `p`, `br`, `ul`, `ol`, `li`, `strong`, `b`, `em`, `i`, `blockquote`, `code`, `pre`, `table`, `thead`, `tbody`, `tr`, `th`, `td`, `a`, `figure`, `figcaption`, `img` (trong đó `figure`, `figcaption`, `img` chỉ do bước lắp ảnh của pipeline sinh ra ở bước 5).
   - **Thuộc tính được phép:** `href` (chỉ nhận `https://`, `http://`, `mailto:` hoặc đường dẫn tương đối bắt đầu bằng `/`), `rel`, `title`, `colspan`, `rowspan`, `scope`. Tự động gắn `rel="noopener noreferrer"` nếu cho phép liên kết ngoài mở tab mới.
   - **Chặn tuyệt đối:** `<script>`, `<iframe>`, `<object>`, `<embed>`, `<svg>`, `<style>`, `<form>`, `<input>`, mọi handler sự kiện `on*`, thuộc tính `style`, và giao thức `javascript:`, `data:`, `vbscript:`.
   - **An toàn JSON-LD:** Khi nhúng `article_schema_jsonld` hoặc `faq_schema_jsonld` vào `<script type="application/ld+json">`, bắt buộc escape chuỗi `</` thành `<\/` (hoặc `\u003c/`) để chống thoát thẻ script.
2. **Sinh ảnh AI & kiểm soát an toàn file:**
   - Nếu `image_mode == "PROMPT_EXPORT"`: bỏ qua bước gọi Image Generation API, giữ nguyên `local_file_path`, `uploaded_url`, `cms_media_id` ở giá trị `null`.
   - Nếu `image_mode == "DIRECT_GEN"`: lọc `images[]` có `should_generate_ai == true`, gọi API với `positive_prompt_en`, `negative_prompt_en` và `aspect_ratio` kèm timeout và retry có backoff.
   - Kiểm tra `filename_slug` bằng regex `^[a-z0-9]+(?:-[a-z0-9]+)*\.(webp|png|jpg|jpeg)$` và chỉ ghi dưới thư mục output cố định để chặn path traversal (`../`) cũng như header injection trong `Content-Disposition`.
   - Nếu tải ảnh từ URL do API trả về: kiểm tra chống SSRF (chỉ cho phép HTTPS tới host hợp lệ, chặn IP nội bộ/metadata), kiểm tra MIME magic bytes đúng định dạng ảnh và giới hạn dung lượng payload.
3. **Resize, nén WebP & ghi kích thước thực:**
   - Resize về kích thước chuẩn web (`1200x675` cho `16:9`, `1000x750` cho `4:3`, `1000x1000` cho `1:1`) và nén `.webp` chất lượng 80–85%.
   - **Ngân sách dung lượng tham chiếu:** ảnh hero (`is_featured: true`) <= `150KB`, ảnh thân bài (`is_featured: false`) <= `100KB`.
   - **Lưu ý vùng an toàn `og:image`:** Ảnh `16:9` (`1200x675`) khi chia sẻ mạng xã hội thường bị crop thành `1200x630` (mất khoảng ~22,5px trên/dưới). Giữ chủ thể chính ở vùng trung tâm.
   - Sau khi resize, **ghi số nguyên thực tế** vào `images[].width` và `images[].height` (Schema bắt buộc 2 trường này là `integer >= 1` khi `uploaded_url != null`).
4. **Xử lý `DIAGRAM_CODE` và `REAL_PHOTO_NEEDED`:**
   - `DIAGRAM_CODE`: giữ nguyên mã gốc trong `diagram_mermaid` (bắt buộc ID node ASCII, mọi nhãn bọc ngoặc kép `step_1["Nhãn (ghi chú)"]`, không chứa HTML hay `"` trần). Dùng `mermaid-cli` (trong môi trường cô lập, có timeout) render sang **`.png`** để tương thích tốt với Google Docs, Word cũ và CMS không hỗ trợ Mermaid. Cập nhật `local_file_path`, `uploaded_url`, `width`, `height` bằng thông số file `.png` đã render.
   - `REAL_PHOTO_NEEDED`: không gọi API sinh ảnh; giữ chuỗi `[REAL_PHOTO_NEEDED: <real_photo_brief>]` trong bản nháp HTML/Markdown để biên tập viên thay ảnh thật.
5. **Thay thế placeholder an toàn & chống lặp Hero (CWV):**
   - Escape theo ngữ cảnh HTML trước khi ghép `uploaded_url` (validate `https://`), `alt_text` và `caption` vào thẻ `<figure><img><figcaption>`.
   - **`hero_render_mode = "omit_featured_in_body"`** (mặc định cho WordPress, Shopify, Haravan và theme tự render ảnh đại diện): tách riêng `IMG_01` (`is_featured: true`) khỏi `content_html_resolved` để không hiển thị 2 ảnh hero.
   - **`hero_render_mode = "inline_featured_eager"`** (cho Google Docs, `.docx` hoặc theme không tự render hero): giữ `IMG_01` trong thân bài kèm **`width="1200" height="675" fetchpriority="high" decoding="async"`** (**tuyệt đối không gắn `loading="lazy"`** lên ảnh hero above-the-fold để bảo vệ LCP).
   - **Mọi ảnh trong thân bài (`is_featured: false`, `IMG_02`+):** bắt buộc gắn **`width="<width>" height="<height>" loading="lazy" decoding="async"`** để tránh CLS và trì hoãn tải ngoài khung nhìn.
6. **Upload Idempotency & Audit Gate:**
   - Khi chạy lại job (retry), dùng `cms_media_id` hoặc `idempotency_key` sẵn có để tránh upload trùng file ảnh hoặc tạo 2 bản nháp trùng nhau.
   - Chỉ chuyển `publishing_state.status` sang `"exported_draft"` khi `audit_report.pass_for_draft == true`. Nếu `false`, khóa trạng thái ở `"blocked_audit_fail"` và báo người xử lý.

## 4. Đặc tả 5 Export Adapters

### 4.1. WordPress Adapter (REST API, dùng chung cho WooCommerce)
1. **Upload Media (idempotent):** Với mỗi ảnh đã có file cục bộ và chưa có `cms_media_id`, gọi `POST /wp-json/wp/v2/media` (kiểm tra trước tên file/hash nếu cần retry; header `Content-Disposition: attachment; filename="<filename_slug>"` lấy từ slug đã qua regex). Sau đó cập nhật `alt_text` và `caption` theo Media ID trả về. Kiểm tra trước xem hosting/WordPress có cho phép MIME `image/webp` không.
2. **Lắp nội dung & chống lặp Hero:** Chạy HTML Allowlist Sanitizer rồi thay `{{IMG_xx}}` bằng thẻ `<figure>` hoặc Gutenberg block `<!-- wp:image {"id":4822,"sizeSlug":"large"} -->`. Mặc định dùng `hero_render_mode: "omit_featured_in_body"`: gắn `cms_media_id` của ảnh `is_featured: true` vào `featured_media`, bỏ `{{IMG_01}}` khỏi thân bài. Ảnh thân bài giữ đủ `width`, `height`, `loading="lazy"`, `decoding="async"`.
3. **Tạo bản nháp:** Gọi `POST /wp-json/wp/v2/posts` với `status: "draft"`, `title: h1_title`, `slug: url_slug`, `excerpt`, `featured_media`, `tags` (ánh xạ/tạo ID từ `suggested_tags`), `content: content_html_resolved`. Tài khoản Application Password nên dùng quyền tối thiểu (`Author` hoặc `Editor`), không dùng `Administrator`.
4. **Metadata SEO & JSON-LD:** WordPress REST API mặc định không mở ghi đè trường meta của Yoast SEO hay RankMath nếu chưa đăng ký `register_meta` phía server. Không chèn thẻ `<script type="application/ld+json">` trực tiếp vào `post_content` (bộ lọc `wp_kses` của WordPress sẽ gỡ bỏ với user không có quyền `unfiltered_html`). Hãy truyền `meta_title`, `meta_description`, `article_schema_jsonld` và `faq_schema_jsonld` qua meta field hoặc hook của plugin SEO đã cấu hình sẵn.

### 4.2. Shopify Adapter (Admin API)
1. **Upload ảnh:** Dùng Shopify GraphQL Admin API theo luồng `stagedUploadsCreate` -> upload file nhị phân lên URL tạm -> `fileCreate` (truyền kèm `alt`). Vì `fileCreate` xử lý bất đồng bộ, cần kiểm tra `fileStatus` chuyển sang `READY` trước khi lấy CDN URL vĩnh viễn.
2. **Lắp nội dung & chống lặp Hero:** Chạy HTML Allowlist Sanitizer, thay `{{IMG_xx}}` bằng thẻ `<figure><img src="..." alt="..." width="..." height="..." loading="lazy" decoding="async" /><figcaption>...</figcaption></figure>`. Mặc định dùng `omit_featured_in_body` khi theme Shopify tự hiển thị `article.image`.
3. **Tạo bản nháp:** Dùng mutation GraphQL `articleCreate` trên `blogId` đích (tránh phụ thuộc REST Blog Article legacy đang dần ngừng hỗ trợ), truyền `title`, `handle` (`url_slug`), `body` (`content_html_resolved`), `summary` (`excerpt`), `tags`, `image` (cho ảnh `is_featured: true`), và bắt buộc đặt `isPublished: false` (nếu còn dùng REST ở hệ cũ thì đặt `published: false`) để bài nằm ở trạng thái draft/bản nháp chờ duyệt.
4. **Lưu ý SEO metafield:** Trước khi chạy tự động, xác nhận đúng khóa metafield SEO theo phiên bản Shopify Admin API của cửa hàng (`seo.title`/`seo.description` hoặc `global.title_tag`/`global.description_tag`).

### 4.3. Haravan Adapter (Blog / Article API)
1. **Luồng xử lý chung:** Chạy HTML Allowlist Sanitizer -> upload ảnh đã resize lấy URL CDN -> lắp `content_html_resolved` với `width`/`height`, `loading="lazy" decoding="async"` cho ảnh thân bài và `omit_featured_in_body` nếu theme tự render ảnh đại diện -> gọi API tạo bài viết trong Blog mục tiêu ở trạng thái draft/bản nháp (chưa xuất bản công khai).
2. **Cảnh báo kiểm chứng bắt buộc (không giả định API):** Tài liệu này **không xác thực trực tiếp** đường dẫn endpoint, phương thức upload ảnh nhị phân, tên trường metadata SEO hay OAuth scope của Haravan Developer API phiên bản hiện hành. Tuyệt đối không tự suy diễn URL endpoint hoặc cấu trúc payload. Trước khi lập trình Adapter Haravan, cần đối chiếu tài liệu API chính thức của cửa hàng đang tích hợp để chốt đủ 5 mục sau:
   - Đường dẫn endpoint và HTTP method cho upload media/files (hoặc xác nhận phải dùng CDN ngoài) và tạo/cập nhật blog article.
   - Tên trường chính xác cho cờ trạng thái bản nháp/chưa xuất bản và ảnh đại diện.
   - Tên trường hoặc metafield lưu `meta_title`, `meta_description` và schema JSON-LD.
   - OAuth scope tối thiểu cần cấp, rate limit và giới hạn kích thước payload.
   - Quy ước xử lý trùng `handle` (`url_slug`) để giữ idempotency khi retry.

### 4.4. Google Docs / Google Drive Adapter
1. Chuyển `content_markdown` sang file `.md` sạch sau khi thay các placeholder `{{IMG_xx}}` bằng đường dẫn URL ảnh HTTPS (hoặc đường dẫn file cục bộ nếu tool import hỗ trợ). Khử các liên kết nguy hiểm (`javascript:`, `data:`) trước khi import.
2. Dùng `hero_render_mode: "inline_featured_eager"` để giữ nguyên `IMG_01` ở đầu tài liệu (vì Google Docs không tự render ảnh đại diện như theme CMS).
3. Dùng file **`.png`** đã render cho `DIAGRAM_CODE` (Mermaid) thay vì giữ mã văn bản, vì trình chuyển đổi Markdown gốc của Google Drive không tự vẽ Mermaid thành hình và có thể không tương thích ổn định với `.webp`.
4. Chèn bảng thông tin đầu tài liệu gồm `seo_meta`, `writer_persona`, `pronoun_system`, tóm tắt `article_schema_jsonld`/`faq_schema_jsonld`, giữ nguyên các thẻ `[CẦN XÁC MINH: ...]` và `[REAL_PHOTO_NEEDED: ...]`, và gắn toàn bộ `audit_report` (gồm `voice_and_tone_check`, `unverified_claims_detected`, `ymyl_compliance_flags`, `human_action_items`) ở cuối tài liệu để biên tập viên duyệt trực tiếp.
5. Nếu dùng CLI tự động chuyển đổi (ví dụ công cụ dạng `gdocs mutate import-md`), cần kiểm tra môi trường vận hành có sẵn CLI đó trước khi cấu hình workflow; nếu không có thì gọi Google Drive/Docs API chính thức.

### 4.5. Word (`.docx`) Adapter
1. Chuẩn hóa đường dẫn ảnh cục bộ (`local_file_path`) bằng `basename` và kiểm tra nằm gọn trong thư mục output gốc để chặn path traversal.
2. Dùng `hero_render_mode: "inline_featured_eager"` và ưu tiên file **`.png`** cho `DIAGRAM_CODE` để tương thích tốt với các phiên bản Microsoft Word cũ.
3. Chạy `pandoc` (`pandoc input.md -o output.docx --resource-path=<output_dir>`) hoặc script `python-docx` đọc trực tiếp từ Canonical JSON để tạo 1 file `.docx` duy nhất gồm:
   - Trang bìa/tóm tắt: bảng `seo_meta`, `writer_persona`, `pronoun_system`, trạng thái `publishing_state.status`.
   - Thân bài kèm toàn bộ ảnh nhúng, giữ nguyên các đánh dấu `[CẦN XÁC MINH: ...]` và `[REAL_PHOTO_NEEDED: ...]`.
   - Phụ lục cuối tài liệu: checklist `audit_report` đầy đủ và khối JSON của `article_schema_jsonld` / `faq_schema_jsonld` để đội kỹ thuật dễ sao chép.
