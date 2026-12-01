"""Typeset fetched Wikipedia articles into page images with exact layout boxes (DocLayNet's 11 classes).

    python -I render_pages.py --src D:/board_data/wiki_src --out D:/board_data/wiki_v0 --max-pages 4

Each article gets one template drawn from its own seed (columns 1-3, page size, font, sizes, spacing, header /
footer / footnote variants, table style), is cut into blocks (headings, paragraphs, list items, figures with
captions, tables with captions, display formulas), and is paginated in Chrome by paginate.js. Every box is read
from the laid-out DOM, so the labels are exact by construction: text from the client rects of its glyphs (one box
per column fragment), pictures / tables / formulas from their elements. Output:

    OUT/pages/<key>_pNN.png       page images (device scale 1.5)
    OUT/coco_gt.json              COCO ground truth, categories in DocLayNet's order (score_doclaynet.py reads it)
    OUT/pages.jsonl               per page: article key, language, template, licence and attribution
"""
import argparse
import hashlib
import json
import random
import re
import urllib.parse
from pathlib import Path

from bs4 import BeautifulSoup, NavigableString, Tag
from PIL import Image
from playwright.sync_api import sync_playwright

DLN = ["Caption", "Footnote", "Formula", "List-item", "Page-footer", "Page-header", "Picture", "Section-header",
       "Table", "Text", "Title"]
HERE = Path(__file__).parent
SCALE = 1.5
STOP_HEADINGS = re.compile(
    r"^(references?|notes?|notes and references|footnotes|citations|sources|bibliography|further reading|external links|"
    r"see also|literature|参考文献|参考资料|參考資料|参考來源|參考來源|参考来源|外部链接|外部連結|外部連結|参见|參見|相关条目|相關條目|注释|註釋|"
    r"脚注|注釈|出典|参考資料|外部リンク|関連項目|각주|참고 문헌|외부 링크|같이 보기|المراجع|مراجع|وصلات خارجية|انظر أيضا|انظر أيضًا|"
    r"примечания|литература|ссылки|см\. также|источники|संदर्भ|बाहरी कड़ियाँ|इन्हें भी देखें|einzelnachweise|weblinks|"
    r"anmerkungen|siehe auch|notes et références|références|liens externes|voir aussi|bibliographie|referencias|"
    r"enlaces externos|véase también|bibliografía|notas)$", re.I)
# Public set of a company based in China: articles on politically sensitive subjects, war and violence are left out.
SENSITIVE = re.compile(
    r"选举|選舉|立法會|立法会|六四|天安[门門]|法[轮輪]功|[达達][赖賴]|西藏|新疆|[维維]吾[尔爾]|台[独獨]|藏[独獨]|港[独獨]|"
    r"民主派|反送中|共[产產][党黨]|[习習]近平|毛[泽澤][东東]|文化大革命|屠[杀殺]|恐怖[袭襲]|"
    r"\b(tiananmen|falun gong|dalai lama|tibet\w*|xinjiang|uyghurs?|uighurs?|xi jinping|mao zedong|"
    r"cultural revolution|communist party of china|chinese communist party|taiwan independence|"
    r"hong kong (protests?|independence|legislative)|massacres?|genocides?|terroris[mt]s?)\b|"
    r"天安門|ダライ|チベット|ウイグル|천안문|티베트|위구르|Тяньаньмэнь|Тибет|Синьцзян|уйгур|تيانانمن|التبت|الإيغور|"
    r"तियानानमेन|तिब्बत|Tian’?anmen|Tibet|Xinjiang|Ouïghours?|Uigur|"
    r"\b(porn\w*|nudity|nude|sexual\w*|erotic\w*|breasts?|thong|murders?|stabbings?|mass shootings?|killings?|mord(e|es|en|fall\w*)?|meurtres?|asesinatos?|homicid\w*)\b|殺人|殺害|杀人|杀害|通り魔|살인|убийств\w*|قتل|हत्या|色情|裸体|裸體|性行[为為]|ポルノ|ヌード|포르노", re.I)

