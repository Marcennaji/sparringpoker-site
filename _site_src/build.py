"""Build or check localized static pages and isolated previews."""

import argparse
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from html import escape, unescape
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
GUIDES_ROUTE = "/articles/"
GUIDE_CARDS_SLOT = "<!-- guide cards -->"
VOID_TAGS = set("area base br col embed hr img input link meta param source track wbr".split())
LOCALIZED_ATTRIBUTES = ("src", "href", "alt", "aria-label", "width", "height")
LOCALIZATION_PREFIXES = ("data-lang", "data-i18n", "data-srcset-") + tuple(f"data-{name}-" for name in LOCALIZED_ATTRIBUTES)
GENERATED_PREFIX = "<!-- Generated from _site_src/pages/"
LEGACY_SITEMAP_SHA256 = "9e041f7fc76198d18a801bbcfb73c8ba514f532b2aab1e9907beca4aa1e4c5e4"
REQUIRED_LABELS = (
    "skip", "navigation", "home_label", "version_label", "language_label", "image_alt",
    "guides", "read_guide", "breadcrumb", "home", "whats_new", "screenshots", "bots", "faq",
    "resources", "privacy", "support", "changelog_label", "changelog",
)


def active_languages(languages):
    return [lang for lang, config in languages.items() if config["enabled"]]


def default_language(languages):
    return next(lang for lang, config in languages.items() if config["default"])


def page_path(route, lang, languages):
    return languages[lang]["prefix"].rstrip("/") + route


def flag_paths(languages):
    return {config["flag"]["src"] for config in languages.values() if "flag" in config}


