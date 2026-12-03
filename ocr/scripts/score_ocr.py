"""Character accuracy of OCR outputs on the WikiStruct text crops, per language and image condition.

Both sides are normalised the same way: NFKC (full/half width), curly quotes to straight, Markdown emphasis /
heading marks and math delimiters removed, a leading bullet removed, all whitespace removed. Per crop:
accuracy = 1 - Levenshtein(pred, gt) / max(len(pred), len(gt)) (OmniDocBench's normalised edit distance); a crop
whose output is missing counts as 0. "bad" = crops below 0.8.

usage: python score_ocr.py manifest.jsonl gt.jsonl NAME=out.jsonl[:field] ... [--json out.json]
"""
import collections
import json
import re
import sys
import unicodedata

import Levenshtein

QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u201c": '"', "\u201d": '"',
                        "\u201e": '"', "\u201f": '"', "\u2032": "'", "\u2033": '"'})
BULLET = re.compile(r"^\s*[•·\-–—*◦▪●○■□►▶]\s*")


L2U = None  # set by --latex: formulas ($..$, $$..$$, \( \), \[ \]) reduced to plain symbols on both sides

SYM = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ",
       "eta": "η", "theta": "θ", "vartheta": "θ", "iota": "ι", "kappa": "κ", "lambda": "λ", "mu": "μ", "nu": "ν",
       "xi": "ξ", "pi": "π", "varpi": "π", "rho": "ρ", "varrho": "ρ", "sigma": "σ", "varsigma": "ς", "tau": "τ",
       "upsilon": "υ", "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω", "Gamma": "Γ", "Delta": "Δ",
       "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ", "Upsilon": "Υ", "Phi": "Φ", "Psi": "Ψ",
       "Omega": "Ω", "nabla": "∇", "times": "×", "cdot": "·", "cdots": "⋯", "ldots": "…", "dots": "…", "pm": "±",
       "mp": "∓", "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥", "neq": "≠", "ne": "≠", "approx": "≈", "equiv": "≡",
       "infty": "∞", "partial": "∂", "int": "∫", "oint": "∮", "sum": "∑", "prod": "∏", "to": "→", "rightarrow": "→",
       "leftarrow": "←", "Rightarrow": "⇒", "Leftarrow": "⇐", "leftrightarrow": "↔", "Leftrightarrow": "⇔",
       "mapsto": "↦", "in": "∈", "notin": "∉", "subset": "⊂", "subseteq": "⊆", "supset": "⊃", "cup": "∪",
       "cap": "∩", "odot": "⊙", "otimes": "⊗", "oplus": "⊕", "circ": "∘", "ell": "ℓ", "hbar": "ℏ", "sim": "∼",
       "simeq": "≃", "propto": "∝", "forall": "∀", "exists": "∃", "mid": "|", "vert": "|", "Vert": "‖", "langle": "⟨",
       "rangle": "⟩", "sqrt": "√", "angle": "∠", "perp": "⊥", "parallel": "∥", "emptyset": "∅", "varnothing": "∅",
       "deg": "°", "prime": "′", "ast": "∗", "star": "⋆", "div": "÷", "neg": "¬", "land": "∧", "lor": "∨",
       "wedge": "∧", "vee": "∨", "bullet": "•", "aleph": "ℵ", "Re": "ℜ", "Im": "ℑ", "%": "%", "$": "$", "&": "&",
       "#": "#", "_": "_", "{": "", "}": ""}
FORMAT = re.compile(r"\\(?:boldsymbol|mathbf|mathrm|mathit|mathcal|mathbb|mathsf|mathtt|mathfrak|mathscr|bm|"
                    r"operatorname\*?|textrm|textbf|textit|text|mbox|hat|bar|tilde|widehat|widetilde|overline|"
                    r"underline|vec|dot|ddot|left|right|bigl|bigr|Bigl|Bigr|big|Big|bigg|Bigg|displaystyle|"
                    r"textstyle|scriptstyle|limits|nolimits|d?t?frac|binom|quad|qquad)(?![a-zA-Z])")


def tex_plain(t):
    t = re.sub(r"\\(?:begin|end)\{[^}]*\}", "", t)
    t = FORMAT.sub("", t)
    t = re.sub(r"\\([a-zA-Z]+|.)", lambda m: SYM.get(m.group(1), m.group(1) if len(m.group(1)) > 1 else ""), t)
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    return re.sub(r"[{}^_\s]", "", t)


