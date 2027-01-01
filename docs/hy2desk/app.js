// Latest-release lookup. The page works without JavaScript: every download
// link falls back to the Releases page, and this upgrades them to the exact
// asset of the newest release.
(() => {
  const REPO = "noelbennettz/hy2desk";
  const API = `https://api.github.com/repos/${REPO}/releases/latest`;

  const assetMatchers = {
    windows: (name) => name.endsWith(".msi"),
    "mac-arm": (name) => name.includes("arm64") && name.endsWith(".dmg"),
    "mac-x64": (name) => name.includes("x64") && name.endsWith(".dmg"),
    linux: (name) => name.endsWith(".deb"),
  };

  function setText(id, text) {
    const node = document.getElementById(id);
    if (node) node.textContent = text;
  }

  function formatDate(iso, locale) {
    const date = new Date(iso);
    if (Number.isNaN(date.getTime())) return "";
    return date.toLocaleDateString(locale, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  }

  function apply(release) {
    const tag = release.tag_name || "";
    const locale = document.documentElement.lang || "en";
    const date = release.published_at ? formatDate(release.published_at, locale) : "";

    setText("release-version", tag);
    setText("release-version-2", tag);
    setText("release-version-3", tag);
    if (date) setText("release-date", date);

    const assets = Array.isArray(release.assets) ? release.assets : [];
    document.querySelectorAll("[data-asset]").forEach((link) => {
      const match = assetMatchers[link.dataset.asset];
      const asset = match && assets.find((a) => match(a.name));
      if (asset && asset.browser_download_url) {
        link.href = asset.browser_download_url;
        if (asset.size) {
          link.title = `${(asset.size / 1024 / 1024).toFixed(1)} MB`;
        }
      }
    });
  }

  fetch(API, { headers: { Accept: "application/vnd.github+json" } })
    .then((response) => (response.ok ? response.json() : null))
    .then((release) => {
      if (release && !release.draft && !release.prerelease) apply(release);
    })
    .catch(() => {
      // Offline, rate limited, or GitHub is down: keep the static links.
    });
})();
