// Drive one session of the admin chat in a Playwright page and take the
// screenshots of tutorial 2. record.mjs calls run(); see README.md.
//
// CFG: name, base (the URL of `accent serve`), token (the admin token),
// root (the checkout that serves the site), shots (the output folder),
// timeout (seconds), goal, and the optional keys of a session file:
//   startPath       an admin path to open before the panel
//   shotBeforeSend  a screenshot of the goal before it is sent
//   panelOnly       the goal screenshot shows the panel only
//   thinkingShotsAt screenshots when "Thinking" reaches these seconds
//   actions         what the operator does, in order:
//     {type: "approve"}
//     {type: "deny", reason}
//     {type: "later", then: "dot-and-review", navigate, wait}
//     {type: "steer", at, text, shot}  sent while the run is running
//     {type: "answer", text}           an answer to a question, or a
//                                      reply after the session ended
export async function run(page, CFG) {
  const SHOTS = CFG.shots;
  const t = () => ((Date.now() - t0) / 1000);
  const log = []; const shots = []; const dialogs = []; let t0 = Date.now();
  const note = (kind, text) => log.push({ t: +t().toFixed(1), kind, text });
  const shot = async (name, sel) => {
    const path = `${SHOTS}/${CFG.name}-${name}.png`;
    if (sel) { await page.locator(sel).first().screenshot({ path }); } else { await page.screenshot({ path }); }
    shots.push({ t: +t().toFixed(1), name });
  };
  // A clean login: one run per login.
  await page.goto(CFG.base + '/_admin/dashboard');
  if (await page.locator('button:has-text("Sign out")').count()) {
    await page.locator('button:has-text("Sign out")').first().click();
    await page.waitForURL(/\/_admin\/login/);
  } else { await page.goto(CFG.base + '/_admin/login'); }
  await page.getByRole('textbox', { name: 'Admin token' }).fill(CFG.token);
  await page.getByRole('textbox', { name: 'Admin token' }).press('Enter');
  await page.waitForURL(/dashboard/);
  if (CFG.startPath) await page.goto(CFG.base + CFG.startPath);
  await page.waitForSelector('accent-island[data-component="agent-chat"][data-hydrated="true"]', { state: 'attached', timeout: 20000 });
  await page.locator('button.admin-agent-launcher').click();
  await page.waitForSelector('#agent-chat-panel:not([hidden])');
  const panel = '#agent-chat-panel';
  await page.locator('#agent-chat-input').fill(CFG.goal);
  if (CFG.shotBeforeSend) await shot('00-goal', CFG.panelOnly ? panel : null);
  t0 = Date.now();
  await page.locator('.agent-chat-form button[type=submit]').click();
  const seen = new Map(); let lastStatus = ''; const actions = [...(CFG.actions || [])];
  const thinkShots = [...(CFG.thinkingShotsAt || [])];
  let ended = false;
  while (t() < CFG.timeout) {
    await page.waitForTimeout(250);
    const items = await page.$$eval(`${panel} .agent-chat-transcript > *`, els => els.map(e => ({ cls: ((e.className.match(/agent-chat-msg--([\w-]+)/) || [])[1] || e.className), text: e.innerText.trim() })));
    items.forEach((it, i) => {
      const prev = seen.get(i);
      if (!prev) { seen.set(i, it); note('+' + it.cls, it.text.slice(0, 400)); }
      else if (prev.text !== it.text || prev.cls !== it.cls) {
        if (it.cls !== prev.cls || !(it.text.startsWith(prev.text) && /Thinking|Thought/.test(it.text))) { if (!(it.cls === prev.cls && it.cls === 'assistant')) note('~' + it.cls, it.text.slice(0, 400)); }
        if (it.cls === 'activity' && /Thinking/.test(it.text) && thinkShots.length) {
          const m = it.text.match(/(\d+)\s*s/); const secs = m ? +m[1] : 0;
          if (secs >= thinkShots[0]) { thinkShots.shift(); shot('thinking-' + secs + 's', panel); }
        }
        seen.set(i, it);
      }
    });
    const status = await page.$eval(`${panel} .agent-chat-status`, el => el.textContent.trim()).catch(() => '');
    if (status !== lastStatus) { note('status', status); lastStatus = status; }
    if (actions.length && actions[0].type === 'steer' && t() >= actions[0].at && /running/i.test(status)) {
      const a = actions.shift();
      await page.locator('#agent-chat-input').fill(a.text);
      if (a.shot) await shot('steer-typed', panel);
      await page.locator('.agent-chat-form button[type=submit]').click(); note('you', 'steer: ' + a.text);
      continue;
    }
    const dlg = page.getByRole('dialog', { name: 'Agent write approval' });
    if (await dlg.count() && await dlg.isVisible()) {
      const preview = await dlg.locator('pre').innerText().catch(() => '');
      const n = dialogs.length + 1;
      dialogs.push({ t: +t().toFixed(1), preview });
      note('dialog', 'open #' + n);
      // The preview names the absolute path of the file: show a neutral one.
      await page.evaluate((root) => {
        document.querySelectorAll('.admin-modal pre').forEach(el => {
          el.innerHTML = el.innerHTML.split(root + '/./').join('/path/to/accent-ai-tutorials/').split(root + '/').join('/path/to/accent-ai-tutorials/');
        });
      }, CFG.root);
      await page.waitForTimeout(300);
      await shot(`dialog-${n}`, null);
      await shot(`dialog-${n}-modal`, '.admin-modal[role=dialog]');
      const a = actions.shift() || { type: 'approve' };
      if (a.type === 'deny') {
        if (a.reason) await dlg.getByLabel(/Denial reason/).fill(a.reason);
        if (a.reason) await shot(`dialog-${n}-reason`, '.admin-modal[role=dialog]');
        await dlg.getByRole('button', { name: 'Deny', exact: true }).click(); note('you', 'Deny' + (a.reason ? ': ' + a.reason : ''));
      } else if (a.type === 'later') {
        await dlg.getByRole('button', { name: 'Later' }).click(); note('you', 'Later');
        await page.waitForTimeout(600);
        if (a.then === 'dot-and-review') {
          await page.locator('.agent-chat-close').click(); await page.waitForTimeout(300);
          await page.goto(CFG.base + (a.navigate || '/_admin/pages'));
          await page.waitForSelector('accent-island[data-component="agent-chat"][data-hydrated="true"]', { state: 'attached', timeout: 20000 });
          await page.waitForTimeout(800);
          note('you', 'closed the panel, went to ' + (a.navigate || '/_admin/pages'));
          await shot('dot-topbar', 'header, .admin-topbar, nav');
          await shot('dot-page', null);
          const attn = await page.$$eval('[data-agent-chat-toggle]', els => els.map(e => e.hasAttribute('data-agent-attention')));
          note('attention', JSON.stringify(attn));
          await page.waitForTimeout(a.wait || 0);
          await page.locator('button.admin-agent-launcher').click();
          await page.waitForSelector('#agent-chat-panel:not([hidden])'); await page.waitForTimeout(500);
          await shot('review-button', panel);
          await page.locator('.agent-chat-review').click(); note('you', 'Review pending write');
        }
      } else {
        await dlg.getByRole('button', { name: 'Approve' }).click(); note('you', 'Approve');
      }
      await page.waitForTimeout(400);
      continue;
    }
    const q = await page.$$eval(`${panel} .agent-chat-msg--question`, els => els.length);
    if (q && actions.length && actions[0].type === 'answer' && /Waiting for your answer/.test(status)) {
      const a = actions.shift();
      await page.waitForTimeout(400);
      await shot('question', panel);
      await page.locator('#agent-chat-input').fill(a.text);
      await page.locator('.agent-chat-form button[type=submit]').click(); note('you', 'answer: ' + a.text);
      // The status says "Waiting for your answer" until the run goes on. A
      // second answer sent before that would reach the model as a steer.
      await page.waitForFunction((sel) => !/Waiting for your answer/.test((document.querySelector(sel) || {}).textContent || ''),
        `${panel} .agent-chat-status`, { timeout: 15000 }).catch(() => {});
      continue;
    }
    if (/Session ended/.test(status) && actions.length && actions[0].type === 'answer') {
      const a = actions.shift();
      await page.waitForTimeout(400);
      await shot('ended-before-answer', panel);
      await page.locator('#agent-chat-input').fill(a.text);
      await page.locator('.agent-chat-form button[type=submit]').click(); note('you', 'reply after the end: ' + a.text);
      // The status says "Session ended" until the new run starts.
      await page.waitForFunction((sel) => !/Session ended/.test((document.querySelector(sel) || {}).textContent || ''),
        `${panel} .agent-chat-status`, { timeout: 15000 }).catch(() => {});
      continue;
    }
    if (/Session ended/.test(status)) { ended = true; break; }
  }
  await page.waitForTimeout(500);
  await shot('end-panel', panel);
  await shot('end-page', null);
  const final = await page.$$eval(`${panel} .agent-chat-msg--final`, els => els.map(e => e.innerText.trim()));
  return JSON.stringify({ name: CFG.name, total_s: +t().toFixed(1), ended, final, dialogs, shots, log: log.map(l => l.t + ' ' + l.kind + ' ' + (l.kind.endsWith('final') ? '(see final)' : l.text.slice(0, 160))) }, null, 1);
}
