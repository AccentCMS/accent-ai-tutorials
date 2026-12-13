// Make the illustration of a blog post from its HTML source: a PNG of
// 2400 × 1260 pixels (1200 × 630 at twice the density).
//
//   node tools/illustrations/make.mjs agentic-cms content/02.blog/<post>/agentic-cms.png
//
// The page is served over HTTP from the checkout, because Chromium does
// not load web fonts from file:// URLs. Playwright: see tools/social-cards/README.md.
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const [name, target] = process.argv.slice(2);
if (!name || !target) throw new Error('usage: make.mjs <name> <target.png>');
const here = path.dirname(fileURLToPath(import.meta.url));
const root = execFileSync('git', ['-C', here, 'rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const types = { '.html': 'text/html', '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const file = path.join(root, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return res.writeHead(404).end();
  res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const browser = await chromium.launch({ channel: process.env.CARD_CHANNEL || undefined });
try {
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 2 });
  await page.goto(`http://127.0.0.1:${server.address().port}/${path.relative(root, here)}/${name}.html`);
  await page.evaluate(() => document.fonts.ready);
  const missing = await page.evaluate(() => ['Source Sans 3', 'JetBrains Mono'].filter((f) => !document.fonts.check(`16px "${f}"`)));
  if (missing.length) throw new Error(`fonts not loaded: ${missing.join(', ')}`);
  await page.locator('#art').screenshot({ path: path.resolve(root, target) });
  console.log(target);
} finally {
  await browser.close();
  server.close();
}
