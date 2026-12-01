"""Fetch Wikipedia articles (Parsoid HTML) and their freely licensed pictures for the synthetic layout set.

    python -I fetch_wiki.py --out D:/board_data/wiki_src --langs en,zh,ja,ko,ar,ru,hi,de,fr,es --per-lang 8

Text: CC BY-SA 4.0 (attribution = article URL + revision, kept in articles.jsonl).
Pictures: only files whose LicenseShortName is public domain, CC0, CC BY or CC BY-SA (any version); the licence,
author and description URL are kept per file in pictures.jsonl. Everything else (fair use, non-free, unknown) is
dropped before download. Articles are picked at random among main-namespace pages of 20-150 kB wikitext, so a run is
not a hand-picked set; the random seed of Wikipedia is not ours, so the article list itself is the record.
No user data is sent anywhere; the User-Agent names the tool only.
"""
import argparse
import hashlib
import json
import re
import time
import urllib.parse
from pathlib import Path

import requests

UA = {"User-Agent": "OmniDocStructBench-builder/0.2 (+https://github.com/omnidocai/OmniDocStructBench) python-requests"}
FREE = re.compile(r"^(public domain|pd\b|pd-|cc0|cc[- ]by(-sa)?[- ]?\d(\.\d)?|cc[- ]by(-sa)?$)", re.I)
S = requests.Session()
S.headers.update(UA)


def get(url, **kw):
    """GET with polite retries: 429 / 5xx wait for Retry-After (or a growing pause, up to about 10 minutes)."""
    for attempt in range(8):
        r = S.get(url, timeout=60, **kw)
        if r.status_code == 429 or r.status_code >= 500:
            wait = int(r.headers.get("Retry-After", "0") or 0) or min(120, 10 * 2 ** attempt)
            print(f"  {r.status_code} from {url.split('/')[2]}, waiting {wait} s", flush=True)
            time.sleep(wait)
            continue
        return r
    return r


def api(lang, **params):
    params.update(format="json", formatversion=2)
    r = get(f"https://{lang}.wikipedia.org/w/api.php", params=params)
    r.raise_for_status()
    time.sleep(1.0)
    return r.json()


def pick_articles(lang, n, min_len, max_len, query=None):
    """n random main-namespace articles of min_len..max_len bytes; with query, random among the search hits
    (CirrusSearch, srsort=random), e.g. insource:"<math" for formulas or insource:"wikitable" for tables."""
    picked, seen = [], set()
    for _ in range(40):
        if query:
            q = api(lang, action="query", generator="search", gsrsearch=query, gsrnamespace=0, gsrlimit=50,
                    gsrsort="random", prop="info")
        else:
            q = api(lang, action="query", generator="random", grnnamespace=0, grnlimit=50, prop="info")
        for p in q.get("query", {}).get("pages", []):
            if p["pageid"] in seen or "redirect" in p:
                continue
            seen.add(p["pageid"])
            if min_len <= p.get("length", 0) <= max_len:
                picked.append(p["title"])
                if len(picked) >= n:
                    return picked
        time.sleep(0.5)
    return picked


