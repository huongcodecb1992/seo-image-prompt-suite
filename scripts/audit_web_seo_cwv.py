#!/usr/bin/env python3
"""Static HTML / local URL SEO, JSON-LD, CWV image and copy-hygiene auditor.

Usage:
    python audit_web_seo_cwv.py <html-file-or-dir-or-url> [--json]
    python audit_web_seo_cwv.py --self-test
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import urllib.request
from html.parser import HTMLParser
from typing import Any

PLACEHOLDER_PATTERNS = [
    (re.compile(r"\blorem ipsum\b", re.I), "leftover 'Lorem ipsum'"),
    (re.compile(r"\{\{IMG_"), "unresolved {{IMG_xx}} placeholder"),
    (re.compile(r"\[CẦN XÁC MINH", re.I), "unresolved [CẦN XÁC MINH] tag"),
    (re.compile(r"\[REAL_PHOTO_NEEDED", re.I), "unresolved [REAL_PHOTO_NEEDED] tag"),
]
AI_SLOP_PATTERNS = [
    (re.compile(r"trong thời đại 4\.0", re.I), "cliché 'trong thời đại 4.0'"),
    (re.compile(r"không thể phủ nhận rằng", re.I), "cliché 'không thể phủ nhận rằng'"),
]
ALT_CLICHE_RE = re.compile(r"^\s*hình ảnh minh họa\b", re.I)


class SEOHTMLAuditor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.html_lang: str | None = None
        self.in_title = False
        self.title_parts: list[str] = []
        self.title_count = 0
        self.meta_description: str | None = None
        self.canonical_href: str | None = None
        self.og_props: dict[str, str] = {}
        self.in_h1 = False
        self.current_h1: list[str] = []
        self.h1_texts: list[str] = []
        self.in_ld_json = False
        self.current_ld: list[str] = []
        self.ld_blocks: list[str] = []
        self.images: list[dict[str, str | None]] = []
        self.skip_text_depth = 0
        self.visible_text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        ad = {k.lower(): v for k, v in attrs}

        if t == "html":
            self.html_lang = (ad.get("lang") or "").strip() or None
        elif t == "title":
            self.in_title = True
            self.title_count += 1
        elif t == "meta":
            name = (ad.get("name") or "").lower()
            prop = (ad.get("property") or "").lower()
            content = (ad.get("content") or "").strip()
            if name == "description" and content:
                self.meta_description = content
            if prop.startswith("og:") and content:
                self.og_props[prop] = content
        elif t == "link":
            rel = (ad.get("rel") or "").lower().split()
            href = (ad.get("href") or "").strip()
            if "canonical" in rel and href:
                self.canonical_href = href
        elif t == "h1":
            self.in_h1 = True
            self.current_h1 = []
        elif t == "script":
            self.skip_text_depth += 1
            if (ad.get("type") or "").lower() == "application/ld+json":
                self.in_ld_json = True
                self.current_ld = []
        elif t == "style":
            self.skip_text_depth += 1
        elif t == "img":
            self.images.append(ad)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self.in_title = False
        elif t == "h1" and self.in_h1:
            self.in_h1 = False
            self.h1_texts.append("".join(self.current_h1).strip())
        elif t == "script":
            if self.in_ld_json:
                self.in_ld_json = False
                self.ld_blocks.append("".join(self.current_ld).strip())
            if self.skip_text_depth > 0:
                self.skip_text_depth -= 1
        elif t == "style" and self.skip_text_depth > 0:
            self.skip_text_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_h1:
            self.current_h1.append(data)
        if self.in_ld_json:
            self.current_ld.append(data)
        if self.skip_text_depth == 0:
            self.visible_text_parts.append(data)


def _is_pos_int(val: str | None) -> bool:
    return bool(val and val.isdigit() and int(val) > 0)


def audit_html(html: str, label: str = "<input>") -> dict[str, Any]:
    parser = SEOHTMLAuditor()
    parser.feed(html)

    errors: list[str] = []
    warnings: list[str] = []

    if not parser.html_lang:
        errors.append("Missing <html lang='...'>")

    title = "".join(parser.title_parts).strip()
    if parser.title_count != 1 or not title:
        errors.append(f"Expected exactly 1 non-empty <title>, found {parser.title_count}")
    elif len(title) < 15:
        warnings.append(f"<title> is short ({len(title)} < 15 chars)")
    elif len(title) > 70:
        errors.append(f"<title> too long ({len(title)} > 70 chars)")
    elif len(title) > 60:
        warnings.append(f"<title> exceeds soft target ({len(title)} > 60 chars)")

    if not parser.meta_description:
        errors.append("Missing <meta name='description'>")
    elif len(parser.meta_description) > 170:
        errors.append(f"meta description too long ({len(parser.meta_description)} > 170 chars)")
    elif len(parser.meta_description) < 120 or len(parser.meta_description) > 158:
        warnings.append(f"meta description outside optimal 120-158 chars ({len(parser.meta_description)})")

    if not parser.canonical_href:
        warnings.append("Missing <link rel='canonical'>")
    for prop in ("og:title", "og:description", "og:image"):
        if prop not in parser.og_props:
            warnings.append(f"Missing <meta property='{prop}'>")

    non_empty_h1 = [h for h in parser.h1_texts if h]
    if len(non_empty_h1) != 1:
        errors.append(f"Expected exactly 1 non-empty <h1>, found {len(non_empty_h1)}")

    for idx, raw in enumerate(parser.ld_blocks):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"JSON-LD[{idx}] invalid JSON: {exc.msg}")
            continue
        if not isinstance(data, dict) or not data:
            errors.append(f"JSON-LD[{idx}] must be a non-empty JSON object")
            continue
        if "@context" not in data:
            errors.append(f"JSON-LD[{idx}] missing @context")
        nodes = data.get("@graph") if isinstance(data.get("@graph"), list) else [data]
        if "@graph" not in data and "@type" not in data:
            errors.append(f"JSON-LD[{idx}] missing @type or @graph")
        for node in nodes:
            if not isinstance(node, dict):
                continue
            author = node.get("author")
            if isinstance(author, dict) and author.get("@type") == "Organization" and author.get("jobTitle"):
                errors.append(f"JSON-LD[{idx}] Organization author must not include non-null jobTitle")

    for idx, img in enumerate(parser.images):
        src = img.get("src") or ""
        if not (_is_pos_int(img.get("width")) and _is_pos_int(img.get("height"))):
            errors.append(f"<img>[{idx}] ({src!r}) missing positive integer width/height")
        alt = img.get("alt")
        if alt is None:
            warnings.append(f"<img>[{idx}] ({src!r}) missing alt attribute")
        elif ALT_CLICHE_RE.search(alt):
            warnings.append(f"<img>[{idx}] ({src!r}) alt starts with cliché 'hình ảnh minh họa'")
        loading = (img.get("loading") or "").lower()
        fetchpriority = (img.get("fetchpriority") or "").lower()
        is_hero = fetchpriority == "high" or idx == 0
        if is_hero and loading == "lazy":
            errors.append(f"Hero/first <img>[{idx}] ({src!r}) must NOT use loading='lazy'")
        if idx > 0 and not is_hero and loading != "lazy":
            warnings.append(f"Below-the-fold <img>[{idx}] ({src!r}) should use loading='lazy'")

    visible_text = " ".join(parser.visible_text_parts)
    for pat, desc in PLACEHOLDER_PATTERNS:
        if pat.search(visible_text):
            errors.append(f"Copy hygiene failure: {desc}")
    for pat, desc in AI_SLOP_PATTERNS:
        if pat.search(visible_text):
            warnings.append(f"AI-slop warning: {desc}")

    return {
        "target": label,
        "pass": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "title_length": len(title),
            "meta_desc_length": len(parser.meta_description or ""),
            "h1_count": len(non_empty_h1),
            "json_ld_count": len(parser.ld_blocks),
            "img_count": len(parser.images),
        },
    }


GOOD_HTML = """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <title>Cách chọn máy lọc không khí phòng ngủ đúng diện tích</title>
  <meta name="description" content="Hướng dẫn chọn máy lọc không khí cho phòng ngủ 15-25 m2 dựa trên độ ồn ngủ dưới 30 dB, màng HEPA H13 và chỉ số CADR thực tế.">
  <link rel="canonical" href="https://example.com/may-loc-khong-khi-phong-ngu">
  <meta property="og:title" content="Cách chọn máy lọc không khí phòng ngủ đúng diện tích">
  <meta property="og:description" content="3 tiêu chí thực tế giúp chọn máy lọc phòng ngủ chạy êm suốt đêm.">
  <meta property="og:image" content="https://example.com/images/hero.webp">
  <script type="application/ld+json">
  {"@context":"https://schema.org","@type":"Article","headline":"Cách chọn máy lọc không khí phòng ngủ","author":{"@type":"Organization","name":"Biên tập Kỹ thuật"}}
  </script>