# Fonts: families installed on the generating PC (checked 12-01 with InstalledFontCollection) and OFL fonts from
# google/fonts loaded with @font-face from --fonts-dir (OFL texts kept beside them). A family that is not there is
# never named, so the recorded font is the font on the page.
FONTS = {
    "latin": ["Times New Roman", "Georgia", "Cambria", "Calibri", "Arial", "Segoe UI", "Bookman Old Style", "Century",
              "Arial Narrow", "Tahoma", "WS Noto Serif"],
    "zh": ["SimSun", "Microsoft YaHei", "SimHei", "KaiTi", "Microsoft JhengHei", "FangSong", "DengXian", "WS Noto Serif SC"],
    "ja": ["Yu Gothic", "MS Gothic", "WS Noto Serif JP", "WS Noto Serif JP"],
    "ko": ["Malgun Gothic", "WS Noto Serif KR", "WS Nanum Myeongjo"],
    "ar": ["Arial", "Times New Roman", "Tahoma", "Segoe UI", "WS Noto Naskh Arabic", "WS Amiri", "WS Noto Sans Arabic"],
    "hi": ["Nirmala UI", "WS Noto Serif Devanagari", "WS Noto Sans Devanagari"],
}
WEBFONTS = {  # family: [(file, weight)]
    "WS Noto Serif": [("NotoSerif[wdth,wght].ttf", "100 900")],
    "WS Noto Serif SC": [("NotoSerifSC[wght].ttf", "200 900")],
    "WS Noto Serif JP": [("NotoSerifJP[wght].ttf", "200 900")],
    "WS Noto Serif KR": [("NotoSerifKR[wght].ttf", "200 900")],
    "WS Nanum Myeongjo": [("NanumMyeongjo-Regular.ttf", "400"), ("NanumMyeongjo-Bold.ttf", "700")],
    "WS Noto Naskh Arabic": [("NotoNaskhArabic[wght].ttf", "400 700")],
    "WS Amiri": [("Amiri-Regular.ttf", "400"), ("Amiri-Bold.ttf", "700")],
    "WS Noto Sans Arabic": [("NotoSansArabic[wdth,wght].ttf", "100 900")],
    "WS Noto Serif Devanagari": [("NotoSerifDevanagari[wdth,wght].ttf", "100 900")],
    "WS Noto Sans Devanagari": [("NotoSansDevanagari[wdth,wght].ttf", "100 900")],
}
FONTS_DIR = None


def font_face(family):
    if family not in WEBFONTS:
        return ""
    return "".join(f"@font-face{{font-family:'{family}';src:url('{(FONTS_DIR / f).resolve().as_uri()}');font-weight:{w}}}"
                   for f, w in WEBFONTS[family])


MATH_ATTRS = {"mathvariant", "stretchy", "fence", "separator", "lspace", "rspace", "displaystyle", "scriptlevel",
              "linethickness", "columnalign", "rowspacing", "columnspacing", "accent", "accentunder", "movablelimits",
              "largeop", "symmetric", "width", "height", "depth", "voffset", "notation", "open", "close", "form",
              "minsize", "maxsize", "rowalign", "columnlines", "rowlines", "frame", "equalrows", "equalcolumns"}
SCRIPT = {"zh": "zh", "ja": "ja", "ko": "ko", "ar": "ar", "fa": "ar", "he": "ar", "hi": "hi"}
RTL = {"ar", "fa", "he"}


