// Font specimens, rendered by the same Chromium as the posts. Called by kit/fonts.py with cwd = a folder that has node_modules/playwright-core.
//   node kit/specimen.mjs <folder with index.html and fonts.json> [--sheet-only]
// Writes <face>.png per section[data-face] and sheet.png (all of them), and proves each face loaded and drew its glyphs.
import { createRequire } from 'module'; const require = createRequire(process.cwd() + '/'); const pw = require('playwright-core');
import fs from 'fs';
import { verifyFonts, fontLines } from './fontcheck.mjs';
const dir = process.argv[2].replace(/\/?$/, '/'); const sheetOnly = process.argv.includes('--sheet-only');
const aliases = JSON.parse(fs.readFileSync(dir + 'fonts.json')).aliases;
const b = await pw.chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
await p.goto('file://' + dir + 'index.html'); await p.waitForFunction('window.READY===true'); await p.waitForTimeout(500);
const v = await verifyFonts(p, aliases, { strict: false, skip: '.meta,.miss' });
const lines = fontLines(v); for (const l of lines) console.log(l);
if (!sheetOnly) for (const s of await p.$$('section[data-face]')) await s.screenshot({ path: dir + (await s.getAttribute('data-face')) + '.png' });
if (sheetOnly) await p.screenshot({ path: dir + 'sheet.png', fullPage: true }); else await p.screenshot({ path: dir + 'sheet.jpg', type: 'jpeg', quality: 82, fullPage: true }); await b.close();
const bad = lines.filter(l => l.includes('<--')).length;
console.log(bad ? `SPECIMENS FAILED: ${bad} problems` : 'SPECIMENS OK');
process.exit(bad ? 1 : 0);
