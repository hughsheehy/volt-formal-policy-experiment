#!/usr/bin/env python3
"""Download Volt Europa's published policy PDFs and split them into page-anchored chunks."""

import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

import fitz  # pymupdf

BASE_DIR = Path(__file__).resolve().parent
PDF_DIR = BASE_DIR / "pdfs"
EXTRACTED_DIR = BASE_DIR / "extracted"
CHUNK_DIR = BASE_DIR / "chunks"

PDF_URLS = [
    "https://volteuropa.org/storage/pdf/policies/mop-9.0-challenge-1-smart-state.pdf",
    "https://volteuropa.org/storage/pdf/policies/mop-9.0-challenge-2-economic-renaissance.pdf",
    "https://volteuropa.org/storage/pdf/policies/mop-9.0-challenge-3-social-equality.pdf",
    "https://volteuropa.org/storage/pdf/policies/mop-9.0-challenge-4-global-balance.pdf",
    "https://volteuropa.org/storage/pdf/policies/mop-9.0-challenge-5-citizen-empowerment.pdf",
    "https://volteuropa.org/storage/pdf/policies/mop-9.0-challenge-5-1-eu-reform.pdf",
    "https://volteuropa.org/storage/pdf/policies/electoral-reform-policy.pdf",
    "https://volteuropa.org/storage/pdf/policies/energy-transition-&-climate-change.pdf",
    "https://volteuropa.org/storage/pdf/policies/provisions-for-a-european-constitution.pdf",
    "https://volteuropa.org/storage/pdf/policies/regulation-of-live-animal-transportation.pdf",
    "https://volteuropa.org/storage/pdf/policies/the-economic-vision-of-volt-europa-final.pdf",
    "https://volteuropa.org/storage/pdf/policies/volt-space-policy.pdf",
    "https://volteuropa.org/storage/pdf/policies/amsterdam_declaration.pdf",
    "https://volteuropa.org/storage/pdf/policies/supporting_document_amsterdam_declaration.pdf",
    "https://volteuropa.org/storage/pdf/eu-elections-2024/campaign-narrative-2024-eu-elections.pdf",
]

MAX_CHUNK_CHARS = 22000  # ~5,500 tokens per chunk for clean Pass 1 extraction


def safe_filename(url: str) -> str:
    name = url.rsplit("/", 1)[-1]
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", name)


def download_pdf(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        return
    # Encode special chars like '&' in path if needed while preserving scheme/host
    parts = urllib.parse.urlsplit(url)
    encoded_path = urllib.parse.quote(parts.path, safe="/")
    clean_url = urllib.parse.urlunsplit((parts.scheme, parts.netloc, encoded_path, parts.query, parts.fragment))
    req = urllib.request.Request(clean_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        dest.write_bytes(resp.read())


def extract_and_chunk(pdf_path: Path) -> dict:
    doc = fitz.open(pdf_path)
    stem = pdf_path.stem
    pages = []
    total_words = 0

    for i, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        # Collapse excessive blank lines while keeping structure
        text = re.sub(r"\n{3,}", "\n\n", text)
        words = len(text.split())
        total_words += words
        pages.append((i, f"<!-- {stem} | Page {i} -->\n## [Page {i}]\n\n{text}"))

    full_md = f"# {stem}\n\n" + "\n\n---\n\n".join(p[1] for p in pages)
    (EXTRACTED_DIR / f"{stem}.md").write_text(full_md, encoding="utf-8")

    # Group pages into chunks up to MAX_CHUNK_CHARS
    chunks = []
    current_pages = []
    current_len = 0
    for page_num, page_text in pages:
        if current_pages and current_len + len(page_text) > MAX_CHUNK_CHARS:
            chunks.append(current_pages)
            current_pages = []
            current_len = 0
        current_pages.append((page_num, page_text))
        current_len += len(page_text)
    if current_pages:
        chunks.append(current_pages)

    chunk_files = []
    for idx, ch in enumerate(chunks, start=1):
        p_start, p_end = ch[0][0], ch[-1][0]
        chunk_name = f"{stem}_part{idx:02d}_p{p_start}-{p_end}.md"
        header = f"# {stem} (Part {idx}/{len(chunks)}, Pages {p_start}-{p_end})\n\n"
        body = "\n\n---\n\n".join(p[1] for p in ch)
        (CHUNK_DIR / chunk_name).write_text(header + body, encoding="utf-8")
        chunk_files.append(chunk_name)

    return {
        "file": pdf_path.name,
        "pages": len(doc),
        "words": total_words,
        "est_tokens": int(total_words * 1.35),
        "chunks": chunk_files,
    }


def main() -> None:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    CHUNK_DIR.mkdir(parents=True, exist_ok=True)

    manifest = []
    for url in PDF_URLS:
        fname = safe_filename(html.unescape(url))
        dest = PDF_DIR / fname
        try:
            download_pdf(url, dest)
            info = extract_and_chunk(dest)
            manifest.append(info)
            print(f"OK: {fname} ({info['pages']}p, ~{info['est_tokens']} tok, {len(info['chunks'])} chunks)")
        except Exception as exc:
            print(f"ERR: {fname}: {exc}")
            manifest.append({"file": fname, "error": str(exc)})

    (BASE_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    total_pages = sum(m.get("pages", 0) for m in manifest)
    total_tokens = sum(m.get("est_tokens", 0) for m in manifest)
    total_chunks = sum(len(m.get("chunks", [])) for m in manifest)
    print(f"\nTOTAL: {total_pages} pages, ~{total_tokens:,} est. tokens, {total_chunks} chunks")


if __name__ == "__main__":
    main()
