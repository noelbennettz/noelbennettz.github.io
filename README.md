# noelbennettz.github.io

Source of <https://noelbennettz.github.io/>, an index of the open-source
projects:

- [Hy2droid](https://noelbennettz.github.io/Hy2droid/): Hysteria 2 for Android
- [Hy2desk](https://noelbennettz.github.io/hy2desk/): Hysteria 2 for Windows, macOS and Linux
- [AmneziaWG Web UI](https://noelbennettz.github.io/amneziawg-ui/): self-hosted Docker panel
- [iMail](https://noelbennettz.github.io/imail/): mail for your own domains
- [Flow Notes](https://noelbennettz.github.io/flownotes/): self-hosted Markdown notes

Every page is here: the index and the About page
(`docs/about.html`) at the top, and the five project sites under `docs/Hy2droid/`, `docs/hy2desk/`,
`docs/amneziawg-ui/`, `docs/imail/` and `docs/flownotes/`, each served at the
`https://noelbennettz.github.io/<project>/` path above. The project
repositories do not serve Pages sites of their own; this repository is the
only place the pages live.

The site is plain HTML/CSS in English, Russian and Traditional Chinese, with no
build step, deployed to GitHub Pages by `.github/workflows/pages.yml`. English
pages live at the paths above, Russian under `docs/ru/` and Traditional Chinese
under `docs/zh-hant/`, with the same page paths and shared CSS, JS and images.
Every public page carries its language's `lang`, a self-referencing canonical,
`hreflang` alternates for `en`, `ru`, `zh-Hant` and `x-default`, Open Graph and
Twitter tags, JSON-LD and the shared language menu. `docs/sitemap.xml` lists
all 21 pages with their alternates and last commit dates; `docs/robots.txt`
points crawlers at it.

The pages share one design system. `docs/m3.css` holds the Material 3
roles (colour, shape, motion, type), the one system sans stack (no webfonts)
and the shared skeleton: top bar, hero grid, section heading, chips, buttons
and footer. `docs/theme.js` boots the theme before the first paint and
localises its button; `docs/lang.js` closes the language menu on Escape or an
outside click (the menu itself is a native `<details>` element). Each page
seeds the palette in its own
`style.css` (the same neutral surfaces, its own primary) and keeps one
signature element: one skeleton with five accents. The index is a hairline
list of five rows: number, name, one sentence and three labels. Run
`python3 scripts/check-contrast.py` after changing a colour.

Before a pull request, follow the checks and CI notes in
[CONTRIBUTING.md](CONTRIBUTING.md).

