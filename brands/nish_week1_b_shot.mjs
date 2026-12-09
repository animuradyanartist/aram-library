// Renders each post of brands/nish/week-2026-12-07-b/index.html to its own 1080x1350 file and prints every text box, flagging any near an edge.
// Run from a folder that has node_modules/playwright-core:   node nish_week1_shot.mjs [output folder name, default "posts"]
import { createRequire } from 'module'; const require = createRequire(process.cwd() + '/'); const pw = require('playwright-core');
import fs from 'fs';
const dir = '/Users/animuradyan/project/Zarg-video/aram-library/brands/nish/week-2026-12-07-b/'; const out = dir + (process.argv[2] || 'posts') + '/'; fs.mkdirSync(out, { recursive: true });
const names = ['1-picture-room-grows', '2-carousel-1', '2-carousel-2', '2-carousel-3', '3-picture-handover-day'];
const b = await pw.chromium.launch(); const p = await b.newPage({ viewport: { width: 5400, height: 1350 } }); await p.goto('file://' + dir + 'index.html');
await p.waitForFunction('window.READY===true'); await p.waitForTimeout(1500);
const info = await p.evaluate(() => [...document.querySelectorAll('.p')].map((post, i) => { const pr = post.getBoundingClientRect(); return [...post.querySelectorAll('.se,.sc,.sm,.lab,.btn,.num')].map(el => { const r = document.createRange(); r.selectNodeContents(el); const q = r.getBoundingClientRect(); return { i: i + 1, t: el.textContent.slice(0, 22), l: Math.round(q.left - pr.left), r: Math.round(q.right - pr.left), top: Math.round(q.top - pr.top), bot: Math.round(q.bottom - pr.top), fs: el.dataset.fs || '' }; }); }).flat());
for (const x of info) console.log(x.i, JSON.stringify(x.t), 'x', x.l, x.r, 'y', x.top, x.bot, x.fs, (x.l < 56 || x.r > 1024 || x.top < 40 || x.bot > 1300) ? '  <-- EDGE' : '');
const posts = await p.$$('.p'); for (let i = 0; i < posts.length; i++) await posts[i].screenshot({ path: out + names[i] + '.jpg', type: 'jpeg', quality: 95 });
await p.screenshot({ path: out + 'sheet.jpg', type: 'jpeg', quality: 80 }); await b.close();
