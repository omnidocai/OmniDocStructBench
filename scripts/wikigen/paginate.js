// Paginate a block list into fixed-size pages and return the exact box of every block fragment.
// Runs inside Chrome (Playwright page.evaluate). Input: {blocks, tpl}; output: {pages: [{boxes: [...]}]}.
// Every box is measured from the laid-out DOM: text blocks from the client rects of their text (one box per column
// fragment, so a paragraph broken across columns gives two boxes), pictures / tables / formulas from their element.
(function (arg) {
  const {blocks, tpl} = arg;
  const root = document.getElementById('root');
  root.innerHTML = '';
  const pages = [];
  let content = null, colsEl = null, pageEl = null, pageNo = 0;
  let footnotesLeft = tpl.footnotes.slice();
  let seed = tpl.seed >>> 0;
  function rand() {  // mulberry32, so a page set is reproducible from its seed
    seed = (seed + 0x6D2B79F5) >>> 0;
    let t = seed;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }

  function el(tag, cls, html) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html !== undefined) e.innerHTML = html;
    return e;
  }

  function newPage() {
    pageNo += 1;
    pageEl = el('div', 'page');
    root.appendChild(pageEl);
    if (tpl.header) {
      const h = el('div', 'hdr');
      for (const p of tpl.header.map(x => x.replace('{n}', pageNo))) { const s = el('span', 'hpart', p); s.dataset.cls = 'Page-header'; h.appendChild(s); }
      pageEl.appendChild(h);
    }
    const body = el('div', 'body');
    pageEl.appendChild(body);
    let titleH = 0;
    if (pageNo === 1 && tpl.title) {
      const tb = el('div', 'titleblock');
      const t = el('div', 'title', tpl.title); t.dataset.cls = 'Title';
      tb.appendChild(t);
      if (tpl.byline) { const b = el('div', 'byline', tpl.byline); b.dataset.cls = 'Text'; tb.appendChild(b); }
      body.appendChild(tb);
      titleH = tb.getBoundingClientRect().height;
    }
    let fnH = 0;
    let fnBox = null;
    if (tpl.footnoteP > 0 && footnotesLeft.length && rand() < tpl.footnoteP) {
      fnBox = el('div', 'fnarea');
      const k = 1 + Math.floor(rand() * Math.min(3, footnotesLeft.length));
      for (let i = 0; i < k; i++) {
        const f = el('div', 'fn', footnotesLeft.shift());
        f.dataset.cls = 'Footnote';
        fnBox.appendChild(f);
      }
    }
    colsEl = el('div', 'cols');
    body.appendChild(colsEl);
    if (fnBox) { body.appendChild(fnBox); fnH = fnBox.getBoundingClientRect().height + tpl.fnGap; }
    const bodyH = body.getBoundingClientRect().height;
    colsEl.style.height = Math.floor(bodyH - titleH - fnH - (titleH ? tpl.titleGap : 0)) + 'px';
    if (titleH) colsEl.style.marginTop = tpl.titleGap + 'px';
    if (tpl.footer) {
      const f = el('div', 'ftr');
      for (const p of tpl.footer.map(x => x.replace('{n}', pageNo))) { const s = el('span', 'fpart', p); s.dataset.cls = 'Page-footer'; f.appendChild(s); }
      pageEl.appendChild(f);
    }
    content = colsEl;
    pages.push(pageEl);
  }

  function overflows() {
    // the block just appended must lie inside the column box: content past the last column is laid out in an extra
    // column outside it (right of the box in left-to-right pages, left of it in right-to-left ones). scrollWidth
    // missed the right-to-left case (an Arabic page started a new page with its left column empty, 12-01).
    const e = colsEl.lastElementChild;
    if (!e) return false;
    const cr = colsEl.getBoundingClientRect();
    for (const r of e.getClientRects()) {
      if (r.left < cr.left - 2 || r.right > cr.right + 2 || r.top < cr.top - 2 || r.bottom > cr.bottom + 2) return true;
    }
    // no scrollHeight test: MathML ink below a formula's box raised it and sent a fitting formula to a new page,
    // leaving the second column of an Arabic page empty (12-01)
    return false;
  }

  function make(b, text) {
    let e;
    switch (b.t) {
      case 'section': e = el('div', 'sec h' + b.level, text); e.dataset.cls = 'Section-header'; break;
      case 'text': e = el('div', 'para' + (b.cont ? ' cont' : ''), text); e.dataset.cls = 'Text'; break;
      case 'list': e = el('div', 'li lvl' + (b.level || 0), '<span class="mk">' + b.marker + '</span>' + text);
        e.dataset.cls = 'List-item'; break;
      case 'figure': {
        e = el('div', 'fig');
        const im = el('img'); im.src = b.src; im.dataset.cls = 'Picture'; im.style.width = b.width + '%'; if (b.style) im.style.cssText += ';' + b.style;
        e.appendChild(im);
        if (b.caption) { const c = el('div', 'cap', b.caption); c.dataset.cls = 'Caption'; e.appendChild(c); }
        break;
      }
      case 'table': {
        e = el('div', 'tblwrap');
        if (b.caption) { const c = el('div', 'cap tcap', b.caption); c.dataset.cls = 'Caption'; e.appendChild(c); }
        const t = el('table', 'tbl ' + tpl.tableStyle, b.html); t.dataset.cls = 'Table'; e.appendChild(t);
        break;
      }
      case 'formula': {
        e = el('div', 'formula');
        const m = el('span', 'fwrap', b.html); m.dataset.cls = 'Formula'; e.appendChild(m);
        break;
      }
    }
    return e;
  }

  function splittable(b) { return b.t === 'text'; }

  function tokens(s) {
    // keep tags whole; split text into words (space scripts) or characters (CJK / Thai)
    return s.match(/<[^>]+>|[　-鿿가-힯豈-﫿฀-๿]|[^\s<　-鿿가-힯豈-﫿฀-๿]+\s*|\s+/g) || [];
  }

  function placeSplit(b) {
    // largest prefix of the paragraph that still fits; returns the rest (or null when nothing fits)
    const toks = tokens(b.text);
    let lo = 0, hi = toks.length, best = 0;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      const e = make(b, toks.slice(0, mid).join(''));
      content.appendChild(e);
      const ok = !overflows();
      content.removeChild(e);
      if (ok) { best = mid; lo = mid + 1; } else { hi = mid - 1; }
    }
    // no unclosed inline tag in a split, and at least a few tokens on each side
    const head = toks.slice(0, best).join('');
    if (best < 8 || toks.length - best < 4 || /<(math|b|i|sub|sup)[ >](?![\s\S]*<\/\1>)/.test(head)) return b;
    content.appendChild(make(b, head));
    return Object.assign({}, b, {text: toks.slice(best).join(''), cont: true});
  }

  // A block must fit one column: content wider than the column (a long formula, an unbreakable string) spilled into
  // the next column and gave duplicate or cut-off boxes, and a table taller than a column was split across two
  // columns under one box (audit of 12-01). Too wide: the block's font is reduced in 10 % steps down to 60 %.
  // Too tall: a table loses rows from its end (at least two stay). Otherwise the block is dropped.
  function colW() { const cr = colsEl.getBoundingClientRect(); return (cr.width - tpl.colGap * (tpl.columns - 1)) / tpl.columns; }
  function colH() { return colsEl.getBoundingClientRect().height; }
  function tall(e) { return [...e.getClientRects()].reduce((s, r) => s + r.height, 0); }
  function wide(e) {
    const w = colW();
    if (e.scrollWidth > e.clientWidth + 1) return true;
    for (const r of e.getClientRects()) if (r.width > w + 2) return true;
    for (const x of e.querySelectorAll('math, table, img')) if (x.getBoundingClientRect().width > w + 2) return true;
    return false;
  }
  function fixBlock(e, b) {
    let scale = 1;
    while (wide(e) && scale > 0.65) { scale -= 0.1; e.style.fontSize = scale.toFixed(2) + 'em'; }
    if (wide(e)) return false;
    if (b.t === 'table') {
      const tb = e.querySelector('table');
      while (tall(e) > colH() - 4 && tb.rows.length > 2) tb.deleteRow(tb.rows.length - 1);
    }
    return tall(e) <= colH() - 4 && e.getClientRects().length <= 1 || b.t === 'text' || b.t === 'list' || b.t === 'section';
  }

  newPage();
  let dropped = 0;
  for (let i = 0; i < blocks.length && pageNo <= tpl.maxPages; i++) {
    let b = blocks[i];
    const e = make(b, b.text);
    content.appendChild(e);
    if (!fixBlock(e, b)) { content.removeChild(e); dropped += 1; continue; }
    if (!overflows()) continue;
    content.removeChild(e);
    if (splittable(b)) {
      const rest = placeSplit(b);
      if (rest !== b) { b = rest; }
    }
    // a heading left at the end of a page moves to the next page with the block that follows it
    const orphans = [];
    while (content.lastElementChild && content.lastElementChild.classList.contains('sec') && content.childElementCount > 1) {
      orphans.unshift(content.lastElementChild);
      content.removeChild(content.lastElementChild);
    }
    newPage();
    if (pageNo > tpl.maxPages) { pages.pop(); pageEl.remove(); break; }
    for (const o of orphans) content.appendChild(o);
    const e2 = make(b, b.text);
    content.appendChild(e2);
    if (!fixBlock(e2, b)) { content.removeChild(e2); dropped += 1; continue; }
    if (overflows()) {
      content.removeChild(e2);
      if (splittable(b)) {
        const rest = placeSplit(b);
        if (rest !== b) { blocks.splice(i + 1, 0, rest); continue; }
      }
      dropped += 1;
    }
  }
  // a last page holding only a header or nothing is removed
  while (pages.length > 1 && pages[pages.length - 1].querySelector('.cols').childElementCount === 0) {
    pages.pop().remove();
  }

  // ---- measure
  const out = [];
  for (const p of pages) {
    const pr = p.getBoundingClientRect();
    const cols = p.querySelector('.cols');
    const cr = cols.getBoundingClientRect();
    const n = tpl.columns, gap = tpl.colGap;
    const cw = (cr.width - gap * (n - 1)) / n;
    const colOf = (x) => {
      let k = Math.floor((x - cr.left) / (cw + gap));
      k = Math.max(0, Math.min(n - 1, k));
      return tpl.rtl ? n - 1 - k : k;
    };
    const boxes = [];
    for (const e of p.querySelectorAll('[data-cls]')) {
      const cls = e.dataset.cls;
      // pictures and tables: their element's fragments; text and formulas: the extent of their content
      let rects;
      if (['Picture', 'Table'].includes(cls)) {
        rects = e.getClientRects();
      } else if (cls === 'Formula') {
        // the extent of the formula's tokens: a MathML container's own box can be as wide as the column (audit, 12-01)
        rects = [];
        for (const x of e.querySelectorAll('mi, mn, mo, mtext, ms, mfrac, msqrt, mroot, mover, munder, munderover')) {
          for (const r of x.getClientRects()) rects.push(r);
        }
        if (!rects.length) rects = e.getClientRects();
      } else {
        const range = document.createRange();
        range.selectNodeContents(e);
        rects = range.getClientRects();
      }
      const groups = {};
      for (const r of rects) {
        if (r.width < 0.5 || r.height < 0.5) continue;
        const inCols = cols.contains(e);
        const k = inCols ? colOf((r.left + r.right) / 2) : 0;
        const g = groups[k] || (groups[k] = {x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9});
        g.x0 = Math.min(g.x0, r.left); g.y0 = Math.min(g.y0, r.top); g.x1 = Math.max(g.x1, r.right); g.y1 = Math.max(g.y1, r.bottom);
      }
      for (const k of Object.keys(groups)) {
        const g = groups[k];
        boxes.push({cls, x0: g.x0 - pr.left, y0: g.y0 - pr.top, x1: g.x1 - pr.left, y1: g.y1 - pr.top, frag: Number(k)});
      }
    }
    out.push({boxes, w: pr.width, h: pr.height});
  }
  return {pages: out, dropped};
})
