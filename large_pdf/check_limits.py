#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Evaluate single-pass ingestion eligibility of every document in the Large-PDF
Structural Corpus against published official provider service limits.

Rules are purely deterministic (no subjective scores):
- File size check: size_mb <= max_size_mb
- Native page check: pages <= max_pages_native
- Scanned page check: if >=50% of pages are scanned/full-page raster, check pages <= max_pages_scanned
- Character count check: total_chars <= max_chars

Usage:
    python large_pdf/check_limits.py
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
PROFILE_PATH = BASE / "results" / "corpus_profile.json"
LIMITS_PATH = BASE / "provider_limits.json"
OUT_JSON = BASE / "results" / "eligibility_matrix.json"
OUT_MD = BASE / "results" / "eligibility_matrix.md"


def evaluate(doc: dict, prov: dict) -> dict:
    m = doc["metrics"]
    size_mb = doc["size_mb"]
    pages = m["pages"]
    chars = m["total_chars"]
    scan_pages = m["scanned_or_fullpage_raster_pages"]
    is_scanned_doc = (scan_pages / max(1, pages)) >= 0.50

    reasons = []
    if prov["max_size_mb"] is not None and size_mb > prov["max_size_mb"]:
        reasons.append(f"size {size_mb:.2f} MB > {prov['max_size_mb']:g} MB")
    if is_scanned_doc:
        if prov["max_pages_scanned"] is not None and pages > prov["max_pages_scanned"]:
            reasons.append(f"scanned {pages:,} p > {prov['max_pages_scanned']:,} p")
    else:
        if prov["max_pages_native"] is not None and pages > prov["max_pages_native"]:
            reasons.append(f"pages {pages:,} > {prov['max_pages_native']:,}")
    if prov["max_chars"] is not None and chars > prov["max_chars"]:
        reasons.append(f"chars {chars:,} > {prov['max_chars']:,}")

    return {
        "pass": len(reasons) == 0,
        "reasons": reasons,
        "is_scanned_doc": is_scanned_doc,
    }


def main() -> None:
    prof = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    lim = json.loads(LIMITS_PATH.read_text(encoding="utf-8"))
    docs = prof["documents"]
    providers = lim["providers"]

    matrix = []
    totals = {p["id"]: 0 for p in providers}
    for d in docs:
        row = {"id": d["id"], "title": d["title"], "size_mb": d["size_mb"], "pages": d["metrics"]["pages"], "total_chars": d["metrics"]["total_chars"], "scanned_pages": d["metrics"]["scanned_or_fullpage_raster_pages"], "verdicts": {}}
        for p in providers:
            ev = evaluate(d, p)
            row["verdicts"][p["id"]] = ev
            if ev["pass"]:
                totals[p["id"]] += 1
        matrix.append(row)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(
        json.dumps(
            {
                "verified_date": lim["verified_date"],
                "corpus_count": len(docs),
                "pass_totals": totals,
                "matrix": matrix,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    # Render clean Markdown summary table
    cloud_provs = [p for p in providers if p["deployment"].startswith("cloud")]
    local_provs = [p for p in providers if not p["deployment"].startswith("cloud")]

    lines = [
        "# Large-PDF Single-Pass Ingestion Eligibility Matrix (2027-01-01)",
        "",
        "Deterministic evaluation of 10 unmodified public PDFs against each provider's published hard file-size, page-count, scanned-page, and character limits (no manual PDF splitting).",
        "",
        "## 1. Cloud Web / REST API Services (Published Hard Caps)",
        "",
        "| Document | Size (MB) | Pages | Chars | Scanned p. | " + " | ".join(p["name"] for p in cloud_provs) + " |",
        "|---|---:|---:|---:|---:|" + "|".join(["---"] * len(cloud_provs)) + "|",
    ]
    for r in matrix:
        cells = []
        for p in cloud_provs:
            v = r["verdicts"][p["id"]]
            if v["pass"]:
                cells.append("PASS")
            else:
                cells.append("FAIL (" + "; ".join(v["reasons"]) + ")")
        lines.append(
            f"| `{r['id']}` | {r['size_mb']:.2f} | {r['pages']:,} | {r['total_chars']:,} | {r['scanned_pages']:,} | "
            + " | ".join(cells)
            + " |"
        )
    lines.append(
        "| **Total PASS (single pass)** | | | | | "
        + " | ".join(f"**{totals[p['id']]} / {len(docs)}**" for p in cloud_provs)
        + " |"
    )

    lines += [
        "",
        "## 2. Local Desktop & Self-Hosted CLI Tools (Local RAM / Disk Bounded)",
        "",
        "| Tool | Deployment | Hard Upload / Page Cap | Bilingual PDF Output | Pass Count (Local Resource Bounded) | Source |",
        "|---|---|---|---|---|---|",
    ]
    for p in local_provs:
        lines.append(
            f"| {p['name']} | `{p['deployment']}` | None published (bounded by local RAM/disk) | {'Yes' if p['bilingual_pdf_output'] else 'No'} | **{totals[p['id']]} / {len(docs)}** | {p['source_url']} |"
        )

    lines += [
        "",
        "## 3. Primary Documentation Sources",
        "",
    ]
    for p in providers:
        lines.append(f"- **{p['name']}**: {p['source_note']} ([official docs]({p['source_url']}))")

    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_MD}")
    for p in providers:
        print(f"  {p['name']:42s}: {totals[p['id']]} / {len(docs)}")


if __name__ == "__main__":
    main()
