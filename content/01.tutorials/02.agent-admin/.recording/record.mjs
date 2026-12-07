// Record sessions of tutorial 2 in the admin chat.
//
//   node record.mjs sessions/s1.json [sessions/s2.json ...]
//
// It needs `accent serve` with the admin chat on (see README.md), the
// admin token in ACCENT_ADMIN_TOKEN, and the `playwright` package with its
// Chromium. Before each session it resets the practice pages with
// `git restore`. It writes the screenshots and a JSON log of each session
// to recordings/agent-admin/ in the root of the checkout (ignored by git).
//
// RECORD_BASE     the URL of `accent serve` (default http://127.0.0.1:4474)
// RECORD_OUT      another output folder
// RECORD_CHANNEL  an installed browser instead of the Chromium of
//                 Playwright, such as `chrome`
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { run } from './recorder.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = execFileSync('git', ['-C', here, 'rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const token = (process.env.ACCENT_ADMIN_TOKEN || '').trim();
const files = process.argv.slice(2);
if (!token || !files.length) {
  console.error('usage: ACCENT_ADMIN_TOKEN=... node record.mjs SESSION.json [...]');
  process.exit(2);
}
const base = process.env.RECORD_BASE || 'http://127.0.0.1:4474';
const out = process.env.RECORD_OUT || path.join(root, 'recordings', 'agent-admin');
fs.mkdirSync(out, { recursive: true });

const browser = await chromium.launch({ channel: process.env.RECORD_CHANNEL || undefined });
try {
  for (const file of files) {
    const name = path.basename(file, '.json');
    const session = JSON.parse(fs.readFileSync(path.resolve(file), 'utf8'));
    // A new context for each session: a clean sign-in, no stored state.
    const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
    const page = await context.newPage();
    execFileSync('git', ['-C', root, 'restore', 'content/01.tutorials/02.agent-admin/playground']);
    console.log(`== ${name}`);
    const result = await run(page, { name, base, token, root, shots: out, timeout: 300, ...session });
    fs.writeFileSync(path.join(out, `${name}.json`), result + '\n');
    const r = JSON.parse(result);
    console.log(`${r.total_s} s, ended ${r.ended}, ${r.dialogs.length} dialogs, ${r.shots.length} screenshots`);
    await context.close();
  }
} finally {
  await browser.close();
}