def formulas_plain(s):
    s = re.sub(r"\$\$(.+?)\$\$|\$(.+?)\$|\\\((.+?)\\\)|\\\[(.+?)\\\]",
               lambda m: tex_plain(next(g for g in m.groups() if g is not None)), s, flags=re.S)
    # LaTeX left outside any delimiter and symbols written as Unicode: the same reduction, so character accuracy
    # does not depend on the wrapping (counted separately as "undelimited")
    return tex_plain(s)


def undelimited(s):
    """LaTeX commands outside $..$ / \\( \\) / \\[ \\]: shown as raw code once the text is laid out again."""
    s = re.sub(r"\$\$.+?\$\$|\$.+?\$|\\\(.+?\\\)|\\\[.+?\\\]", "", s or "", flags=re.S)
    return bool(re.search(r"\\[a-zA-Z]{2,}", s))


def norm(s):
    s = s or ""
    if L2U is not None:
        s = L2U(s)
    s = unicodedata.normalize("NFKC", s).translate(QUOTES)
    s = re.sub(r"\\[()\[\]]", "", s)
    s = s.replace("$", "")
    s = re.sub(r"^#+\s*", "", s, flags=re.M)
    s = s.replace("**", "").replace("__", "").replace("`", "")
    s = re.sub(r"</?[a-zA-Z][^>]*>", "", s)
    s = BULLET.sub("", s)
    if CASEFOLD:
        s = s.casefold()
    return re.sub(r"\s+", "", s)


CASEFOLD = False  # --casefold: small capitals in a PDF text layer are lower case while the page shows capitals


def acc(pred, gt):
    p, g = norm(pred), norm(gt)
    if not p and not g:
        return 1.0
    return 1.0 - Levenshtein.distance(p, g) / max(len(p), len(g))


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    jout = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    global L2U, CASEFOLD
    if "--latex" in sys.argv:
        L2U = formulas_plain
    if "--casefold" in sys.argv:
        CASEFOLD = True
    if jout:
        args.remove(jout)
    man = [json.loads(l) for l in open(args[0], encoding="utf-8")]
    gt = {r["id"]: r["gt"] for r in map(json.loads, open(args[1], encoding="utf-8"))}
    systems = {}
    for spec in args[2:]:
        name, path = spec.split("=", 1)
        field = "out"
        if ":" in path[2:]:
            path, field = path.rsplit(":", 1)
        outs = {}
        for l in open(path, encoding="utf-8"):
            r = json.loads(l)
            outs[r["id"]] = r.get(field)
        systems[name] = outs
    res = {}
    for name, outs in systems.items():
        cell = collections.defaultdict(list)
        missing = 0
        for m in man:
            o = outs.get(m["id"])
            if o is None:
                missing += 1
            a = acc(o or "", gt[m["id"]]) if o is not None else 0.0
            for key in (("all",), ("cond", m["cond"]), ("lang", m["lang"]), ("lang_cond", m["lang"], m["cond"])):
                cell[key].append(a)
        res[name] = {"|".join(k): {"n": len(v), "acc": round(100 * sum(v) / len(v), 2),
                                   "bad": sum(1 for x in v if x < 0.8)} for k, v in cell.items()}
        res[name]["missing"] = missing
        res[name]["undelimited"] = sum(1 for m in man if undelimited(outs.get(m["id"])))
    langs = sorted({m["lang"] for m in man})
    names = list(systems)
    print("missing:", {n: res[n]["missing"] for n in names})
    print("%-12s" % "", *("%9s" % n for n in names))
    conds = [c for c in ("clean", "scan", "photo", "screenshot") if any(m["cond"] == c for m in man)]
    for row in ["all"] + ["cond|" + c for c in conds] + ["lang|" + l for l in langs]:
        print("%-16s" % row, *("%9.2f" % res[n][row]["acc"] for n in names))
    print("bad (<0.8) all:", {n: res[n]["all"]["bad"] for n in names})
    print("LaTeX outside delimiters:", {n: res[n]["undelimited"] for n in names})
    print("\nper language x condition (" + "/".join(conds) + ")")
    for l in langs:
        print("%-4s" % l, *("%s %s" % (n, "/".join("%5.1f" % res[n]["lang_cond|%s|%s" % (l, c)]["acc"]
                                                 for c in conds if "lang_cond|%s|%s" % (l, c) in res[n]))
                            for n in names))
    if jout:
        json.dump(res, open(jout, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
