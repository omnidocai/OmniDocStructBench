"""Recover the exact text of every WikiStruct text box by laying the articles out again.

WikiStruct v0 (our layout board) kept only boxes. The layout is deterministic (per-article seed, same fonts, same
Chrome), so this re-runs render_pages.py's layout for chosen articles with paginate.js extended to collect, per box,
the characters whose glyphs fall in it. No screenshots are taken; the boxes are matched to the published coco_gt.json
by page, class and IoU in a second step (match_text.py), and only matched boxes are used.

usage: python render_text.py --src D:/board_data/wiki_src,D:/board_data/wiki_src_math,D:/board_data/wiki_src_table
          --keys-from D:/board_data/sets/wiki_v0/pages.jsonl --per-lang 4 --out text_boxes.jsonl
"""
import argparse
import collections
import hashlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WIKIGEN = HERE.parent / "layout_board" / "wikigen"
sys.path.insert(0, str(WIKIGEN))
import render_pages as rp  # noqa: E402
from bs4 import BeautifulSoup  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

OLD = """      for (const k of Object.keys(groups)) {
        const g = groups[k];
        boxes.push({cls, x0: g.x0 - pr.left, y0: g.y0 - pr.top, x1: g.x1 - pr.left, y1: g.y1 - pr.top, frag: Number(k)});"""
NEW = """      let texts = null, hasMath = false;
      if (!['Picture', 'Table'].includes(cls)) {
        texts = {};
        hasMath = !!e.querySelector('math');
        const inCols2 = cols.contains(e);
        const rg = document.createRange();
        let lastK = null;
        const pend = [];
        const put = (k, s) => {
          if (k === null) { if (lastK === null) { pend.push(s); return; } k = lastK; }
          if (pend.length) { texts[k] = (texts[k] || '') + pend.join(''); pend.length = 0; }
          texts[k] = (texts[k] || '') + s;
          lastK = k;
        };
        const kOf = (rects) => { for (const r of rects) { if (r.width > 0 || r.height > 0) return inCols2 ? colOf((r.left + r.right) / 2) : 0; } return null; };
        // inline formulas become $LaTeX$ (data-tex, kept from Parsoid's alttext); display ones $$LaTeX$$
        const walk = (node) => {
          if (node.nodeType === 3) {
            let i = 0;
            for (const ch of node.data) {
              const len = ch.length;
              rg.setStart(node, i); rg.setEnd(node, i + len); i += len;
              put(kOf(rg.getClientRects()), ch);
            }
          } else if (node.nodeType === 1 && node.tagName.toLowerCase() === 'math') {
            const d = cls === 'Formula' ? '$$' : '$';
            put(kOf(node.getClientRects()), ' ' + d + (node.getAttribute('data-tex') || '') + d + ' ');
          } else {
            for (const c of node.childNodes) walk(c);
          }
        };
        walk(e);
      }
      for (const k of Object.keys(groups)) {
        const g = groups[k];
        boxes.push({cls, x0: g.x0 - pr.left, y0: g.y0 - pr.top, x1: g.x1 - pr.left, y1: g.y1 - pr.top, frag: Number(k),
                    text: texts ? (texts[k] || '') : null, hasMath});"""


def tidy_tex(s):
    s = (s or "").strip()
    for w in ("{\\displaystyle", "{\\textstyle"):
        if s.startswith(w) and s.endswith("}"):
            s = s[len(w):-1].strip()
    return s


_orig_clean = rp.clean_inline


def clean_keep_tex(node):
    """render_pages.clean_inline, plus each formula's LaTeX in a data-tex attribute (no effect on layout)."""
    for math in node.find_all("math"):
        tex = math.get("alttext")
        if not tex:
            ann = math.find("annotation", attrs={"encoding": "application/x-tex"})
            tex = ann.get_text() if ann else ""
        # current Parsoid: the source is in data-mw body.extsrc, on the math or on a wrapping span (display
        # formulas); the fallback image's alt holds it too
        holder = math
        for _ in range(4):
            if tex or holder is None:
                break
            if holder.get("data-mw"):
                try:
                    tex = json.loads(holder["data-mw"]).get("body", {}).get("extsrc", "")
                except ValueError:
                    tex = ""
            if not tex and holder is not math:
                img = holder.find("img", class_="mwe-math-fallback-image-display") or holder.find(
                    "img", class_="mwe-math-fallback-image-inline") or holder.find("img", class_="mwe-math-fallback-image")
                if img is not None and img.get("alt"):
                    tex = img["alt"]
            holder = holder.parent
        math["data-tex"] = tidy_tex(tex)
    return _orig_clean(node)