def validate_languages(languages):
    if not isinstance(languages, dict) or not languages:
        raise ValueError("Expected a nonempty language configuration")
    for lang, config in languages.items():
        if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", lang) or lang in {"x-default", "type"} or not isinstance(config, dict):
            raise ValueError(f"Invalid language identifier: {lang}")
        for field in ("default", "enabled"):
            if type(config.get(field)) is not bool:
                raise ValueError(f"Missing or invalid {field} for {lang}")
        for field in ("prefix", "native_name", "short_label", "html_lang", "hreflang", "og_locale",
                      "date_locale", "social_image"):
            if not isinstance(config.get(field), str) or not config[field].strip():
                raise ValueError(f"Missing or invalid {field} for {lang}")
        prefix = config["prefix"]
        if prefix != "/" and (not re.fullmatch(r"/[a-z0-9-]+/", prefix) or
                              prefix in {"/articles/", "/assets/", "/docs/", "/scripts/"}):
            raise ValueError(f"Invalid URL prefix for {lang}: {prefix}")
        if config["hreflang"].lower() == "x-default":
            raise ValueError(f"Reserved hreflang for {lang}")
        for field in ("html_lang", "hreflang", "date_locale"):
            if not re.fullmatch(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", config[field]):
                raise ValueError(f"Invalid {field} for {lang}")
        if not re.fullmatch(r"[A-Za-z0-9]+(?:_[A-Za-z0-9]+)+", config["og_locale"]):
            raise ValueError(f"Invalid Open Graph locale for {lang}")
        if not config["social_image"].startswith("assets/"):
            raise ValueError(f"Invalid social image for {lang}")
        if "flag" in config:
            flag = config["flag"]
            if (not isinstance(flag, dict) or not isinstance(flag.get("src"), str) or
                    not re.fullmatch(r"/flag_[a-z0-9-]+\.png", flag["src"]) or
                    any(type(flag.get(field)) is not int or flag[field] <= 0 for field in ("width", "height"))):
                raise ValueError(f"Invalid selector flag for {lang}")
    defaults = [config for config in languages.values() if config["default"]]
    if len(defaults) != 1 or not defaults[0]["enabled"] or defaults[0]["prefix"] != "/":
        raise ValueError("Expected one enabled default language with root URL prefix")
    for field in ("prefix", "html_lang", "hreflang", "og_locale"):
        values = [config[field].casefold() for config in languages.values()]
        if len(set(values)) != len(values):
            raise ValueError(f"Duplicate language {field}")


def validate_translations(values, languages, context):
    if not isinstance(values, dict):
        raise ValueError(f"Invalid translations for {context}")
    for lang, value in values.items():
        if lang not in languages:
            raise ValueError(f"Undeclared language {lang} for {context}")
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid translation for {context} ({lang})")
    for lang in active_languages(languages):
        if lang not in values:
            raise ValueError(f"Missing translation for {context} ({lang})")


def validate_labels(labels, languages):
    for key in REQUIRED_LABELS:
        if key not in labels:
            raise ValueError(f"Missing shared label: {key}")
    for key, values in labels.items():
        validate_translations(values, languages, key)


def output_name(url):
    return (url + "index.html" if url.endswith("/") else url).lstrip("/")


def marker(name, source=None):
    if name == "sitemap.xml":
        return "<!-- Generated from _site_src/pages.json. Edit source and rebuild. -->"
    source = source or name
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


def validate_routes(pages, languages):
    destinations = set()
    for route, translations in pages.items():
        if route in ("/index.html", "/articles/index.html") or any(
            route.startswith(config["prefix"]) for config in languages.values() if config["prefix"] != "/"
        ):
            raise ValueError(f"Reserved default-language route: {route}")
        if route not in ("/", GUIDES_ROUTE) and not re.fullmatch(r"/(?:articles/)?[a-z0-9-]+\.html", route):
            raise ValueError(f"Invalid default-language route: {route}")
        page_type = translations.get("type", "website")
        if page_type not in ("website", "article") or (
            page_type == "article" and (route in ("/", GUIDES_ROUTE) or
                                        (route.startswith(GUIDES_ROUTE) and GUIDES_ROUTE not in pages))
        ):
            raise ValueError(f"Invalid page type for {route}: {page_type}")
        fields = ("title", "description")
        if page_type == "article" and route.startswith(GUIDES_ROUTE):
            fields += ("card_title", "card_summary")
        unknown = set(translations) - set(languages) - {"type"}
        if unknown:
            raise ValueError(f"Undeclared language for {route}: {sorted(unknown)}")
        for lang in languages:
            name = output_name(page_path(route, lang, languages)).casefold()
            if name in destinations:
                raise ValueError(f"Output collision: {name}")
            destinations.add(name)
            metadata = translations.get(lang, {})
            if not isinstance(metadata, dict):
                raise ValueError(f"Invalid metadata for {route} ({lang})")
            for field in fields:
                value = metadata.get(field)
                if (languages[lang]["enabled"] or field in metadata) and (not isinstance(value, str) or not value.strip()):
                    raise ValueError(f"Missing {field} for {route} ({lang})")
            if "lastmod" in metadata:
                value = metadata["lastmod"]
                try:
                    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
                        raise ValueError
                    date.fromisoformat(value)
                except ValueError:
                    raise ValueError(f"Invalid lastmod for {route} ({lang}); expected YYYY-MM-DD") from None


def render_sitemap(pages, languages):
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', marker("sitemap.xml"),
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for route, translations in pages.items():
        for lang in active_languages(languages):
            url = escape(ORIGIN + page_path(route, lang, languages))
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

    def __init__(self, source, route, lang, routes, installer, languages, breadcrumbs=""):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [match.end() for match in re.finditer("\n", source)]
        self.route = route
        self.lang = lang
        self.routes = routes
        self.installer = installer
        self.languages = languages
        self.active = set(active_languages(languages))
        self.flags = flag_paths(languages)
        self.groups = defaultdict(set)
        self.group_parents = {}
        self.group_content = set()
        self.ids = defaultdict(set)
        self.breadcrumbs = breadcrumbs
        self.stack = []
        self.parts = []
        self.assets = set()
        self.feed(source)
        self.close()
        if self.stack:
            raise ValueError(f"Unclosed <{self.stack[-1][0]}> in source for {route}")
        for group, variants in self.groups.items():
            missing = self.active - variants
            if missing:
                raise ValueError(f"Missing editorial translation {group} in {route}: {sorted(missing)}")
            for code in self.active:
                if (group, code) not in self.group_content:
                    raise ValueError(f"Empty editorial translation {group} ({code}) in {route}")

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
            target = page_path(target, self.lang, self.languages)
        elif target not in self.flags and not target.startswith("/assets/"):
            raise ValueError(f"Unrecognized local URL in {self.route}: {value}")
        if selected and (target.startswith("/assets/") or target in self.flags):
            self.assets.add(unquote(target.lstrip("/")))
        return urlunsplit(("", "", target, url.query, url.fragment))

    def start(self, tag, pairs, self_closing=False):
        attrs = dict(pairs)
        if len(attrs) != len(pairs) or (self_closing and tag not in VOID_TAGS):
            raise ValueError(f"Unsupported <{tag}> in source for {self.route}")
        inherited = self.stack[-1][1] if self.stack else None
        language = attrs.pop("data-lang", inherited)
        group = attrs.pop("data-i18n", None)
        explicit = "data-lang" in dict(pairs)
        if explicit and (language not in self.languages or inherited not in (None, language)):
            raise ValueError(f"Invalid or conflicting data-lang in source for {self.route}")
        if explicit and inherited is None:
            if not group or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", group):
                raise ValueError(f"Missing or invalid data-i18n in source for {self.route}")
            if language in self.groups[group]:
                raise ValueError(f"Duplicate editorial translation {group} ({language}) in {self.route}")
            parent = self.stack[-1][2] if self.stack else None
            if self.group_parents.setdefault(group, parent) != parent:
                raise ValueError(f"Editorial group {group} must share a parent in {self.route}")
            self.groups[group].add(language)
        elif "data-i18n" in dict(pairs):
            raise ValueError(f"Unexpected data-i18n in source for {self.route}")
        selected = language in (None, self.lang)
        group = group or (self.stack[-1][3] if self.stack else None)
        if "id" in attrs:
            for code in self.languages if language is None else (language,):
                if attrs["id"] in self.ids[code]:
                    raise ValueError(f"Duplicate HTML id: {attrs['id']} ({code}) in {self.route}")
                self.ids[code].add(attrs["id"])
        for key in LOCALIZED_ATTRIBUTES:
            prefix = f"data-{key}-"
            values = {name[len(prefix):]: attrs.pop(name) for name in list(attrs) if name.startswith(prefix)}
            if not values:
                continue
            for code, value in values.items():
                if code not in self.languages or value is None or (not value.strip() and key != "alt"):
                    raise ValueError(f"Invalid localized {key} ({code}) in source for {self.route}")
                if key in ("width", "height") and not re.fullmatch(r"[1-9][0-9]*", value):
                    raise ValueError(f"Invalid localized {key} ({code}) in source for {self.route}")
                if key in ("href", "src"):
                    self.local_url(value, False)
            required = self.active if language is None else {language} & self.active
            if required - values.keys():
                raise ValueError(f"Incomplete localized {key} in source for {self.route}")
            attribute_language = language or self.lang
            if attribute_language in values:
                attrs[key] = values[attribute_language]
        if "data-windows-installer" in attrs:
            if tag != "a" or "href" in attrs:
                raise ValueError("Ambiguous Windows installer link")
            del attrs["data-windows-installer"]
            attrs["href"] = self.installer
        for name in attrs:
            if (name.startswith(LOCALIZATION_PREFIXES)
                    or (name.startswith("data-") and any(name.endswith("-" + code) for code in self.languages))):
                raise ValueError(f"Unsupported localization attribute: {name}")
        for key in ("href", "src"):
            if attrs.get(key):
                attrs[key] = self.local_url(attrs[key], selected)
        if group and tag == "img" and attrs.get("alt"):
            self.group_content.add((group, language))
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
            self.stack.append((tag, language, self.source_offset(), group))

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
        if data.strip() and self.stack and self.stack[-1][3]:
            self.group_content.add((self.stack[-1][3], self.stack[-1][1]))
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
        if self.stack and self.stack[-1][3] and unescape(value + ";").strip():
            self.group_content.add((self.stack[-1][3], self.stack[-1][1]))
        self.emit(value + (";" if self.source[end:end + 1] == ";" else ""))


def guide_cards(pages, lang, template, languages, labels):
    label = escape(labels["read_guide"][lang], quote=True)
    return "\n".join(
        template.substitute(
            url=page_path(route, lang, languages), title=escape(page[lang]["card_title"]),
            summary=escape(page[lang]["card_summary"]), label=label,
        ).strip()
        for route, page in pages.items()
        if route.startswith(GUIDES_ROUTE) and page.get("type") == "article"
    )


def guide_breadcrumbs(route, lang, metadata, languages, labels):
    label, home = labels["breadcrumb"][lang], labels["home"][lang]
    trail = [(home, page_path("/", lang, languages)), (labels["guides"][lang], page_path(GUIDES_ROUTE, lang, languages))]
    if route != GUIDES_ROUTE:
        trail.append((metadata["card_title"], page_path(route, lang, languages)))
    markup = [f'<nav class="breadcrumbs" aria-label="{escape(label, quote=True)}"><ol role="list">']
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


def language_links(route, lang, languages):
    links = []
    for code in active_languages(languages):
        config = languages[code]
        active = " active" if code == lang else ""
        current = ' aria-current="page"' if code == lang else ""
        content = escape(config["short_label"])
        if "flag" in config:
            flag = config["flag"]
            content = (f'<img alt="" decoding="async" height="{flag["height"]}" '
                       f'src="{flag["src"]}" width="{flag["width"]}"/>')
        links.append(f'<a aria-label="{escape(config["native_name"], quote=True)}" '
                     f'lang="{config["html_lang"]}" hreflang="{config["hreflang"]}" '
                     f'class="lang-btn{active}" href="{page_path(route, code, languages)}"{current}>{content}</a>')
    return "\n".join(links)


def render_page(route, lang, source, pages, templates, schema, installer, asset_versions, languages, labels):
    config = languages[lang]
    translated = {key: escape(values[lang], quote=True) for key, values in labels.items()}
    home = route == "/"
    page_type = pages[route].get("type", "website")
    metadata = pages[route][lang]
    hub = route == GUIDES_ROUTE
    breadcrumbs, breadcrumb_schema = "", None
    if hub or (route.startswith(GUIDES_ROUTE) and page_type == "article"):
        breadcrumbs, breadcrumb_schema = guide_breadcrumbs(route, lang, metadata, languages, labels)
    head = templates["header"].substitute(
        tag="nav" if home else "header", navigation_label=f' aria-label="{translated["navigation"]}"' if home else "",
        home_label=f' aria-label="{translated["home_label"]}"' if home else "", home=page_path("/", lang, languages),
        brand=('<span class="brand-mark">♠</span><span>SparringPoker</span><span class="brand-mark">♥</span>' if home
               else '<span class="brand-mark">♠</span> SparringPoker <span class="brand-mark">♥</span>'),
        version_label=translated["version_label"], changelog=page_path("/changelog.html", lang, languages),
        version_id=' id="version-badge"' if home else "", language_label=translated["language_label"],
        date_locale=config["date_locale"], whats_new=translated["whats_new"],
        guides=page_path(GUIDES_ROUTE, lang, languages), guides_label=translated["guides"],
        guides_current=' aria-current="page"' if hub else "", language_links=language_links(route, lang, languages),
    )
    footer = templates["footer"].substitute(**translated, resources_link=(
        f'<a href="/resources.html"><span>{translated["resources"]}</span></a>' if home else ""
    ))
    localized_body = Localize(source, route, lang, pages, installer, languages, breadcrumbs)
    body = "".join(localized_body.parts)
    if hub:
        if body.count(GUIDE_CARDS_SLOT) != 1:
            raise ValueError(f"Expected one guide cards slot in {route} ({lang})")
        body = body.replace(GUIDE_CARDS_SLOT, guide_cards(pages, lang, templates["guide-card"], languages, labels))
    localized_footer = Localize(footer, route, lang, pages, installer, languages)
    canonical = ORIGIN + page_path(route, lang, languages)
    social_image = f'{ORIGIN}/{config["social_image"]}'
    structured = None
    if home:
        structured = {**schema, "url": canonical, "downloadUrl": [*schema["downloadUrl"], installer]}
        structured["description"] = schema["description"][lang]
        structured["offers"] = {**schema["offers"], "description": schema["offers"]["description"][lang]}
    elif page_type == "article":
        headings = PageLinks(body).headings
        if len(headings) != 1 or not headings[0]:
            raise ValueError(f"Expected one nonempty H1 in {canonical}")
        structured = {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": headings[0],
            "description": metadata["description"],
            "inLanguage": config["html_lang"],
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
    alternates = [(languages[code]["hreflang"], ORIGIN + page_path(route, code, languages))
                  for code in active_languages(languages)]
    alternates.append(("x-default", ORIGIN + page_path(route, default_language(languages), languages)))
    return templates["page"].substitute(
        **fields, lang=config["html_lang"], canonical=canonical,
        alternates="\n".join(f'<link rel="alternate" hreflang="{code}" href="{url}">' for code, url in alternates),
        page_type=page_type, social_image=social_image, image_alt=translated["image_alt"],
        locale=config["og_locale"], alternate_locales="\n".join(
            f'<meta property="og:locale:alternate" content="{languages[code]["og_locale"]}">'
            for code in active_languages(languages) if code != lang), structured_data=structured_data,
        skip=translated["skip"], header=head, body=body, footer="".join(localized_footer.parts),
        generated=marker(output_name(page_path(route, lang, languages)), output_name(route)), **asset_versions,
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


def validate_site(documents, assets, pages, languages):
    active = active_languages(languages)
    expected = {page_path(route, lang, languages): (route, lang) for route in pages for lang in active}
    markup = {url: PageLinks(documents[output_name(url)].decode("utf-8")) for url in expected}
    seen = {"title": set(), "description": set()}
    for url, page in markup.items():
        route, lang = expected[url]
        if page.lang != languages[lang]["html_lang"] or len(page.headings) != 1 or not page.headings[0]:
            raise ValueError(f"Expected language {lang} and one H1 in {url}")
        for crawler in ("robots", "googlebot", "bingbot"):
            if any(set(re.split(r"[,\s]+", value.lower())) & {"noindex", "none"} for value in page.meta[crawler]):
                raise ValueError(f"Sitemap page is marked non-indexable: {url}")
        canonical = ORIGIN + url
        head_links = [(attrs, link) for tag, attrs, link in page.links if tag == "link"]
        if [link for attrs, link in head_links if attrs.get("rel") == "canonical"] != [canonical]:
            raise ValueError(f"Incorrect canonical in {url}")
        alternatives = [(attrs.get("hreflang"), link) for attrs, link in head_links if attrs.get("rel") == "alternate"]
        target_alternates = [(languages[code]["hreflang"], ORIGIN + page_path(route, code, languages)) for code in active]
        target_alternates.append(("x-default", ORIGIN + page_path(route, default_language(languages), languages)))
        if Counter(alternatives) != Counter(target_alternates):
            raise ValueError(f"Incorrect language alternates in {url}")
        alternate_locales = [languages[code]["og_locale"] for code in active if code != lang]
        if (page.meta["og:locale"] != [languages[lang]["og_locale"]] or
                Counter(page.meta["og:locale:alternate"]) != Counter(alternate_locales)):
            raise ValueError(f"Incorrect Open Graph locales in {url}")
        choices = [(attrs.get("lang"), attrs.get("hreflang"), link, attrs.get("aria-current"))
                   for tag, attrs, link in page.links if tag == "a" and "lang-btn" in attrs.get("class", "").split()]
        expected_choices = [(languages[code]["html_lang"], languages[code]["hreflang"],
                             page_path(route, code, languages), "page" if code == lang else None) for code in active]
        if choices != expected_choices:
            raise ValueError(f"Incorrect language selector in {url}")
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
                if tag == "a" and (target_lang or languages[lang]["hreflang"]) != languages[expected[destination][1]]["hreflang"]:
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
    languages = read_json(read("_site_src/languages.json"))
    validate_languages(languages)
    labels = read_json(read("_site_src/labels.json"))
    validate_labels(labels, languages)
    pages = read_json(read("_site_src/pages.json"))
    validate_routes(pages, languages)
    version = read("assets/version.json")
    installer = install_url(read_json(version))
    schema = read_json(read("_site_src/pages/software-application.json"))
    validate_translations(schema["description"], languages, "SoftwareApplication description")
    validate_translations(schema["offers"]["description"], languages, "Offer description")
    templates = {name: Template(read(f"_site_src/templates/{name}.html").decode("utf-8"))
                 for name in ("page", "header", "footer", "guide-card")}
    css = read("assets/site.css")
    js = read("assets/site.js")
    asset_versions = {"styles_version": sha256(css).hexdigest()[:12], "script_version": sha256(js).hexdigest()[:12]}
    active = active_languages(languages)
    assets = {"assets/mobile.css"}
    for lang in active:
        config = languages[lang]
        assets.add(config["social_image"])
        if "flag" in config:
            assets.add(config["flag"]["src"].lstrip("/"))
    for route in pages:
        source = read("_site_src/pages/" + output_name(route)).decode("utf-8")
        for lang in active:
            document, used = render_page(route, lang, source, pages, templates, schema, installer, asset_versions, languages, labels)
            outputs[output_name(page_path(route, lang, languages))] = document.encode("utf-8")
            assets.update(used)
    for name in sorted(assets):
        path = (root / name).resolve()
        asset_root = (root.resolve() / "assets")
        flags = {root.resolve() / flag.lstrip("/") for flag in flag_paths(languages)}
        if (asset_root not in path.parents and path not in flags) or path.suffix.lower() not in {
            ".css", ".png", ".jpg", ".jpeg", ".webp", ".svg", ".ico",
        }:
            raise ValueError(f"Unsafe preview asset: {name}")
        outputs[name] = read(name)
    outputs.update({"assets/version.json": version, "assets/site.js": js, "assets/site.css": css})
    validate_site(outputs, {name for name in outputs if not name.endswith(".html")}, pages, languages)
    outputs["sitemap.xml"] = render_sitemap(pages, languages)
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
    candidates = []
    for directory, folders, files in os.walk(root):
        folder = Path(directory)
        folders[:] = [name for name in folders if not name.startswith(("_", ".")) and
                      name not in {"assets", "docs", "scripts"} and not is_link(folder / name)]
        candidates.extend(folder / name for name in files if name.endswith(".html"))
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
            if not any(line in normalized(before).splitlines()[:3] for line in data.splitlines()[:3]
                       if line.startswith(b"<!-- Generated from _site_src/")):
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