def clean_inline(node):
    """Inner HTML of a text block: refs, edit links, images and styles removed; MathML kept; links unwrapped."""
    for t in node.select("sup.mw-ref, sup.reference, span.mw-ref, .mw-editsection, style, link, .noprint, "
                         "span[typeof='mw:Nowiki'], .mw-cite-backlink"):
        t.decompose()
    for m in node.select("span.mwe-math-element"):  # older Parsoid: a span around the MathML
        math = m.find("math")
        if math is None:
            m.decompose()
            continue
        m.replace_with(math)
    for math in node.find_all("math"):  # current Parsoid: <math class="mwe-math-element mwe-math-element-block|inline">
        for ann in math.find_all("annotation"):
            ann.decompose()
        block = "mwe-math-element-block" in (math.get("class") or []) or math.get("display") == "block"
        for t in [math] + math.find_all(True):
            t.attrs = {k: v for k, v in t.attrs.items() if k in MATH_ATTRS}
        math["display"] = "block" if block else "inline"
    for im in node.find_all("img"):
        im.decompose()
    for br in node.find_all("br"):  # a <br> inside a span stacks a superscript over a subscript (particle templates)
        if br.find_parent("span") is not None and br.find_parent("math") is None:
            br.decompose()
    for t in node.find_all(["p", "div", "blockquote", "center", "dl", "dd", "dt", "figure", "section"]):
        if t is node or t.find_parent("math") is not None:
            continue
        t.insert_after(" ")
        t.unwrap()
    for t in node.find_all(["table", "ul", "ol", "figcaption", "style"]):
        if t.find_parent("math") is None:
            t.decompose()
    for t in node.find_all(["a", "span", "abbr", "bdi", "small", "font", "cite", "q", "s", "u", "code", "time",
                            "data", "dfn", "var", "kbd", "samp", "mark", "ruby", "rb", "rt", "rp"]):
        if t.find_parent("math"):
            continue
        t.unwrap()
    for t in node.find_all(True):
        if t.find_parent("math") or t.name == "math":
            continue
        t.attrs = {}
    html = node.decode_contents()
    html = re.sub(r"\s+", " ", html).strip()
    return html


def text_of(html):
    return re.sub(r"<[^>]+>", "", html).strip()


def pic_map(art):
    return {urllib.parse.unquote(p["fname"]).replace(" ", "_"): p["local"] for p in art["pictures"]}


