// Text check for every post of a page: text outside the post's safe area, outside its own right limit, or text on top of other text.
import { createRequire } from 'module'; const require = createRequire(process.cwd() + '/'); const pw = require('playwright-core');
import http from 'http'; import fs from 'fs'; import path from 'path';
const dirs = process.argv.slice(2); const b = await pw.chromium.launch(); let bad = 0;
for (const d of dirs) {
  const srv = http.createServer((q, r) => { const f = path.join(d, decodeURIComponent(q.url.replace('/@film/', '/').split('?')[0])); fs.readFile(f.endsWith('/') ? f + 'index.html' : f, (e, buf) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.svg') ? 'image/svg+xml' : f.endsWith('.ttf') ? 'font/ttf' : 'application/octet-stream' }); r.end(buf); } }); });
  await new Promise(r => srv.listen(0, r)); const p = await b.newPage({ viewport: { width: 1700, height: 1000 } });
  await p.goto('http://127.0.0.1:' + srv.address().port + '/index.html'); await p.waitForFunction('window.READY===true', null, { timeout: 240000 });
  const res = await p.evaluate(() => { const out = []; document.querySelectorAll('.p').forEach((post, i) => { const pr = post.getBoundingClientRect(), k = 1080 / pr.width; const items = [];
    post.querySelectorAll('h1,.b,.num,.tab,.chip,.cta,.mono,.tag,.sw,.sc,.se,.sm,.bd,.btn,.pill,.lab').forEach(el => { if (el.dataset.bleed !== undefined) return; const r = document.createRange(); r.selectNodeContents(el); const q = r.getBoundingClientRect(); if (!q.width) return;
      const R = { l: (q.left - pr.left) * k, r: (q.right - pr.left) * k, t: (q.top - pr.top) * k, b: (q.bottom - pr.top) * k, txt: el.textContent.trim().slice(0, 26), num: el.classList.contains('num') || el.classList.contains('sc') || el.dataset.deco !== undefined, fit: el.dataset.fitted || 0 }; const lim = +(el.dataset.r || 1024);
      if (R.r > lim + 1) out.push(`post ${i + 1}: "${R.txt}" right ${R.r | 0} > ${lim}`); if (R.l < 40) out.push(`post ${i + 1}: "${R.txt}" left ${R.l | 0}`); if (R.b > 1350 - 40) out.push(`post ${i + 1}: "${R.txt}" bottom ${R.b | 0}`); if (R.t < 30) out.push(`post ${i + 1}: "${R.txt}" top ${R.t | 0}`);
      if (R.fit) out.push(`(fitted) post ${i + 1}: "${R.txt}" shrunk ${R.fit} steps`); items.push(R); });
    for (let a = 0; a < items.length; a++) for (let c = a + 1; c < items.length; c++) { const A = items[a], B = items[c]; if (A.num || B.num) continue; const ox = Math.min(A.r, B.r) - Math.max(A.l, B.l), oy = Math.min(A.b, B.b) - Math.max(A.t, B.t); if (ox > 6 && oy > 10) out.push(`post ${i + 1}: "${A.txt}" overlaps "${B.txt}" by ${oy | 0}px`); } }); return out; });
  const real = res.filter(x => !x.startsWith('(fitted)')); bad += real.length; console.log('== ' + d.split('variants/')[1] + (real.length ? '' : '  OK')); res.forEach(x => console.log('   ' + x)); await p.close(); srv.close();
}
await b.close(); console.log('PROBLEMS', bad);
