# noelbennettz.github.io

Source of <https://noelbennettz.github.io/>, an index of the open-source
projects:

- [Hy2droid](https://noelbennettz.github.io/Hy2droid/) — Hysteria 2 for Android
- [AmneziaWG Web UI](https://noelbennettz.github.io/amneziawg-ui/) — self-hosted Docker panel
- [AmneziaWG Controller](https://github.com/noelbennettz/amneziawg-controller) — one panel for a fleet of those installations
- [iMail](https://noelbennettz.github.io/imail/) — mail for your own domains
- [Flow Notes](https://noelbennettz.github.io/flownotes/) — self-hosted Markdown notes
- [actions-openwrt-x86](https://github.com/noelbennettz/actions-openwrt-x86) — OpenWrt x86/64 image built on Actions

Two link straight to their repositories: the controller keeps a screenshot like
the hosted sites, while actions-openwrt-x86 carries the repository path in the
row and drops the screenshot cell (`.entry.noshot`). Every page is here: the index and the About page
(`docs/about.html`) at the top, and the four project sites under
`docs/Hy2droid/`, `docs/amneziawg-ui/`, `docs/imail/` and `docs/flownotes/`, each served at the
`https://noelbennettz.github.io/<project>/` path above. The project
repositories no longer serve Pages sites of their own — this repository is the
only place the pages live, so a change to a project page is a change here.

The site is plain HTML/CSS in English, with no build step, deployed to GitHub
Pages by `.github/workflows/pages.yml`. `docs/sitemap.xml` lists all six pages
and `docs/robots.txt` points crawlers at it.

The pages share one design contract. `docs/m3.css` holds the Material 3
roles (colour, shape, motion, type) and the shared top-bar controls, buttons
and `.visually-hidden`; `docs/theme.js` boots the theme before the first paint.
Each page seeds the roles in its own `style.css` and keeps its own fonts and one
signature element, which is why the sites look related without looking the
same. Run `python3 scripts/check-contrast.py` after changing a colour.

Before a pull request, run `python3 scripts/check-links.py`,
`python3 scripts/gen-sitemap.py --check` and
`python3 scripts/check-contrast.py`. The deploy stamps CSS/JS references
with the commit SHA; `checks.yml` runs the same checks in CI and asserts that
the project repositories' Pages sites stay disabled. See
[CONTRIBUTING.md](CONTRIBUTING.md). A 404 page lists the four project sites.

