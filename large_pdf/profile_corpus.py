#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Reproducible profiler for the OmniDocStructBench Large-PDF Structural Corpus.

Downloads unmodified public PDFs from their original institutional URLs (we do not
redistribute third-party PDFs in this repository), verifies SHA-256 digests, and
computes deterministic structural complexity metrics with PyMuPDF (fitz):
- byte size & MiB
- exact page count
- exact extracted character count (relevant to character-capped translators)
- scanned / full-page raster page count (relevant to 20-page scan caps)
- multi-column page estimate
- embedded raster image count, internal/external link annotations, TOC entries
- PyMuPDF full-document structural parse wall-clock time

Usage:
    python large_pdf/profile_corpus.py --download --cache-dir /tmp/large_pdf_cache
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.request
from pathlib import Path

import fitz

MANIFEST_PATH = Path(__file__).resolve().parent / "corpus_manifest.json"
DEFAULT_OUT = Path(__file__).resolve().parent / "results" / "corpus_profile.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 10_000:
        return dest.stat().st_size
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "OmniDocStructBench-LargePDF/1.0 (reproducible benchmark)"},
    )
    with urllib.request.urlopen(req, timeout=300) as resp, dest.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 512)
            if not chunk:
                break
            out.write(chunk)
    return dest.stat().st_size


def profile_pdf(path: Path) -> dict:
    t0 = time.perf_counter()
    doc = fitz.open(str(path))
    n_pages = len(doc)
    total_chars = 0
    total_images = 0
    total_links = 0
    scanned_like_pages = 0
    multi_col_pages = 0
    font_names = set()
    toc_entries = len(doc.get_toc(simple=True))

    for i in range(n_pages):
        page = doc[i]
        rect = page.rect
        pw = rect.width or 612.0
        txt = page.get_text("text")
        n_ch = len(txt.strip())
        total_chars += n_ch
        imgs = page.get_images(full=False)
        n_im = len(imgs)
        total_images += n_im
        total_links += len(page.get_links())

        # Detect scanned / full-page raster archival pages (both image-only and OCR-layered scans)
        is_scan = False
        if n_im > 0 and n_ch < 40:
            is_scan = True
        elif n_im > 0:
            for info in page.get_image_info(xrefs=False):
                bx = info.get("bbox")
                if bx:
                    area = max(0.0, bx[2] - bx[0]) * max(0.0, bx[3] - bx[1])
                    if area >= 0.65 * (rect.width * rect.height):
                        is_scan = True
                        break
        if is_scan:
            scanned_like_pages += 1

        blocks = page.get_text("blocks")
        left_b = sum(1 for b in blocks if b[6] == 0 and len(b[4].strip()) >= 30 and b[2] <= 0.53 * pw)
        right_b = sum(1 for b in blocks if b[6] == 0 and len(b[4].strip()) >= 30 and b[0] >= 0.47 * pw)
        if left_b >= 2 and right_b >= 2:
            multi_col_pages += 1

        if i < 50:
            for f in page.get_fonts(full=False):
                if len(f) >= 4 and f[3]:
                    font_names.add(f[3])

    elapsed = round(time.perf_counter() - t0, 3)
    meta = doc.metadata or {}
    doc.close()
    return {
        "pages": n_pages,
        "total_chars": total_chars,
        "avg_chars_per_page": round(total_chars / max(1, n_pages), 1),
        "total_images": total_images,
        "total_links": total_links,
        "toc_entries": toc_entries,
        "scanned_or_fullpage_raster_pages": scanned_like_pages,
        "multi_column_pages_est": multi_col_pages,
        "sample_fonts_first50p": len(font_names),
        "pymupdf_parse_sec": elapsed,
        "pymupdf_pages_per_sec": round(n_pages / max(0.001, elapsed), 1),
        "pdf_producer": (meta.get("producer") or "")[:80],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    ap.add_argument("--cache-dir", type=Path, default=Path("large_pdf_cache"))
    ap.add_argument("--download", action="store_true", help="Download missing PDFs from their institutional URLs")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    results = []
    for item in manifest["documents"]:
        dest = args.cache_dir / f"{item['id']}.pdf"
        if not dest.exists():
            if not args.download:
                raise SystemExit(f"Missing {dest}; pass --download to fetch public corpus PDFs.")
            download_file(item["url"], dest)
        sz = dest.stat().st_size
        digest = sha256_file(dest)
        expected = item.get("expected_sha256")
        sha_match = (digest == expected) if expected else None
        prof = profile_pdf(dest)
        rec = dict(item)
        rec["bytes"] = sz
        rec["size_mb"] = round(sz / 1048576.0, 2)
        rec["sha256"] = digest
        if sha_match is not None:
            rec["sha256_matches_manifest"] = sha_match
        rec["metrics"] = prof
        results.append(rec)
        print(
            f"{item['id']:22s} {rec['size_mb']:7.2f} MB  {prof['pages']:5d} p  "
            f"chars={prof['total_chars']:10d}  scan={prof['scanned_or_fullpage_raster_pages']:4d}  "
            f"mcol={prof['multi_column_pages_est']:4d}  t={prof['pymupdf_parse_sec']}s"
        )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pymupdf_version": fitz.__version__,
        "documents": results,
    }
    args.out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.out} ({len(results)} documents)")


if __name__ == "__main__":
    main()