def blocks_of(html, art, rng, pics_dir):
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    for t in body.select(".navbox, .ambox, .hatnote, .metadata, .sidebar, .infobox, .vertical-navbox, .mw-empty-elt, "
                         ".noprint, .gallery, .mw-references-wrap, ol.references, .reflist, .portalbox, .toc, "
                         "table.vcard, .mbox-small, .shortdescription, .dablink, .rellink, style, link, meta"):
        t.decompose()
    pmap = pic_map(art)
    blocks = []

    def section_title(sec):
        h = sec.find(["h2", "h3", "h4", "h5", "h6"], recursive=False)
        return h.get_text(" ", strip=True) if h else ""

    def add_list(lst, level):
        ordered = lst.name == "ol"
        k = 0
        for li in lst.find_all("li", recursive=False):
            k += 1
            sub = [s.extract() for s in li.find_all(["ul", "ol"], recursive=False)]
            h = clean_inline(li)
            if len(text_of(h)) >= 2:
                blocks.append({"t": "list", "text": h, "level": min(level, 1),
                               "marker": f"{k}." if ordered else ("•" if level == 0 else "–")})
            for s in sub:
                add_list(s, level + 1)

    def as_formula(html):
        """math set inline in display style inside a centred line, so the box is the formula's own extent"""
        html = re.sub(r'(<math[^>]*?)\sdisplay="[^"]*"', r"\1", html)
        html = re.sub(r'(<math[^>]*?)\sdisplaystyle="[^"]*"', r"\1", html)
        return html.replace("<math", '<math display="inline" displaystyle="true"')

    def add_text_or_formula(node):
        h = clean_inline(node)
        rest = re.sub(r"[\s,.;:]", "", text_of(re.sub(r"<math[\s\S]*?</math>", "", h)))
        # a line holding formulas only (possibly several MathML pieces joined by =, +, arrows): one Formula
        if "<math" in h and len(rest) <= 4 and re.fullmatch(r"[=+\-−→←↔⇌≤≥<>×·()（）＝＋]*", rest):
            blocks.append({"t": "formula", "html": as_formula(h)})
            return
        parts = re.split(r'(<math[^>]*display="block"[^>]*>[\s\S]*?</math>)', h)
        if len(parts) > 1:  # display formulas inside a paragraph: text / formula / text blocks
            for x in parts:
                if x.startswith("<math"):
                    blocks.append({"t": "formula", "html": as_formula(x)})
                elif len(re.sub(r"[\s,.;:]", "", text_of(x))) >= 2:
                    blocks.append({"t": "text", "text": x.strip()})
            return
        if len(text_of(h)) >= 2:
            lines = [x.strip() for x in re.split(r"<br\s*/?>", h) if len(text_of(x)) >= 1]
            if len(lines) >= 3:  # a line-broken run (set list, verse, address): one box per line, numbered lines are list items
                for x in lines:
                    m = re.match(r"^(\d{1,3}[.)]|[•·\-–])\s*", text_of(x))
                    if m:
                        lead = x.startswith(m.group(0))
                        blocks.append({"t": "list", "text": x[len(m.group(0)):] if lead else x,
                                       "level": 0, "marker": m.group(1) if lead else ""})
                    else:
                        blocks.append({"t": "text", "text": x})
            else:
                blocks.append({"t": "text", "text": h.replace("<br>", " ").replace("<br/>", " ")})

    def walk(node):
        for ch in list(node.children):
            if not isinstance(ch, Tag):
                continue
            name = ch.name
            if name == "section":
                if STOP_HEADINGS.match(section_title(ch)):
                    continue
                walk(ch)
            elif name in ("h2", "h3", "h4", "h5", "h6"):
                t = clean_inline(ch)
                if t and not STOP_HEADINGS.match(text_of(t)):
                    blocks.append({"t": "section", "text": t, "level": min(int(name[1]), 4)})
            elif name == "p":
                add_text_or_formula(ch)
            elif name in ("ul", "ol"):
                add_list(ch, 0)
            elif name == "dl":
                for dd in ch.find_all(["dd", "dt"], recursive=False):
                    add_text_or_formula(dd)
            elif name == "figure":
                img = ch.find("img")
                res = (img.get("resource") if img else None) or (ch.find(attrs={"resource": True}) or {}).get("resource")
                if not res:
                    continue
                fname = urllib.parse.unquote(res.split(":", 1)[-1]).replace(" ", "_")
                local = pmap.get(fname)
                if not local or not (pics_dir / local).exists():
                    continue
                cap = ch.find("figcaption")
                capt = clean_inline(cap) if cap else ""
                blocks.append({"t": "figure", "local": local, "caption": capt if len(text_of(capt)) >= 2 else ""})
            elif name == "table" and "wikitable" in (ch.get("class") or []):
                cap = ch.find("caption")
                capt = clean_inline(cap) if cap else ""
                if cap:
                    cap.extract()
                rows = ch.find_all("tr")
                if len(rows) < 2:
                    continue
                ncol = max(sum(int(c.get("colspan", 1) or 1) for c in r.find_all(["td", "th"], recursive=False)) for r in rows)
                if ncol > 7 or ncol < 2:
                    continue
                for r in rows[16:]:
                    r.decompose()
                for c in ch.find_all(["td", "th"]):
                    inner = clean_inline(c)
                    attrs = {k: v for k, v in c.attrs.items() if k in ("colspan", "rowspan")}
                    c.clear()
                    c.attrs = attrs
                    for x in list(BeautifulSoup(inner, "html.parser").contents):
                        c.append(x)
                for t in ch.find_all(["thead", "tbody", "tfoot", "tr"]):
                    t.attrs = {}
                blocks.append({"t": "table", "html": ch.decode_contents(), "caption": capt if len(text_of(capt)) >= 2 else ""})
            elif name == "blockquote":
                if ch.find(["p", "div", "dl", "ul", "ol"], recursive=False):
                    walk(ch)  # quote paragraphs, verse and attribution lines are separate blocks
                else:
                    add_text_or_formula(ch)
            elif name == "div":
                walk(ch)

    walk(body)
    refs = []
    soup2 = BeautifulSoup(html, "html.parser")
    for li in soup2.select("ol.references > li, ol.mw-references > li"):
        t = li.select_one(".mw-reference-text") or li
        s = re.sub(r"\s+", " ", t.get_text(" ", strip=True))
        if 20 <= len(s):
            refs.append(s[:170] + ("…" if len(s) > 170 else ""))
    rng.shuffle(refs)
    return blocks, refs


