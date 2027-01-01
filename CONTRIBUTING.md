# Contributing to the site

This repository is the only place the pages live. The project repositories
(`Hy2droid`, `hy2desk`, `amneziawg-ui`, `imail`, `flownotes`) do not serve Pages sites of their
own. Their pages are served from this repository at:

- `/Hy2droid/`
- `/hy2desk/`
- `/amneziawg-ui/`
- `/imail/`
- `/flownotes/`

The same seven pages exist in Russian under `/ru/` (`docs/ru/`) and in
Traditional Chinese under `/zh-hant/` (`docs/zh-hant/`). Those directories keep
the same inner paths (`/ru/Hy2droid/`, `/zh-hant/about.html`, …) and reference
the shared CSS, JS and images from the English directories, so assets are not
duplicated. English keeps the existing URLs at the domain root.

Do not copy a project site back into its own repository. A page change is a pull
request here.

Every index row links to a project page here (same tab) and shows a number,
the project name, one sentence and three labels (`Platform · Language ·
Licence`). Each row seeds a per-row `primary` in `docs/style.css`, once for
light and once for dark; `check-contrast.py` fails any one below 4.5:1.

`docs/about.html` is the only page that is not an index or a project site. It
reuses the index stylesheet and palette (`.prose`), so a colour change there is
a change to `docs/style.css` like any other.

## Before opening a pull request

```sh
python3 scripts/check-links.py          # local href/src, site URLs and anchors
python3 scripts/check-seo.py            # head metadata, JSON-LD, language menus, sitemap
python3 scripts/gen-sitemap.py --check  # sitemap URLs and alternates match the files
python3 scripts/check-contrast.py       # colour roles meet WCAG AA
python3 -m py_compile scripts/*.py
shfmt -i 2 -d scripts/*.sh && shellcheck scripts/*.sh
```

## Languages and search metadata

Every public page (the 7 pages in each of `en`, `ru` and `zh-Hant`, 21 in all)
carries:

- `<html lang="…">` with `en`, `ru` or `zh-Hant`, charset and viewport;
- a unique `<title>` and `<meta name="description">` within its language;
- an exact self-referencing canonical and `hreflang` alternates for `en`, `ru`,
  `zh-Hant` and `x-default` (the English URL), mirrored in `docs/sitemap.xml`;
- `og:type`, `og:site_name`, `og:title`, `og:description`, `og:url`, `og:image`,
  `og:locale` and matching `twitter:*` fields; every `og:image` is an existing
  1200×630 PNG shared by the three languages;
- exactly one `<h1>`;
- JSON-LD: `WebSite` + `ItemList` on each home page, `SoftwareApplication` on
  each project page with the seven fields `name`, `description`,
  `applicationCategory`, `operatingSystem`, `url`, `license`, `codeRepository`
  (no ratings, reviews, offers or download URLs);
- one language menu in the header, visible at every width, linking to the same
  page in all three languages with `hreflang`, `lang` and
  `aria-current="page"` on the current one.

Language names in the menu stay in their own language (English, Русский,
繁體中文); theme labels and the copy-button text come from `theme.js` and each
`app.js`, which read `document.documentElement.lang`. Code blocks, commands,
package names and product names stay untranslated.

To add a language: translate the 7 pages into `docs/<prefix>/` with the same
inner paths, add the language to `LANGUAGES` in `scripts/gen-sitemap.py` and
`LANGUAGES` / `PREFIX` in `scripts/check-seo.py`, add one menu link per page
in the header menu pointing at the new counterpart, and add the UI strings to
`docs/theme.js` and the copy-button `app.js` files. `x-default` stays English.
Run the checks above; `check-seo.py` fails on any missing alternate or menu
link.

`docs/sitemap.xml` `<lastmod>` values are the last git commit date of each page
(`scripts/gen-sitemap.py` reads `git log`). `pages.yml` regenerates the sitemap
before staging so the deployed dates are current; `gen-sitemap.py --check`
compares URLs and alternates only, because the commit that changes a page also
moves its date.

## Design system

All the pages share `docs/m3.css`: Material 3 roles for colour, shape, motion
and type; the one system sans stack (`--md-sys-font-sans`) and monospace stack
(`--md-sys-font-mono`); the shared skeleton (`.container`, the top bar
(`.site-header`, `.brand`, `.nav`), `.hero` / `.intro`, `.eyebrow`, `h1`,
`.lede`, `.actions`, `.pills` / `.pill`, `.hero-shot`, `main section`, the
section heading (`.section-head`) and `.site-footer`); the theme toggle
(`.theme-toggle`); the button components; and `.visually-hidden`. Each page
links `m3.css` before its own `style.css`, seeds the colour roles there once
for light and once for dark (same neutral surfaces, its own `primary` and
`on-primary`), and keeps one signature element. No page writes its own header,
hero grid, section heading, chip, button or footer rules and no page loads a
webfont: the top bar on every page is the open-box mark, `noelbennettz /` and
the current page name; the brand returns to the index. The index adds `About`
and the project pages add section anchors (hidden ≤860px) and `GitHub ↗`
(hidden ≤560px); there is no separate `Projects` or `Index` link. Every page
ends with the language menu and the theme toggle. The language trigger is the
same compact globe + current-code + chevron in every language, so adding a
language does not widen the bar, and it stays in the header on narrow screens.

Page CSS is unlayered and therefore wins over the shared token/base layers;
the skeleton and components are unlayered so that a page's `a { color: … }`
cannot repaint a nav link, a filled button or the footer.

The token list is kept to what a component actually reads: shape steps, motion
durations and easings, type sizes, and the colour roles `primary`,
`on-primary`, `surface`, `surface-container-low` / `-container` /
`-high`, `on-surface`, `on-surface-variant`, `outline`, `outline-variant`
(plus `tertiary` where a page uses it). Add a role only together with the
component that consumes it. An unused token is dead code like any other.

When changing a page's look, keep the rule of one skeleton and five accents:
pick shape steps from the shared scale instead of writing a new radius, use
the 8% hover / 12% pressed state convention, spend the accent on the primary
action and small markers, and keep one signature element per page (iMail's
app-blue tonal cards, Hy2droid's hairline readouts, Hy2desk's status card, the
AmneziaWG panel shell, Flow Notes’ editor sheet). Then run
`check-contrast.py`, which reads the seeds straight out of each `style.css` and
fails on a pair below 4.5:1 for text or 3:1 for a control edge.

A link label ending in ↗ opens in a new tab; every anchor whose text carries
one also carries `target="_blank" rel="noopener"`. Links without the arrow stay
in the current tab.

`docs/theme.js` boots `data-theme` before the first paint and drives every
`.theme-toggle`, with labels in the page's language; the `theme` key in
localStorage is shared by all project sites, so switching on one page switches
the rest. `docs/lang.js` closes an open language menu on Escape or an outside
click.

If a page is added, add its translations in the same change, run
`python3 scripts/gen-sitemap.py` and commit the updated `docs/sitemap.xml`.
Every page carries its language's `lang` and the alternates listed above.

`pages.yml` deploys a copy of `docs/` with CSS/JS references stamped with the
commit SHA, so a stylesheet change is not served from the GitHub Pages cache.
`checks.yml` runs the link, SEO, sitemap and contrast checks on every pull
request; the Pages state job asserts that the five project repositories keep
Pages disabled so they do not shadow the pages here.

The 404 page (`docs/404.html`) lists the five project sites for links that do
not resolve, carries `robots: noindex`, is not translated and is not in the
sitemap.
