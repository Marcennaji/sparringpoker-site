"""Build or check localized static pages and isolated previews."""

import argparse
from collections import defaultdict
from datetime import date
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import stat
from string import Template
import sys
from tempfile import NamedTemporaryFile
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://sparringpoker.com"
SOCIAL_IMAGE = "assets/images/social-preview.jpg"
LANGUAGES = ("en", "fr")
GUIDES_ROUTE = "/articles/"
GUIDE_CARDS_SLOT = "<!-- guide cards -->"
VOID_TAGS = set("area base br col embed hr img input link meta param source track wbr".split())
LOCALIZED_ATTRIBUTES = ("src", "href", "alt", "aria-label", "width", "height")
LOCALIZATION_PREFIXES = ("data-lang", "data-srcset-") + tuple(f"data-{name}-" for name in LOCALIZED_ATTRIBUTES)
ASSET_FLAGS = {"/flag_en.png", "/flag_fr.png"}
GENERATED_PREFIX = "<!-- Generated from _site_src/pages/"
LEGACY_SITEMAP_SHA256 = "9e041f7fc76198d18a801bbcfb73c8ba514f532b2aab1e9907beca4aa1e4c5e4"
LABELS = {
    "en": ("Skip to content", "Main navigation", "SparringPoker home", "Latest version", "Language",
           "SparringPoker offline Texas Hold’em training table"),
    "fr": ("Aller au contenu", "Navigation principale", "Accueil de SparringPoker", "Dernière version", "Langue",
           "Table d’entraînement au Texas Hold’em hors ligne de SparringPoker"),
}
SCHEMA_DESCRIPTION_FR = (
    "Entraînement au Texas Hold’em hors ligne sur Android et Windows. Les bots suivent des règles, jouent "
    "selon des styles calibrés à partir de statistiques et peuvent adapter certaines décisions à votre jeu. "
    "Lecture des adversaires, replay des mains, statistiques, coaching personnalisé et suivi des progrès."
)
FREE_OFFER_DESCRIPTION_FR = (
    "Téléchargement gratuit. Toutes les fonctionnalités sont accessibles pendant les 300 premières mains. "
    "Ensuite, le jeu reste gratuit sans limite de durée avec des options réduites. Un achat Premium unique "
    "et facultatif débloque toutes les fonctionnalités."
)


def page_path(route, lang):
    return route if lang == "en" else "/fr" + route


def output_name(url):
    return (url + "index.html" if url.endswith("/") else url).lstrip("/")


def marker(name):
    if name == "sitemap.xml":
        return "<!-- Generated from _site_src/pages.json. Edit source and rebuild. -->"
    source = name[3:] if name.startswith("fr/") else name
    return f"{GENERATED_PREFIX}{source} for {name}. Edit source and rebuild. -->"


def read_json(data):
    def unique_keys(pairs):
        values = {}
        for key, value in pairs:
            if key in values:
                raise ValueError(f"Duplicate JSON key: {key}")
            values[key] = value
        return values

    return json.loads(data, object_pairs_hook=unique_keys)


def validate_routes(pages):
    destinations = set()
    for route, translations in pages.items():
        if route in ("/index.html", "/articles/index.html") or route.startswith("/fr/"):
            raise ValueError(f"Reserved English route: {route}")
        if route not in ("/", GUIDES_ROUTE) and not re.fullmatch(r"/(?:articles/)?[a-z0-9-]+\.html", route):
            raise ValueError(f"Invalid English route: {route}")
        page_type = translations.get("type", "website")
        if page_type not in ("website", "article") or (
            page_type == "article" and (route in ("/", GUIDES_ROUTE) or
                                        (route.startswith(GUIDES_ROUTE) and GUIDES_ROUTE not in pages))
        ):
            raise ValueError(f"Invalid page type for {route}: {page_type}")
        fields = ("title", "description")
        if page_type == "article" and route.startswith(GUIDES_ROUTE):
            fields += ("card_title", "card_summary")
        for lang in LANGUAGES:
            name = output_name(page_path(route, lang)).casefold()
            if name in destinations:
                raise ValueError(f"Output collision: {name}")
            destinations.add(name)
            for field in fields:
                value = translations[lang].get(field)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"Missing {field} for {route} ({lang})")
            if "lastmod" in translations[lang]:
                value = translations[lang]["lastmod"]
                try:
                    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                        raise ValueError
                    date.fromisoformat(value)
                except ValueError:
                    raise ValueError(f"Invalid lastmod for {route} ({lang}); expected YYYY-MM-DD") from None


