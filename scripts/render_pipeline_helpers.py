#!/usr/bin/env python3
"""Deterministic pipeline helpers: Markdown -> safe HTML (nh3) and Mermaid -> PNG (mmdc).

Usage:
    python render_pipeline_helpers.py sanitize-html <input.html|->
    python render_pipeline_helpers.py md-to-safe-html <input.md|->
    python render_pipeline_helpers.py render-mermaid <input.mmd> <output.png>
    python render_pipeline_helpers.py --self-test
"""

from __future__ import annotations

import pathlib
import shutil
import subprocess
import sys
import tempfile

import markdown as md_lib
import nh3

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PUPPETEER_CONFIG = SCRIPT_DIR / "puppeteer-config.json"

ALLOWED_TAGS = {
    "h2", "h3", "h4", "p", "br",
    "ul", "ol", "li", "strong", "b", "em", "i",
    "blockquote", "code", "pre",
    "table", "thead", "tbody", "tr", "th", "td",
    "a", "figure", "figcaption", "img",
}
ALLOWED_ATTRIBUTES = {
    "a": {"href", "title"},
    "th": {"colspan", "rowspan", "scope"},
    "td": {"colspan", "rowspan"},
    "img": {"src", "alt", "width", "height", "loading", "decoding", "fetchpriority"},
}
ALLOWED_URL_SCHEMES = {"http", "https", "mailto"}


def sanitize_html(raw_html: str) -> str:
    """Clean LLM/CMS HTML strictly using the v2.0 allowlist."""
    return nh3.clean(
        raw_html,
        tags=ALLOWED_TAGS,
        attributes=ALLOWED_ATTRIBUTES,
        url_schemes=ALLOWED_URL_SCHEMES,
        clean_content_tags={"script", "style", "iframe", "object", "embed", "svg"},
        link_rel="noopener noreferrer",
    )


def md_to_safe_html(raw_md: str) -> str:
    """Convert Markdown to HTML deterministically, then sanitize with nh3."""
    rendered = md_lib.markdown(raw_md, extensions=["tables", "fenced_code"])
    return sanitize_html(rendered)


def find_mmdc() -> str:
    for candidate in ("mmdc.cmd", "mmdc"):
        found = shutil.which(candidate)
        if found:
            return found
    npm_default = pathlib.Path.home() / "AppData" / "Roaming" / "npm" / "mmdc.cmd"
    if npm_default.is_file():
        return str(npm_default)
    raise FileNotFoundError("mmdc (mermaid-cli) not found. Install with: npm install -g @mermaid-js/mermaid-cli")


def render_mermaid_to_png(mmd_path: pathlib.Path, png_path: pathlib.Path) -> None:
    mmdc = find_mmdc()
    cmd = [mmdc, "-i", str(mmd_path), "-o", str(png_path), "-b", "white", "-s", "2"]
    if PUPPETEER_CONFIG.is_file():
        cmd.extend(["-p", str(PUPPETEER_CONFIG)])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"mmdc failed (exit {proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}")


def _read_arg(arg: str) -> str:
    if arg == "-":
        return sys.stdin.read()
    return pathlib.Path(arg).read_text(encoding="utf-8")


def run_self_test() -> int:
    sample_md = """## Tiêu đề kiểm thử

Đoạn văn bình thường với **chữ đậm**.

| Thông số | Giá trị |
|---|---|
| Độ ồn | < 30 dB |

<script>alert('xss')</script>
<img src="x" onerror="alert(1)" alt="ảnh lỗi">
<a href="javascript:alert(2)">Bấm vào đây</a>
"""
    safe = md_to_safe_html(sample_md)
    assert "<h2>Tiêu đề kiểm thử</h2>" in safe, f"Missing heading in: {safe}"
    assert "<table>" in safe and "Độ ồn" in safe, f"Missing table in: {safe}"
    for forbidden in ("<script", "alert(", "onerror=", "javascript:"):
        assert forbidden.lower() not in safe.lower(), f"XSS payload leaked ({forbidden!r}) in: {safe}"
    print("[PASS] Markdown -> safe HTML (tables/headings preserved, 100% XSS stripped by nh3)")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = pathlib.Path(tmp)
        mmd_file = tmp_dir / "diagram.mmd"
        png_file = tmp_dir / "diagram.png"
        mmd_file.write_text(
            'flowchart LR\n  step_1["Bước 1: Làm sạch dữ liệu (CSV)"] --> step_2["Bước 2: Đồng bộ CRM"]\n',
            encoding="utf-8",
        )
        render_mermaid_to_png(mmd_file, png_file)
        data = png_file.read_bytes()
        assert data.startswith(b"\x89PNG\r\n\x1a\n"), "Output is not a valid PNG file"
        from PIL import Image
        with Image.open(png_file) as img:
            w, h = img.size
            assert w > 0 and h > 0, f"Invalid PNG dimensions: {w}x{h}"
        print(f"[PASS] Mermaid Vietnamese diagram rendered via mmdc + Chrome ({w}x{h} px, {len(data)} bytes)")

    print("PIPELINE HELPERS SELF-TEST PASSED (100%)")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "--self-test":
        return run_self_test()
    if len(argv) == 3 and argv[1] == "sanitize-html":
        print(sanitize_html(_read_arg(argv[2])))
        return 0
    if len(argv) == 3 and argv[1] == "md-to-safe-html":
        print(md_to_safe_html(_read_arg(argv[2])))
        return 0
    if len(argv) == 4 and argv[1] == "render-mermaid":
        render_mermaid_to_png(pathlib.Path(argv[2]), pathlib.Path(argv[3]))
        print(f"Rendered: {argv[3]}")
        return 0

    print(
        "Usage:\n"
        "  python render_pipeline_helpers.py sanitize-html <input.html|->\n"
        "  python render_pipeline_helpers.py md-to-safe-html <input.md|->\n"
        "  python render_pipeline_helpers.py render-mermaid <input.mmd> <output.png>\n"
        "  python render_pipeline_helpers.py --self-test",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
