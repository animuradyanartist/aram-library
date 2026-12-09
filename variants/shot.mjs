// Full-page screenshot of a built page, waiting for web fonts and images. Used for the "Editorial" package and the Instagram mockups,
// whose pages need a longer font wait than still.mjs gives.   node shot.mjs <page.html> <out.jpg> [viewport width, default 5400]
// Needs playwright-core resolvable from the current directory (run it from a folder that has node_modules/playwright-core).
import { createRequire } from 'module'; const require = createRequire(process.cwd() + '/'); const pw = require('playwright-core');
const [page, out, w] = process.argv.slice(2); const b = await pw.chromium.launch();
const p = await b.newPage({ viewport: { width: +w || 5400, height: 1200 } }); await p.goto('file://' + page);
await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(2500);
await p.screenshot({ path: out, fullPage: true, quality: 90, type: 'jpeg' }); await b.close(); console.log(out);
