# mirantis-docs-theme

Shared look and behaviour for the Mirantis and k0rdent documentation sites, as a plugin on top of
[Material for MkDocs](https://squidfunk.github.io/mkdocs-material/).

Work in progress: nothing here is in use yet.

Planned contents:

* The standard docs header: the Mirantis wordmark, a rule, and the product name as text, with a
  text-only phone layout.
* Night mode only.
* Plausible analytics and Sentry error monitoring, with the site's settings taken from `mkdocs.yml`.

Each docs repository pins a released version in its `requirements.txt` and sets its product name in
`mkdocs.yml`. Its pages, plugins and local build commands don't change.

This repository will move to the Mirantis GitHub organization later.
