---
title: Welcome to My Site
---

# Welcome

This is your new Accent CMS site. Edit this page at `content/01.home/default.md`.

## Getting Started

- Check out the [Blog](/blog) for sample posts
- See [Events](/events) for upcoming happenings
- Read the [Accent CMS docs](https://docs.accentcms.dev) for more features

{% callout type="info" %}
This is a **callout component**. You can use the `info`, `warning`, `success`, or `danger` types.
{% /callout %}

## Text-Based Diagrams

Accent CMS renders text-based diagrams inline. Here is a flowchart
written as a fenced code block:

```mermaid
flowchart LR
  Edit[Edit Markdown] --> Build[accent build]
  Build --> Site[Static Site]
  Build --> Serve[accent serve]
```

Run `accent init my-docs --docs` to extract the bundled documentation
site, which includes the full diagrams user guide.

## What's Next?

- Add new pages by creating folders in `content/`
- Customize the theme in `themes/simple/`
- Configure your site in `config.yaml`