rp.MATH_ATTRS.add("data-tex")
rp.clean_inline = clean_keep_tex


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--picked", default="", help="only articles picked this way (random / math / table)")
    ap.add_argument("--src", required=True)
    ap.add_argument("--keys-from", required=True)
    ap.add_argument("--per-lang", type=int, default=4)
    ap.add_argument("--out", required=True)
    ap.add_argument("--fonts-dir", default="D:/board_data/fonts_ofl")
    ap.add_argument("--max-pages", type=int, default=4)
    a = ap.parse_args()
    rp.FONTS_DIR = Path(a.fonts_dir)
    js = (WIKIGEN / "paginate.js").read_text(encoding="utf-8")
    assert OLD in js, "paginate.js changed"
    js = js.replace(OLD, NEW)
    # the published set's articles, in their order; a fixed seeded pick of N per language
    pages = [json.loads(l) for l in open(a.keys_from, encoding="utf-8")]
    by_lang = collections.OrderedDict()
    for p in pages:
        if a.picked and p.get("picked_by") != a.picked:
            continue
        by_lang.setdefault(p["lang"], [])
        if p["article"] not in by_lang[p["lang"]]:
            by_lang[p["lang"]].append(p["article"])
    rng0 = random.Random(20261203)
    want = set()
    for lang, keys in by_lang.items():
        want.update(rng0.sample(keys, min(a.per_lang, len(keys))))
    arts = []
    seen = set()
    for sd in a.src.split(","):
        src = Path(sd)
        for l in (src / "articles.jsonl").open(encoding="utf-8"):
            art = json.loads(l)
            if art["key"] in want and art["key"] not in seen:
                seen.add(art["key"])
                art["_src"] = src
                arts.append(art)
    print("articles", len(arts), "of", len(want), flush=True)
    work = HERE / "_work"
    work.mkdir(exist_ok=True)
    fo = open(a.out, "w", encoding="utf-8")
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        print("chrome", br.version, flush=True)
        ctx = br.new_context(device_scale_factor=rp.SCALE, viewport={"width": 900, "height": 1200})
        pg = ctx.new_page()
        for art in arts:
            key, src = art["key"], art["_src"]
            pics_dir = src / "pics"
            html = (src / "html" / f"{key}.html").read_text(encoding="utf-8")
            plain = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
            if rp.SENSITIVE.search(art["title"]) or rp.SENSITIVE.search(plain[:3000]):
                continue
            rng = random.Random(int(hashlib.sha1(key.encode()).hexdigest()[:8], 16))
            blocks, refs = rp.blocks_of(html, art, rng, pics_dir)
            wantt = {"math": "formula", "table": "table"}.get(art.get("picked_by"))
            first = next((k for k, b in enumerate(blocks) if b["t"] == wantt), None) if wantt else None
            if first and first > 6:
                start = max([k for k in range(first) if blocks[k]["t"] == "section"] or [first - 2])
                blocks = blocks[start:]
            if sum(1 for b in blocks if b["t"] == "text") < 3:
                continue
            tpl = rp.template(art["lang"], rng, art["title"], refs)
            tpl["maxPages"] = a.max_pages
            body_h = tpl["h"] - 2 * tpl["margin"] - 16
            colw = (tpl["w"] - 2 * tpl["margin"] - tpl["colGap"] * (tpl["columns"] - 1)) / tpl["columns"]
            for b in blocks:
                if b["t"] == "figure":
                    with Image.open(pics_dir / b["local"]) as im:
                        iw, ih = im.size
                    w = rng.uniform(0.6, 1.0)
                    max_w = min(1.0, 0.42 * body_h * iw / ih / colw)
                    b["width"] = round(100 * min(w, max_w), 1)
                    b["src"] = (pics_dir / b["local"]).resolve().as_uri()
                    b["ratio"] = f"{iw} / {ih}"
            doc = (f"<!doctype html><html lang='{art['lang']}'><head><meta charset='utf-8'><style>{rp.css(tpl)}"
                   f"</style></head><body><div id='root'></div></body></html>")
            wp = work / f"{key}.html"
            wp.write_text(doc, encoding="utf-8")
            pg.goto(wp.resolve().as_uri())
            pg.evaluate("""async f => { await document.fonts.load(`16px "${f}"`, 'Aa字'); await document.fonts.load(`bold 16px "${f}"`, 'Aa字');
                         await document.fonts.ready; return true; }""", tpl["font"])
            for b in blocks:
                if b["t"] == "figure":
                    b["style"] = f"aspect-ratio:{b['ratio']}"
            res = pg.evaluate(js, {"blocks": blocks, "tpl": tpl})
            for i, pr in enumerate(res["pages"]):
                name = f"{key}_p{i + 1:02d}.png"
                W, H = round(pr["w"] * rp.SCALE), round(pr["h"] * rp.SCALE)
                out = []
                for bx in pr["boxes"]:
                    x0, y0 = max(0.0, bx["x0"] * rp.SCALE), max(0.0, bx["y0"] * rp.SCALE)
                    x1, y1 = min(W, bx["x1"] * rp.SCALE), min(H, bx["y1"] * rp.SCALE)
                    if x1 - x0 < 2 or y1 - y0 < 2:
                        continue
                    out.append({"cls": bx["cls"], "bbox": [round(x0, 1), round(y0, 1), round(x1 - x0, 1),
                                                            round(y1 - y0, 1)],
                                "text": bx.get("text"), "hasMath": bx.get("hasMath", False)})
                fo.write(json.dumps({"file_name": name, "lang": art["lang"], "w": W, "h": H, "boxes": out},
                                    ensure_ascii=False) + "\n")
            fo.flush()
            print(key, len(res["pages"]), "pages", flush=True)
        br.close()


if __name__ == "__main__":
    main()
