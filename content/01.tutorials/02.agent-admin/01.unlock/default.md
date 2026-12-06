---
title: Unlock the admin
nav_title: Unlock the admin
template: chapter
chapter: 1
minutes: 6
lead: The admin needs three things before the chat panel shows - a license key, an admin token, and one line in config.yaml. Then you sign in.
learn:
  - What happens without a license key
  - How to give the key and the admin token without putting them in git
  - How to turn on the chat panel
  - How to sign in, and how to tell that the panel is on
aliases: ["/agent-admin-chat/unlock/"]
---

## Without a key, there is no admin

Start the site with no license key and open `/_admin/login`. The server
answers `404`. The serve output tells you why:

```bash
accent serve --no-tls
```

```text
WARN accent::commands::serve::init: Admin UI requires a Core+, Standard, or Pro license; disabling (/_admin/* will return 404)
  The Accent Author admin UI requires a Core+, Standard, or Pro license.
  Get a license at https://accentcms.dev/pricing
```

The public site still works. `accent build` and `accent agent` in a
terminal do not need a key.

## 1. Give the license key

Accent reads the key from the environment variable `ACCENTCMS_LICENSE`,
or from `license.key` in `config.yaml`. Use the variable. Then the key
stays out of `config.yaml` and out of git:

```bash
export ACCENTCMS_LICENSE='<your license key>'
accent license status
```

`accent license status` shows the plan, the expiry date and the holder
of the key. Keep that output, and the **Settings** screen of the admin,
out of screenshots that you share.

> [!NOTE]
> With Core+, the admin runs on `accent serve` on your own machine.
> `accent serve --production` needs a Standard or Pro key.

## 2. Make an admin token

In `0.30.0-rc.3`, you sign in to the admin with one shared token. Make a
long random one, and give it to the server in the variable
`ACCENT_ADMIN_TOKEN`:

```bash
export ACCENT_ADMIN_TOKEN="$(openssl rand -base64 32)"
echo "$ACCENT_ADMIN_TOKEN"   # copy it for the sign-in
```

You can also set `admin.token` in `config.yaml`. The variable wins when
both are set. Do not commit a token.

> [!NOTE]
> This is how 0.30.0-rc.3 signs in. A later version can sign in in a
> different way. If the sign-in screen asks for something other than a
> token, follow the admin documentation of your version.

## 3. Turn on the chat panel

The chat panel uses the `agent:` block of `config.yaml`, the same block
that `accent agent` reads in a terminal. It shows only when the agent is
on. Change one line:

```yaml
# config.yaml
agent:
  enabled: true          # was false: shows the chat panel in the admin
  llm:
    provider: openai
    endpoint: http://127.0.0.1:11434
    model: inkling-2-mini
    max_completion_tokens: 16384
```

The admin itself is on by default (`admin.enabled: true`), so you do not
need an `admin:` block.

## 4. Sign in

Start the server in the same terminal, so that it gets both variables:

```bash
accent serve --no-tls
```

Open <http://127.0.0.1:4410/_admin/login>, paste the token, and click
**Sign in**.

<figure class="shot">

![The admin sign-in screen with one field, Admin token, and a Sign in button.](sign-in.png)

<figcaption>The sign-in screen of 0.30.0-rc.3: one field for the admin token.</figcaption>
</figure>

The admin opens on the dashboard. The sign-in lasts 8 hours.

<figure class="shot">

![The admin dashboard. The top bar has the Agent chat button. Below the lists of recent pages and open issues is a card named Content agent with an Open agent chat button.](dashboard.png)

<figcaption>The chat panel is on: the top bar has <b>Agent chat</b>, and the dashboard has a <b>Content agent</b> card.</figcaption>
</figure>

If the **Agent chat** button is not there, `agent.enabled` is still
`false`. Change it and restart the server.

## Check the model before the first goal

The panel uses Ollama like `accent agent` does. Load the model once
before you start, so that the first goal does not wait for the load:

```bash
curl -s http://127.0.0.1:11434/api/generate \
  -d '{"model": "inkling-2-mini", "prompt": "", "keep_alive": "30m"}'
```

The model then stays in memory for 30 minutes. `ollama ps` shows it.

The time of the load depends on the disk and on the file cache of the
system. On the Mac of the recordings, it took 2.2 s with the model file
still in the cache; from the disk, it takes longer. With the model in
memory, the first goal of [chapter 2](/tutorials/agent-admin/chat-panel/)
ended after 21.5 s.
