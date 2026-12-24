# Cổng Kiểm Thử SEO & CWV Tự Động Trên Trình Duyệt Cho Web (v2.1)

Tài liệu này mô tả cổng kiểm tra kỹ thuật sau khi dựng mới hoặc chỉnh sửa bất kỳ trang web nào có nội dung hiển thị (HTML tĩnh, Next.js, Astro, Laravel Blade, Shopify Liquid, WordPress). Cổng này đi kèm với kiểm thử giao diện trên trình duyệt thực tế (`Playwright` / `Chrome DevTools MCP`) và đi kèm script chạy dòng lệnh `scripts/audit_web_seo_cwv.py`.

## 1. Bảng 10 tiêu chí Pass / Fail

| # | Hạng mục | Mức độ | Điều kiện ĐẠT | Dấu hiệu lỗi cần sửa ngay |
|---|---|---|---|---|
| 1 | Ngôn ngữ tài liệu | Chặn cứng | Thẻ `<html lang="vi">` (hoặc mã ngôn ngữ đúng của trang) | Thiếu thuộc tính `lang` trên `<html>` |
| 2 | Thẻ `<title>` | Chặn cứng | Tồn tại đúng 1 `<title>`, độ dài `15–70` ký tự (tối ưu `<= 60`) | Thiếu `<title>`, rỗng hoặc dài quá 70 ký tự |
| 3 | `<meta name="description">` | Chặn cứng | Tồn tại, không rỗng, độ dài `<= 170` ký tự (tối ưu `120–158`) | Thiếu meta description hoặc nhồi quá 170 ký tự |
| 4 | Canonical & Open Graph | Cao | Có `<link rel="canonical">`, `og:title`, `og:description`, `og:image` | Thiếu canonical hoặc mất `og:image` khi chia sẻ |
| 5 | Cấu trúc tiêu đề `<h1>` | Chặn cứng | Đúng **1 thẻ `<h1>`** có chữ hiển thị rõ | 0 thẻ `<h1>` hoặc từ 2 thẻ `<h1>` trở lên |
| 6 | JSON-LD Structured Data | Chặn cứng | Mọi `<script type="application/ld+json">` parse JSON hợp lệ, không rỗng `{}`; có `@context` và `@type` (hoặc `@graph`) | Vỡ cú pháp JSON, quên escape `<\/`, `Organization` chứa `jobTitle` khác `null`, hoặc bịa `aggregateRating` |
| 7 | Ảnh Hero / Above-the-fold (LCP) | Chặn cứng | Có `width` và `height` nguyên dương; **không gắn `loading="lazy"`**; ưu tiên `fetchpriority="high"` | Ảnh đầu màn hình có `loading="lazy"` làm chậm LCP |
| 8 | Ảnh dưới fold (CLS & Lazy) | Chặn cứng / Cao | Mọi `<img>` có `width` và `height` nguyên dương, có `alt` mô tả thật (không mở đầu `"hình ảnh minh họa"`). Ảnh dưới fold dùng `loading="lazy" decoding="async"` | Thiếu `width`/`height` gây nhảy bố cục (CLS) hoặc ảnh tải lỗi (`naturalWidth === 0`) |
| 9 | Vệ sinh copy & placeholder | Chặn cứng | `0` cụm `Lorem ipsum`, `0` thẻ nháp (`{{IMG_`, `[CẦN XÁC MINH`, `[REAL_PHOTO_NEEDED`, `TODO`) | Sót chữ mẫu hoặc placeholder biên tập trên trang chạy thật |
| 10 | Dấu hiệu văn AI nặng | Cao | `0` cụm mở bài sáo kiểu `"trong thời đại 4.0"`, `"không chỉ... mà còn"` lặp dày hoặc mất nhất quán xưng hô | Lẫn ngôi `bạn / mình / người dùng` hoặc văn mẫu máy móc |

## 2. Chạy kiểm tra tự động bằng `scripts/audit_web_seo_cwv.py`

Script đọc trực tiếp file `.html`, cả thư mục build tĩnh (`.html`/`.htm`) hoặc URL đang chạy local (`http://localhost:...`):

```powershell
# Kiểm tra 1 file HTML
C:\Python314\python.exe "C:\Users\Admin\.gemini\config\skills\seo-image-prompt-suite\scripts\audit_web_seo_cwv.py" ".\dist\index.html"

# Kiểm tra cả thư mục build tĩnh và xuất báo cáo JSON
C:\Python314\python.exe "C:\Users\Admin\.gemini\config\skills\seo-image-prompt-suite\scripts\audit_web_seo_cwv.py" ".\dist" --json

# Kiểm tra URL dev server local
C:\Python314\python.exe "C:\Users\Admin\.gemini\config\skills\seo-image-prompt-suite\scripts\audit_web_seo_cwv.py" "http://127.0.0.1:4321/"

# Chạy bộ tự kiểm chứng của script (1 trang chuẩn + 5 trang lỗi giả lập)
C:\Python314\python.exe "C:\Users\Admin\.gemini\config\skills\seo-image-prompt-suite\scripts\audit_web_seo_cwv.py" --self-test
```

