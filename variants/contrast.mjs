// Contrast check: every text element against the colour actually behind it (nearest painted ancestor or earlier sibling box under its centre).
// Reports text below 3:1 (below 2.2:1 for text of 60px and larger). Text over photos is skipped: it cannot be judged from CSS colours.
import { createRequire } from 'module'; const require = createRequire(process.cwd() + '/'); const pw = require('playwright-core');
import fs from 'fs';
// --fix: where a text fails, give it the group's dark or light (whichever reads better on what is really behind it) and save the page.
const FIX = process.argv.includes('--fix'); const dirs = process.argv.slice(2).filter(x => x !== '--fix'); const b = await pw.chromium.launch(); let bad = 0, fixed = 0;
for (const d of dirs) {
  const p = await b.newPage({ viewport: { width: 5400, height: 5600 } });   // the whole sheet must be on screen: elementsFromPoint sees nothing outside the viewport
  let pal = null; try { pal = JSON.parse(fs.readFileSync(d + '/../../group.json', 'utf8')); } catch (e) {} await p.goto('file://' + d + '/index.html'); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600);
  const res = await p.evaluate(({ FIX, pal }) => {
    const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
    const rgb = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const v = m[1].split(',').map(Number); return (v.length > 3 && v[3] < .5) ? null : v.slice(0, 3); };
    const out = [];
    document.querySelectorAll('.p').forEach((post, i) => {
      post.querySelectorAll('h1,.b,.num,.tab,.chip,.cta,.tag,.sw,.mono,.sc,.se,.sm,.bd,.btn,.pill,.lab').forEach(el => {
        if (el.dataset.bleed !== undefined || el.classList.contains('pat')) return; const r = document.createRange(); r.selectNodeContents(el); const q = r.getBoundingClientRect(); if (!q.width) return;
        const cs = getComputedStyle(el); const fg = rgb(cs.color); if (!fg || +cs.opacity < .5) return; const cx = q.left + q.width / 2, cy = q.top + q.height / 2; let bg = rgb(cs.backgroundColor), photo = false;
        if (!bg) { const stack = document.elementsFromPoint(cx, cy); for (const n of stack) { if (n === el || el.contains(n)) continue; if (n.tagName === 'IMG') { photo = true; break; } if (n.closest('svg')) { const f = getComputedStyle(n).fill; const c = rgb(f); if (c) { bg = c; break; } continue; } const c = rgb(getComputedStyle(n).backgroundColor); if (c) { if (+getComputedStyle(n).opacity < .5) continue; bg = c; break; } } }
        if (photo || !bg) return; const a = lum(fg), c2 = lum(bg), ratio = (Math.max(a, c2) + .05) / (Math.min(a, c2) + .05), big = parseFloat(cs.fontSize) >= 60;
        if (ratio < (big ? 2.2 : 3) && FIX && pal) { const hex = h => [1, 3, 5].map(k => parseInt(h.slice(k, k + 2), 16)); const cr = c => { const x = lum(hex(c)); return (Math.max(x, c2) + .05) / (Math.min(x, c2) + .05); }; const best = cr(pal.dark) >= cr(pal.light) ? pal.dark : pal.light; if (cr(best) > ratio) { el.style.color = best; el.dataset.recol = 1; out.push('FIXED'); return; } }
        if (ratio < (big ? 2.2 : 3)) out.push(`post ${i + 1}: "${el.textContent.trim().slice(0, 24)}" ${ratio.toFixed(2)} (${big ? 'big' : 'small'}) fg ${fg} on ${bg}`);
      });
    }); return out; }, { FIX, pal });
  const nf = res.filter(x => x === 'FIXED').length; fixed += nf; if (nf) fs.writeFileSync(d + '/index.html', '<!doctype html>' + await p.evaluate(() => document.documentElement.outerHTML));
  const real = res.filter(x => x !== 'FIXED'); bad += real.length; console.log('== ' + d.split('/groups/')[1] + (real.length ? '' : '  OK') + (nf ? '  fixed ' + nf : '')); real.forEach(x => console.log('   ' + x)); await p.close();
}
await b.close(); console.log('LOW CONTRAST', bad, FIX ? '| FIXED ' + fixed : '');