def render_sitemap(pages):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', marker("sitemap.xml"),
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for route, translations in pages.items():
        for lang in LANGUAGES:
            url = escape(ORIGIN + page_path(route, lang))
            lines.extend(("  <url>", f"    <loc>{url}</loc>"))
            if "lastmod" in translations[lang]:
                lines.append(f'    <lastmod>{translations[lang]["lastmod"]}</lastmod>')
            lines.append("  </url>")
    return ("\n".join(lines + ["</urlset>"]) + "\n").encode("utf-8")


def install_url(release):
    version = release["latest_version"]
    url = release["windows"]["url"]
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", version):
        raise ValueError("Invalid latest_version in assets/version.json")
    expected = f"/Marcennaji/SparringPoker-downloads/releases/download/v{version}/SparringPoker-{version}-windows-installer.exe"
    if not isinstance(url, str) or url != "https://github.com" + expected:
        raise ValueError("The Windows installer URL in assets/version.json must match the release version")
    return url


class Localize(HTMLParser):
    """Keep raw text and unmodified tags while selecting marked HTML subtrees."""

    def __init__(self, source, route, lang, routes, installer, breadcrumbs=""):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [match.end() for match in re.finditer("\n", source)]
        self.route = route
        self.lang = lang
        self.routes = routes
        self.installer = installer
        self.breadcrumbs = breadcrumbs
        self.stack = []
        self.parts = []
        self.assets = set()
        self.feed(source)
        self.close()
        if self.stack:
            raise ValueError(f"Unclosed <{self.stack[-1][0]}> in source for {route}")

    def source_offset(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def emit(self, value):
        if not self.stack or self.stack[-1][1] in (None, self.lang):
            self.parts.append(value)

    def local_url(self, value, selected):
        if value.startswith("#"):
            return value
        original = urlsplit(value)
        if (original.scheme or original.netloc) and original.netloc != "sparringpoker.com":
            return value
        url = urlsplit(urljoin(ORIGIN + self.route, value))
        target = url.path
        if target in self.routes:
            target = page_path(target, self.lang)
        elif target not in ASSET_FLAGS and not target.startswith("/assets/"):
            raise ValueError(f"Unrecognized local URL in {self.route}: {value}")
        if selected and (target.startswith("/assets/") or target in ASSET_FLAGS):
            self.assets.add(unquote(target.lstrip("/")))
        return urlunsplit(("", "", target, url.query, url.fragment))

    def start(self, tag, pairs, self_closing=False):
        attrs = dict(pairs)
        if len(attrs) != len(pairs) or (self_closing and tag not in VOID_TAGS):
            raise ValueError(f"Unsupported <{tag}> in source for {self.route}")
        inherited = self.stack[-1][1] if self.stack else None
        language = attrs.pop("data-lang", inherited)
        if "data-lang" in dict(pairs) and (language not in LANGUAGES or inherited not in (None, language)):
            raise ValueError(f"Invalid or conflicting data-lang in source for {self.route}")
        selected = language in (None, self.lang)
        for key in LOCALIZED_ATTRIBUTES:
            names = [f"data-{key}-{lang}" for lang in LANGUAGES]
            if any(name in attrs for name in names):
                if any(attrs.get(name) is None for name in names):
                    raise ValueError(f"Incomplete localized {key} in source for {self.route}")
                values = {lang: attrs.pop(name) for lang, name in zip(LANGUAGES, names)}
                attrs[key] = values[self.lang]
        if "data-windows-installer" in attrs:
            if tag != "a" or "href" in attrs:
                raise ValueError("Ambiguous Windows installer link")
            del attrs["data-windows-installer"]
            attrs["href"] = self.installer
        for name in attrs:
            if (name.startswith(LOCALIZATION_PREFIXES)
                    or (name.startswith("data-") and name.endswith(("-en", "-fr")))):
                raise ValueError(f"Unsupported localization attribute: {name}")
        for key in ("href", "src"):
            if attrs.get(key):
                attrs[key] = self.local_url(attrs[key], selected)
        if selected:
            raw = self.get_starttag_text()
            if attrs != dict(pairs):
                fields = [f' {key}' if value is None else f' {key}="{escape(value, quote=True)}"'
                          for key, value in attrs.items()]
                raw = f"<{tag}{''.join(fields)}{'/' if self_closing else ''}>"
            self.parts.append(raw)
            if tag == "main" and attrs.get("id") == "main-content" and self.breadcrumbs:
                self.parts.append(self.breadcrumbs)
        if tag not in VOID_TAGS:
            self.stack.append((tag, language))

    def handle_starttag(self, tag, attrs):
        self.start(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self.start(tag, attrs, self_closing=True)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1][0] != tag:
            opened = self.stack[-1][0] if self.stack else "none"
            raise ValueError(f"Unmatched </{tag}> in {self.route} at line {self.getpos()[0]} (open: {opened})")
        start = self.source_offset()
        self.emit(self.source[start:self.source.index(">", start) + 1])
        self.stack.pop()

    def handle_data(self, data):
        self.emit(data)

    def handle_comment(self, data):
        self.emit(f"<!--{data}-->")

    def handle_decl(self, declaration):
        raise ValueError(f"Unsupported declaration in fragment for {self.route}")

    unknown_decl = handle_decl
    handle_pi = handle_decl

    def handle_entityref(self, name):
        self.entity("&" + name)

    def handle_charref(self, name):
        self.entity("&#" + name)

    def entity(self, value):
        end = self.source_offset() + len(value)
        self.emit(value + (";" if self.source[end:end + 1] == ";" else ""))


def guide_cards(pages, lang, template):
    label = "Lire le guide" if lang == "fr" else "Read the guide"
    return "\n".join(
        template.substitute(
            url=page_path(route, lang), title=escape(page[lang]["card_title"]),
            summary=escape(page[lang]["card_summary"]), label=label,
        ).strip()
        for route, page in pages.items()
        if route.startswith(GUIDES_ROUTE) and page.get("type") == "article"
    )


def guide_breadcrumbs(route, lang, metadata):
    label, home = ("Fil d’Ariane", "Accueil") if lang == "fr" else ("Breadcrumb", "Home")
    trail = [(home, page_path("/", lang)), ("Guides", page_path(GUIDES_ROUTE, lang))]
    if route != GUIDES_ROUTE:
        trail.append((metadata["card_title"], page_path(route, lang)))
    markup = [f'<nav class="breadcrumbs" aria-label="{label}"><ol role="list">']
    for index, (name, path) in enumerate(trail):
        separator = '<span aria-hidden="true">›</span> ' if index else ""
        crumb = (f'<span aria-current="page">{escape(name)}</span>' if index == len(trail) - 1
                 else f'<a href="{path}">{escape(name)}</a>')
        markup.append(f"<li>{separator}{crumb}</li>")
    markup.append("</ol></nav>")
    schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": position, "name": name, "item": ORIGIN + path}
            for position, (name, path) in enumerate(trail, 1)
        ],
    }
    return "\n" + "\n".join(markup) + "\n", schema


