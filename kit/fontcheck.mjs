// Proof, from the browser itself, that every letter was drawn by the font file the page asked for.
// Chromium's DevTools protocol reports, per element, which font files actually drew its glyphs (CSS.getPlatformFontsForNode).
// Each element may use only the faces of its own CSS font-family stack, mapped to the names inside the font files
// (fonts.json "aliases", written by kit/make.py and kit/fonts.py). A system font, a fallback, or a face that failed to load
// is reported; nothing is substituted silently.
//   strict  every glyph must come from an allowed face (posts)
//   loose   the requested face must have drawn glyphs; other fonts tolerated (specimens, where missing marks are shown on purpose)
export async function verifyFonts(page, aliases, { strict = true, skip = '.meta' } = {}) {
  const failed = await page.evaluate(() => [...document.fonts].filter(f => f.status === 'error').map(f => f.family.replace(/^["']|["']$/g, '')));
  const els = await page.evaluate((skip) => {
    const out = []; let n = 0;
    const stack = el => getComputedStyle(el).fontFamily.split(',').map(s => s.trim().replace(/^["']|["']$/g, ''));
    for (const el of document.querySelectorAll('body *')) {
      if (['STYLE', 'SCRIPT', 'svg'].includes(el.tagName) || (skip && el.closest(skip))) continue;
      const own = [...el.childNodes].filter(c => c.nodeType === 3).map(c => c.textContent).join('').trim();
      if (!own) continue;
      el.dataset.vf = n++;
      const fams = new Set(stack(el)); for (const d of el.querySelectorAll('*')) for (const f of stack(d)) fams.add(f);
      const post = el.closest('.p'), card = el.closest('[data-face]');
      out.push({ i: n - 1, el, text: el.textContent.trim().slice(0, 24), first: stack(el)[0], fams: [...fams],
                 where: post ? 'post ' + ([...document.querySelectorAll('.p')].indexOf(post) + 1) : card ? card.dataset.face : '' });
    }
    for (const o of out) { o.kids = out.filter(k => k !== o && o.el.contains(k.el)).map(k => k.i); delete o.el; }
    for (const o of out) delete o.el;
    return out;
  }, skip);
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('DOM.enable'); await cdp.send('CSS.enable');
  const { root } = await cdp.send('DOM.getDocument', { depth: -1 });
  const { nodeIds } = await cdp.send('DOM.querySelectorAll', { nodeId: root.nodeId, selector: '[data-vf]' });
  const byIdx = {};
  for (const id of nodeIds) {
    const { attributes } = await cdp.send('DOM.getAttributes', { nodeId: id });
    const k = attributes[attributes.indexOf('data-vf') + 1];
    byIdx[k] = (await cdp.send('CSS.getPlatformFontsForNode', { nodeId: id })).fonts;
  }
  const results = [];
  for (const e of els) {
    const used = (byIdx[e.i] || []).map(f => ({ family: f.familyName, ps: f.postScriptName, custom: f.isCustomFont, glyphs: f.glyphCount }));
    const allowed = new Set(e.fams.flatMap(f => aliases[f] || []));
    const own = new Set(aliases[e.first] || []);
    const ok = f => f.custom && (allowed.has(f.family) || allowed.has(f.ps));
    const bad = strict ? used.filter(f => !ok(f)) : [];
    const primaryUsed = used.some(f => f.custom && (own.has(f.family) || own.has(f.ps)));
    const known = aliases[e.first] !== undefined;
    const problems = [];
    if (!known && strict) problems.push(`FONT-UNREGISTERED "${e.first}" is not a registry face`);
    for (const f of bad) problems.push(`FONT-SUBST "${f.family}"${f.custom ? '' : ' (system font)'} drew ${f.glyphs} glyphs instead of ${e.first}`);
    if (!strict && known && !primaryUsed) problems.push(`FONT-NOT-USED ${e.first} drew nothing`);
    results.push({ ...e, used, problems });
  }
  for (const r of results) {   // a glyph drawn inside a child element is reported once, on the child
    const inKids = new Set(results.filter(k => r.kids.includes(k.i)).flatMap(k => k.problems));
    r.problems = r.problems.filter(p => !inKids.has(p.replace(r.first, '')) && !results.some(k => r.kids.includes(k.i) && k.problems.some(q => q.split(' instead of')[0] === p.split(' instead of')[0])));
  }
  await cdp.detach();
  return { failed, results };
}

export function fontLines(v, label = r => r.where) {
  const lines = [];
  for (const f of v.failed) lines.push(`FONTS ${JSON.stringify(f)}  <-- FONT-LOAD the file did not load`);
  for (const r of v.results) for (const p of r.problems) lines.push(`${label(r)} ${JSON.stringify(r.text)}  <-- ${p}`);
  const tally = {};
  for (const r of v.results) for (const f of r.used) if (f.custom) tally[f.family] = (tally[f.family] || 0) + f.glyphs;
  lines.push('FONTS USED: ' + (Object.entries(tally).map(([k, n]) => `${k} (${n} glyphs)`).join(', ') || 'none'));
  return lines;
}