</head>
<body>
  <h1>Cách chọn máy lọc không khí phòng ngủ đúng diện tích</h1>
  <img src="https://example.com/images/hero.webp" alt="Phòng ngủ sáng thoáng với ánh sáng ban ngày" width="1200" height="675" fetchpriority="high" decoding="async">
  <p>Phòng 15 đến 25 mét vuông cần máy lọc có độ ồn chế độ ngủ dưới 30 dB để chạy êm cả đêm.</p>
  <img src="https://example.com/images/detail.webp" alt="Góc đặt máy thoáng cách tường 20 cm" width="1000" height="750" loading="lazy" decoding="async">
</body>
</html>"""


def run_self_test() -> int:
    ok = audit_html(GOOD_HTML, "good.html")
    if not ok["pass"] or ok["warnings"]:
        print(f"[FAIL] Reference GOOD_HTML failed: {ok}", file=sys.stderr)
        return 1
    print("[PASS] Reference GOOD_HTML (errors=0, warnings=0)")

    cases = [
        ("hero loading='lazy'", GOOD_HTML.replace('fetchpriority="high"', 'fetchpriority="high" loading="lazy"')),
        ("missing width/height", GOOD_HTML.replace('width="1000" height="750"', "")),
        ("broken JSON-LD", GOOD_HTML.replace('"author":', '"author": {BROKEN')),
        (
            "multiple h1 + missing meta description",
            GOOD_HTML.replace('<meta name="description" content="Hướng dẫn chọn máy lọc không khí cho phòng ngủ 15-25 m2 dựa trên độ ồn ngủ dưới 30 dB, màng HEPA H13 và chỉ số CADR thực tế.">', "").replace("</body>", "<h1>Thứ hai</h1></body>"),
        ),
        ("leftover Lorem ipsum", GOOD_HTML.replace("</body>", "<p>Lorem ipsum dolor sit amet.</p></body>")),
    ]
    for name, html in cases:
        res = audit_html(html, name)
        if res["pass"]:
            print(f"[FAIL] Defective HTML was NOT rejected: {name}", file=sys.stderr)
            return 1
        print(f"[PASS] Rejected '{name}' ({res['errors'][0]})")

    print("WEB SEO/CWV SELF-TEST PASSED (100%)")
    return 0


def load_targets(arg: str) -> list[tuple[str, str]]:
    if arg.startswith(("http://", "https://")):
        with urllib.request.urlopen(arg, timeout=15) as resp:  # nosec B310
            charset = resp.headers.get_content_charset() or "utf-8"
            return [(arg, resp.read().decode(charset, errors="replace"))]
    p = pathlib.Path(arg)
    if p.is_file():
        return [(str(p), p.read_text(encoding="utf-8"))]
    if p.is_dir():
        files = sorted(list(p.rglob("*.html")) + list(p.rglob("*.htm")))
        return [(str(f), f.read_text(encoding="utf-8")) for f in files]
    raise FileNotFoundError(f"Target not found: {arg}")


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "--self-test":
        return run_self_test()

    args = [a for a in argv[1:] if a != "--json"]
    as_json = "--json" in argv[1:]
    if len(args) != 1:
        print("Usage: python audit_web_seo_cwv.py <html-file-or-dir-or-url> [--json] | --self-test", file=sys.stderr)
        return 2

    targets = load_targets(args[0])
    if not targets:
        print("No HTML files found.", file=sys.stderr)
        return 2

    results = [audit_html(content, label) for label, content in targets]
    all_pass = all(r["pass"] for r in results)

    if as_json:
        print(json.dumps({"pass": all_pass, "results": results}, ensure_ascii=False, indent=2))
    else:
        for r in results:
            status = "PASS" if r["pass"] else "FAIL"
            print(f"[{status}] {r['target']} (errors={len(r['errors'])}, warnings={len(r['warnings'])})")
            for e in r["errors"]:
                print(f"  [ERROR] {e}")
            for w in r["warnings"]:
                print(f"  [WARN]  {w}")

    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
