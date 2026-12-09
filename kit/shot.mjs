// ARAM POST KIT renderer + automatic checks. Called by kit/make.py with cwd = a folder that has node_modules/playwright-core.
//   node kit/shot.mjs <output folder with index.html and names.json>
// Writes posts/<name>.jpg and posts/sheet.jpg, prints one line per text box and flags:
//   EDGE   text nearer than 56 px to a side, 40 px to the top or 50 px to the bottom
//   SMALL  text under 22 px (unreadable in the feed)
//   BIG / TINY-HEAD  headline outside 56–92 px (the owner rejected giant headlines)
//   UPPER-ԵՎ  «և» inside CSS-uppercased text (the browser turns it into «ԵՒ»: type the capitals by hand)
//   OVERLAP  two text boxes of one post cross each other
//   FIT      a "fit" headline does not fit its box even at the brand's minimum size
//   FONT-LOAD / FONT-SUBST / FONT-UNREGISTERED  a font file did not load, or a letter was drawn by a font other than the
//            requested face (a fallback or system font): kit/fontcheck.mjs, from Chromium's own record of the fonts it used
import { createRequire } from 'module'; const require = createRequire(process.cwd() + '/'); const pw = require('playwright-core');
import fs from 'fs';
import { verifyFonts, fontLines } from './fontcheck.mjs';
const dir = process.argv[2]; const out = dir + 'posts/'; fs.mkdirSync(out, { recursive: true });
const names = JSON.parse(fs.readFileSync(dir + 'names.json'));
const b = await pw.chromium.launch(); const p = await b.newPage({ viewport: { width: 1080 * names.length, height: 1350 } }); await p.goto('file://' + dir + 'index.html');
await p.waitForFunction('window.READY===true'); await p.waitForTimeout(1500);
const info = await p.evaluate(() => [...document.querySelectorAll('.p')].map((post, i) => { const pr = post.getBoundingClientRect();
  return [...post.querySelectorAll('.t,.s')].map(el => { const r = document.createRange(); r.selectNodeContents(el); const q = r.getBoundingClientRect(); const cs = getComputedStyle(el);
    return { i, t: el.textContent, l: Math.round(q.left - pr.left), r: Math.round(q.right - pr.left), top: Math.round(q.top - pr.top), bot: Math.round(q.bottom - pr.top),
      fs: parseFloat(el.querySelector('.pill') ? getComputedStyle(el.querySelector('.pill')).fontSize : cs.fontSize), head: el.classList.contains('h') && el.classList.contains('s'), up: cs.textTransform === 'uppercase', fit: el.dataset.fitFail || '' }; }); }).flat());
const lim = await p.evaluate(() => { const m = document.querySelector('main'); return [+(m.dataset.hmin || 56), +(m.dataset.hmax || 92)]; });
let bad = 0;
for (const x of info) { const f = [];
  if (x.l < 56 || x.r > 1024 || x.top < 40 || x.bot > 1300) f.push('EDGE');
  if (x.fs < 22) f.push('SMALL');
  if (x.head && x.fs > lim[1]) f.push('BIG'); if (x.head && x.fs < lim[0]) f.push('TINY-HEAD');
  if (x.up && x.t.includes('և')) f.push('UPPER-ԵՎ');
  if (x.fit) f.push('FIT ' + x.fit);
  for (const y of info) if (y !== x && y.i === x.i && x.l < y.r && y.l < x.r && x.top + 6 < y.bot && y.top + 6 < x.bot) { f.push('OVERLAP with ' + JSON.stringify(y.t.slice(0, 14))); break; }
  if (f.length) bad++;
  console.log(names[x.i], JSON.stringify(x.t.slice(0, 24)), 'x', x.l, x.r, 'y', x.top, x.bot, x.fs + 'px', f.length ? '  <-- ' + f.join(', ') : ''); }
if (fs.existsSync(dir + 'fonts.json')) {   // every letter from the requested face, or a flag
  const v = await verifyFonts(p, JSON.parse(fs.readFileSync(dir + 'fonts.json')).aliases, { strict: true });
  for (const l of fontLines(v, r => names[+r.where.split(' ')[1] - 1] || r.where)) { if (l.includes('<--')) bad++; console.log(l); }
} else { bad++; console.log('FONTS  <-- FONT-UNVERIFIED no fonts.json: render through kit/make.py'); }
const posts = await p.$$('.p'); for (let i = 0; i < posts.length; i++) { await posts[i].screenshot({ path: out + names[i] + '.jpg', type: 'jpeg', quality: 95 }); if (process.env.ARAM_PNG) await posts[i].screenshot({ path: out + names[i] + '.png', type: 'png' }); }
await p.screenshot({ path: out + 'sheet.jpg', type: 'jpeg', quality: 80 }); await b.close();
console.log(bad ? `CHECKS FAILED: ${bad} problems flagged` : `CHECKS OK: ${info.length} text boxes, ${names.length} pictures, every letter from its requested face`);
