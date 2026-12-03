"""Formula accuracy with structure kept: LaTeX token edit distance after a symmetric normalisation.

Both sides: delimiters, equation tags, spacing commands (\\, \\; \\! \\  \\quad ~), font and size commands (\\mathbf,
\\mathrm, \\boldsymbol, \\text, \\left, \\right, \\big ...), environment markers and & are removed; \\dfrac/\\tfrac ->
\\frac, \\le -> \\leq, \\to -> \\rightarrow, ^{\\prime} -> '; braces around a single token and braces that are not an
argument (not after ^, _, a command or a closing brace) are removed. Sub/superscripts, fractions, roots and their
grouping stay, so x^2 against x_2 or a swapped fraction costs. Tokens: commands, escaped characters, single characters.
Per crop: accuracy = 1 - token Levenshtein / max(token count); exact = equal token lists.
(OmniDocBench's normalized_formula was tried first: it strips "\\right" inside "\\rightarrow" and leaves "\\ " as "\\".)

usage: python score_formula.py manifest.jsonl gt.jsonl NAME=out.jsonl[:field] ... [--json out.json]
"""
import collections
import json
import re
import sys

import Levenshtein

DROP = re.compile(r"\\(?:mathbf|mathrm|mathit|mathsf|mathtt|boldsymbol|bm|textbf|textit|textrm|textnormal|text|mbox|"
                  r"operatorname\*?|displaystyle|textstyle|scriptstyle|scriptscriptstyle|mathcal|mathbb|mathfrak|"
                  r"mathscr|rm|bf|it|limits|nolimits|left|right|bigl|bigr|Bigl|Bigr|biggl|biggr|bigg|Bigg|big|Big|"
                  r"quad|qquad|notag|nonumber|hfill)(?![a-zA-Z])|\\[,;:! ]|~|&")
CANON = {r"\dfrac": r"\frac", r"\tfrac": r"\frac", r"\le": r"\leq", r"\ge": r"\geq", r"\ne": r"\neq",
         r"\to": r"\rightarrow", r"\gets": r"\leftarrow", r"\lbrace": r"\{", r"\rbrace": r"\}", r"\vert": "|",
         r"\mid": "|", r"\dots": r"\ldots", r"\lvert": "|", r"\rvert": "|", r"\lVert": r"\|", r"\rVert": r"\|",
         r"\Vert": r"\|", r"\land": r"\wedge", r"\lor": r"\vee", r"\neg": r"\lnot", r"\widehat": r"\hat",
         r"\widetilde": r"\tilde", r"\part": r"\partial", r"\infin": r"\infty", r"\sdot": r"\cdot",
         r"\plusmn": r"\pm", r"\larr": r"\leftarrow", r"\rarr": r"\rightarrow", r"\exist": r"\exists"}
# commands whose braced arguments are structure; a group after any other token is only grouping
ARGCMD = {r"\frac", r"\sqrt", r"\hat", r"\bar", r"\vec", r"\tilde", r"\dot", r"\ddot", r"\overline",
          r"\underline", r"\overbrace", r"\underbrace", r"\overrightarrow", r"\overleftarrow", r"\binom",
          r"\mathring", r"\check", r"\breve", r"\acute", r"\grave", r"\stackrel", r"\overset", r"\underset",
          r"\xrightarrow", r"\xleftarrow", r"\cancel", r"\boxed", r"\pmod", r"\ce"}


def groups(toks):
    """Matching brace pairs (start, end) of a token list."""
    stack, pairs = [], []
    for i, t in enumerate(toks):
        if t == "{":
            stack.append(i)
        elif t == "}" and stack:
            pairs.append((stack.pop(), i))
    return pairs


def unit_end(toks, i):
    """End (exclusive) of the unit starting at i: a braced group or one token."""
    if toks[i] == "{":
        depth = 0
        for j in range(i, len(toks)):
            depth += toks[j] == "{"
            depth -= toks[j] == "}"
            if depth == 0:
                return j + 1
    return i + 1


def over_to_frac(toks):
    """TeX's {a \\over b} -> \\frac{a}{b} (innermost enclosing group; no group: the whole formula)."""
    while r"\over" in toks:
        k = toks.index(r"\over")
        start, end = -1, len(toks)
        for i, j in groups(toks):
            if i < k < j and i > start:
                start, end = i, j
        num, den = toks[start + 1:k], toks[k + 1:end]
        toks = toks[:start + 1] + [r"\frac", "{"] + num + ["}", "{"] + den + ["}"] + toks[end:]
    return toks


ARITY2 = {r"\frac", r"\binom", r"\stackrel", r"\overset", r"\underset"}


def split_relations_for_over(toks):
    """Two \\over at the top level ('a \\over b = c \\over d'): read each side of '=' as its own fraction."""
    depth, top = 0, 0
    for t in toks:
        depth += t == "{"
        depth -= t == "}"
        top += t == r"\over" and depth == 0
    if top < 2:
        return toks
    out, seg, depth = [], [], 0
    for t in toks:
        depth += t == "{"
        depth -= t == "}"
        if t == "=" and depth == 0:
            out += ["{"] + seg + ["}", "="]
            seg = []
        else:
            seg.append(t)
    return out + ["{"] + seg + ["}"]


