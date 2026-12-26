"""Offline regression checks for the static site. Run with python3 tests/check_site.py."""

from collections import Counter, defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://www.pataki-dev.hu"
PRICING = {"/arazas", "/en/pricing"}
FORMS = PRICING | {"/kapcsolat", "/en/contact"}
LEGAL = {"/adatkezelesi-tajekoztato", "/szolgaltatasi-feltetelek",
         "/cookie-tajekoztato", "/impresszum"}


def route(file):
    path = "/" + file.relative_to(ROOT).with_suffix("").as_posix()
    return path[:-5] if path.endswith("/index") else path


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.tags = defaultdict(list)
        self.ids = {}
        self.meta = {}
        self.alternates = {}
        self.refs = []
        self.problems = []
        self.title = ""
        self.in_title = False
        self.in_schema = False
        self.feed(file.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, pairs):
        a = dict(pairs)
        self.tags[tag].append(a)
        if "id" in a:
            if a["id"] in self.ids:
                self.problems.append("duplicate ID #" + a["id"])
            self.ids[a["id"]] = a
        if tag == "title":
            self.in_title = True
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_schema = True
        if tag == "link" and "hreflang" in a:
            self.alternates[a["hreflang"]] = a.get("href")
        if tag == "meta":
            key = a.get("name") or a.get("property")
            self.meta[key] = a.get("content", "")
            if key in ("og:image", "twitter:image", "og:url"):
                self.refs.append(self.meta[key])
        if tag == "img" and ("alt" not in a or not a.get("src")):
            self.problems.append(f"image needs src and alt at line {self.getpos()[0]}")
        for key in ("href", "src", "action", "poster", "data-lang-url"):
            if key in a:
                self.refs.append(a[key])
        for key in ("for", "aria-controls", "aria-describedby", "aria-labelledby"):
            self.refs.extend("#" + name for name in a.get(key, "").split())
        for key in ("srcset", "imagesrcset"):
            for candidate in a.get(key, "").split(","):
                if candidate.strip():
                    self.refs.append(candidate.split()[0])

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        elif self.in_schema:
            try:
                json.loads(data)
            except ValueError as exc:
                self.problems.append(f"invalid JSON-LD: {exc}")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "script":
            self.in_schema = False