## 3. Snippet JavaScript kiểm tra DOM thực tế trên Trình duyệt

Dán vào `page.evaluate(...)` (Playwright) hoặc `evaluate_script` (Chrome DevTools MCP) sau khi trang đã render và hydrate xong. Snippet này bắt được cả lỗi ảnh thật nằm trong viewport đầu tiên nhưng bị gắn `loading="lazy"` và ảnh vỡ (`naturalWidth === 0`):

```javascript
(() => {
  const errors = [];
  const warnings = [];
  const htmlLang = document.documentElement.getAttribute('lang')?.trim() || '';
  if (!htmlLang) errors.push('Missing <html lang="...">');

  const title = document.title.trim();
  if (!title) errors.push('Missing <title>');
  else if (title.length > 70) errors.push(`<title> too long (${title.length} > 70)`);
  else if (title.length > 60) warnings.push(`<title> over soft target (${title.length} > 60)`);

  const metaDesc = document.querySelector('meta[name="description"]')?.getAttribute('content')?.trim() || '';
  if (!metaDesc) errors.push('Missing meta description');
  else if (metaDesc.length > 170) errors.push(`meta description too long (${metaDesc.length} > 170)`);

  if (!document.querySelector('link[rel="canonical"]')?.getAttribute('href')) {
    warnings.push('Missing <link rel="canonical">');
  }
  for (const prop of ['og:title', 'og:description', 'og:image']) {
    if (!document.querySelector(`meta[property="${prop}"]`)?.getAttribute('content')?.trim()) {
      warnings.push(`Missing meta property="${prop}"`);
    }
  }

  const h1s = [...document.querySelectorAll('h1')].filter((el) => el.textContent.trim().length > 0);
  if (h1s.length !== 1) errors.push(`Expected exactly 1 non-empty <h1>, found ${h1s.length}`);

  const ldScripts = [...document.querySelectorAll('script[type="application/ld+json"]')];
  ldScripts.forEach((s, i) => {
    try {
      const data = JSON.parse(s.textContent);
      if (!data || typeof data !== 'object' || Object.keys(data).length === 0) {
        errors.push(`JSON-LD[${i}] is empty`);
      }
      const nodes = Array.isArray(data['@graph']) ? data['@graph'] : [data];
      for (const n of nodes) {
        if (n?.author?.['@type'] === 'Organization' && n.author.jobTitle) {
          errors.push(`JSON-LD[${i}] Organization author must not include jobTitle`);
        }
      }
    } catch (e) {
      errors.push(`JSON-LD[${i}] invalid JSON: ${e.message}`);
    }
  });

  const imgs = [...document.querySelectorAll('img')];
  let lazyAboveFold = 0;
  let brokenImgs = 0;
  imgs.forEach((img, i) => {
    const src = img.getAttribute('src') || '';
    const w = parseInt(img.getAttribute('width') || '0', 10);
    const h = parseInt(img.getAttribute('height') || '0', 10);
    if (!(w > 0 && h > 0)) errors.push(`img[${i}] (${src}) missing positive width/height`);
    if (img.getAttribute('alt') === null) warnings.push(`img[${i}] (${src}) missing alt attribute`);
    const rect = img.getBoundingClientRect();
    const inInitialViewport = rect.width > 0 && rect.height > 0 && rect.top < window.innerHeight;
    const isLazy = (img.getAttribute('loading') || '').toLowerCase() === 'lazy';
    const isHigh = (img.getAttribute('fetchpriority') || '').toLowerCase() === 'high';
    if ((inInitialViewport || isHigh) && isLazy) {
      lazyAboveFold += 1;
      errors.push(`Above-the-fold/hero img[${i}] (${src}) uses loading="lazy"`);
    }
    if (img.complete && img.naturalWidth === 0) {
      brokenImgs += 1;
      errors.push(`Broken img[${i}] (${src}) naturalWidth === 0`);
    }
  });

  const bodyText = document.body?.innerText || '';
  for (const bad of [/lorem ipsum/i, /\{\{IMG_/, /\[CẦN XÁC MINH/, /\[REAL_PHOTO_NEEDED/]) {
    if (bad.test(bodyText)) errors.push(`Leftover draft/placeholder matched ${bad}`);
  }

  return {
    pass: errors.length === 0,
    errors,
    warnings,
    stats: {
      titleLength: title.length,
      metaDescLength: metaDesc.length,
      h1Count: h1s.length,
      jsonLdCount: ldScripts.length,
      imgCount: imgs.length,
      lazyAboveFold,
      brokenImgs
    }
  };
})();
```