def brace_args(toks):
    """Give every argument of an argument command braces (\\frac a b -> \\frac{a}{b}); return the argument starts."""
    out, argstarts, i = [], set(), 0
    pending = []  # stack of remaining argument counts for commands being read
    while i < len(toks):
        t = toks[i]
        out.append(t)
        i += 1
        if t in ARGCMD:
            n = 2 if t in ARITY2 else 1
            if t == r"\sqrt" and i < len(toks) and toks[i] == "[":
                while i < len(toks) and toks[i] != "]":
                    out.append(toks[i])
                    i += 1
                if i < len(toks):
                    out.append(toks[i])
                    i += 1
            for _ in range(n):
                if i >= len(toks):
                    break
                if toks[i] == "{":
                    e = unit_end(toks, i)
                    inner, inner_args = brace_args(toks[i + 1:e - 1])
                    argstarts.add(len(out))
                    base = len(out) + 1
                    argstarts.update(base + k for k in inner_args)
                    out += ["{"] + inner + ["}"]
                    i = e
                else:
                    argstarts.add(len(out))
                    sub, sub_args = brace_args([toks[i]])
                    out += ["{"] + sub + ["}"]
                    i += 1
    del pending
    return out, argstarts


def order_scripts(toks):
    """Scripts of one base in one order: subscript, then primes, then superscript."""
    out, i = [], 0
    while i < len(toks):
        if toks[i] in ("_", "^", "'") and out:
            subs, sups, primes = [], [], []
            while i < len(toks) and toks[i] in ("_", "^", "'"):
                if toks[i] == "'":
                    primes.append("'")
                    i += 1
                    continue
                if i + 1 >= len(toks):
                    out.append(toks[i])
                    i += 1
                    break
                e = unit_end(toks, i + 1)
                (subs if toks[i] == "_" else sups).append(toks[i:e])
                i = e
            for x in subs:
                out += x
            out += primes
            for x in sups:
                out += x
            continue
        out.append(toks[i])
        i += 1
    return out


def strip_delims(s):
    s = (s or "").strip()
    parts = re.findall(r"\$\$(.+?)\$\$|\$(.+?)\$|\\\[(.+?)\\\]|\\\((.+?)\\\)", s, flags=re.S)
    if parts:  # one or several delimited formulas (an answer may split one display formula into pieces)
        s = " ".join(next(x for x in p if x) for p in parts)
    return s


def tokens(s):
    s = strip_delims(s)
    s = re.sub(r"\\tag\*?\{[^}]*\}", "", s)
    s = re.sub(r"\\(?:begin|end)\{[^}]*\}(\{[lcr|]*\})?", " ", s)
    s = DROP.sub(" ", s)
    s = re.sub(r"\^\s*\{\s*\\prime\s*\\prime\s*\}|\^\s*\\prime\s*\\prime", "''", s)
    s = re.sub(r"\^\s*\{\s*\\prime\s*\}|\^\s*\\prime", "'", s)
    toks = [CANON.get(t, t) for t in re.findall(r"\\[a-zA-Z]+|\\.|\S", s)]
    toks = over_to_frac(split_relations_for_over(toks))
    toks, argstarts = brace_args(toks)
    drop = set()
    for i, j in groups(toks):
        if i in argstarts:
            continue  # command arguments keep their braces (brace_args gave every argument one)
        prev = toks[i - 1] if i > 0 else None
        if prev in ("^", "_") and j - i - 1 > 1:
            continue  # a multi-token script
        drop.update((i, j))
    toks = [t for k, t in enumerate(toks) if k not in drop]
    toks = order_scripts(toks)
    while toks and toks[-1] in (".", ",", ";"):  # trailing punctuation after a display formula
        toks.pop()
    return toks


def tok_lev(a, b):
    vocab = {}
    enc = lambda ts: "".join(chr(0x4E00 + vocab.setdefault(t, len(vocab))) for t in ts)  # noqa: E731
    return Levenshtein.distance(enc(a), enc(b))


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    jout = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    if jout:
        args.remove(jout)
    man = [json.loads(l) for l in open(args[0], encoding="utf-8")]
    # WikiStruct ground truth is raw LaTeX; a formula block made of several pieces carries "$$" between them
    gt = {r["id"]: tokens(r["gt"] if r["id"].startswith("odb_") else r["gt"].replace("$$", " "))
          for r in map(json.loads, open(args[1], encoding="utf-8"))}
    res, names = {}, []
    for spec in args[2:]:
        name, path = spec.split("=", 1)
        field = "out"
        if ":" in path[2:]:
            path, field = path.rsplit(":", 1)
        outs = {r["id"]: r.get(field) for r in map(json.loads, open(path, encoding="utf-8"))}
        names.append(name)
        cell = collections.defaultdict(list)
        for m in man:
            p, g = tokens(outs.get(m["id"])), gt[m["id"]]
            a = 1.0 if not p and not g else 1.0 - tok_lev(p, g) / max(len(p), len(g))
            for key in ("all", "src|" + m["src"], "cond|%s|%s" % (m["src"], m["cond"])):
                cell[key].append((a, p == g))
        res[name] = {k: {"n": len(v), "acc": round(100 * sum(x[0] for x in v) / len(v), 2),
                         "exact": round(100 * sum(x[1] for x in v) / len(v), 1),
                         "bad": sum(1 for x in v if x[0] < 0.8)} for k, v in cell.items()}
    keys = ["all", "src|wiki", "cond|wiki|clean", "cond|wiki|scan", "cond|wiki|photo", "src|odb"]
    print("%-16s" % "", *("%22s" % n for n in names))
    for k in keys:
        print("%-16s" % k, *("%13.2f (%5.1f%%)" % (res[n][k]["acc"], res[n][k]["exact"]) for n in names))
    print("(token accuracy, in brackets exact-match share); below 0.8:", {n: res[n]["all"]["bad"] for n in names})
    if jout:
        json.dump(res, open(jout, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
