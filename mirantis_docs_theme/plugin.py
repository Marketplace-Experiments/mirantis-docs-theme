"""MkDocs plugin that lays the shared Mirantis docs header and site behaviour over Material.

A docs repository turns it on in mkdocs.yml:

    plugins:
      - search
      - mirantis-docs-theme:
          product: Agent Platform
          plausible: pa-_eW186RuXA9E4d1n1kGie

Everything else about the repository (its pages, its other plugins, its own theme overrides in
custom_dir) keeps working. The repository's custom_dir still wins over this theme, so a repo that
still carries its own partials/header.html must delete it to get the shared header.
"""

from __future__ import annotations

import html
import os

from mkdocs.config import config_options as c
from mkdocs.config.base import Config
from mkdocs.plugins import BasePlugin, get_plugin_logger

log = get_plugin_logger(__name__)

OVERRIDES = os.path.join(os.path.dirname(__file__), "overrides")
ASSETS = "assets/mirantis-docs-theme"

SENTRY_LOADER = "https://js.sentry-cdn.com/a26d695b51a397745cfe61d89f016b0c.min.js"
SENTRY_INGEST = "https://o1310511.ingest.us.sentry.io"
PLAUSIBLE = "https://plausible.io"
FONTS = "https://fonts.googleapis.com/css2?family=Overpass:wght@500&display=swap"


class ThemeConfig(Config):
    # Header text. Desktop: "<product> <label>". Phones and tablets: "<product_short> <label_short>".
    product = c.Type(str)
    product_short = c.Optional(c.Type(str))
    label = c.Type(str, default="Documentation")
    label_short = c.Type(str, default="Docs")
    # The Mirantis wordmark and rule before the product name, on desktop only. Off for k0rdent OSS.
    wordmark = c.Type(bool, default=True)
    # The repository link Material shows at the right of the header. Off unless asked for.
    repo_link = c.Type(bool, default=False)
    # Night mode only: replaces the palette with a single slate scheme, so there is no toggle.
    night_only = c.Type(bool, default=True)
    # Plausible script ID (pa-...). Empty means no analytics, which is right for private staging.
    plausible = c.Type(str, default="")
    # Sentry error monitoring, on every page.
    sentry = c.Type(bool, default=True)
    # A Content-Security-Policy limiting where the page may send data (connect-src only). Off by
    # default, because a site that already calls other hosts would break until they are listed.
    csp = c.Type(bool, default=False)
    csp_connect_src = c.ListOfItems(c.Type(str), default=[])


class MirantisDocsTheme(BasePlugin[ThemeConfig]):
    def on_config(self, config):
        o = self.config
        if not o.product:
            raise ValueError("mirantis-docs-theme: set 'product', for example: product: Agent Platform")

        theme = config.theme
        if theme.name != "material":
            raise ValueError("mirantis-docs-theme needs theme: material")

        # After the repository's own custom_dir (so the repository can still override anything),
        # before Material's templates.
        dirs = theme.dirs
        at = 1 if theme.custom_dir and dirs and os.path.abspath(dirs[0]) == os.path.abspath(theme.custom_dir) else 0
        if OVERRIDES not in dirs:
            dirs.insert(at, OVERRIDES)

        if o.night_only:
            palette = theme.get("palette")
            entry = {}
            if isinstance(palette, dict):
                entry = dict(palette)
            elif isinstance(palette, list) and palette:
                entry = next((dict(p) for p in palette if p.get("scheme") == "slate"), dict(palette[0]))
            entry.pop("toggle", None)
            entry.pop("media", None)
            entry["scheme"] = "slate"
            theme["palette"] = entry

        # Material asks the GitHub API for the repository's stars and latest release whenever
        # repo_url is a GitHub repository (the drawer shows it even if the header doesn't).
        self._github = "github.com" in (config.repo_url or "")

        config.extra["mirantis_docs_theme"] = {
            "product": o.product,
            "product_short": o.product_short or o.product,
            "label": o.label,
            "label_short": o.label_short,
            "wordmark": o.wordmark,
            "repo_link": o.repo_link,
            "assets": ASSETS,
        }

        css = f"{ASSETS}/mirantis-docs-theme.css"
        js = f"{ASSETS}/mirantis-docs-theme.js"
        if css not in config.extra_css:
            config.extra_css.append(css)
        if js not in [str(s) for s in config.extra_javascript]:
            config.extra_javascript.append(js)
        return config

    # Everything that belongs in <head> goes in here rather than in a main.html block, so it still
    # arrives when a repository keeps its own main.html.
    def _head(self) -> tuple[str, str]:
        o = self.config
        first = ""
        if o.csp:
            hosts = ["'self'"]
            if o.plausible:
                hosts.append(PLAUSIBLE)
            if o.sentry:
                hosts.append(SENTRY_INGEST)
            if getattr(self, "_github", False):
                hosts.append("https://api.github.com")
            hosts += [h for h in o.csp_connect_src if h not in hosts]
            first = f'<meta http-equiv="Content-Security-Policy" content="connect-src {" ".join(hosts)};">'

        last = [
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>',
            f'<link rel="stylesheet" href="{FONTS}">',
        ]
        if o.plausible:
            pid = html.escape(o.plausible, quote=True)
            last.append(
                "<script>window.__plausibleLoaded=true;"
                "window.plausible=window.plausible||function(){(plausible.q=plausible.q||[]).push(arguments)},"
                "plausible.init=plausible.init||function(i){plausible.o=i||{}};plausible.init()</script>"
                f'<script async src="{PLAUSIBLE}/js/{pid}.js"></script>'
            )
        if o.sentry:
            last.append(
                "<script>window.__sentryLoaderAdded=true</script>"
                f'<script src="{SENTRY_LOADER}" crossorigin="anonymous"></script>'
            )
        return first, "\n".join(last)

    def _inject(self, output: str) -> str:
        first, last = self._head()
        if first and "<head>" in output:
            output = output.replace("<head>", "<head>\n" + first, 1)
        if "</head>" in output:
            output = output.replace("</head>", last + "\n</head>", 1)
        return output

    def on_post_page(self, output, page, config):
        return self._inject(output)

    def on_post_template(self, output_content, template_name, config):
        if template_name == "404.html":
            return self._inject(output_content)
        return output_content
