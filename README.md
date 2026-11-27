<p align="center">
  <img src="themes/guide/assets/img/accent-logo.svg" alt="Accent CMS" width="72" height="72">
</p>

# Accent AI tutorials

Hands-on tutorials for the AI features of
[Accent CMS](https://accentcms.dev). The site is
itself an Accent site. Its playground pages are the practice material: each
tutorial runs real commands against them and shows the recorded session.

| # | Tutorial | What it covers |
|---|---|---|
| 1 | **accent agent with inkling-2-mini** | 9 chapters, 14 recorded sessions with `inkling-2-mini` through Ollama 0.40.18 and `accent` 0.29.0: connect a model, ask before you edit, the dry-run trap, steer and deny, budgets and resume, goals, scripting, known limits, and a cheat sheet |

> **Status: private draft.** Tutorial 1 documents the behaviour of 0.29,
> including open bugs (b498 to b504 in the Accent specs). The site opens
> when those bugs are fixed and the chapters are updated.

## Run it

```bash
accent serve --no-tls        # http://127.0.0.1:4410
```

In a second terminal, run the sessions from the chapters. Each chapter
starts from clean practice pages:

```bash
git restore content/03.playground
```

The `agent:` block in `config.yaml` points at Ollama on
`http://127.0.0.1:11434` with `inkling-2-mini`. Use `--model` to try
another model.

## Layout

| Path | What it is |
|---|---|
| `content/01.home` | The home page of the series. It lists every tutorial |
| `content/02.agent-inkling-2-mini` | Tutorial 1. Its chapters are the pages below it, ordered by `chapter:` |
| `content/03.playground` | The practice pages, with planted mistakes. All tutorials share them |
| `themes/guide` | The theme: templates (`series`, `guide`, `chapter`, `playground`), styles, and `guide.js`, which renders the session transcripts |
| `tools/approve-all.py` | Approves every write of a session; refuses to run on `main` (chapter 7) |
| `.github/workflows/pages.yml` | Builds on every push; publishes to GitHub Pages when the repository is public |

## Add a tutorial

1. Make a directory under `content/`, for example `content/04.my-topic`.
   Its `default.md` uses `template: guide` and gives a `guide:` number, the
   order on the home page. Optional: `headline:` for the large heading,
   `highlight:` for a word to keep on one line and mark in red,
   `sessions:` for the count of recordings, and `stack:` for the tools
   that the tutorial uses.
2. Put each chapter in a directory below it, with `template: chapter`,
   `chapter:` (its number), `minutes:`, and `learn:` (a list). A chapter
   whose URL ends in `/cheat-sheet` gets a button on the tutorial page.
3. Run the sessions for real against `/playground`, and copy them into
   `agent` blocks (see below). Name the versions in the tutorial.

The home page, the chapter sidebar, the pager and the counts come from the
directory layout. Nothing else needs a change.

The branch `agent/faq-facts` is a real agent edit. Chapter 7 refers to it.

## Write a transcript

A fenced block with the language `agent` renders as a terminal window:

````text
```agent
#! inkling-2-mini · read-only audit | 40.5 s | +0 writes
$ accent agent "…"
[tool] get_page
[approval needed] reply with: approve call_x  |  deny call_x <reason>
approve call_x
The model's text.
[done] The model's text.
# a note from the guide
…
```
````

The `#!` line is the title bar. A `|` separates the stats; `+` marks a good
result and `!` a bad one. The line after `[approval needed]` is what the
operator typed. A `worddiff` block colours `[-removed-]` and `{+added+}`
words from `git diff --word-diff`.

## Publish

The workflow builds and validates the site on every push and pull request.
The deploy job runs only on `main` and only when the repository is public.
To open the site up:

1. Make the repository public.
2. Turn on Pages with GitHub Actions as the source, once:
   `gh api -X POST repos/AccentCMS/accent-agent-tutorial/pages -f build_type=workflow`
3. Push to `main`, or run the workflow by hand.

The site is then at <https://accentcms.github.io/accent-agent-tutorial/>.
For a custom domain such as `accentcms.ai`, set the repository variable
`SITE_URL` (for example `https://accentcms.ai`) and add the domain in the
Pages settings. The templates work at the root of a domain and under a
sub-path.

The footer shows the date of the newest page as "Last updated". The
workflow sets each page file to the time of its last commit before the
build, so the date is the date of the content, not of the build.

Before you open it up, check every tutorial against the current release.
`ACCENT_VERSION` in the workflow pins the version of the recordings.
