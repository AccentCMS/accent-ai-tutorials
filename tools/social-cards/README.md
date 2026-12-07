# Social cards

The image that a social platform shows when someone shares a page of this
site (`og:image`, `twitter:image`). Each card is 1200 × 630 pixels.

| Card | File | Used by |
|---|---|---|
| `site` | `themes/guide/assets/img/social/site.png` | Every page without a card of its own: `structured_data.default_image` in `config.yaml` |
| `agent-shell` | `…/social/agent-shell.png` | Tutorial 1 |
| `agent-admin` | `…/social/agent-admin.png` | Tutorial 2, and its chapters 2 and 4 |
| `blog-two-tutorials` | `…/social/blog-two-tutorials.png` | The post "Two tutorials for the Accent agent" |

A page names its card with `image:` in its frontmatter. Its `meta:` block
gives the size and the alt text. Accent picks the card of a page in this
order: `image:`, then the first image in the folder of the page, then the
default card. So the chapters 1 and 3 of tutorial 2 show their first
screenshot, and all other pages show the default card.

## Make the cards again

`cards.html` holds the four cards, with the colours and the fonts of the
theme. The terminal lines are copied from the recorded session of
chapter 3 of tutorial 1. The dialog is
`content/01.tutorials/02.agent-admin/approval-dialog.png`.

1. Install Playwright where Node finds it, for example in the root of the
   checkout (`node_modules/` is ignored by git):

   ```bash
   npm install --no-save playwright
   npx playwright install chromium   # or use CARD_CHANNEL=chrome
   ```

2. Change `cards.html`, and run:

   ```bash
   node tools/social-cards/make.mjs
   ```

   The script serves the checkout on a local port, opens `cards.html`,
   checks that the fonts loaded, and writes one PNG for each
   `<section class="card">`, named by its `id`.

3. Look at each PNG, and at a page in a card preview, for example the
   post inspector of LinkedIn, after the deploy. A platform keeps a card in
   its cache for some days.

The headings use the serif of the theme, a font of the system ("Iowan Old
Style" on macOS). On another system, the cards come out with another serif.

To add a card, add a `<section class="card" id="…">` to `cards.html`, run
the script, and set `image:` and `meta:` on the page.
