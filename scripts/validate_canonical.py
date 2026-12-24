#!/usr/bin/env python3
"""Validator for Canonical Output JSON v2.0 and Omnichannel Repurposing Pack v2.1.

Usage:
    python validate_canonical.py <path-to-canonical.json>
    python validate_canonical.py --repurposing <path-to-repurposing-pack.json>
    python validate_canonical.py --self-test
"""

from __future__ import annotations

import copy
import datetime as dt
import importlib.metadata
import json
import pathlib
import re
import sys
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlparse

try:
    import jsonschema
    from jsonschema import Draft202012Validator, FormatChecker
    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False

SKILL_ROOT = pathlib.Path(__file__).resolve().parent.parent


def resolve_doc(filename: str) -> pathlib.Path:
    ref_path = SKILL_ROOT / "references" / filename
    if ref_path.is_file():
        return ref_path
    root_path = SKILL_ROOT / filename
    if root_path.is_file():
        return root_path
    raise FileNotFoundError(f"Could not locate reference document: {filename} (checked {ref_path} and {root_path})")


SCHEMA_DOC_NAME = "04-canonical-json-schema-va-adapters.md"
REPURPOSING_DOC_NAME = "06-omnichannel-repurposing-pack.md"

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SLOT_ID_RE = re.compile(r"^IMG_[0-9]{2,}$")
FILENAME_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*\.(webp|png|jpg|jpeg)$")
XSS_PATTERNS = [
    (re.compile(r"<\s*script\b", re.I), "<script> tag"),
    (re.compile(r"<\s*iframe\b", re.I), "<iframe> tag"),
    (re.compile(r"<\s*object\b", re.I), "<object> tag"),
    (re.compile(r"<\s*embed\b", re.I), "<embed> tag"),
    (re.compile(r"javascript\s*:", re.I), "javascript: URI"),
    (re.compile(r"vbscript\s*:", re.I), "vbscript: URI"),
    (re.compile(r"\bon[a-z]+\s*=", re.I), "inline event handler (on*=)"),
]
POSITIVE_CLEAN_MARKER = "clean text-free composition"


def extract_schema_and_example(md_path: pathlib.Path) -> tuple[dict[str, Any], dict[str, Any]]:
    text = md_path.read_text(encoding="utf-8")
    blocks = re.findall(r"```json\s*\n(.*?)\n```", text, re.S)
    if len(blocks) < 2:
        raise ValueError(f"Expected >=2 json blocks in {md_path}, found {len(blocks)}")
    return json.loads(blocks[0]), json.loads(blocks[1])


def matches_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def check_format(value: str, fmt: str) -> bool:
    if fmt == "date-time":
        try:
            dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
            return True
        except ValueError:
            return False
    if fmt == "uri":
        parsed = urlparse(value)
        return bool(parsed.scheme and parsed.netloc)
    return True