def template(lang, rng, title, refs):
    script = SCRIPT.get(lang, "latin")
    cols = rng.choices([1, 2, 3], [0.4, 0.45, 0.15])[0]
    if script == "hi" or lang in RTL:
        cols = rng.choices([1, 2], [0.5, 0.5])[0]
    w, h = rng.choice([(794, 1123), (816, 1056), (760, 1075)])
    margin = rng.randint(48, 80)
    fsize = {1: rng.uniform(14, 16.5), 2: rng.uniform(12.5, 14.5), 3: rng.uniform(11.5, 13)}[cols]
    if script in ("zh", "ja", "ko"):
        fsize -= 0.5
    font = rng.choice(FONTS[script])
    hdr = rng.choice([None, [title[:60], "{n}"], ["{n}", title[:60]], [title[:60]], ["Wikipedia", title[:50]]])
    ftr = rng.choice([None, ["{n}"], ["CC BY-SA 4.0 · Wikipedia", "{n}"], ["— {n} —"], ["{n}"]])
    if hdr is None and ftr is None:
        ftr = ["{n}"]
    return {
        "lang": lang, "rtl": lang in RTL, "columns": cols, "colGap": rng.randint(16, 30) if cols > 1 else 0,
        "w": w, "h": h, "margin": margin, "fontSize": round(fsize, 2), "font": font,
        "lineHeight": round(rng.uniform(1.3, 1.65), 2), "justify": rng.random() < 0.6,
        "indent": rng.random() < 0.4, "paraGap": round(rng.uniform(0.2, 0.8), 2),
        "header": hdr, "footer": ftr, "hdrRule": rng.random() < 0.4,
        "title": title if rng.random() < 0.9 else None, "byline": None, "titleGap": rng.randint(8, 24),
        "titleAlign": rng.choice(["start", "center"]),
        "footnotes": [f"<sup>{i + 1}</sup> {r}" for i, r in enumerate(refs[:12])],
        "footnoteP": rng.choice([0.0, 0.0, 0.35, 0.6]), "fnGap": 8,
        "tableStyle": rng.choice(["grid", "rules", "zebra"]), "capItalic": rng.random() < 0.4,
        "capAlign": rng.choice(["center", "left"]), "secNumbered": False,
        "seed": rng.randint(1, 2 ** 31 - 1), "maxPages": 4,
    }