def render_page(route, lang, source, pages, templates, schema, installer, asset_versions):
    skip, navigation, home_label, version_label, language_label, image_alt = LABELS[lang]
    home = route == "/"
    page_type = pages[route].get("type", "website")
    metadata = pages[route][lang]
    hub = route == GUIDES_ROUTE
    breadcrumbs, breadcrumb_schema = "", None
    if hub or (route.startswith(GUIDES_ROUTE) and page_type == "article"):
        breadcrumbs, breadcrumb_schema = guide_breadcrumbs(route, lang, metadata)
    head = templates["header"].substitute(
        tag="nav" if home else "header", navigation_label=f' aria-label="{navigation}"' if home else "",
        home_label=f' aria-label="{home_label}"' if home else "", home=page_path("/", lang),
        brand=('<span class="brand-mark">♠</span><span>SparringPoker</span><span class="brand-mark">♥</span>' if home
               else '<span class="brand-mark">♠</span> SparringPoker <span class="brand-mark">♥</span>'),
        version_label=version_label, changelog=page_path("/changelog.html", lang),
        version_id=' id="version-badge"' if home else "", language_label=language_label,
        guides=page_path(GUIDES_ROUTE, lang), guides_current=' aria-current="page"' if hub else "",
        en_path=route, fr_path=page_path(route, "fr"), en_active=" active" if lang == "en" else "",
        fr_active=" active" if lang == "fr" else "", en_current=' aria-current="page"' if lang == "en" else "",
        fr_current=' aria-current="page"' if lang == "fr" else "",
    )
    footer = templates["footer"].substitute(resources=(
        '<a href="/resources.html"><span data-lang="en">Poker resources</span>'
        '<span data-lang="fr">Ressources poker</span></a>' if home else ""
    ))
    localized_body = Localize(source, route, lang, pages, installer, breadcrumbs)
    body = "".join(localized_body.parts)
    if hub:
        if body.count(GUIDE_CARDS_SLOT) != 1:
            raise ValueError(f"Expected one guide cards slot in {route} ({lang})")
        body = body.replace(GUIDE_CARDS_SLOT, guide_cards(pages, lang, templates["guide-card"]))
    localized_footer = Localize(footer, route, lang, pages, installer)
    canonical = ORIGIN + page_path(route, lang)
    social_image = f"{ORIGIN}/{SOCIAL_IMAGE}"
    structured = None
    if home:
        structured = {**schema, "url": canonical, "downloadUrl": [*schema["downloadUrl"], installer]}
        if lang == "fr":
            structured["description"] = SCHEMA_DESCRIPTION_FR
            structured["offers"] = {**schema["offers"], "description": FREE_OFFER_DESCRIPTION_FR}
    elif page_type == "article":
        headings = PageLinks(body).headings
        if len(headings) != 1 or not headings[0]:
            raise ValueError(f"Expected one nonempty H1 in {canonical}")
        structured = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": headings[0],
            "description": metadata["description"],
            "inLanguage": lang,
            "url": canonical,
            "mainEntityOfPage": canonical,
            "publisher": {"@type": "Organization", "name": "M87 DEV"},
            "image": social_image,
        }
    structured_data = "\n".join(
        '<script type="application/ld+json">' +
        json.dumps(item, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
        for item in (structured, breadcrumb_schema) if item is not None
    )
    fields = {key: escape(metadata[key], quote=True) for key in ("title", "description")}
    return templates["page"].substitute(
        **fields, lang=lang, canonical=canonical, english=ORIGIN + route, french=ORIGIN + page_path(route, "fr"),
        page_type=page_type, social_image=social_image, image_alt=escape(image_alt, quote=True),
        locale="en_US" if lang == "en" else "fr_FR",
        alternate_locale="fr_FR" if lang == "en" else "en_US", structured_data=structured_data,
        skip=skip, header=head, body=body, footer="".join(localized_footer.parts),
        generated=marker(output_name(page_path(route, lang))), **asset_versions,
    ), localized_body.assets | localized_footer.assets


class PageLinks(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.lang = None
        self.headings = []
        self.heading = None
        self.ids = set()
        self.links = []
        self.meta = defaultdict(list)
        self.titles = []
        self.title = None
        self.feed(content)
        self.close()

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "h1":
            self.heading = ""
        if tag == "title":
            self.title = ""
        if tag == "meta":
            self.meta[attrs.get("name") or attrs.get("property")].append(attrs.get("content"))
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise ValueError(f"Duplicate HTML id: {attrs['id']}")
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.links.append((tag, attrs, attrs[key]))

    def handle_endtag(self, tag):
        if tag == "h1" and self.heading is not None:
            self.headings.append(" ".join(self.heading.split()))
            self.heading = None
        if tag == "title":
            self.titles.append(self.title)
            self.title = None

    def handle_data(self, data):
        if self.heading is not None:
            self.heading += data
        if self.title is not None:
            self.title += data


def validate_site(documents, assets, pages):
    expected = {page_path(route, lang): (route, lang) for route in pages for lang in LANGUAGES}
    markup = {url: PageLinks(documents[output_name(url)].decode("utf-8")) for url in expected}
    seen = {"title": set(), "description": set()}
    for url, page in markup.items():
        route, lang = expected[url]
        if page.lang != lang or len(page.headings) != 1:
            raise ValueError(f"Expected language {lang} and one H1 in {url}")
        for crawler in ("robots", "googlebot", "bingbot"):
            if any(set(re.split(r"[,\s]+", value.lower())) & {"noindex", "none"} for value in page.meta[crawler]):
                raise ValueError(f"Sitemap page is marked non-indexable: {url}")
        canonical = ORIGIN + url
        head_links = [(attrs, link) for tag, attrs, link in page.links if tag == "link"]
        if [link for attrs, link in head_links if attrs.get("rel") == "canonical"] != [canonical]:
            raise ValueError(f"Incorrect canonical in {url}")
        alternatives = [(attrs.get("hreflang"), link) for attrs, link in head_links if attrs.get("rel") == "alternate"]
        target_alternates = [(code, ORIGIN + page_path(route, code)) for code in LANGUAGES]
        if sorted(alternatives) != sorted(target_alternates + [("x-default", ORIGIN + route)]):
            raise ValueError(f"Incorrect language alternates in {url}")
        for field in seen:
            value = pages[route][lang][field]
            actual = page.titles if field == "title" else page.meta[field]
            if value in seen[field] or any(values != [value] for values in (
                actual, page.meta[f"og:{field}"], page.meta[f"twitter:{field}"],
            )):
                raise ValueError(f"Incorrect or duplicate {field} in {url}")
            seen[field].add(value)
        for tag, attrs, value in page.links:
            target = urlsplit(urljoin(ORIGIN + url, value))
            if target.netloc != "sparringpoker.com":
                continue
            destination = target.path
            if destination in expected:
                target_lang = attrs.get("hreflang") if tag == "a" else None
                if tag == "a" and (target_lang or page.lang) != expected[destination][1]:
                    raise ValueError(f"Incorrect locale in {url}: {value}")
                if target.fragment and unquote(target.fragment) not in markup[destination].ids:
                    raise ValueError(f"Missing fragment in {url}: {value}")
            elif unquote(destination.lstrip("/")) not in assets:
                raise ValueError(f"Missing internal URL in {url}: {value}")


def build_files(root):
    inputs = {}
    outputs = {}

    def read(name):
        data = (root / name).read_bytes()
        inputs[name] = sha256(data).hexdigest()
        return data

    read("_site_src/build.py")
    pages = read_json(read("_site_src/pages.json"))
    validate_routes(pages)
    version = read("assets/version.json")
    installer = install_url(read_json(version))
    schema = read_json(read("_site_src/pages/software-application.json"))
    templates = {name: Template(read(f"_site_src/templates/{name}.html").decode("utf-8"))
                 for name in ("page", "header", "footer", "guide-card")}
    css = read("assets/site.css")
    js = read("assets/site.js")
    asset_versions = {"styles_version": sha256(css).hexdigest()[:12], "script_version": sha256(js).hexdigest()[:12]}
    assets = {"assets/mobile.css", SOCIAL_IMAGE, "flag_en.png", "flag_fr.png"}
    for route in pages:
        source = read("_site_src/pages/" + output_name(route)).decode("utf-8")
        for lang in LANGUAGES:
            document, used = render_page(route, lang, source, pages, templates, schema, installer, asset_versions)
            outputs[output_name(page_path(route, lang))] = document.encode("utf-8")
            assets.update(used)
    for name in sorted(assets):
        path = (root / name).resolve()
        asset_root = (root.resolve() / "assets")
        flags = {root.resolve() / flag.lstrip("/") for flag in ASSET_FLAGS}
        if (asset_root not in path.parents and path not in flags) or path.suffix.lower() not in {
            ".css", ".png", ".jpg", ".jpeg", ".webp", ".svg", ".ico",
        }:
            raise ValueError(f"Unsafe preview asset: {name}")
        outputs[name] = read(name)
    outputs.update({"assets/version.json": version, "assets/site.js": js, "assets/site.css": css})
    validate_site(outputs, {name for name in outputs if not name.endswith(".html")}, pages)
    outputs["sitemap.xml"] = render_sitemap(pages)
    outputs[".preview-inputs.json"] = (json.dumps(inputs, sort_keys=True, indent=2) + "\n").encode("utf-8")
    return outputs


def is_link(path):
    try:
        return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    except FileNotFoundError:
        return False


def preview_root(path, checkout):
    if is_link(path):
        raise ValueError("Preview root cannot be a symbolic link or junction")
    resolved = path.resolve()
    checkout = checkout.resolve()
    if resolved == checkout or checkout in resolved.parents or resolved in checkout.parents:
        raise ValueError("Preview root must be outside the checkout")
    return resolved


def output_path(root, name):
    path = root / name
    if root not in path.resolve().parents:
        raise ValueError(f"Output escapes preview root: {name}")
    if any(is_link(part) for part in (path, *path.parents) if part != root and root in part.parents):
        raise ValueError(f"Output contains a symbolic link or junction: {name}")
    return path


def write_preview(root, outputs):
    root.mkdir(exist_ok=False)
    for name, data in outputs.items():
        path = output_path(root, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


def check_preview(root, outputs):
    mismatches = []
    for name, data in outputs.items():
        path = output_path(root, name)
        if not path.is_file() or path.read_bytes() != data:
            mismatches.append(name)
    return mismatches


def normalized(data):
    return data.replace(b"\r\n", b"\n")


def obsolete_pages(root, expected):
    candidates = list(root.glob("*.html"))
    for directory in ("articles", "fr", "fr/articles"):
        folder = output_path(root, directory)
        candidates.extend(folder.glob("*.html"))
    obsolete = []
    for path in candidates:
        name = path.relative_to(root).as_posix()
        if name not in expected and not is_link(path) and path.is_file():
            with path.open("rb") as stream:
                if GENERATED_PREFIX.encode("utf-8") in stream.read(1024):
                    obsolete.append(name)
    return sorted(obsolete)


def public_plan(root, pages, adopt=False, adopt_sitemap=False):
    obsolete = obsolete_pages(root, pages)
    if obsolete:
        raise ValueError("Obsolete generated pages require manual review: " + ", ".join(obsolete))
    legacy = read_json((root / "_site_src/legacy-english.json").read_bytes()) if adopt else {}
    if adopt_sitemap:
        legacy["sitemap.xml"] = LEGACY_SITEMAP_SHA256
    plan = []
    for name, data in pages.items():
        path = output_path(root, name)
        before = path.read_bytes() if path.exists() else None
        if before is not None:
            if normalized(before) == data:
                continue
            if marker(name).encode() not in normalized(before).splitlines()[:3]:
                if legacy.get(name) != sha256(normalized(before)).hexdigest():
                    raise ValueError(f"Refusing to overwrite {name}. Adoption requires the reviewed baseline.")
        plan.append((path, before, data))
    return plan


def write_public(root, pages, adopt=False, adopt_sitemap=False):
    plan = public_plan(root, pages, adopt, adopt_sitemap)
    staged = []
    try:
        for path, before, data in plan:
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=path.parent, prefix=".site-", delete=False) as stream:
                staged.append((path, before, Path(stream.name)))
                stream.write(data)
        for path, before, temporary in staged:
            output_path(root, path.relative_to(root))
            if (path.read_bytes() if path.exists() else None) != before:
                raise ValueError(f"Output changed during generation: {path.relative_to(root)}")
            os.replace(temporary, path)
    finally:
        for _, _, temporary in staged:
            temporary.unlink(missing_ok=True)
    return len(plan)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, help="fresh preview directory outside the checkout")
    parser.add_argument("--check", action="store_true", help="compare expected files without writing")
    parser.add_argument("--adopt-english", action="store_true", help="replace reviewed legacy English files once")
    parser.add_argument("--adopt-sitemap", action="store_true", help="replace the reviewed legacy sitemap once")
    args = parser.parse_args(argv)
    if (args.adopt_english or args.adopt_sitemap) and (args.output_dir or args.check):
        parser.error("Adoption applies only to writing the checkout")
    try:
        outputs = build_files(ROOT)
        if args.output_dir:
            destination = preview_root(args.output_dir.expanduser(), ROOT)
            if args.check:
                mismatches = check_preview(destination, outputs)
                if mismatches:
                    raise ValueError("Missing or stale preview files: " + ", ".join(mismatches))
                print("Preview is current.")
            else:
                write_preview(destination, outputs)
                print(f"Built localized preview in {destination}")
        else:
            pages = {name: data for name, data in outputs.items() if name.endswith(".html") or name == "sitemap.xml"}
            if args.check:
                paths = public_plan(ROOT, pages)
                if paths:
                    raise ValueError("Missing or stale generated outputs: " + ", ".join(str(p.relative_to(ROOT)) for p, _, _ in paths))
                print(f"All {len(pages) - 1} generated pages and sitemap.xml are current.")
            else:
                count = write_public(ROOT, pages, args.adopt_english, args.adopt_sitemap)
                print(f"Validated {len(pages) - 1} localized pages and sitemap.xml; wrote {count} changed or missing outputs.")
    except (OSError, RuntimeError, KeyError, TypeError, ValueError) as error:
        print(f"Site build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
