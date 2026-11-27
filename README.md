<p align="center">
  <img src="themes/guide/assets/img/accent-logo.svg" alt="Accent CMS" width="72" height="72">
</p>

# accent agent field guide

A hands-on tutorial for `accent agent`, the content agent of
[Accent CMS](https://accentcms.dev), with a local model through Ollama.
The guide is itself an Accent site. Its playground pages are the practice
material: every chapter runs the agent against them and shows the real
session.

- **9 chapters**: connect a model, ask before you edit, the first edit and
  the dry-run trap, steer and deny, budgets and resume, goals, scripting,
  known limits, and a cheat sheet.
- **14 recorded sessions** with `inkling-2-mini` through Ollama 0.40.18 and
  `accent` 0.29.0. The tool lines, prompts, replies, answers, times and
  diffs are copied from the recordings.

> **Status: private draft.** The guide documents the behaviour of 0.29,
> including open bugs (b498 to b504 in the Accent specs). It opens when
> those bugs are fixed and the chapters are updated.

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
| `content/01.home` | The landing page |
| `content/02.tutorial` | The chapters, ordered by `chapter:` in each page |
| `content/03.playground` | The practice pages, with planted mistakes |
| `themes/guide` | The theme: templates, styles, and `guide.js`, which renders the session transcripts |
| `tools/approve-all.py` | Approves every write of a session; refuses to run on `main` (chapter 7) |
| `.github/workflows/pages.yml` | Builds on every push; publishes to GitHub Pages when the repository is public |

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
To open the guide up:

1. Make the repository public.
2. Turn on Pages with GitHub Actions as the source, once:
   `gh api -X POST repos/AccentCMS/accent-agent-tutorial/pages -f build_type=workflow`
3. Push to `main`, or run the workflow by hand.

The site is then at <https://accentcms.github.io/accent-agent-tutorial/>.
For a custom domain, set the repository variable `SITE_URL` and add the
domain in the Pages settings.

Before you open it up, check every chapter against the current release.
`ACCENT_VERSION` in the workflow pins the version of the recordings.
