# mirantis-docs-theme

Shared look and behaviour for the Mirantis and k0rdent documentation sites: a plugin on top of
[Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) 9.5.

It provides:

* **The standard docs header.**
  * Desktop: the Mirantis wordmark, a rule, then "*Product* Documentation".
  * Phones and tablets: text only, "*Product* Docs".
  * The version selector and a "Search Ctrl+K" button on the header's midline.
  * On phones and tablets, the version selector is in the navigation drawer.
* **Night mode only.** The light/dark toggle is removed.
* **Plausible analytics**, using the site's script ID.
* **Sentry error monitoring** on every page.
* **Optionally, a Content-Security-Policy** that limits where pages may send data.

Each site's pages, its other plugins, and its local build commands stay as they are.

## Using it

Add the theme to `requirements.txt`, pinned to a release:

```text
mirantis-docs-theme @ git+https://github.com/Marketplace-Experiments/mirantis-docs-theme@v0.1.0
```

Turn it on in `mkdocs.yml`, after `search`:

```yaml
plugins:
  - search
  - mirantis-docs-theme:
      product: Agent Platform
      plausible: pa-_eW186RuXA9E4d1n1kGie
```

The site must use `theme: name: material`.

If the repository has its own `partials/header.html` in `custom_dir`, delete it. The repository's
`custom_dir` overrides this theme, so a leftover header file would hide the shared one.

Remove these from the repository too, so nothing is loaded twice:

* its own Plausible and Sentry scripts;
* any Content-Security-Policy tag of its own.

## Settings

| Setting | Default | What it does |
|---|---|---|
| `product` | (required) | Product name in the header, for example `Kubernetes Engine`. |
| `product_short` | `product` | Shorter name for phones and tablets, for example `Gateway On-Demand`. |
| `label` / `label_short` | `Documentation` / `Docs` | The word after the product name. |
| `wordmark` | `true` | The Mirantis wordmark and rule on desktop. `false` for k0rdent OSS. |
| `repo_link` | `false` | Material's repository link at the right of the header. |
| `night_only` | `true` | One dark scheme, no toggle. |
| `plausible` | empty | Plausible script ID (`pa-…`). Empty means no analytics, which is right for staging. |
| `sentry` | `true` | Sentry's loader on every page. The full SDK downloads only when an error happens. |
| `csp` | `false` | Adds `connect-src` policy: the site itself, plus Plausible, Sentry and the GitHub API when in use. |
| `csp_connect_src` | `[]` | More hosts the site's pages are allowed to contact. |

The current values for each site:

| Site | `product` | `product_short` | Other settings |
|---|---|---|---|
| k0rdent AI | `k0rdent AI` | (same) | — |
| AI Gateway On-Demand | `AI Gateway On-Demand` | `Gateway On-Demand` | — |
| Agent Platform | `Agent Platform` | (same) | — |
| MKE | `Kubernetes Engine` | (same) | — |
| MSR | `Secure Registry` | (same) | — |
| k0rdent OSS | `k0rdent` | (same) | `wordmark: false`, `repo_link: true` |

The Plausible ID is `pa-_eW186RuXA9E4d1n1kGie` for docs.mirantis.com and `pa-Xi7nR1a8jzyurDX76fr59`
for docs.k0rdent.io.

## The header specification

All sizes are CSS pixels.

* **Bar:** 76px tall, black.
* **Wordmark:** 21.5px tall; its letters are 21px. Its capitals are centred in the bar, with 27.5px
  above and below.
* **Rule:** 1px wide, `#757575`. It runs from 7.3px above the letters to 12.6px below their
  baseline, with 18px either side.
* **Desktop text:** Overpass 500 with 16px capitals, on the MIRANTIS baseline.
* **Phone and tablet text:** 15.2px capitals, centred in the bar. These layouts apply wherever
  Material uses the navigation drawer, that is below 76.25em (1220px).
* **Fitting:** a name too long for the space shrinks until it fits.
* **Version selector and search:** centred on the bar's midline.

`overrides/assets/mirantis-docs-theme/mirantis-docs-theme.css` explains how the text is placed on
the baseline without measuring anything in the browser.

`overrides/partials/header.html` is a copy of Material 9.5.49's header, with the changes marked.
When the Material version the sites pin changes, copy the new header and reapply those changes.

## Releasing

1. Change `version` in `pyproject.toml`.
2. Tag the commit `vX.Y.Z` and push the tag.
3. Bump the pin in each docs repository's `requirements.txt`.

This repository will move to the Mirantis GitHub organization. When it does, update the address
in each repository's `requirements.txt` in the same change as the next version bump. GitHub
redirects the old address in the meantime.
