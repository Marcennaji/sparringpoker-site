"""Build or check the four-page B3.1 preview outside the checkout."""

import argparse
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import stat
from string import Template
import sys
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://sparringpoker.com"
PILOT = ("/", "/articles/how-to-practice-poker-offline.html")
LANGUAGES = ("en", "fr")
VOID_TAGS = set("area base br col embed hr img input link meta param source track wbr".split())
LOCALIZED_ATTRIBUTES = ("src", "href", "alt", "aria-label")
LOCALIZATION_PREFIXES = ("data-lang", "data-srcset-") + tuple(f"data-{name}-" for name in LOCALIZED_ATTRIBUTES)
ASSET_FLAGS = {"/flag_en.png", "/flag_fr.png"}
LABELS = {
    "en": ("Skip to content", "Main navigation", "SparringPoker home", "Latest version", "Language",
           "SparringPoker offline Texas Hold’em training table"),
    "fr": ("Aller au contenu", "Navigation principale", "Accueil de SparringPoker", "Dernière version", "Langue",
           "Table d’entraînement au Texas Hold’em hors ligne de SparringPoker"),
}
SCHEMA_DESCRIPTION_FR = (
    "Entraînement au Texas Hold’em hors ligne sur Android et Windows contre des adversaires aux règles "
    "calibrées statistiquement et au comportement adaptatif, avec lecture des adversaires, replay des mains, "
    "statistiques, coaching personnalisé et suivi de progression."
)


def page_path(route, lang):
    return route if lang == "en" else "/fr" + route


def output_name(url):
    return (url + "index.html" if url.endswith("/") else url).lstrip("/")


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
        if route != "/" and not re.fullmatch(r"/(?:[a-z0-9-]+/)*[a-z0-9-]+\.html", route):
            raise ValueError(f"Invalid English route: {route}")
        if route == "/index.html" or route.startswith("/fr/"):
            raise ValueError(f"Reserved English route: {route}")
        for lang in LANGUAGES:
            name = output_name(page_path(route, lang)).casefold()
            if name in destinations:
                raise ValueError(f"Output collision: {name}")
            destinations.add(name)
            for field in ("title", "description"):
                if not isinstance(translations[lang][field], str) or not translations[lang][field].strip():
                    raise ValueError(f"Missing {field} for {route} ({lang})")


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

    def __init__(self, source, route, lang, routes, installer):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [match.end() for match in re.finditer("\n", source)]
        self.route = route
        self.lang = lang
        self.routes = routes
        self.installer = installer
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


def render_page(route, lang, source, pages, templates, schema, installer):
    skip, navigation, home_label, version_label, language_label, image_alt = LABELS[lang]
    home = route == "/"
    head = templates["header"].substitute(
        tag="nav" if home else "header", navigation_label=f' aria-label="{navigation}"' if home else "",
        home_label=f' aria-label="{home_label}"' if home else "", home=page_path("/", lang),
        brand=('<span class="brand-mark">♠</span><span>SparringPoker</span><span class="brand-mark">♥</span>' if home
               else '<span class="brand-mark">♠</span> SparringPoker <span class="brand-mark">♥</span>'),
        version_label=version_label, changelog=page_path("/changelog.html", lang),
        version_id=' id="version-badge"' if home else "", language_label=language_label,
        en_path=route, fr_path=page_path(route, "fr"), en_active=" active" if lang == "en" else "",
        fr_active=" active" if lang == "fr" else "", en_current=' aria-current="page"' if lang == "en" else "",
        fr_current=' aria-current="page"' if lang == "fr" else "",
    )
    footer = templates["footer"].substitute(resources=(
        '<a href="/resources.html"><span data-lang="en">Poker resources</span>'
        '<span data-lang="fr">Ressources poker</span></a>' if home else ""
    ))
    body = Localize(source, route, lang, pages, installer)
    localized_footer = Localize(footer, route, lang, pages, installer)
    canonical = ORIGIN + page_path(route, lang)
    structured = ""
    if home:
        app = {**schema, "url": canonical, "downloadUrl": [*schema["downloadUrl"], installer]}
        if lang == "fr":
            app["description"] = SCHEMA_DESCRIPTION_FR
        structured = '<script type="application/ld+json">' + json.dumps(app, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    fields = {key: escape(value, quote=True) for key, value in pages[route][lang].items()}
    return templates["page"].substitute(
        **fields, lang=lang, canonical=canonical, english=ORIGIN + route, french=ORIGIN + page_path(route, "fr"),
        image_alt=escape(image_alt, quote=True), locale="en_US" if lang == "en" else "fr_FR",
        alternate_locale="fr_FR" if lang == "en" else "en_US", structured_data=structured,
        skip=skip, header=head, body="".join(body.parts), footer="".join(localized_footer.parts),
    ), body.assets | localized_footer.assets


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
                 for name in ("page", "header", "footer")}
    assets = {"assets/site.css", "assets/mobile.css", "assets/images/social-preview.jpg", "flag_en.png", "flag_fr.png"}
    for route in PILOT:
        source = read("_site_src/pages/" + output_name(route)).decode("utf-8")
        for lang in LANGUAGES:
            document, used = render_page(route, lang, source, pages, templates, schema, installer)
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
    outputs["assets/version.json"] = version
    outputs["assets/site.js"] = read("_site_src/preview/site.js")
    outputs[".pilot-inputs.json"] = (json.dumps(inputs, sort_keys=True, indent=2) + "\n").encode("utf-8")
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True, help="preview directory outside the checkout")
    parser.add_argument("--check", action="store_true", help="compare expected files without writing")
    args = parser.parse_args(argv)
    try:
        destination = preview_root(args.output_dir.expanduser(), ROOT)
        outputs = build_files(ROOT)
        if args.check:
            mismatches = check_preview(destination, outputs)
            if mismatches:
                print("Missing or stale preview files: " + ", ".join(mismatches), file=sys.stderr)
                return 1
            print("Preview is current.")
        else:
            write_preview(destination, outputs)
            print(f"Built four pilot pages in {destination}")
    except (OSError, RuntimeError, KeyError, TypeError, ValueError) as error:
        print(f"Pilot build failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