def check_page(path, page, pages):
    lang = "en" if path.startswith("/en/") else "hu"
    issues = page.problems
    tags, ids = page.tags, page.ids
    if len(tags["html"]) != 1 or tags["html"][0].get("lang") != lang:
        issues.append("incorrect HTML language")
    if len(tags["title"]) != 1 or not page.title.strip():
        issues.append("missing or duplicate title")
    if len(tags["h1"]) != 1 or len(tags["main"]) != 1 or "main" not in ids:
        issues.append("expected one main#main and one h1")
    for name in ("themeToggle", "navToggle", "mobileNavOverlay", "mobileNavClose"):
        if name not in ids:
            issues.append("missing #" + name)
    for name in ("description", "viewport", "robots"):
        if not page.meta.get(name):
            issues.append("missing " + name)
    if path == "/404":
        if "noindex" not in page.meta.get("robots", ""):
            issues.append("404 must be noindex")
        return
    canonical = [a.get("href") for a in tags["link"] if a.get("rel") == "canonical"]
    if canonical != [ORIGIN + path] or page.meta.get("og:url") != ORIGIN + path:
        issues.append("canonical/og:url mismatch")
    for name in ("og:title", "og:description", "og:image", "twitter:title", "twitter:description"):
        if not page.meta.get(name):
            issues.append("missing " + name)
    alt = page.alternates
    expected = {"hu", "x-default"} if path in LEGAL else {"hu", "en", "x-default"}
    if set(alt) != expected or alt.get(lang) != ORIGIN + path or alt.get("x-default") != alt.get("hu"):
        issues.append("incorrect alternate languages")
    for code in expected - {"x-default"}:
        url = urlsplit(alt.get(code, "")).path
        if url not in pages or pages[url].alternates != alt:
            issues.append("missing reciprocal hreflang " + code)
        switch = [a.get("href") for a in tags["a"] if "data-lang-url" in a and a.get("hreflang") == code]
        if switch != [url, url]:
            issues.append("desktop/mobile language links do not match " + code)

    scripts = {a.get("src") for a in tags["script"]}
    if "/assets/scripts/main.js" not in scripts:
        issues.append("missing main module")
    if path in FORMS:
        form = ids.get("contactForm", {})
        if form not in tags["form"] or form.get("method") != "post" or form.get("action") != "/api/contact":
            issues.append("incorrect contact form endpoint")
        for field in ("name", "email", "company", "message", "projectType"):
            control = ids.get(field, {})
            if control.get("name") != field or not any(a.get("for") == field for a in tags["label"]):
                issues.append("missing field/label " + field)
            if (field != "company") != ("required" in control):
                issues.append("incorrect required state " + field)
        if "formStatus" not in ids or ids.get("contactSubmitBtn", {}).get("type") != "submit":
            issues.append("missing form controls")
    if path in PRICING:
        if not {"calculator", "pricingCategory", "pricingTask", "pricingResult"} <= set(ids):
            issues.append("incomplete calculator")
        if "/assets/scripts/pricing-calculator.js" not in scripts:
            issues.append("missing calculator module")
    if path in ("/", "/en/"):
        panels = [a for a in tags["a"] if "feature" in a.get("class", "").split()]
        choices = [a for a in tags["a"] if "data-show" in a]
        if len(panels) != 3 or len(choices) != 3 or "/assets/scripts/showcase.js" not in scripts:
            issues.append("incomplete project switcher")
        if not any("data-project-announcement" in a and a.get("aria-live") == "polite"
                   for elements in tags.values() for a in elements):
            issues.append("missing project announcement")
        for i, (panel, choice) in enumerate(zip(panels, choices)):
            if (choice["data-show"] != str(i) or not panel.get("id")
                    or choice.get("href") != panel.get("href")
                    or ("inert" in panel) != (i != 0)
                    or any(("is-active" in a.get("class", "").split()) != (i == 0)
                           for a in (panel, choice))):
                issues.append(f"incorrect initial project state at {i}")
        if not panels or not panels[0].get("href", "").endswith("/projects/studoid"):
            issues.append("Studoid must be first")


def main():
    pages = {route(f): Page(f) for f in ROOT.rglob("*.html")
             if not {".git", "node_modules", ".vercel"} & set(f.parts)}
    errors = []
    sitemap = ET.parse(ROOT / "sitemap.xml")
    urls = [e.text for e in sitemap.findall(".//{*}loc")]
    if Counter(urls) != Counter(ORIGIN + path for path in pages if path != "/404"):
        errors.append("sitemap does not match indexable pages")
    refs = []
    for path, page in pages.items():
        check_page(path, page, pages)
        errors.extend(f"{path}: {msg}" for msg in page.problems)
        refs.extend((path, url) for url in page.refs)
    for asset in (ROOT / "assets").rglob("*"):
        if asset.suffix not in (".css", ".js"):
            continue
        pattern = (r"""url\(\s*['"]?([^'")\s]+)""" if asset.suffix == ".css"
                   else r"""\b(?:from|import)\s+['"](\.[^'"]+)""")
        refs.extend(("/" + asset.relative_to(ROOT).as_posix(), ref)
                    for ref in re.findall(pattern, asset.read_text(encoding="utf-8")))
    for path, ref in refs:
        url = urlsplit(urljoin(ORIGIN + path, ref))
        if url.netloc not in ("www.pataki-dev.hu", "pataki-dev.hu"):
            continue
        dest, fragment = unquote(url.path), unquote(url.fragment)
        if dest in pages:
            if fragment and fragment not in pages[dest].ids:
                errors.append(f"{path}: unknown anchor {ref}")
        else:
            local = dest.lstrip("/") + (".js" if dest.startswith("/api/") else "")
            if not (ROOT / local).is_file():
                errors.append(f"{path}: missing target {ref}")
    if errors:
        raise SystemExit("\n".join(sorted(set(errors))))
    print(f"OK: {len(pages)} HTML pages, {len(urls)} sitemap URLs, {len(refs)} references")


if __name__ == "__main__":
    main()