def css(t):
    d = "rtl" if t["rtl"] else "ltr"
    start = "right" if t["rtl"] else "left"
    hdr_rule = "border-bottom:1px solid #666;padding-bottom:3px;" if t["hdrRule"] else ""
    return font_face(t["font"]) + f"""
html,body{{margin:0;background:#777}}
#root{{display:flex;flex-direction:column;gap:24px;padding:24px;align-items:flex-start}}
.page{{position:relative;width:{t['w']}px;height:{t['h']}px;background:#fff;overflow:hidden;direction:{d};
 font-family:"{t['font']}";font-size:{t['fontSize']}px;line-height:{t['lineHeight']};color:#111}}
.hdr,.ftr{{position:absolute;left:{t['margin']}px;right:{t['margin']}px;display:flex;justify-content:space-between;
 font-size:0.78em;color:#333;line-height:1.3}}
.hdr{{top:{max(18, t['margin'] // 2 - 6)}px;{hdr_rule}}}
.ftr{{bottom:{max(16, t['margin'] // 2 - 10)}px}}
.ftr:has(span:only-child),.hdr:has(span:only-child){{justify-content:center}}
.body{{position:absolute;left:{t['margin']}px;right:{t['margin']}px;top:{t['margin'] + 10}px;bottom:{t['margin'] + 6}px;
 display:flex;flex-direction:column}}
.titleblock{{flex:none;text-align:{t['titleAlign']}}}
.title{{font-size:{2.0 if t['columns'] > 1 else 1.8}em;font-weight:bold;line-height:1.2}}
.cols{{column-count:{t['columns']};column-gap:{t['colGap']}px;column-fill:auto;overflow:hidden;flex:none}}
.sec{{break-inside:avoid;break-after:avoid;font-weight:bold;margin:0.7em 0 0.35em;line-height:1.25}}
.sec.h2{{font-size:1.28em}}.sec.h3{{font-size:1.12em}}.sec.h4{{font-size:1.02em;font-style:italic}}
.para{{margin:0 0 {t['paraGap']}em;text-align:{'justify' if t['justify'] else start};text-indent:{'1.6em' if t['indent'] else '0'}}}
.para.cont{{text-indent:0}}
.li{{break-inside:avoid;padding-inline-start:1.5em;text-indent:-1.2em;margin:0 0 0.25em;text-align:{start}}}
.li .mk{{display:inline-block;min-width:1.2em;text-indent:0}}
.li.lvl1{{margin-inline-start:1.3em}}
.fig{{break-inside:avoid;margin:0.7em 0}}
.fig img{{display:block;margin:0 auto}}
.cap{{font-size:0.84em;margin-top:0.35em;line-height:1.3;text-align:{t['capAlign']};{'font-style:italic;' if t['capItalic'] else ''}}}
.tcap{{margin:0 0 0.3em}}
.tblwrap{{break-inside:avoid;margin:0.7em 0}}
.tbl{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:0.8em;line-height:1.25;overflow-wrap:anywhere}}
.tbl td,.tbl th{{padding:2px 4px;vertical-align:top;text-align:{start}}}
.tbl.grid td,.tbl.grid th{{border:1px solid #555}}
.tbl.rules{{border-top:1.6px solid #000;border-bottom:1.6px solid #000}}
.tbl.rules tr:first-child td,.tbl.rules tr:first-child th{{border-bottom:1px solid #000}}
.tbl.zebra tr:nth-child(even){{background:#e9e9e9}} .tbl.zebra th{{background:#cfd8e3}}
.formula{{break-inside:avoid;text-align:center;margin:0.5em 0}}
.formula math{{font-size:1.05em}}
.fnarea{{flex:none;border-top:1px solid #777;padding-top:4px;font-size:0.76em;line-height:1.3;margin-top:{t['fnGap']}px}}
.fn{{margin:0 0 2px}}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-pages", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--keys", default="", help="only these article keys (comma list), for checks")
    ap.add_argument("--fonts-dir", default="D:/board_data/fonts_ofl")
    a = ap.parse_args()
    global FONTS_DIR
    FONTS_DIR = Path(a.fonts_dir)
    out = Path(a.out)
    (out / "pages").mkdir(parents=True, exist_ok=True)
    (out / "work").mkdir(parents=True, exist_ok=True)
    js = (HERE / "paginate.js").read_text(encoding="utf-8")
    arts = []
    for sd in a.src.split(","):  # several fetch directories (random / formula / table picks) make one set
        src = Path(sd)
        for l in (src / "articles.jsonl").open(encoding="utf-8"):
            art = json.loads(l)
            art["_src"] = src
            arts.append(art)
    seen_keys = set()
    arts = [x for x in arts if not (x["key"] in seen_keys or seen_keys.add(x["key"]))]
    if a.keys:
        arts = [x for x in arts if x["key"] in a.keys.split(",")]
    if a.limit:
        arts = arts[:a.limit]
    images, anns, meta = [], [], []
    skipped = {}
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        ctx = br.new_context(device_scale_factor=SCALE, viewport={"width": 900, "height": 1200})
        pg = ctx.new_page()
        for art in arts:
            key = art["key"]
            src = art["_src"]
            pics_dir = src / "pics"
            html = (src / "html" / f"{key}.html").read_text(encoding="utf-8")
            plain = BeautifulSoup(html, "html.parser").get_text(" ", strip=True)
            if SENSITIVE.search(art["title"]) or SENSITIVE.search(plain[:3000]):
                skipped[key] = "sensitive"
                continue
            rng = random.Random(int(hashlib.sha1(key.encode()).hexdigest()[:8], 16))
            blocks, refs = blocks_of(html, art, rng, pics_dir)
            # formula / table picks start at the section before their first formula / table, so the four pages
            # typeset hold what the article was picked for (the title stays on page 1)
            want = {"math": "formula", "table": "table"}.get(art.get("picked_by"))
            first = next((k for k, b in enumerate(blocks) if b["t"] == want), None) if want else None
            if first and first > 6:
                start = max([k for k in range(first) if blocks[k]["t"] == "section"] or [first - 2])
                blocks = blocks[start:]
            if sum(1 for b in blocks if b["t"] == "text") < 3:
                skipped[key] = "too little text"
                continue
            tpl = template(art["lang"], rng, art["title"], refs)
            tpl["maxPages"] = a.max_pages
            # pictures: explicit aspect ratio so the layout is final before the files load; height capped
            body_h = tpl["h"] - 2 * tpl["margin"] - 16
            colw = (tpl["w"] - 2 * tpl["margin"] - tpl["colGap"] * (tpl["columns"] - 1)) / tpl["columns"]
            for b in blocks:
                if b["t"] == "figure":
                    with Image.open(pics_dir / b["local"]) as im:
                        iw, ih = im.size
                    want = rng.uniform(0.6, 1.0)
                    max_w = min(1.0, 0.42 * body_h * iw / ih / colw)
                    b["width"] = round(100 * min(want, max_w), 1)
                    b["src"] = (pics_dir / b["local"]).resolve().as_uri()
                    b["ratio"] = f"{iw} / {ih}"
            doc = (f"<!doctype html><html lang='{art['lang']}'><head><meta charset='utf-8'><style>{css(tpl)}"
                   f"</style></head><body><div id='root'></div></body></html>")
            wp = out / "work" / f"{key}.html"
            wp.write_text(doc, encoding="utf-8")
            pg.goto(wp.resolve().as_uri())
            # the page's font must be loaded before anything is measured
            pg.evaluate("""async f => { await document.fonts.load(`16px "${f}"`, 'Aa字'); await document.fonts.load(`bold 16px "${f}"`, 'Aa字');
                         await document.fonts.ready; return [...document.fonts].map(x => x.family + ':' + x.status); }""", tpl["font"])
            # aspect ratios go in as inline styles through the block list
            for b in blocks:
                if b["t"] == "figure":
                    b["style"] = f"aspect-ratio:{b['ratio']}"
            res = pg.evaluate(js, {"blocks": blocks, "tpl": tpl})
            pg.evaluate("Promise.all([...document.images].map(i => i.decode().catch(() => null)))")
            pg.evaluate("document.fonts.ready.then(() => true)")
            n_pages = len(res["pages"])
            for i in range(n_pages):
                name = f"{key}_p{i + 1:02d}.png"
                pg.locator(".page").nth(i).screenshot(path=str(out / "pages" / name))
                pr = res["pages"][i]
                W, H = round(pr["w"] * SCALE), round(pr["h"] * SCALE)
                iid = len(images)
                images.append({"id": iid, "file_name": name, "width": W, "height": H, "lang": art["lang"],
                               "article": key})
                nb = 0
                for bx in pr["boxes"]:
                    x0, y0 = max(0.0, bx["x0"] * SCALE), max(0.0, bx["y0"] * SCALE)
                    x1, y1 = min(W, bx["x1"] * SCALE), min(H, bx["y1"] * SCALE)
                    if x1 - x0 < 2 or y1 - y0 < 2:
                        continue
                    anns.append({"id": len(anns) + 1, "image_id": iid, "category_id": DLN.index(bx["cls"]) + 1,
                                 "bbox": [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)],
                                 "area": round((x1 - x0) * (y1 - y0), 1), "iscrowd": 0})
                    nb += 1
                meta.append({"file_name": name, "article": key, "lang": art["lang"], "title": art["title"],
                             "picked_by": art.get("picked_by", "random"),
                             "url": art["url"], "revision": art["revision"], "licence": "CC BY-SA 4.0",
                             "pictures": sorted({b["local"] for b in blocks if b["t"] == "figure"}),
                             "template": {k: v for k, v in tpl.items() if k not in ("footnotes",)}, "boxes": nb})
            print(key, art["lang"], f"cols {tpl['columns']} font {tpl['font']}", n_pages, "pages", "dropped", res["dropped"], flush=True)
        br.close()
    json.dump({"images": images, "annotations": anns, "categories": [{"id": k + 1, "name": n} for k, n in enumerate(DLN)]},
              open(out / "coco_gt.json", "w", encoding="utf-8"))
    with open(out / "pages.jsonl", "w", encoding="utf-8") as f:
        for m in meta:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print(len(images), "pages", len(anns), "boxes; skipped", skipped)


if __name__ == "__main__":
    main()
