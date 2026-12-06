// Take the screenshots of tutorial 2 that are not part of a session:
// the sign-in screen, the dashboard, and the page editor in Diff mode.
//
//   node shots.mjs
//
// Run it right after `node record.mjs sessions/s2.json`, while the
// spelling fixes of that session are still in the release notes: the
// Diff view compares the file with git. Same setup and environment
// variables as record.mjs (see README.md).
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = execFileSync('git', ['-C', here, 'rev-parse', '--show-toplevel'], { encoding: 'utf8' }).trim();
const token = (process.env.ACCENT_ADMIN_TOKEN || '').trim();
if (!token) {
  console.error('usage: ACCENT_ADMIN_TOKEN=... node shots.mjs');
  process.exit(2);
}
const base = process.env.RECORD_BASE || 'http://127.0.0.1:4474';
const out = process.env.RECORD_OUT || path.join(root, 'recordings', 'agent-admin');
const target = '/tutorials/agent-admin/playground/release-notes';
fs.mkdirSync(out, { recursive: true });

const browser = await chromium.launch({ channel: process.env.RECORD_CHANNEL || undefined });
try {
  const context = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await context.newPage();
  const shot = async (name) => {
    await page.waitForTimeout(500);
    await page.screenshot({ path: path.join(out, `${name}.png`) });
    console.log(`${name}.png`);
  };

  await page.goto(base + '/_admin/login');
  await page.getByRole('textbox', { name: 'Admin token' }).waitFor();
  await shot('sign-in');

  await page.getByRole('textbox', { name: 'Admin token' }).fill(token);
  await page.getByRole('textbox', { name: 'Admin token' }).press('Enter');
  await page.waitForURL(/dashboard/);
  await page.waitForSelector('button.admin-agent-launcher');
  // A taller window, so that the Open agent chat button of the Content
  // agent card shows.
  await page.setViewportSize({ width: 1280, height: 880 });
  await shot('dashboard');
  await page.setViewportSize({ width: 1280, height: 800 });

  // The page editor of the release notes of tutorial 2 (Pages, then the
  // page), then Diff.
  await page.goto(base + '/_admin/pages' + target);
  await page.getByRole('link', { name: 'Diff', exact: true }).click();
  await page.waitForURL(/mode=diff/);
  await page.waitForTimeout(1500);
  await shot('page-diff');
  await context.close();
} finally {
  await browser.close();
}