def validate_schema_fallback(data: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    """Recursive fallback validator when `jsonschema` package is unavailable."""
    errors: list[str] = []

    if "oneOf" in schema:
        matches = sum(1 for sub in schema["oneOf"] if not validate_schema_fallback(data, sub, path))
        if matches != 1:
            errors.append(f"{path}: matched {matches} branches of oneOf (expected 1)")
        return errors

    if "type" in schema:
        t = schema["type"]
        allowed = t if isinstance(t, list) else [t]
        if not any(matches_type(data, et) for et in allowed):
            errors.append(f"{path}: expected type {allowed}, got {type(data).__name__}")
            return errors

    if "const" in schema and data != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {data!r}")

    if "enum" in schema and data not in schema["enum"]:
        errors.append(f"{path}: value {data!r} not in enum {schema['enum']!r}")

    if isinstance(data, str):
        if "minLength" in schema and len(data) < schema["minLength"]:
            errors.append(f"{path}: length {len(data)} < minLength {schema['minLength']}")
        if "maxLength" in schema and len(data) > schema["maxLength"]:
            errors.append(f"{path}: length {len(data)} > maxLength {schema['maxLength']}")
        if "pattern" in schema and not re.search(schema["pattern"], data):
            errors.append(f"{path}: value {data!r} does not match pattern {schema['pattern']!r}")
        if "format" in schema and not check_format(data, schema["format"]):
            errors.append(f"{path}: value {data!r} fails format {schema['format']!r}")

    if isinstance(data, (int, float)) and not isinstance(data, bool):
        if "minimum" in schema and data < schema["minimum"]:
            errors.append(f"{path}: value {data} < minimum {schema['minimum']}")
        if "maximum" in schema and data > schema["maximum"]:
            errors.append(f"{path}: value {data} > maximum {schema['maximum']}")

    if isinstance(data, dict):
        props = schema.get("properties", {})
        for req in schema.get("required", []):
            if req not in data:
                errors.append(f"{path}: missing required property {req!r}")
        if schema.get("additionalProperties") is False:
            extra = set(data.keys()) - set(props.keys())
            if extra:
                errors.append(f"{path}: unexpected additional properties {sorted(extra)}")
        for k, v in data.items():
            if k in props:
                errors.extend(validate_schema_fallback(v, props[k], f"{path}.{k}"))

    if isinstance(data, list):
        if "minItems" in schema and len(data) < schema["minItems"]:
            errors.append(f"{path}: array length {len(data)} < minItems {schema['minItems']}")
        if "items" in schema:
            for idx, item in enumerate(data):
                errors.extend(validate_schema_fallback(item, schema["items"], f"{path}[{idx}]"))

    if "if" in schema and "then" in schema:
        if not validate_schema_fallback(data, schema["if"], path):
            errors.extend(validate_schema_fallback(data, schema["then"], path))

    return errors


def validate_against_json_schema(data: Any, schema: dict[str, Any]) -> list[str]:
    if HAS_JSONSCHEMA:
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        errs = sorted(validator.iter_errors(data), key=lambda e: list(e.absolute_path))
        formatted: list[str] = []
        for err in errs:
            loc = "$" + "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in err.absolute_path)
            formatted.append(f"{loc}: {err.message}")
        return formatted
    return validate_schema_fallback(data, schema)


class ImgCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.images: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "img":
            self.images.append({k.lower(): v for k, v in attrs})


def is_positive_int_attr(val: str | None) -> bool:
    return bool(val and val.isdigit() and int(val) >= 1)


def validate_canonical_domain_rules(doc: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    meta = doc.get("meta") if isinstance(doc.get("meta"), dict) else {}
    if meta.get("schema_version") != "2.0":
        errors.append("meta.schema_version must equal '2.0'")

    seo = doc.get("seo_meta") if isinstance(doc.get("seo_meta"), dict) else {}
    title = seo.get("meta_title")
    if isinstance(title, str):
        if len(title) > 70:
            errors.append(f"seo_meta.meta_title length {len(title)} exceeds hard ceiling 70")
        elif len(title) > 60:
            warnings.append(f"seo_meta.meta_title length {len(title)} exceeds soft target 60")
    desc = seo.get("meta_description")
    if isinstance(desc, str):
        if len(desc) > 170:
            errors.append(f"seo_meta.meta_description length {len(desc)} exceeds hard ceiling 170")
        elif len(desc) < 140 or len(desc) > 155:
            warnings.append(f"seo_meta.meta_description length {len(desc)} outside soft target 140-155")
    slug = seo.get("url_slug")
    if isinstance(slug, str) and not SLUG_RE.match(slug):
        errors.append(f"seo_meta.url_slug {slug!r} fails safe slug regex")

    ctx = doc.get("input_context") if isinstance(doc.get("input_context"), dict) else {}
    selected_style = ctx.get("visual_style_preset_selected")

    featured_urls: set[str] = set()
    images = doc.get("images") if isinstance(doc.get("images"), list) else []
    for idx, img in enumerate(images):
        if not isinstance(img, dict):
            continue
        slot_id = img.get("slot_id")
        if isinstance(slot_id, str) and not SLOT_ID_RE.match(slot_id):
            errors.append(f"images[{idx}].slot_id {slot_id!r} fails pattern")
        fname = img.get("filename_slug")
        if isinstance(fname, str) and not FILENAME_SLUG_RE.match(fname):
            errors.append(f"images[{idx}].filename_slug {fname!r} fails safe filename regex")
        uploaded_url = img.get("uploaded_url")
        if uploaded_url is not None:
            w, h = img.get("width"), img.get("height")
            if not (matches_type(w, "integer") and w >= 1 and matches_type(h, "integer") and h >= 1):
                errors.append(f"images[{idx}] has uploaded_url but width/height are not positive integers")
            if img.get("is_featured") is True and isinstance(uploaded_url, str):
                featured_urls.add(uploaded_url)
        if img.get("asset_type") == "AI_IMAGE" and selected_style != "CUSTOM":
            prompt = img.get("positive_prompt_en") or ""
            if POSITIVE_CLEAN_MARKER not in prompt:
                errors.append(
                    f"images[{idx}].positive_prompt_en missing affirmative marker {POSITIVE_CLEAN_MARKER!r}"
                )

    article = doc.get("article") if isinstance(doc.get("article"), dict) else {}
    faq_items = article.get("faq_items")
    faq_ld = article.get("faq_schema_jsonld")
    if (not faq_items) and faq_ld == {}:
        errors.append("article.faq_schema_jsonld must be null (not {}) when faq_items is empty")

    for field in ("content_html_clean", "content_html_resolved"):
        html = article.get(field)
        if isinstance(html, str):
            for pat, label in XSS_PATTERNS:
                if pat.search(html):
                    errors.append(f"article.{field} contains unsafe XSS pattern: {label}")

    resolved = article.get("content_html_resolved")
    if isinstance(resolved, str):
        parser = ImgCollector()
        parser.feed(resolved)
        for idx, attrs in enumerate(parser.images):
            src = attrs.get("src") or ""
            if not is_positive_int_attr(attrs.get("width")) or not is_positive_int_attr(attrs.get("height")):
                errors.append(f"content_html_resolved <img>[{idx}] ({src!r}) missing positive integer width/height")
            is_hero = (attrs.get("fetchpriority") or "").lower() == "high" or src in featured_urls
            if is_hero and (attrs.get("loading") or "").lower() == "lazy":
                errors.append(f"content_html_resolved hero <img>[{idx}] ({src!r}) must NOT use loading='lazy'")

    audit = doc.get("audit_report") if isinstance(doc.get("audit_report"), dict) else {}
    pub = doc.get("publishing_state") if isinstance(doc.get("publishing_state"), dict) else {}
    if audit.get("pass_for_draft") is False and pub.get("status") != "blocked_audit_fail":
        errors.append("publishing_state.status must be 'blocked_audit_fail' when audit_report.pass_for_draft is false")

    return errors, warnings


def validate_canonical(doc: dict[str, Any], schema: dict[str, Any]) -> tuple[list[str], list[str]]:
    schema_errors = validate_against_json_schema(doc, schema)
    domain_errors, warnings = validate_canonical_domain_rules(doc)
    return list(dict.fromkeys(schema_errors + domain_errors)), warnings


def validate_repurposing(doc: dict[str, Any], schema: dict[str, Any]) -> tuple[list[str], list[str]]:
    schema_errors = validate_against_json_schema(doc, schema)
    warnings: list[str] = []
    video = doc.get("short_video_script") if isinstance(doc.get("short_video_script"), dict) else {}
    hook = video.get("hook_0_3s")
    if isinstance(hook, str) and len(hook.split()) > 15:
        warnings.append(f"short_video_script.hook_0_3s has {len(hook.split())} words (target <= 15)")
    return schema_errors, warnings


def run_self_test() -> int:
    engine = (
        f"jsonschema {importlib.metadata.version('jsonschema')} (Draft202012Validator + FormatChecker)"
        if HAS_JSONSCHEMA
        else "builtin fallback"
    )
    print(f"[INFO] Schema engine: {engine}")

    schema_04, example_04 = extract_schema_and_example(resolve_doc(SCHEMA_DOC_NAME))
    errs, warns = validate_canonical(example_04, schema_04)
    if errs:
        print("SELF-TEST FAILED: canonical example in 04 produced errors:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"[PASS] Canonical example from 04 (errors=0, warnings={len(warns)})")

    negative_cases: list[tuple[str, Any]] = []

    c1 = copy.deepcopy(example_04)
    c1["images"][0]["width"] = None
    negative_cases.append(("uploaded_url with null width", c1))

    c2 = copy.deepcopy(example_04)
    c2["article"]["content_html_resolved"] = c2["article"]["content_html_resolved"].replace(
        'fetchpriority="high"', 'fetchpriority="high" loading="lazy"', 1
    )
    negative_cases.append(("hero <img> with loading='lazy'", c2))

    c3 = copy.deepcopy(example_04)
    c3["article"]["content_html_clean"] += '\n<script>alert(1)</script>'
    negative_cases.append(("XSS <script> injection in HTML", c3))

    c4 = copy.deepcopy(example_04)
    c4["audit_report"]["pass_for_draft"] = False
    c4["publishing_state"]["status"] = "exported_draft"
    negative_cases.append(("pass_for_draft=false with exported_draft", c4))

    c5 = copy.deepcopy(example_04)
    c5["seo_meta"]["url_slug"] = "../evil-slug"
    negative_cases.append(("path traversal url_slug", c5))

    for name, mutated in negative_cases:
        m_errs, _ = validate_canonical(mutated, schema_04)
        if not m_errs:
            print(f"[FAIL] Negative case was NOT rejected: {name}", file=sys.stderr)
            return 1
        print(f"[PASS] Rejected '{name}' ({m_errs[0]})")

    schema_06, example_06 = extract_schema_and_example(resolve_doc(REPURPOSING_DOC_NAME))
    r_errs, r_warns = validate_repurposing(example_06, schema_06)
    if r_errs:
        print("SELF-TEST FAILED: repurposing example in 06 produced errors:", file=sys.stderr)
        for e in r_errs:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"[PASS] Repurposing example from 06 (errors=0, warnings={len(r_warns)})")

    r_bad = copy.deepcopy(example_06)
    r_bad["email_newsletter"]["subject_lines"] = ["Only one subject line"]
    rb_errs, _ = validate_repurposing(r_bad, schema_06)
    if not rb_errs:
        print("[FAIL] Repurposing negative case was NOT rejected", file=sys.stderr)
        return 1
    print(f"[PASS] Rejected 'repurposing email subject_lines < 2' ({rb_errs[0]})")

    print("SELF-TEST PASSED (100%)")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "--self-test":
        return run_self_test()

    if len(argv) == 3 and argv[1] == "--repurposing":
        target = pathlib.Path(argv[2])
        if not target.is_file():
            print(f"ERROR: file not found: {target}", file=sys.stderr)
            return 2
        schema_06, _ = extract_schema_and_example(resolve_doc(REPURPOSING_DOC_NAME))
        doc = json.loads(target.read_text(encoding="utf-8"))
        errors, warnings = validate_repurposing(doc, schema_06)
    elif len(argv) == 2:
        target = pathlib.Path(argv[1])
        if not target.is_file():
            print(f"ERROR: file not found: {target}", file=sys.stderr)
            return 2
        schema_04, _ = extract_schema_and_example(resolve_doc(SCHEMA_DOC_NAME))
        doc = json.loads(target.read_text(encoding="utf-8"))
        errors, warnings = validate_canonical(doc, schema_04)
    else:
        print(
            "Usage: python validate_canonical.py <file.json> | --repurposing <pack.json> | --self-test",
            file=sys.stderr,
        )
        return 2

    for w in warnings:
        print(f"[WARN] {w}")
    if errors:
        for e in errors:
            print(f"[ERROR] {e}", file=sys.stderr)
        print(f"VALIDATION FAILED ({len(errors)} errors, {len(warnings)} warnings)", file=sys.stderr)
        return 1

    print(f"VALIDATION PASSED (0 errors, {len(warnings)} warnings)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
