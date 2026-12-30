"""Check generated discovery artifacts after `deltadocs build --strict`."""

import json
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import re
import tomllib
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

from _tools.comparison_render import PAGE_CATEGORIES, assessment_label


ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
BASE = "https://gh.amiri.cc/django-zero-settings/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links = []
        self.ids = set()
        self.meta = {}
        self.canonical = None
        self.h1 = 0
        self.details = []
        self.title = ""
        self.structured = ""
        self.in_title = False
        self.in_structured = False
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag in ("a", "link") and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs["href"]
        if tag == "meta":
            self.meta[attrs.get("property", attrs.get("name", attrs.get("http-equiv")))] = (
                attrs.get("content")
            )
        if tag == "h1":
            self.h1 += 1
        if tag == "details":
            self.details.append(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.in_structured = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script":
            self.in_structured = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_structured:
            self.structured += data


def local_path(url):
    parsed = urlsplit(url)
    if parsed.netloc != urlsplit(BASE).netloc:
        return None
    prefix = urlsplit(BASE).path
    if not parsed.path.startswith(prefix):
        return None
    relative = unquote(parsed.path[len(prefix) :])
    path = SITE / relative
    if parsed.path.endswith("/"):
        path /= "index.html"
    assert path.is_file(), "Missing target: " + url
    return path


def main():
    pages = {path: Page(path) for path in SITE.rglob("*.html")}
    sitemap = ElementTree.parse(SITE / "sitemap.xml")
    urls = [node.text for node in sitemap.findall(".//{*}loc")]
    assert urls and len(urls) == len(set(urls))
    for url in urls:
        assert url.startswith(BASE), url
        path = local_path(url)
        page = pages[path]
        assert page.canonical == url, url
        assert page.title.strip() and page.meta.get("description"), url
        assert page.meta.get("og:url") == url, url
        assert page.meta.get("og:title") and page.meta.get("og:description"), url
        assert page.h1 == 1, (url, page.h1)
    for path, page in pages.items():
        page_url = BASE + path.relative_to(SITE).as_posix()
        for link in page.links:
            url = urljoin(page_url, link)
            target = local_path(url)
            fragment = unquote(urlsplit(url).fragment)
            if target in pages and fragment:
                assert fragment in pages[target].ids, (path, link)
    data = json.loads(pages[SITE / "index.html"].structured)
    assert data["@type"] == "SoftwareSourceCode"
    assert data["url"] == BASE
    assert data["codeRepository"] == "https://github.com/aasmpro/django-zero-settings"
    from zero_settings import __version__

    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert data["version"] == __version__ == metadata["version"]
    assert data["description"] == metadata["description"]
    llms = (SITE / "llms.txt").read_text()
    full = (SITE / "llms-full.txt").read_text()
    for url in re.findall(r"\]\(<?(https://[^)>]+)>?\)", llms):
        assert url.startswith(BASE), url
        local_path(url)
    for slug in (
        "usage/faq/",
        "usage/migration-v2/",
        "comparisons/",
        "comparisons/migration/",
        *("comparisons/" + name + "/" for name in PAGE_CATEGORIES),
    ):
        assert BASE + slug in llms, slug
        assert BASE + slug in urls, slug
    for heading in (
        "Reusable Django app settings FAQ",
        "Migrate from v1 to v2",
        "Why choose Django Zero Settings?",
        "Migrate to Django Zero Settings",
        "Configuration comparison",
        "Lifecycle comparison",
        "Development comparison",
        "Project details",
    ):
        assert heading in full, heading
    comparison = json.loads((ROOT / "docs/comparisons/comparison.json").read_text())
    published_data = json.loads((SITE / "comparisons/comparison.json").read_text())
    assert comparison == published_data
    overview = pages[SITE / "comparisons/index.html"]
    assert len(overview.details) == 2
    assert all("open" not in attrs for attrs in overview.details)
    comparison_pages = {
        name: pages[SITE / "comparisons" / name / "index.html"] for name in PAGE_CATEGORIES
    }
    owners = {key: name for name, keys in PAGE_CATEGORIES.items() for key in keys}
    for name, page in comparison_pages.items():
        assert len(page.details) == len(PAGE_CATEGORIES[name]) + (
            2 if name == "project-details" else 0
        )
        assert all("open" not in attrs for attrs in page.details)
    migration = pages[SITE / "comparisons/migration/index.html"]
    assert len(migration.details) == 9
    assert all("open" not in attrs for attrs in migration.details)
    machine_text = re.sub(r"\\([^\w\s]|_)", r"\1", unescape(full))
    for category in comparison["categories"]:
        comparison_page = comparison_pages[owners[category["id"]]]
        assert category["title"] in full
        for feature in category["features"]:
            assert "feature-" + feature["id"] in comparison_page.ids
            assert feature["definition"] in machine_text
            for solution in comparison["solutions"]:
                anchor = "assessment-" + feature["id"] + "-" + solution["id"]
                if category["id"] == "q" and solution["id"] == "django":
                    assert anchor not in comparison_page.ids
                    continue
                assert anchor in comparison_page.ids
                if feature.get("kind") == "metadata":
                    assessment = feature["assessments"][solution["id"]]
                    row = "| %s | %s |" % (
                        solution["short_name"],
                        assessment_label(feature, assessment),
                    )
                    assert row in machine_text, row
                    assert assessment["note"] in machine_text
                else:
                    assert anchor in full
    redirects = {
        "caching": "resolution",
        "removed-settings": "deprecation",
        "reference": "api-reference",
        "troubleshooting": "errors",
    }
    for old, new in redirects.items():
        page = pages[SITE / "usage" / old / "index.html"]
        assert urljoin(BASE + "usage/" + old + "/", page.canonical) == (BASE + "usage/" + new + "/")
        assert page.meta.get("refresh"), old
    print(
        "Validated %s sitemap pages, %s HTML files, local links, redirects and LLM output."
        % (len(urls), len(pages))
    )


if __name__ == "__main__":
    main()
