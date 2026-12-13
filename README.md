<p align="center">
  <img src="themes/guide/assets/img/accent-logo.svg" alt="Accent CMS" width="72" height="72">
</p>

# Accent agentic CMS tutorials

Hands-on tutorials for the AI features of
[Accent CMS](https://accentcms.dev). The site is
itself an Accent site. Each tutorial has its own practice pages: it runs
real commands against them and shows the recorded session. The tutorials
teach you to check what the agent did, not what it says. The post
[Spec-driven development with AI agents](https://accentcms.dev/blog/spec-driven-development-with-ai-agents)
on the Accent blog applies the same idea to code.

| # | Tutorial | What it covers |
|---|---|---|
| 1 | **accent agent in the shell** | 10 chapters, 45 recorded sessions with `inkling-2-mini` (and 9 with `gemma4` for the comparison) through Ollama 0.40.19 and `accent` 0.30.0-rc.3: connect a model, ask before you edit, read the diff, steer and deny, budgets and resume, goals, scripting, known limits, the same sessions with `qwen4:35b-a3b` (47 more, through Ollama 0.40.21), and a cheat sheet |
| 2 | **accent agent in the admin chat** | 7 chapters, 13 recorded sessions in the agent chat panel of the admin, with a Core+ license, `inkling-2-mini` and `accent` 0.30.0-rc.3: unlock the admin, the chat panel, approve a write, steer, deny and Later, the audit and session logs, the same sessions with `qwen4:35b-a3b` (10 more), limits and a cheat sheet |

Read the tutorials at <https://accentcms.github.io/accent-ai-tutorials/>.
The site has three parts: the home page at `/`, the tutorials under
`/tutorials/` (tutorial 1 at `/tutorials/agent-shell/`, tutorial 2 at
`/tutorials/agent-admin/`), and a blog at `/blog/` with a feed at
`/blog/feed.xml`. The old URLs (`/home/`, `/agent-inkling-2-mini/…`,
`/agent-admin-chat/…`) redirect to the new ones.

## What it costs

Tutorial 1 works with the free version of Accent, Core: `accent agent`
needs no license key. Tutorial 2 needs Core+ or higher, because the admin
and its chat panel need a license. Core+ costs $6 a month for each editor
(December 2026). See [Accent pricing](https://accentcms.dev/pricing) for
all plans. No license includes a model: the agent calls the model that
you configure. Both tutorials use a local model through Ollama, so they
need no API key for a model.

## Run it

```bash
accent serve --no-tls        # http://127.0.0.1:4410
```

In a second terminal, run the sessions from the chapters. Each chapter
starts from clean practice pages:

```bash
git restore content/01.tutorials/01.agent-shell/playground   # tutorial 1
git restore content/01.tutorials/02.agent-admin/playground   # tutorial 2
```

The `agent:` block in `config.yaml` points at Ollama on
`http://127.0.0.1:11434` with `inkling-2-mini`. Use `--model` to try
another model.

Tutorial 2 needs a license key for Core+ or higher in `ACCENTCMS_LICENSE`,
an admin token in `ACCENT_ADMIN_TOKEN`, and `agent.enabled: true`. Keep
the key and the token out of git.

## Layout

| Path | What it is |
|---|---|
| `content/default.md` | The home page. It lists every tutorial and the newest posts |
| `content/01.tutorials` | The tutorials index. Each tutorial is a directory below it |
| `content/01.tutorials/01.agent-shell` | Tutorial 1. Its chapters are the pages below it, ordered by `chapter:` |
| `content/01.tutorials/02.agent-admin` | Tutorial 2. Its screenshots sit next to the page that shows them |
| `content/01.tutorials/*/.recording` | The scripts that recorded each tutorial, with a README. The site does not publish them |
| `content/02.blog` | The blog. Each post is a directory below it, with a `date:` |
| `content/01.tutorials/*/playground` | The practice pages of each tutorial, with planted mistakes. They have `noindex`, so search engines leave them out. `/playground/…` redirects to the pages of tutorial 1 |
| `themes/guide` | The theme: templates (`series`, `guide`, `chapter`, `blog`, `post`, `playground`), styles, fonts, and `guide.js`, which renders the session transcripts |
| `tools/approve-all.py` | Approves every write of a session; refuses to run on `main` (chapter 7) |
| `tools/social-cards` | The source of the social cards (`og:image`), and the script that makes them, with a README |
| `.github/workflows/pages.yml` | Builds on every push; publishes to GitHub Pages when the repository is public |

## Add a tutorial

1. Make a directory under `content/01.tutorials/`, for example
   `content/01.tutorials/03.my-topic`. Its `default.md` uses
   `template: guide` and gives a `guide:` number, the order on the home
   page. Optional: `headline:` for the large heading,
   `highlight:` for a word to keep on one line and mark in red,
   `sessions:` for the count of recordings, and `stack:` for the tools
   that the tutorial uses.
2. Put each chapter in a directory below it, with `template: chapter`,
   `chapter:` (its number), `minutes:`, and `learn:` (a list). A chapter
   whose URL ends in `/cheat-sheet` gets a button on the tutorial page.
   Only pages with a `chapter:` number are chapters.
3. Give the tutorial its own practice pages in a `playground` directory
   below it, with `template: playground`, `noindex: true`, and `reset:`
   (the `git restore` command that resets them). The tutorial page links
   to them, and each practice page shows the reset command.
4. Run the sessions for real against the practice pages, and copy them into
   `agent` blocks (see below). Name the versions in the tutorial. Keep
   the scripts that ran them in a `.recording` directory of the
   tutorial.
5. For a screenshot, put the PNG next to the `default.md` of the page, and
   wrap the Markdown image in `<figure class="shot">` with a
   `<figcaption>`. Leave a blank line before and after the image.
6. Give the tutorial its own social card: add a card to
   `tools/social-cards/cards.html`, run `make.mjs`, and set `image:` and
   `meta:` in its `default.md` (see `tools/social-cards/README.md`).
   Without one, the tutorial page shows the default card of the site.

Keep everything that a tutorial uses in its own directory: the pages,
the screenshots and other files. The site loads nothing from other
servers; the fonts are files of the theme.

The home page, the chapter sidebar, the breadcrumb, the pager and the
counts come from the directory layout. Nothing else needs a change.

## Write a post

Make a directory under `content/02.blog/` with a `default.md` that has
`template: post`, a `date:` and a `lead:`. The blog page, the feed and the
home page list the posts by date, newest first.

The branch `agent/faq-facts` is the real agent edit of chapter 7, recorded
with 0.30.0-rc.3. Chapter 7 links to its diff. Do not merge it: the
practice pages must keep their mistakes.

## Write a transcript

A fenced block with the language `agent` renders as a terminal window:

````text
```agent
#! inkling-2-mini · read-only audit | 44.3 s | +0 writes
$ accent agent "…"
[tool] get_page
[thought] 34 s
[approval needed] call call_x
  update_body /playground/release-notes
  @@ -6,3 +6,3 @@
  -editor toolbar. We recieved hundreds of
  +editor toolbar. We received hundreds of
[approval needed] reply with: approve call_x  |  deny call_x <reason>
approve call_x
The model's text.
[note] a note of the agent
[done]
# a note from the guide
…
```
````

The `#!` line is the title bar. A `|` separates the stats; `+` marks a good
result and `!` a bad one. The indented lines after `[approval needed] call`
are the preview of the call, coloured as a diff. The line after
`[approval needed] reply with:` is what the operator typed, and so is the
line after `[question] reply with one line`. `[thought]` lines are dim, and
`[note]` lines are red. A `worddiff`
block colours `[-removed-]` and `{+added+}` words from
`git diff --word-diff`.

## Publish

The workflow builds and validates the site on every push and pull request.
The deploy job runs only on `main` and only when the repository is public.
To open the site up:

1. Make the repository public.
2. Turn on Pages with GitHub Actions as the source, once:
   `gh api -X POST repos/AccentCMS/accent-ai-tutorials/pages -f build_type=workflow`
3. Push to `main`, or run the workflow by hand.

The site is then at <https://accentcms.github.io/accent-ai-tutorials/>.
For a custom domain such as `accentcms.ai`, set the repository variable
`SITE_URL` (for example `https://accentcms.ai`) and add the domain in the
Pages settings. The templates work at the root of a domain and under a
sub-path.

The footer shows the date of the newest page as "Last updated". The
workflow sets each page file to the time of its last commit before the
build, so the date is the date of the content, not of the build.

Before you open it up, check every tutorial against the current release.
`ACCENT_VERSION` in the workflow pins the version of the recordings.
