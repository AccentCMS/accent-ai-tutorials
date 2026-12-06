# Recording tutorial 2

These scripts recorded the sessions and the screenshots of tutorial 2 in
the admin chat. The site does not publish this folder: Accent skips names
that start with a dot.

| File | What it does |
|---|---|
| `record.mjs` | Runs sessions in a browser with Playwright, one clean sign-in for each |
| `recorder.mjs` | Drives one session in the chat panel: the goal, the approval dialogs, a steer, Later, an answer, and the screenshots |
| `shots.mjs` | Takes the screenshots that are not part of a session: the sign-in screen, the dashboard, and the Diff view of the page editor |
| `sessions/s1.json` … `s6.json`, `s3b.json` | The goal and the actions of the operator for each session. `s3b` is the second take of the denial in chapter 4 |
| `license-env.sh` | Sets `ACCENTCMS_LICENSE` from a key file, so the key is never on a command line |

## Set up

1. Turn on the chat panel in your copy of `config.yaml`:
   `agent.enabled: true`. Do not commit that change.
2. Start the server with a license for Core+ or higher and a new admin
   token:

   ```bash
   . content/01.tutorials/02.agent-admin/.recording/license-env.sh
   export ACCENT_ADMIN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
   accent serve --no-tls --port 4474 > /dev/null 2>&1 &
   ```

   The output of the server names the licensee. Keep it out of the
   tutorial.
3. Install Playwright where Node finds it, for example in the root of the
   checkout (`node_modules/` is ignored by git):

   ```bash
   npm install --no-save playwright
   npx playwright install chromium   # or use RECORD_CHANNEL=chrome
   ```

## Record

```bash
cd content/01.tutorials/02.agent-admin/.recording
node record.mjs sessions/s1.json sessions/s2.json
node shots.mjs      # while the fixes of s2 are still in the page
node record.mjs sessions/s3.json sessions/s3b.json sessions/s4.json sessions/s5.json sessions/s6.json
```

A model does not do the same thing each time. For the chapter, s5 must
give its question as the final answer; in the recording, it did so in two
of five takes. Run it again, and keep each take, until it does.

**Commit your changes first.** Before each session, `record.mjs` runs
`git restore content/01.tutorials/02.agent-admin/playground`, which removes changes to the
practice pages that are not committed.

The screenshots and a JSON log of each session go to
`recordings/agent-admin/` (ignored by git). The log has the times, the
text of each approval dialog, the final answer, and each step of the
operator.

## Before you use a screenshot

- The approval dialog shows the absolute path of the page file. The
  recorder shows `/path/to/accent-ai-tutorials` in its place before each
  screenshot of a dialog. Check that no other local path shows.
- Do not take screenshots of the Settings screen of the admin. Look at
  each full-page screenshot for the license, the licensee and the token.
- Write the times and the quotes in the chapter text from the JSON log,
  not from memory.

When you are done, stop the server, set `agent.enabled: false` again, and
unset `ACCENT_ADMIN_TOKEN`.