def licence_ok(meta):
    short = (meta.get("LicenseShortName", {}) or {}).get("value", "")
    nonfree = (meta.get("NonFree", {}) or {}).get("value", "")
    if nonfree and str(nonfree).lower() not in ("false", "0", ""):
        return None
    short = re.sub(r"<[^>]+>", "", short).strip()
    return short if FREE.match(short) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--langs", default="en,zh,ja,ko,ar,ru,hi,de,fr,es")
    ap.add_argument("--per-lang", type=int, default=8)
    ap.add_argument("--min-len", type=int, default=20000)
    ap.add_argument("--max-len", type=int, default=150000)
    ap.add_argument("--thumb", type=int, default=960, help="a standard thumbnail width (cached; others are rate-limited)")
    ap.add_argument("--max-pics", type=int, default=8)
    ap.add_argument("--query", default=None, help='search filter, e.g. insource:"<math" (random order among hits)')
    ap.add_argument("--tag", default="random", help="recorded per article: how it was picked")
    a = ap.parse_args()
    out = Path(a.out)
    (out / "html").mkdir(parents=True, exist_ok=True)
    (out / "pics").mkdir(parents=True, exist_ok=True)
    arts = out / "articles.jsonl"
    pics = out / "pictures.jsonl"
    done = {json.loads(l)["key"] for l in arts.open(encoding="utf-8")} if arts.exists() else set()
    have_pic = {json.loads(l)["file"] for l in pics.open(encoding="utf-8")} if pics.exists() else set()
    have = {}
    if arts.exists():
        for l in arts.open(encoding="utf-8"):
            r = json.loads(l)
            have[r["lang"]] = have.get(r["lang"], 0) + 1
    for lang in a.langs.split(","):
        need = a.per_lang - have.get(lang, 0)  # a restarted run tops each language up instead of adding more
        if need <= 0:
            continue
        titles = pick_articles(lang, need, a.min_len, a.max_len, a.query)
        print(lang, len(titles), "articles", flush=True)
        for t in titles:
            key = f"{lang}_{hashlib.sha1(t.encode()).hexdigest()[:10]}"
            if key in done:
                continue
            url = f"https://{lang}.wikipedia.org/api/rest_v1/page/html/{urllib.parse.quote(t.replace(' ', '_'), safe='')}"
            r = get(url)
            if r.status_code != 200:
                print("  skip", t, r.status_code)
                continue
            html = r.text
            m = re.search(r'about="[^"]*/revision/(\d+)"', html)
            rev = m.group(1) if m else None
            (out / "html" / f"{key}.html").write_text(html, encoding="utf-8")
            # pictures in document order, only the first --max-pics (at most 4 pages are typeset per article)
            files = list(dict.fromkeys(urllib.parse.unquote(f) for f in
                                       re.findall(r'resource="\./([^"]+?\.(?:jpe?g|png|gif|svg|tiff?|webp))"', html, re.I)))
            files = files[:a.max_pics]
            kept = []
            for i in range(0, len(files), 40):
                chunk = files[i:i + 40]
                q = api(lang, action="query", titles="|".join(chunk), prop="imageinfo",
                        iiprop="url|extmetadata|mime", iiurlwidth=a.thumb)
                for p in q.get("query", {}).get("pages", []):
                    ii = (p.get("imageinfo") or [None])[0]
                    if not ii:
                        continue
                    meta = ii.get("extmetadata", {})
                    lic = licence_ok(meta)
                    if not lic:
                        continue
                    name = p["title"]
                    fn = hashlib.sha1(name.encode()).hexdigest()[:16] + ".png" if ii.get("mime") == "image/svg+xml" \
                        else hashlib.sha1(name.encode()).hexdigest()[:16] + Path(ii.get("thumburl", "")).suffix.lower()
                    if name not in have_pic:
                        tr = get(ii.get("thumburl") or ii["url"])
                        if tr.status_code != 200:
                            continue
                        (out / "pics" / fn).write_bytes(tr.content)
                        rec = {"file": name, "local": fn, "licence": lic,
                               "licence_url": (meta.get("LicenseUrl", {}) or {}).get("value"),
                               "artist": re.sub(r"<[^>]+>", "", (meta.get("Artist", {}) or {}).get("value", ""))[:300],
                               "description_url": ii.get("descriptionurl"), "lang": lang}
                        with pics.open("a", encoding="utf-8") as f:
                            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                        have_pic.add(name)
                        time.sleep(0.3)
                    kept.append({"fname": name.split(":", 1)[-1].replace(" ", "_"), "local": fn})
            with arts.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"key": key, "lang": lang, "title": t, "revision": rev,
                                    "url": f"https://{lang}.wikipedia.org/wiki/{urllib.parse.quote(t.replace(' ', '_'))}",
                                    "licence": "CC BY-SA 4.0", "picked_by": a.tag, "query": a.query, "pictures": kept}, ensure_ascii=False) + "\n")
            done.add(key)
            print("  ", key, t[:40], "rev", rev, "pics", len(kept), "of", len(files), flush=True)
            time.sleep(2.0)


if __name__ == "__main__":
    main()
