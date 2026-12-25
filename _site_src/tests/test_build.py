from collections import Counter, defaultdict
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

import build


# Reviewed bilingual release before L1 internationalization.
L1_BASELINE = "559e97af07750c9212f4746ada5c65c45a920dc0"
LANGUAGES = build.read_json((build.ROOT / "_site_src/languages.json").read_bytes())


# Owner-approved free-mode composition corrections to the immutable L1 baseline.
FREE_MODE_OPPONENTS_EN = "calibrated tight-aggressive opponents with varying degrees of hand selectivity"
FREE_MODE_OPPONENTS_FR = ("adversaires calibrés de style tight-aggressive, plus ou moins sélectifs "
                          "dans le choix de leurs mains")
FREE_MODE_COPY = {
    "index.html": (("Calibrated Tight Aggressive opponents", FREE_MODE_OPPONENTS_EN.capitalize()),),
    "fr/index.html": (("Adversaires Tight Aggressive calibrés", FREE_MODE_OPPONENTS_FR.capitalize()),),
    "faq.html": (("against calibrated Tight Aggressive opponents", f"against {FREE_MODE_OPPONENTS_EN}"),),
    "fr/faq.html": (("face à des bots Tight Aggressive calibrés", f"face à des {FREE_MODE_OPPONENTS_FR}"),),
    "bots.html": (
        ("After the trial, the Tight opponent remains available in the free version",
         f"After the trial, the free version offers {FREE_MODE_OPPONENTS_EN}"),
        ("against Tight opponents", f"against {FREE_MODE_OPPONENTS_EN}"),
    ),
    "fr/bots.html": (
        ("Ensuite, le profil Tight reste accessible en jeu gratuit.",
         f"Ensuite, en mode gratuit, vous affrontez des {FREE_MODE_OPPONENTS_FR}."),
        ("face à des bots Tight", f"face à des {FREE_MODE_OPPONENTS_FR}"),
    ),
    "articles/how-to-practice-poker-offline.html": (
        ("against calibrated Tight opponents", f"against {FREE_MODE_OPPONENTS_EN}"),
    ),
    "fr/articles/how-to-practice-poker-offline.html": (
        ("face à des bots Tight calibrés", f"face à des {FREE_MODE_OPPONENTS_FR}"),
    ),
    "articles/poker-player-types.html": (("against Tight opponents", f"against {FREE_MODE_OPPONENTS_EN}"),),
    "fr/articles/poker-player-types.html": (
        ("face à des adversaires de type Tight", f"face à des {FREE_MODE_OPPONENTS_FR}"),
    ),
    "articles/poker-hand-analysis.html": (("against Tight opponents", f"against {FREE_MODE_OPPONENTS_EN}"),),
    "fr/articles/poker-hand-analysis.html": (
        ("face à des adversaires de type Tight", f"face à des {FREE_MODE_OPPONENTS_FR}"),
    ),
    "articles/poker-statistics-vpip-pfr-leaks.html": (
        ("against Tight opponents", f"against {FREE_MODE_OPPONENTS_EN}"),
    ),
    "fr/articles/poker-statistics-vpip-pfr-leaks.html": (
        ("face à des adversaires de type Tight", f"face à des {FREE_MODE_OPPONENTS_FR}"),
    ),
}


# Owner-approved version-independent editorial wording. Full elements identify
# each passage unambiguously, including labels that occur elsewhere as plain text.
VERSION_INDEPENDENT_COPY = {
    "index.html": (
        ('<p>Version 1.7 connects realistic practice with opponent reading, decision review and progress over time.</p>',
         '<p>SparringPoker connects realistic practice with opponent reading, decision review and progress over time.</p>'),
        ('<div class="section-kicker">New in 1.7 · Progress Tracking</div>',
         '<div class="section-kicker">Progress Tracking</div>'),
        ('<div class="section-kicker">New in 1.7 · Opponent Reading</div>',
         '<div class="section-kicker">Opponent Reading</div>'),
    ),
    "fr/index.html": (
        ('<div class="section-kicker">Nouveau dans la 1.7 · Suivi des progrès</div>',
         '<div class="section-kicker">Suivi des progrès</div>'),
        ('<div class="section-kicker">Nouveau dans la 1.7 · Lecture des adversaires</div>',
         '<div class="section-kicker">Lecture des adversaires</div>'),
    ),
    "screenshots.html": (
        ('<div class="page-kicker">Inside SparringPoker 1.7</div>',
         '<div class="page-kicker">Inside SparringPoker</div>'),
    ),
    "fr/screenshots.html": (
        ('<div class="page-kicker">Dans SparringPoker 1.7</div>',
         '<div class="page-kicker">Dans SparringPoker</div>'),
    ),
}


# Owner-approved French guide screenshot substitutions. Each entry identifies
# one figure, its original dimensions and the dimensions of the French capture.
FRENCH_SCREENSHOT_COPY = {
    "fr/articles/how-to-practice-poker-offline.html": (
        ("tablette/tablet opponent reading.png", (2560, 1600), (1587, 891)),
        ("tablette/tablet replay screen.png", (2560, 1600), (1593, 896)),
        ("tablette/tablet how to improve detailed.png", (1084, 807), (1103, 825)),
    ),
    "fr/articles/poker-player-types.html": (
        ("tablette/tablet opponent reading.png", (2560, 1600), (1587, 891)),
        ("smartphone/smartphone bots stats.jpg", (2400, 1080), (1157, 383)),
    ),
    "fr/articles/poker-hand-analysis.html": (
        ("tablette/tablet replay screen.png", (2560, 1600), (1593, 896)),
        ("tablette/tablet how to improve detailed.png", (1084, 807), (1103, 825)),
    ),
    "fr/articles/poker-statistics-vpip-pfr-leaks.html": (
        ("tablette/tablet human statistics.png", None, (2560, 1600)),
        ("tablette/tablet how to improve.png", (1093, 564), (1206, 653)),
        ("tablette/tablet how to improve detailed.png", (1084, 807), (1103, 825)),
    ),
}


# Approved visible headlines and short guide titles, independent of generator output.
ARTICLE_COPY = {
    "articles/how-to-practice-poker-offline.html": {
        "en": ("How to practice poker offline without risking real money", "How to practice poker offline"),
        "fr": ("Comment s’entraîner au poker hors ligne sans risquer d’argent réel",
               "Comment s’entraîner au poker hors ligne"),
        "es": ("Cómo practicar póker sin conexión y sin arriesgar dinero real",
               "Cómo practicar póker sin conexión"),
    },
    "articles/poker-player-types.html": {
        "en": ("Poker player types: how to identify your opponents and adapt your strategy",
               "Learn to read your poker opponents"),
        "fr": ("Les différents profils de joueurs au poker : comment les reconnaître et adapter son jeu",
               "Apprendre à lire ses adversaires"),
        "es": ("Tipos de jugadores de póker: cómo identificar a tus rivales y adaptar tu estrategia",
               "Aprende a leer a tus rivales"),
    },
    "articles/poker-statistics-vpip-pfr-leaks.html": {
        "en": ("Poker statistics explained: VPIP, PFR and how to find leaks", "Understanding your poker statistics"),
        "fr": ("Statistiques de poker : comprendre le VPIP, le PFR et identifier ses points faibles",
               "Comprendre ses statistiques de poker"),
        "es": ("Estadísticas de póker: VPIP, PFR y cómo detectar puntos débiles (leaks)",
               "Comprende tus estadísticas de póker"),
    },
    "articles/poker-hand-analysis.html": {
        "en": ("How to review your own poker hands and improve your decisions", "Learn to review your poker hands"),
        "fr": ("Comment analyser ses mains de poker pour améliorer ses décisions", "Apprendre à analyser ses mains"),
        "es": ("Cómo analizar tus propias manos de póker y mejorar tus decisiones",
               "Aprende a revisar tus manos de póker"),
    },
}


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = defaultdict(list)
        self.text = []
        self.feed(source.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags[tag].append(dict(attrs))

    def handle_data(self, data):
        self.text.append(data)


class LocalizationTests(unittest.TestCase):
    # These small fixtures deliberately exercise bilingual fragments.
    BILINGUAL = {**LANGUAGES, "es": {**LANGUAGES["es"], "enabled": False}}

    def localize(self, source, lang="fr", languages=BILINGUAL):
        result = build.Localize(source, "/", lang, {"/", "/faq.html"}, "https://example.com/installer.exe", languages)
        return "".join(result.parts)

    def test_nested_markup_and_entities_are_preserved(self):
        source = ("<section>Shared&nbsp;&#x2660; &amp;<div data-i18n='intro' data-lang='en'><em>English</em></div>"
                  '<div data-i18n="intro" data-lang="fr"><p data-lang="fr">Déjà &eacute;<b> vu</b></p>'
                  "<span>  Deux espaces </span></div><!-- note --></section>")
        self.assertEqual(self.localize(source),
                         "<section>Shared&nbsp;&#x2660; &amp;<div><p>Déjà &eacute;<b> vu</b></p>"
                         "<span>  Deux espaces </span></div><!-- note --></section>")
        self.assertIn("<div><em>English</em></div>", self.localize(source, "en"))
        self.assertNotIn("data-i18n", self.localize(source))

    def test_attributes_and_fragment_destinations(self):
        source = ('<a href="/faq.html?q=1&amp;x=2#existing" target="_blank" '
                  'data-aria-label-en="Help" data-aria-label-fr="Aide">'
                  '<img data-src-en="/assets/en.png" data-src-fr="/assets/fr.png" '
                  'data-alt-en="Example" data-alt-fr="Exemple" width="100"/></a>'
                  '<a href="#section" id="keep">In page</a>')
        output = self.localize(source)
        self.assertIn('href="/fr/faq.html?q=1&amp;x=2#existing"', output)
        self.assertIn('target="_blank" aria-label="Aide"', output)
        self.assertIn('width="100" src="/assets/fr.png" alt="Exemple"', output)
        self.assertIn('<a href="#section" id="keep">', output)

    def test_rejects_ambiguous_or_unsupported_markup_in_both_languages(self):
        for source in ('<p data-i18n="x" data-lang="unknown">Unknown</p>',
                       '<div data-i18n="x" data-lang="en"><i data-lang="fr"></i></div>',
                       '<img data-alt-en="No counterpart">', '<img data-srcset-en="unsupported">', '<img data-alt-unknown="Otra">',
                       '<img data-width-en="100">', '<img data-height-fr="100">',
                       '<p data-alt-en="One" data-alt-en="Two"></p>', '<div><em></div>',
                       '<!DOCTYPE html>', '<a data-windows-installer href="#different">Download</a>'):
            with self.subTest(source=source), self.assertRaises(ValueError):
                self.localize(source)

    def test_editorial_groups_require_complete_unique_variants(self):
        en = '<p data-i18n="intro" data-lang="en">English</p>'
        fr = '<p data-i18n="intro" data-lang="fr">French</p>'
        for source, error in (
            (en, "Missing editorial translation"),
            (en + fr + en, "Duplicate editorial translation"),
            (en + '<p data-lang="fr">French</p>', "Missing or invalid data-i18n"),
            (en + fr.replace("French", " "), "Empty editorial translation"),
            (en + '<div>' + fr + '</div>', "must share a parent"),
            (en + fr + '<p data-i18n="unscoped">Shared</p>', "Unexpected data-i18n"),
        ):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, error):
                self.localize(source)
        images = ('<img data-i18n="image" data-lang="en" src="/assets/en.png" data-alt-en="Photo"/>'
                  '<img data-i18n="image" data-lang="fr" src="/assets/fr.png" data-alt-fr="Image"/>')
        self.assertEqual(self.localize(images), '<img src="/assets/fr.png" alt="Image"/>')

    def test_inactive_editorial_variants_are_optional_but_validated(self):
        languages = {**self.BILINGUAL, "draft": {**LANGUAGES["fr"], "enabled": False}}
        complete = ('<p data-i18n="intro" data-lang="en">English</p>'
                    '<p data-i18n="intro" data-lang="fr">French</p>')
        draft = '<p data-i18n="intro" data-lang="draft"></p>'
        self.assertEqual(self.localize(complete + draft, languages=languages), '<p>French</p>')
        for source, error in (
            (draft + draft, "Duplicate editorial translation"),
            ('<p data-lang="draft">Draft</p>', "Missing or invalid data-i18n"),
            ('<p data-i18n="intro" data-lang="draft"><b></p>', "Unmatched"),
            ('<p data-i18n="intro" data-lang="draft"><a href="/missing.html">Draft</a></p>',
             "Unrecognized local URL"),
            ('<p data-i18n="intro" data-lang="draft"><span id="x"></span><span id="x"></span></p>',
             "Duplicate HTML id"),
            ('<img data-alt-en="Photo" data-alt-fr="Photo" data-alt-unknown="Photo"/>', "Invalid localized alt"),
            ('<img data-width-draft="bad"/>', "Invalid localized width"),
        ):
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, error):
                self.localize(complete + source, languages=languages)
        with self.assertRaisesRegex(ValueError, "Missing editorial translation"):
            self.localize(complete, languages={**languages, "draft": {"enabled": True}})


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outputs = build.build_files(build.ROOT)

    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name).resolve()

    def test_build_is_deterministic_and_emits_all_thirty_nine_pages(self):
        self.assertEqual(self.outputs, build.build_files(build.ROOT))
        html = {name for name in self.outputs if name.endswith(".html")}
        expected = {"index.html", "bots.html", "screenshots.html", "faq.html", "changelog.html",
                    "privacy.html", "resources.html", "support.html", "articles/index.html", *ARTICLE_COPY}
        self.assertEqual(html, expected | {"fr/" + name for name in expected} | {"es/" + name for name in expected})

    def test_bilingual_editorial_content_and_metadata_match_l1_baseline(self):
        # Compare with committed public HTML, independently of the current source manifest.
        available = subprocess.run(["git", "cat-file", "-e", f"{L1_BASELINE}^{{commit}}"],
                                   cwd=build.ROOT, capture_output=True)
        self.assertEqual(available.returncode, 0,
                         f"L1 baseline {L1_BASELINE} is unavailable. Use a checkout with that commit; "
                         "the regression check requires the historical public HTML.")
        pages = ("index.html", "bots.html", "screenshots.html", "faq.html", "changelog.html",
                 "privacy.html", "resources.html", "support.html", "articles/index.html", *ARTICLE_COPY)
        metadata_fields = ("description", "og:title", "og:description", "og:url", "og:type",
                           "og:locale", "og:image", "og:image:alt", "og:image:width", "og:image:height",
                           "twitter:title", "twitter:description", "twitter:image", "twitter:card")
        for prefix in ("", "fr/"):
            for page in pages:
                name = prefix + page
                with self.subTest(page=name):
                    baseline = subprocess.check_output(
                        ["git", "show", f"{L1_BASELINE}:{name}"], cwd=build.ROOT,
                    )
                    current = self.outputs[name]
                    for tag in (b"main", b"title"):
                        pattern = rb"<" + tag + rb"\b[^>]*>.*?</" + tag + rb">"
                        before = re.findall(pattern, build.normalized(baseline), re.DOTALL)
                        after = re.findall(pattern, current, re.DOTALL)
                        self.assertEqual(len(before), 1)
                        self.assertEqual(len(after), 1)
                        expected = before[0].decode("utf-8")
                        actual = after[0].decode("utf-8")
                        if tag == b"main":
                            if page == "changelog.html":
                                # The approved release precedes the historical L1 entries.
                                release = re.search(
                                    r'<div class="release">\s*<div class="release-header">\s*'
                                    r'<span class="release-version">v1\.8\.0</span>\s*'
                                    r'<time class="release-date" datetime="2026-12-25">2026-12-25</time>\s*'
                                    r'</div>\s*<ul>(.*?)</ul>\s*</div>\s*', actual, re.DOTALL)
                                self.assertIsNotNone(release)
                                self.assertEqual(release[1].count("<li>"), 9)
                                actual = actual[:release.start()] + actual[release.end():]
                            for old, new in (*FREE_MODE_COPY.get(name, ()), *VERSION_INDEPENDENT_COPY.get(name, ())):
                                with self.subTest(approved_replacement=old):
                                    self.assertEqual(expected.count(old), 1)
                                    self.assertEqual(actual.count(new), 1)
                                    expected = expected.replace(old, new, 1)
                            for filename, old_dims, new_dims in FRENCH_SCREENSHOT_COPY.get(name, ()):
                                with self.subTest(screenshot=filename):
                                    old_path = "/assets/images/screenshots/" + filename
                                    stem, extension = old_path.rsplit(".", 1)
                                    new_path = stem + "-fr." + extension
                                    figures = [figure for figure in re.findall(r"<figure\b.*?</figure>", expected, re.DOTALL)
                                               if old_path in figure]
                                    self.assertEqual(len(figures), 1)
                                    figure = figures[0]
                                    self.assertEqual(figure.count(old_path), 3)
                                    replacement = figure.replace(old_path, new_path)
                                    if old_dims is None:
                                        image, = re.findall(r"<img\b[^>]*?/>", replacement)
                                        self.assertNotRegex(image, r'\b(?:width|height)="')
                                        width, height = new_dims
                                        self.assertEqual(image.count(' alt="'), 1)
                                        new_image = image.replace(' alt="', f' width="{width}" height="{height}" alt="', 1)
                                        replacement = replacement.replace(image, new_image, 1)
                                    else:
                                        for attribute, old_dim, new_dim in zip(("width", "height"), old_dims, new_dims):
                                            old_field = f'{attribute}="{old_dim}"'
                                            self.assertEqual(replacement.count(old_field), 1)
                                            replacement = replacement.replace(old_field, f'{attribute}="{new_dim}"', 1)
                                    self.assertEqual(actual.count(replacement), 1)
                                    expected = expected.replace(figure, replacement, 1)
                        self.assertEqual(actual, expected)
                    before_doc = Document(baseline)
                    after_doc = Document(current)
                    for field in metadata_fields:
                        with self.subTest(field=field):
                            before = [attrs["content"] for attrs in before_doc.tags["meta"]
                                      if attrs.get("name", attrs.get("property")) == field]
                            after = [attrs["content"] for attrs in after_doc.tags["meta"]
                                     if attrs.get("name", attrs.get("property")) == field]
                            self.assertEqual(len(before), 1)
                            self.assertEqual(after, before)
                    self.assertEqual(self.schemas(current), self.schemas(baseline))

    def test_spanish_draft_homepage_faq_and_metadata_are_complete(self):
        # Validate the translated homepage and FAQ under active-language rules.
        # L1.5b uses the authentic localized screenshot references.
        self.assertTrue(LANGUAGES["es"]["enabled"])
        languages = LANGUAGES
        pages = build.read_json((build.ROOT / "_site_src/pages.json").read_bytes())
        labels = build.read_json((build.ROOT / "_site_src/labels.json").read_bytes())
        schema = build.read_json((build.ROOT / "_site_src/pages/software-application.json").read_bytes())
        release = build.read_json((build.ROOT / "assets/version.json").read_bytes())
        build.validate_languages(languages)
        build.validate_routes(pages, languages)
        build.validate_labels(labels, languages)
        build.validate_translations(schema["description"], languages, "SoftwareApplication description")
        build.validate_translations(schema["offers"]["description"], languages, "Offer description")
        templates = {name: build.Template((build.ROOT / f"_site_src/templates/{name}.html").read_text(encoding="utf-8"))
                     for name in ("page", "header", "footer", "guide-card")}
        versions = {"styles_version": "fixture", "mobile_styles_version": "fixture", "script_version": "fixture"}

        for route, heading in (("/", "Entrena tu juego de póker sin conexión"),
                               ("/faq.html", "Preguntas frecuentes sobre SparringPoker")):
            with self.subTest(route=route):
                name = build.output_name(route)
                source = (build.ROOT / "_site_src/pages" / name).read_text(encoding="utf-8")
                rendered, _ = build.render_page(route, "es", source, pages, templates, schema,
                                                build.install_url(release), versions, languages, labels)
                page = build.PageLinks(rendered)
                self.assertEqual(page.lang, "es")
                self.assertEqual(page.headings, [heading])
                self.assertEqual(page.titles, [pages[route]["es"]["title"]])
                self.assertEqual(page.meta["description"], [pages[route]["es"]["description"]])
                self.assertEqual(page.ids, build.PageLinks(self.outputs[name].decode("utf-8")).ids)
                self.assertNotIn("data-i18n", rendered)
                self.assertNotIn("data-lang=", rendered)
                self.assertNotIn("Download for free", rendered)
                body = re.search(r"<main\b.*?</main>", rendered, re.DOTALL)[0]
                original = re.search(rb"<main\b.*?</main>", self.outputs[name], re.DOTALL)[0]
                spanish_links = {a["href"] for a in Document(body.encode("utf-8")).tags["a"]}
                for anchor in Document(original).tags["a"]:
                    href = anchor["href"]
                    if href.startswith("/") and not href.startswith("/assets/"):
                        self.assertIn("/es" + href, spanish_links)
                    elif not href.startswith("/assets/"):
                        self.assertIn(href, spanish_links)
                self.assertIn("6,49\xa0€", unescape(body))
                self.assertIn("sin límite de manos", body)
                self.assertIn("sin suscripción", body)
                self.assertIn("mesas de seis jugadores", body)
                self.assertIn("rivales calibrados de estilo tight-aggressive, con distintos grados de selección de manos",
                              body.casefold())
                self.assertNotIn("7.99", body)
                self.assertNotIn("8,49", body)
                if route == "/":
                    self.assertIn("<p>SparringPoker combina la práctica realista con la lectura de rivales, "
                                  "la revisión de decisiones y el seguimiento de tus progresos.</p>", body)
                    self.assertIn('<div class="section-kicker">Seguimiento del progreso</div>', body)
                    self.assertIn('<div class="section-kicker">Lectura de rivales</div>', body)
                    app, = self.schemas(rendered.encode("utf-8"))
                    self.assertEqual(app["offers"]["price"], 0)
                    self.assertEqual(app["offers"]["description"], schema["offers"]["description"]["es"])
                    images = Document(body.encode("utf-8")).tags["img"]
                    self.assertEqual(len(images), 5)
                    self.assertTrue(all(image["alt"].strip() and image["src"].endswith("-es.png") for image in images))
                else:
                    self.assertIn("Exportar stats", body)
                    self.assertIn("Importar stats", body)


    def test_spanish_functional_pages_and_privacy_are_complete(self):
        # Validate the active Spanish functional pages using authentic screenshot attributes.
        self.assertTrue(LANGUAGES["es"]["enabled"])
        languages = LANGUAGES
        pages = build.read_json((build.ROOT / "_site_src/pages.json").read_bytes())
        labels = build.read_json((build.ROOT / "_site_src/labels.json").read_bytes())
        schema = build.read_json((build.ROOT / "_site_src/pages/software-application.json").read_bytes())
        release = build.read_json((build.ROOT / "assets/version.json").read_bytes())
        templates = {name: build.Template((build.ROOT / f"_site_src/templates/{name}.html").read_text(encoding="utf-8"))
                     for name in ("page", "header", "footer", "guide-card")}
        versions = {"styles_version": "fixture", "mobile_styles_version": "fixture", "script_version": "fixture"}
        headings = {
            "/bots.html": "Entrena contra rivales con distintas personalidades de póker",
            "/screenshots.html": "De la práctica al progreso medible",
            "/changelog.html": "Historial de cambios",
            "/privacy.html": "Tus datos de póker permanecen en tu dispositivo salvo que decidas compartirlos",
            "/resources.html": "Recursos de póker",
            "/support.html": "¿Necesitas ayuda?",
        }

        for route, heading in headings.items():
            with self.subTest(route=route):
                name = build.output_name(route)
                source = (build.ROOT / "_site_src/pages" / name).read_text(encoding="utf-8")
                rendered, _ = build.render_page(route, "es", source, pages, templates, schema,
                                                build.install_url(release), versions, languages, labels)
                page = build.PageLinks(rendered)
                self.assertEqual(page.lang, "es")
                self.assertEqual(page.headings, [heading])
                self.assertEqual(page.titles, [pages[route]["es"]["title"]])
                self.assertEqual(page.meta["description"], [pages[route]["es"]["description"]])
                self.assertEqual(page.ids, build.PageLinks(self.outputs[name].decode("utf-8")).ids)
                self.assertNotIn("data-i18n", rendered)
                self.assertNotIn("data-lang=", rendered)
                body = re.search(r"<main\b.*?</main>", rendered, re.DOTALL)[0]
                original = re.search(rb"<main\b.*?</main>", self.outputs[name], re.DOTALL)[0]
                translated = Document(body.encode("utf-8"))
                english = Document(original)
                expected_links = ["/es" + a["href"] if a["href"].startswith("/") and
                                  not a["href"].startswith("/assets/") else a["href"]
                                  for a in english.tags["a"]]
                self.assertEqual([a["href"] for a in translated.tags["a"]], expected_links)
                self.assertTrue(all(i["alt"].strip() for i in translated.tags["img"]))
                if route == "/bots.html":
                    self.assertEqual(body.count("rivales calibrados de estilo tight-aggressive, con distintos grados de selección de manos"), 2)
                elif route == "/screenshots.html":
                    self.assertIn('<div class="page-kicker">Dentro de SparringPoker</div>', body)
                    self.assertEqual(len(translated.tags["img"]), 7)
                    self.assertTrue(all(re.search(r"-es\.(png|jpg)$", i["src"]) for i in translated.tags["img"]))
                elif route == "/changelog.html":
                    self.assertEqual(len(translated.tags["li"]), len(english.tags["li"]))
                    for pattern in (r'<span class="release-version">([^<]+)</span>', r'\b20\d{2}-\d{2}-\d{2}\b'):
                        self.assertEqual(re.findall(pattern, body), re.findall(pattern, original.decode("utf-8")))
                elif route == "/privacy.html":
                    self.assertEqual(len(translated.tags["h2"]), 9)
                    self.assertIn("25, 50, 100, 200, 300, 400, 500 y 1\u202f000", body)
                    self.assertIn("21 de octubre de 2026", body)
                    self.assertIn("no tienen un calendario de eliminación automática", body)
                    self.assertIn("CNIL", body)


    def test_spanish_guides_are_complete_and_preserve_educational_examples(self):
        # Render the active Spanish guide bodies under strict translation rules.
        self.assertTrue(LANGUAGES["es"]["enabled"])
        languages = LANGUAGES
        pages = build.read_json((build.ROOT / "_site_src/pages.json").read_bytes())
        labels = build.read_json((build.ROOT / "_site_src/labels.json").read_bytes())
        schema = build.read_json((build.ROOT / "_site_src/pages/software-application.json").read_bytes())
        release = build.read_json((build.ROOT / "assets/version.json").read_bytes())
        templates = {name: build.Template((build.ROOT / f"_site_src/templates/{name}.html").read_text(encoding="utf-8"))
                     for name in ("page", "header", "footer", "guide-card")}
        versions = {"styles_version": "fixture", "mobile_styles_version": "fixture", "script_version": "fixture"}
        headings = {
            "/articles/": "Guías de entrenamiento de póker",
            "/articles/how-to-practice-poker-offline.html": "Cómo practicar póker sin conexión y sin arriesgar dinero real",
            "/articles/poker-player-types.html": "Tipos de jugadores de póker: cómo identificar a tus rivales y adaptar tu estrategia",
            "/articles/poker-hand-analysis.html": "Cómo analizar tus propias manos de póker y mejorar tus decisiones",
            "/articles/poker-statistics-vpip-pfr-leaks.html": "Estadísticas de póker: VPIP, PFR y cómo detectar puntos débiles (leaks)",
        }

        def numbers(document, lang):
            text = " ".join(document.text)
            separator = r"[,\u202f\u00a0]" if lang == "en" else r"[\u202f\u00a0]"
            text = re.sub(r"(?<=\d)" + separator + r"(?=\d{3}\b)", "", text)
            if lang == "es":
                text = text.replace(",", ".")
            return Counter(re.findall(r"(?<!\d)\d+(?:\.\d+)?", text))

        for route, heading in headings.items():
            with self.subTest(route=route):
                name = build.output_name(route)
                source = (build.ROOT / "_site_src/pages" / name).read_text(encoding="utf-8")
                rendered, _ = build.render_page(route, "es", source, pages, templates, schema,
                                                build.install_url(release), versions, languages, labels)
                page = build.PageLinks(rendered)
                self.assertEqual(page.lang, "es")
                self.assertEqual(page.headings, [heading])
                self.assertEqual(page.titles, [pages[route]["es"]["title"]])
                self.assertEqual(page.meta["description"], [pages[route]["es"]["description"]])
                self.assertEqual(page.ids, build.PageLinks(self.outputs[name].decode("utf-8")).ids)
                self.assertNotIn("data-i18n", rendered)
                self.assertNotIn("data-lang=", rendered)
                trail = [("Inicio", "/es/"), ("Guías", "/es/articles/")]
                if route != "/articles/":
                    trail.append((pages[route]["es"]["card_title"], "/es" + route))
                self.assert_breadcrumbs(rendered.encode("utf-8"), "Ruta de navegación", trail)
                body = re.search(r"<main\b.*?</main>", rendered, re.DOTALL)[0]
                original = re.search(rb"<main\b.*?</main>", self.outputs[name], re.DOTALL)[0]
                translated = Document(body.encode("utf-8"))
                english = Document(original)
                expected_links = []
                for a in english.tags["a"]:
                    href = a["href"]
                    if href.startswith("/assets/images/screenshots/"):
                        href = re.sub(r"\.(png|jpg)$", r"-es.\1", href)
                    elif href.startswith("/") and not href.startswith("/assets/"):
                        href = "/es" + href
                    expected_links.append(href)
                self.assertEqual([a["href"] for a in translated.tags["a"]], expected_links)
                if route == "/articles/":
                    cards = [a for a in translated.tags["a"] if "guide-card-link" in a.get("class", "").split()]
                    self.assertEqual([a["href"] for a in cards], ["/es" + r for r in headings if r != route])
                    self.assertEqual([a["aria-label"] for a in cards],
                                     ["Leer la guía – " + pages[r]["es"]["card_title"] for r in headings if r != route])
                    continue
                self.assertIn("rivales calibrados de estilo tight-aggressive, con distintos grados de selección de manos", body)
                self.assertTrue(all(i["alt"].strip() and re.search(r"-es\.(png|jpg)$", i["src"])
                                    for i in translated.tags["img"]))
                for tag in ("table", "tr", "th", "td", "details", "figure", "h2", "h3", "li"):
                    self.assertEqual(len(translated.tags[tag]), len(english.tags[tag]), tag)
                for region in translated.tags["div"]:
                    if region.get("role") == "region":
                        self.assertTrue(region.get("aria-label", "").strip())
                        self.assertEqual(region.get("tabindex"), "0")
                en_article = Document(re.search(rb"<article\b.*?</article>", original, re.DOTALL)[0])
                es_article = Document(re.search(r"<article\b.*?</article>", body, re.DOTALL)[0].encode("utf-8"))
                self.assertEqual(numbers(es_article, "es"), numbers(en_article, "en"))
                contents = re.search(r'<nav\b[^>]*aria-label="Contenido de la guía"[^>]*>(.*?)</nav>', body, re.DOTALL)[1]
                parsed_contents = Document(contents.encode("utf-8"))
                self.assertEqual(len(parsed_contents.tags["ol"]), 1)
                self.assertEqual(parsed_contents.tags["a"][-1]["href"], "#questions")
                if route.endswith("poker-statistics-vpip-pfr-leaks.html"):
                    self.assertIn("WWSF también incluye los botes ganados sin showdown después de ver el flop.", body)
                    self.assertIn("AF = (apuestas + subidas) ÷ igualadas", body)
                    self.assertIn("oportunidad legal de apostar", body)

    def test_sitemap_canonicals_and_dates(self):
        pages = build.read_json((build.ROOT / "_site_src/pages.json").read_bytes())
        namespace = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        sitemap = ET.fromstring(self.outputs["sitemap.xml"])
        locations = [el.text for el in sitemap.findall("s:url/s:loc", namespace)]
        self.assertEqual(len(locations), 39)
        self.assertEqual(len(set(locations)), 39)
        for prefix in ("", "/fr", "/es"):
            self.assertIn(build.ORIGIN + prefix + "/articles/", locations)
            self.assertNotIn(build.ORIGIN + prefix + "/articles/index.html", locations)
        self.assertEqual(locations, [
            build.ORIGIN + build.page_path(route, lang, LANGUAGES) for route in pages for lang in build.active_languages(LANGUAGES)
        ])
        self.assertEqual(sitemap.findall("s:url/s:lastmod", namespace), [])
        article = "/articles/future-article.html"
        pages[article] = {
            "type": "article",
            "en": {**pages["/"]["en"], "card_title": "Future article", "card_summary": "An English guide.",
                   "lastmod": "2028-02-29"},
            "fr": {**pages["/"]["fr"], "card_title": "Futur article", "card_summary": "Un guide en français."},
            "es": {**pages["/"]["es"], "card_title": "Futuro artículo", "card_summary": "Una guía en español."},
        }
        build.validate_routes(pages, LANGUAGES)
        sitemap = ET.fromstring(build.render_sitemap(pages, LANGUAGES))
        en, fr, es = sitemap.findall("s:url", namespace)[-3:]
        self.assertEqual(en.find("s:loc", namespace).text, build.ORIGIN + article)
        self.assertEqual(en.find("s:lastmod", namespace).text, "2028-02-29")
        self.assertEqual(fr.find("s:loc", namespace).text, build.ORIGIN + "/fr" + article)
        self.assertIsNone(fr.find("s:lastmod", namespace))
        self.assertEqual(es.find("s:loc", namespace).text, build.ORIGIN + "/es" + article)
        self.assertIsNone(es.find("s:lastmod", namespace))
        for invalid in (None, "", "2026-02-29", "20261214", "2026-12-14T00:00:00Z", 20261214):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "Invalid lastmod"):
                pages[article]["en"]["lastmod"] = invalid
                build.validate_routes(pages, LANGUAGES)

    def test_public_sitemap_adoption_check_and_overwrite_protection(self):
        sitemap = {"sitemap.xml": self.outputs["sitemap.xml"]}
        path = self.parent / "sitemap.xml"
        self.assertEqual(len(build.public_plan(self.parent, sitemap)), 1)
        self.assertFalse(path.exists())
        path.write_bytes(b"unrelated sitemap")
        for adopt in (False, True):
            with self.assertRaisesRegex(ValueError, "Refusing to overwrite sitemap.xml"):
                build.write_public(self.parent, sitemap, adopt_sitemap=adopt)
        self.assertEqual(path.read_bytes(), b"unrelated sitemap")
        legacy = subprocess.check_output(["git", "show", "2b685f8:sitemap.xml"], cwd=build.ROOT)
        path.write_bytes(legacy)
        with self.assertRaisesRegex(ValueError, "Refusing to overwrite sitemap.xml"):
            build.write_public(self.parent, sitemap)
        self.assertEqual(build.write_public(self.parent, sitemap, adopt_sitemap=True), 1)
        path.write_bytes(sitemap["sitemap.xml"] + b"\n")
        self.assertEqual(len(build.public_plan(self.parent, sitemap)), 1)
        self.assertEqual(path.read_bytes(), sitemap["sitemap.xml"] + b"\n")

    def test_metadata_h1_links_fragments_and_installer(self):
        pages = json.loads((build.ROOT / "_site_src/pages.json").read_bytes())
        legacy = json.loads((build.ROOT / "_site_src/legacy-english.json").read_bytes())
        release = json.loads((build.ROOT / "assets/version.json").read_bytes())
        installer = build.install_url(release)
        # C2's approved editorial expansion (e35faa4) supersedes its migration metadata.
        revised_practice_metadata = {
            "en": ("How to Practice Poker Offline | SparringPoker",
                   "Practice Texas Hold’em without risking real money: choose credible opponents, "
                   "review your hands and follow a 30-minute poker training routine."),
            "fr": ("Comment s’entraîner au poker hors ligne | SparringPoker",
                   "Entraînez-vous au Texas Hold’em sans argent réel : choisissez des adversaires crédibles, "
                   "analysez vos mains et suivez une routine de 30 minutes."),
        }
        titles, descriptions = set(), set()
        for route in pages:
            baseline_name = build.output_name(route)
            baseline = (subprocess.check_output(["git", "show", "788157f:" + baseline_name], cwd=build.ROOT)
                        if baseline_name in legacy else b"")
            baseline_doc = Document(baseline)
            for lang in build.active_languages(LANGUAGES):
                url = build.page_path(route, lang, LANGUAGES)
                name = build.output_name(url)
                with self.subTest(url=url):
                    source = self.outputs[name]
                    parsed = Document(source)
                    self.assertEqual(parsed.tags["html"], [{"lang": lang}])
                    self.assertEqual(len(parsed.tags["h1"]), 1)
                    self.assertNotIn(b"data-lang", source)
                    self.assertTrue(set(a["id"] for tags in baseline_doc.tags.values() for a in tags if "id" in a)
                                    <= set(a["id"] for tags in parsed.tags.values() for a in tags if "id" in a))
                    canonical, = [a["href"] for a in parsed.tags["link"] if a.get("rel") == "canonical"]
                    self.assertEqual(canonical, build.ORIGIN + url)
                    alternates = {a["hreflang"]: a["href"] for a in parsed.tags["link"] if a.get("rel") == "alternate"}
                    self.assertEqual(alternates, {"en": build.ORIGIN + route, "fr": build.ORIGIN + "/fr" + route,
                                                  "es": build.ORIGIN + "/es" + route, "x-default": build.ORIGIN + route})
                    meta = {a.get("property", a.get("name")): a.get("content") for a in parsed.tags["meta"]}
                    self.assertEqual(meta["og:url"], canonical)
                    self.assertEqual(meta["og:locale"], LANGUAGES[lang]["og_locale"])
                    title = pages[route][lang]["title"]
                    description = pages[route][lang]["description"]
                    self.assertIn(f"<title>{build.escape(title, quote=True)}</title>".encode(), source)
                    self.assertNotIn(title, titles)
                    self.assertNotIn(description, descriptions)
                    titles.add(title)
                    descriptions.add(description)
                    for field in ("title", "description"):
                        self.assertEqual(meta["og:" + field], pages[route][lang][field])
                        self.assertEqual(meta["twitter:" + field], pages[route][lang][field])
                    self.assertEqual(meta["description"], pages[route][lang]["description"])
                    if route == "/articles/how-to-practice-poker-offline.html" and lang in revised_practice_metadata:
                        self.assertEqual((title, description), revised_practice_metadata[lang])
                    elif lang == "en" and baseline:
                        baseline_title = baseline.split(b"<title>")[1].split(b"</title>")[0].decode()
                        self.assertEqual(unescape(baseline_title), title)
                        self.assertIn(pages[route][lang]["description"].encode(), baseline)
                    choices = [a for a in parsed.tags["a"] if "lang-btn" in a.get("class", "")]
                    self.assertEqual([a["href"] for a in choices], [route, "/fr" + route, "/es" + route])
                    self.assertEqual([a["lang"] for a in choices], ["en", "fr", "es"])
                    self.assertEqual([a["hreflang"] for a in choices], ["en", "fr", "es"])
                    self.assertEqual([a["lang"] for a in choices if a.get("aria-current") == "page"], [lang])
                    selector = source.split(b'class="lang-switch">', 1)[1].split(b"</div>", 1)[0]
                    selector_doc = Document(selector)
                    self.assertEqual([value.strip() for value in selector_doc.text if value.strip()],
                                     ["EN", "—", "FR", "—", "ES"])
                    self.assertEqual([a["aria-label"] for a in choices], ["English", "Français", "Español"])
                    self.assertEqual(selector_doc.tags["img"], [])
                    self.assertEqual(selector_doc.tags["span"],
                                     [{"class": "lang-separator", "aria-hidden": "true"}] * 2)
                    if lang == "fr":
                        self.assertIn(b">Versions</span>", source)
                        self.assertIn(b'aria-label="Historique des versions"', source)
                    if route == "/":
                        hrefs = {a.get("href") for a in parsed.tags["a"]}
                        self.assertIn(installer, hrefs)
                        self.assertIn(installer.encode(), baseline)
                        original_app, = self.schemas(baseline)
                        localized_app, = self.schemas(source)
                        self.assertEqual(localized_app["url"], canonical)
                        self.assertEqual(
                            {k: v for k, v in localized_app.items() if k not in {"url", "description", "offers"}},
                            {k: v for k, v in original_app.items() if k not in {"url", "description"}},
                        )

    def schemas(self, source):
        return [build.read_json(block.split(b"</script>", 1)[0])
                for block in source.split(b'<script type="application/ld+json">')[1:]]

    def test_localized_structured_data_and_open_graph_type(self):
        for name, source in self.outputs.items():
            if not name.endswith(".html"):
                continue
            with self.subTest(page=name):
                lang = Document(source).tags["html"][0]["lang"]
                page = name[3:] if lang != "en" else name
                metadata = {attrs.get("property") or attrs.get("name"): attrs["content"]
                            for attrs in Document(source).tags["meta"] if "content" in attrs}
                schemas = [item for item in self.schemas(source) if item["@type"] != "BreadcrumbList"]
                self.assertEqual(metadata["og:type"], "article" if page in ARTICLE_COPY else "website")
                if page in ARTICLE_COPY:
                    headline, _ = ARTICLE_COPY[page][lang]
                    self.assertIn(f"<h1>{headline}</h1>".encode(), source)
                    self.assertEqual(schemas, [{
                        "@context": "https://schema.org", "@type": "Article",
                        "headline": headline, "description": metadata["description"],
                        "inLanguage": lang, "url": metadata["og:url"], "mainEntityOfPage": metadata["og:url"],
                        "publisher": {"@type": "Organization", "name": "M87 DEV"}, "image": metadata["og:image"],
                    }])
                elif page == "index.html":
                    app, = schemas
                    self.assertEqual(app["@type"], "SoftwareApplication")
                    offer = app["offers"]
                    self.assertEqual(set(offer), {"@type", "price", "description"})
                    self.assertEqual(offer["@type"], "Offer")
                    self.assertIs(type(offer["price"]), int)
                    self.assertEqual(offer["price"], 0)
                    free_mode, purchase = {
                        "en": ("free indefinitely with reduced features", "optional one-time Premium purchase"),
                        "fr": ("gratuit sans limite de durée avec des options réduites", "achat Premium unique"),
                        "es": ("gratis sin límite de manos, con funciones reducidas", "compra única y opcional de Premium"),
                    }[lang]
                    self.assertIn(free_mode, offer["description"])
                    self.assertIn(purchase, offer["description"])
                else:
                    self.assertEqual(schemas, [])

    def assert_breadcrumbs(self, source, label, trail):
        body = source.decode("utf-8")
        nav = body.split(f'<nav class="breadcrumbs" aria-label="{label}">')[1].split("</nav>")[0]
        parsed = Document(nav.encode())
        self.assertEqual(len(parsed.tags["li"]), len(trail))
        self.assertEqual([link["href"] for link in parsed.tags["a"]], [path for _, path in trail[:-1]])
        for name, path in trail[:-1]:
            self.assertIn(f'<a href="{path}">{name}</a>', nav)
        self.assertNotIn("href=", nav.split("<li>")[-1])
        self.assertIn(f'<span aria-current="page">{trail[-1][0]}</span>', nav)
        schema, = (item for item in self.schemas(source) if item["@type"] == "BreadcrumbList")
        self.assertEqual(schema, {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": position, "name": unescape(name), "item": build.ORIGIN + path}
                for position, (name, path) in enumerate(trail, 1)
            ],
        })

    def test_breadcrumbs_match_localized_hub_and_article_navigation(self):
        for lang, prefix, label, home in (
            ("en", "", "Breadcrumb", "Home"),
            ("fr", "fr/", "Fil d’Ariane", "Accueil"),
            ("es", "es/", "Ruta de navegación", "Inicio"),
        ):
            trail = [(home, "/" + prefix), ("Guías" if lang == "es" else "Guides", "/" + prefix + "articles/")]
            with self.subTest(page=prefix + "articles/index.html"):
                self.assert_breadcrumbs(self.outputs[prefix + "articles/index.html"], label, trail)
            for guide, localized_copy in ARTICLE_COPY.items():
                page = prefix + guide
                _, title = localized_copy[lang]
                with self.subTest(page=page):
                    self.assert_breadcrumbs(self.outputs[page], label, trail + [(title, "/" + page)])
        for name, source in self.outputs.items():
            path = name[3:] if name.startswith(("fr/", "es/")) else name
            if name.endswith(".html") and not path.startswith("articles/"):
                self.assertNotIn(b'class="breadcrumbs"', source)
                self.assertNotIn("BreadcrumbList", [item["@type"] for item in self.schemas(source)])

    def test_guide_contents_use_ordered_list_numbering(self):
        for guide in ARTICLE_COPY:
            for prefix, label in (("", "Guide contents"), ("fr/", "Sommaire du guide"), ("es/", "Contenido de la guía")):
                page = prefix + guide
                with self.subTest(page=page):
                    source = self.outputs[page].decode("utf-8")
                    contents, = re.findall(rf'<nav\b[^>]*\baria-label="{label}"[^>]*>(.*?)</nav>',
                                           source, re.DOTALL)
                    ordered_list, = re.findall(r'<ol\b[^>]*>(.*?)</ol>', contents, re.DOTALL)
                    entries = re.findall(r'<li\b[^>]*>(.*?)</li>', ordered_list, re.DOTALL)
                    self.assertTrue(entries)
                    parsed = Document(contents.encode())
                    self.assertEqual(len(parsed.tags["ol"]), 1)
                    self.assertEqual(parsed.tags["ul"], [])
                    self.assertEqual(len(entries), len(parsed.tags["li"]))
                    self.assertEqual(len(entries), len(parsed.tags["a"]))
                    for entry in entries:
                        item = Document(entry.encode())
                        link, = item.tags["a"]
                        self.assertTrue(link["href"].startswith("#"))
                        self.assertNotRegex("".join(item.text).strip(), r"^\d+\s*[.)]", link["href"])
                    self.assertEqual(parsed.tags["a"][-1]["href"], "#questions")

    def test_guides_hub_cards_follow_training_order(self):
        order = (
            "articles/how-to-practice-poker-offline.html",
            "articles/poker-player-types.html",
            "articles/poker-hand-analysis.html",
            "articles/poker-statistics-vpip-pfr-leaks.html",
        )
        for lang, prefix, label in (("en", "", "Read the guide"), ("fr", "fr/", "Lire le guide"), ("es", "es/", "Leer la guía")):
            with self.subTest(lang=lang):
                hub = Document(self.outputs[prefix + "articles/index.html"])
                cards = [a for a in hub.tags["a"] if "guide-card-link" in a.get("class", "").split()]
                self.assertEqual([a["href"] for a in cards], ["/" + prefix + page for page in order])
                self.assertEqual([a["aria-label"] for a in cards],
                                 [f"{label} – {ARTICLE_COPY[page][lang][1]}" for page in order])

    def test_homepage_screenshots_have_localized_sources_dimensions_and_enlargement(self):
        directory = "/assets/images/screenshots/tablette/"
        stems = ("tablet main table", "tablet how to improve", "tablet opponent reading",
                 "tablet how to improve detailed", "tablet replay screen")
        for prefix, suffix in (("", ""), ("fr/", "-fr")):
            with self.subTest(page=prefix + "index.html"):
                document = Document(self.outputs[prefix + "index.html"])
                screenshots = [img for img in document.tags["img"] if img["src"].startswith(directory)]
                expected = [directory + stem + suffix + ".png" for stem in stems]
                self.assertEqual([img["src"] for img in screenshots], expected)
                for image in screenshots:
                    data = self.outputs[image["src"].lstrip("/")]
                    self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                    self.assertEqual(data[12:16], b"IHDR")
                    dimensions = (int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big"))
                    self.assertEqual((int(image["width"]), int(image["height"])), dimensions)
                    self.assertTrue(image["alt"].strip())
                self.assertEqual(screenshots[0]["fetchpriority"], "high")
                self.assertTrue(all(image.get("loading") == "lazy" for image in screenshots[1:]))
                enlargement = [a for a in document.tags["a"] if a.get("href", "").startswith(directory)]
                self.assertEqual([a["href"] for a in enlargement], [expected[3], expected[3]])
                for link in enlargement:
                    self.assertEqual(link["target"], "_blank")
                    self.assertTrue({"noopener", "noreferrer"} <= set(link["rel"].split()))

    def test_screenshots_page_uses_localized_captures(self):
        directory = "/assets/images/screenshots/"
        stems = ("tablet how to improve detailed", "tablet opponent reading",
                 "tablet how to improve", "tablet main table", "tablet replay screen")
        for prefix, suffix in (("", ""), ("fr/", "-fr")):
            with self.subTest(page=prefix + "screenshots.html"):
                document = Document(self.outputs[prefix + "screenshots.html"])
                images = [img for img in document.tags["img"] if img["src"].startswith(directory)]
                expected = [directory + "tablette/" + stem + suffix + ".png" for stem in stems]
                if prefix:
                    expected.extend((directory + "tablette/tablet setup screen-fr.png",
                                     directory + "smartphone/smartphone bots stats-fr.jpg"))
                else:
                    expected.extend((directory + "smartphone/smartphone setup.jpg",
                                     directory + "smartphone/smartphone bots stats.jpg"))
                self.assertEqual([img["src"] for img in images], expected)
                for image in images:
                    data = self.outputs[image["src"].lstrip("/")]
                    if image["src"].endswith(".png"):
                        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                        self.assertEqual(data[12:16], b"IHDR")
                        dimensions = (int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big"))
                    else:
                        self.assertEqual(data[:2], b"\xff\xd8")
                        dimensions = (1157, 383) if prefix else (2400, 1080)
                    self.assertEqual((int(image["width"]), int(image["height"])), dimensions)
                    self.assertTrue(image["alt"].strip())
                    self.assertEqual(image["loading"], "lazy")

    def copy_build_inputs(self):
        checkout = self.parent / "checkout"
        tracked = json.loads(self.outputs[".preview-inputs.json"])
        for name in tracked:
            target = checkout / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(build.ROOT / name, target)
        return checkout


    def test_authentic_spanish_images_in_trilingual_build(self):
        checkout = self.copy_build_inputs()
        config = checkout / "_site_src/languages.json"
        languages = json.loads(config.read_bytes())
        self.assertTrue(languages["es"]["enabled"])
        directory = "assets/images/screenshots/"
        dimensions = {
            "tablette/tablet main table-es.png": (1588, 893),
            "tablette/tablet opponent reading-es.png": (1586, 892),
            "tablette/tablet how to improve-es.png": (1147, 691),
            "tablette/tablet how to improve detailed-es.png": (1138, 858),
            "tablette/tablet replay screen-es.png": (1588, 893),
            "tablette/tablet setup screen-es.png": (782, 576),
            "smartphone/smartphone bots stats-es.jpg": (1102, 326),
            "tablette/tablet human statistics-es.png": (1106, 509),
        }
        social = "assets/images/social-preview-es.jpg"
        self.assertEqual(languages["es"]["social_image"], social)
        outputs = build.build_files(checkout)
        self.assertEqual(len([name for name in outputs if name.endswith(".html")]), 39)
        self.assertEqual(len([name for name in outputs if name.startswith("es/") and name.endswith(".html")]), 13)
        seen = set()
        for name, source in outputs.items():
            if not (name.startswith("es/") and name.endswith(".html")):
                continue
            with self.subTest(page=name):
                document = Document(source)
                self.assertEqual([meta["content"] for meta in document.tags["meta"]
                                  if meta.get("property") == "og:image"], [build.ORIGIN + "/" + social])
                self.assertEqual([meta["content"] for meta in document.tags["meta"]
                                  if meta.get("name") == "twitter:image"], [build.ORIGIN + "/" + social])
                images = [image for image in document.tags["img"] if image["src"].startswith("/" + directory)]
                for image in images:
                    filename = image["src"][len(directory) + 1:]
                    self.assertIn(filename, dimensions)
                    seen.add(filename)
                    self.assertEqual((int(image["width"]), int(image["height"])), dimensions[filename])
                    self.assertTrue(image["alt"].strip())
                    data = outputs[directory + filename]
                    self.assertEqual(data, (build.ROOT / directory / filename).read_bytes())
                    if filename.endswith(".png"):
                        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
                        self.assertEqual((int.from_bytes(data[16:20], "big"),
                                          int.from_bytes(data[20:24], "big")), dimensions[filename])
                for anchor in document.tags["a"]:
                    href = anchor.get("href", "")
                    if href.startswith("/" + directory):
                        self.assertIn(href, [image["src"] for image in images])
                        self.assertEqual(anchor["target"], "_blank")
        self.assertEqual(seen, set(dimensions))
        self.assertEqual(outputs[social], (build.ROOT / social).read_bytes())

        # The owner can refresh localized files in place, even when their
        # current content is identical to the English capture.
        french_paths = {directory + filename.replace("-es.", "-fr.") for filename in dimensions}
        seen_french = set()
        for name, source in outputs.items():
            if not (name.startswith("fr/") and name.endswith(".html")):
                continue
            with self.subTest(page=name):
                document = Document(source)
                images = [image for image in document.tags["img"] if image["src"].startswith("/" + directory)]
                for image in images:
                    filename = image["src"].lstrip("/")
                    self.assertIn(filename, french_paths)
                    seen_french.add(filename)
                    self.assertTrue(image["alt"].strip())
                    self.assertTrue(int(image["width"]) > 0 and int(image["height"]) > 0)
                    if filename.endswith(".png"):
                        data = outputs[filename]
                        self.assertEqual((int(image["width"]), int(image["height"])),
                                         (int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")))
                for anchor in document.tags["a"]:
                    href = anchor.get("href", "")
                    if href.startswith("/" + directory):
                        self.assertIn(href, [image["src"] for image in images])
        self.assertEqual(seen_french, french_paths)

    def test_four_configured_languages_generate_complete_site(self):
        checkout = self.copy_build_inputs()
        languages = json.loads((checkout / "_site_src/languages.json").read_bytes())
        # Keep the synthetic four-language case independent of production activation.
        languages["es"]["enabled"] = False
        for code, prefix, html_lang, locale in (("qa", "/test-a/", "qaa", "de-DE"),
                                                ("qb", "/test-b/", "qab", "pt-BR"),
                                                ("draft", "/draft/", "qac", "en-GB")):
            languages[code] = {
                "default": False, "enabled": code != "draft", "prefix": prefix,
                "native_name": f"Test {code}", "short_label": code.upper(), "html_lang": html_lang,
                "hreflang": html_lang + "-Latn", "og_locale": html_lang + "_TEST", "date_locale": locale,
                "social_image": "assets/images/social-preview-test.jpg" if code == "qb" else
                                "assets/images/social-preview.jpg",
            }
        social_image = checkout / "assets/images/social-preview-test.jpg"
        shutil.copyfile(checkout / "assets/images/social-preview.jpg", social_image)
        screenshot = "assets/images/screenshots/tablette/tablet main table.png"
        localized_screenshot = "assets/images/screenshots/tablette/test-table.png"
        shutil.copyfile(checkout / screenshot, checkout / localized_screenshot)
        for name in ("languages", "labels", "pages", "pages/software-application"):
            path = checkout / f"_site_src/{name}.json"
            data = json.loads(path.read_bytes())
            if name == "languages":
                data = languages
            elif name == "labels":
                for key, values in data.items():
                    values.update({code: f"{code} {key}" for code in ("qa", "qb")})
            elif name == "pages":
                for route, translations in data.items():
                    for code in ("qa", "qb"):
                        translations[code] = {field: f"{code} {value}" for field, value in translations["en"].items()}
            else:
                for code in ("qa", "qb"):
                    data["description"][code] = f"{code} application description"
                    data["offers"]["description"][code] = f"{code} offer description"
            path.write_text(json.dumps(data), encoding="utf-8")

        pages = json.loads((checkout / "_site_src/pages.json").read_bytes())
        for route in pages:
            headings = "".join(f'<h1 data-i18n="heading" data-lang="{code}">{code} {route}</h1>'
                               for code in build.active_languages(languages))
            content = (headings + '<p data-i18n="heading" data-lang="draft"></p>'
                       '<a href="/faq.html#detail">Details</a><p id="detail">Shared fixture</p>')
            if route == build.GUIDES_ROUTE:
                content += build.GUIDE_CARDS_SLOT
            elif route == "/":
                content += ('<img ' + " ".join(
                    f'data-src-{code}="/{localized_screenshot if code == "qb" else screenshot}" '
                    f'data-alt-{code}="{code} screenshot"' for code in build.active_languages(languages)
                ) + ' data-src-draft="/assets/images/unavailable-draft.png"/>')
            (checkout / "_site_src/pages" / build.output_name(route)).write_text(
                f'<main id="main-content">{content}</main>', encoding="utf-8",
            )

        outputs = build.build_files(checkout)
        self.assertEqual(outputs, build.build_files(checkout))
        self.assertEqual(len([name for name in outputs if name.endswith(".html")]), 52)
        self.assertFalse(any(name.startswith("draft/") for name in outputs))
        sitemap = ET.fromstring(outputs["sitemap.xml"])
        locations = [el.text for el in sitemap.findall("{*}url/{*}loc")]
        self.assertEqual(len(set(locations)), 52)
        for route in pages:
            for code in build.active_languages(languages):
                with self.subTest(route=route, code=code):
                    config = languages[code]
                    url = config["prefix"].rstrip("/") + route
                    name = build.output_name(url)
                    source = outputs[name]
                    self.assertIn(build.ORIGIN + url, locations)
                    self.assertIn(f'<h1>{code} {route}</h1>'.encode(), source)
                    self.assertNotIn(b"data-i18n", source)
                    self.assertNotIn(b"data-lang=", source)
                    document = Document(source)
                    self.assertEqual(document.tags["html"], [{"lang": config["html_lang"]}])
                    selector = Document(source.split(b'class="lang-switch">', 1)[1].split(b"</div>", 1)[0])
                    self.assertEqual([a["aria-label"] for a in selector.tags["a"]],
                                     [languages[key]["native_name"] for key in build.active_languages(languages)])
                    self.assertEqual([text.strip() for text in selector.text if text.strip()],
                                     ["EN", "—", "FR", "—", "QA", "—", "QB"])
                    self.assertIn(config["prefix"].rstrip("/") + "/faq.html#detail",
                                  [a["href"] for a in document.tags["a"]])
                    alternatives = {a["hreflang"]: a["href"] for a in document.tags["link"]
                                    if a.get("rel") == "alternate"}
                    self.assertEqual(alternatives, {
                        **{languages[key]["hreflang"]: build.ORIGIN + languages[key]["prefix"].rstrip("/") + route
                           for key in build.active_languages(languages)}, "x-default": build.ORIGIN + route,
                    })
                    badges = [a for a in document.tags["a"] if a.get("class") == "version-badge"]
                    self.assertEqual(badges[0]["data-date-locale"], config["date_locale"])
                    if route == "/":
                        image = {"src": "/" + (localized_screenshot if code == "qb" else screenshot),
                                 "alt": f"{code} screenshot"}
                        self.assertIn(image, document.tags["img"])
                    if code in ("qa", "qb"):
                        self.assertEqual(badges[0]["data-whats-new"], f"{code} whats_new")
                        if route == "/":
                            app, = self.schemas(source)
                            self.assertEqual(app["description"], f"{code} application description")
                            self.assertEqual(app["offers"]["description"], f"{code} offer description")
                            self.assertEqual(app["offers"]["price"], 0)
                        elif route == build.GUIDES_ROUTE:
                            self.assertIn(f"{code} read_guide".encode(), source)
                        elif pages[route].get("type") == "article":
                            article, breadcrumb = self.schemas(source)
                            self.assertEqual(article["inLanguage"], config["html_lang"])
                            self.assertEqual(breadcrumb["itemListElement"][0]["name"], f"{code} home")
        self.assertIn("assets/images/social-preview-test.jpg", outputs)
        self.assertIn(localized_screenshot, outputs)
        self.assertNotIn("assets/images/unavailable-draft.png", outputs)
        (checkout / localized_screenshot).unlink()
        with self.assertRaises(FileNotFoundError):
            build.build_files(checkout)
        shutil.copyfile(checkout / screenshot, checkout / localized_screenshot)
        social_image.unlink()
        with self.assertRaises(FileNotFoundError):
            build.build_files(checkout)

    def test_language_configuration_and_translation_validation(self):
        languages = json.loads((build.ROOT / "_site_src/languages.json").read_bytes())
        build.validate_languages(languages)
        for change, error in (({"prefix": "/"}, "Duplicate language prefix"),
                              ({"prefix": "/articles/"}, "Invalid URL prefix"),
                              ({"prefix": "/../"}, "Invalid URL prefix"),
                              ({"hreflang": "x-default"}, "Reserved hreflang"),
                              ({"enabled": "true"}, "Invalid|invalid"),
                              ({"default": True}, "Expected one enabled default")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, error):
                build.validate_languages({**languages, "fr": {**languages["fr"], **change}})
        pages = json.loads((build.ROOT / "_site_src/pages.json").read_bytes())
        labels = json.loads((build.ROOT / "_site_src/labels.json").read_bytes())
        with self.assertRaisesRegex(ValueError, "Output collision"):
            build.validate_routes(pages, {**languages, "fr": {**languages["fr"], "prefix": "/"}})
        with self.assertRaisesRegex(ValueError, "Missing title"):
            build.validate_routes({**pages, "/": {"en": pages["/"]["en"]}}, languages)
        with self.assertRaisesRegex(ValueError, "Undeclared language"):
            build.validate_routes({**pages, "/": {**pages["/"], "unknown": {}}}, languages)
        with self.assertRaisesRegex(ValueError, "Missing shared label"):
            build.validate_labels({key: value for key, value in labels.items() if key != "guides"}, languages)
        with self.assertRaisesRegex(ValueError, "Missing translation"):
            build.validate_labels({**labels, "guides": {"en": "Guides"}}, languages)
        with self.assertRaisesRegex(ValueError, "Undeclared language"):
            build.validate_labels({**labels, "guides": {**labels["guides"], "unknown": "Guides"}}, languages)

    def test_three_language_selector_with_inactive_language(self):
        languages = {**LANGUAGES, "es": {
            "default": False, "enabled": True, "prefix": "/es/", "native_name": "Español",
            "short_label": "ES", "html_lang": "es", "hreflang": "es", "og_locale": "es_ES",
            "date_locale": "es-ES", "social_image": "assets/images/social-preview.jpg",
        }}
        languages["draft"] = {**languages["es"], "enabled": False, "prefix": "/draft/",
                              "short_label": "DR", "html_lang": "qaa", "hreflang": "qaa", "og_locale": "qaa_TEST"}
        build.validate_languages(languages)
        for route in ("/", "/faq.html", "/articles/", "/articles/poker-hand-analysis.html"):
            for lang in ("en", "fr", "es"):
                with self.subTest(route=route, lang=lang):
                    selector = Document(build.language_links(route, lang, languages).encode("utf-8"))
                    self.assertEqual([text.strip() for text in selector.text if text.strip()],
                                     ["EN", "—", "FR", "—", "ES"])
                    self.assertEqual([a["href"] for a in selector.tags["a"]],
                                     [route, "/fr" + route, "/es" + route])
                    self.assertEqual([a["aria-label"] for a in selector.tags["a"]], ["English", "Français", "Español"])
                    self.assertEqual([a["hreflang"] for a in selector.tags["a"]], ["en", "fr", "es"])
                    self.assertEqual([a["lang"] for a in selector.tags["a"] if a.get("aria-current") == "page"], [lang])
                    self.assertEqual([a["lang"] for a in selector.tags["a"] if "active" in a["class"].split()], [lang])
                    self.assertEqual(selector.tags["img"], [])
                    self.assertEqual(selector.tags["span"],
                                     [{"class": "lang-separator", "aria-hidden": "true"}] * 2)

    def test_future_article_is_generated_from_its_manifest_entry(self):
        checkout = self.copy_build_inputs()
        route = "/articles/future-article.html"
        manifest = checkout / "_site_src/pages.json"
        pages = build.read_json(manifest.read_bytes())
        pages[route] = {
            "type": "article",
            "en": {"title": "Future article", "description": "A future guide in English.",
                   "card_title": "Review & practice", "card_summary": "An English card summary."},
            "fr": {"title": "Futur article", "description": "Un futur guide en français.",
                   "card_title": "Revoir puis jouer", "card_summary": "Un résumé en français."},
            "es": {"title": "Futuro artículo", "description": "Una futura guía en español.",
                   "card_title": "Revisar y practicar", "card_summary": "Un resumen en español."},
        }
        manifest.write_text(json.dumps(pages), encoding="utf-8")
        (checkout / "_site_src/pages/articles/future-article.html").write_text(
            '<main id="main-content"><h1 data-i18n="title" data-lang="en">Practice &amp; <em>review</em></h1>'
            '<h1 data-i18n="title" data-lang="fr">Jouer <em>puis revoir</em></h1>'
            '<h1 data-i18n="title" data-lang="es">Practicar <em>y revisar</em></h1></main>',
            encoding="utf-8",
        )
        outputs = build.build_files(checkout)
        for lang, headline, label, home, title in (
            ("en", "Practice & review", "Breadcrumb", "Home", "Review &amp; practice"),
            ("fr", "Jouer puis revoir", "Fil d’Ariane", "Accueil", "Revoir puis jouer"),
            ("es", "Practicar y revisar", "Ruta de navegación", "Inicio", "Revisar y practicar"),
        ):
            with self.subTest(lang=lang):
                path = build.page_path(route, lang, LANGUAGES)
                source = outputs[build.output_name(path)]
                self.assertIn(b'<meta property="og:type" content="article">', source)
                article, = (item for item in self.schemas(source) if item["@type"] == "Article")
                self.assertEqual(article["@type"], "Article")
                self.assertEqual(article["headline"], headline)
                self.assertEqual(article["description"], pages[route][lang]["description"])
                self.assertEqual(article["inLanguage"], lang)
                self.assertEqual(article["mainEntityOfPage"], build.ORIGIN + path)
                hub = build.page_path("/articles/", lang, LANGUAGES)
                self.assert_breadcrumbs(source, label, [
                    (home, build.page_path("/", lang, LANGUAGES)), ("Guías" if lang == "es" else "Guides", hub), (title, path),
                ])
                cards = outputs[build.output_name(hub)].decode("utf-8")
                self.assertIn(f"<h2>{title}</h2>", cards)
                self.assertIn(pages[route][lang]["card_summary"], cards)
                first_guide = "how-to-practice-poker-offline.html"
                self.assertLess(cards.index(f'href="{hub}{first_guide}"'), cards.index(f'href="{path}"'))
                self.assertIn(f"<loc>{build.ORIGIN}{path}</loc>".encode(), outputs["sitemap.xml"])

    def test_check_reports_all_used_input_changes_without_writing(self):
        checkout = self.copy_build_inputs()
        preview = self.parent / "preview"
        build.write_preview(preview, self.outputs)
        self.assertEqual(build.check_preview(preview, build.build_files(checkout)), [])
        before = {name: ((preview / name).read_bytes(), (preview / name).stat().st_mtime_ns) for name in self.outputs}
        for name in ("_site_src/pages/index.html", "_site_src/templates/header.html", "_site_src/pages.json",
                     "_site_src/pages/bots.html", "_site_src/languages.json", "_site_src/labels.json",
                     "assets/version.json", "assets/site.css", "assets/site.js"):
            with self.subTest(name=name):
                path = checkout / name
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                self.assertIn(".preview-inputs.json", build.check_preview(preview, build.build_files(checkout)))
                path.write_bytes(original)
        self.assertEqual(before, {name: ((preview / name).read_bytes(), (preview / name).stat().st_mtime_ns)
                                  for name in self.outputs})

    def test_write_refuses_existing_roots_and_output_escapes(self):
        checkout = self.parent / "checkout"
        checkout.mkdir()
        for path in (checkout, checkout / "preview", self.parent / "other" / ".." / "checkout" / "out", self.parent):
            with self.subTest(path=path), self.assertRaises(ValueError):
                build.preview_root(path, checkout)
        root = self.parent / "preview"
        build.write_preview(root, {"index.html": b"first"})
        with self.assertRaises(FileExistsError):
            build.write_preview(root, {"index.html": b"overwrite"})
        self.assertEqual((root / "index.html").read_bytes(), b"first")
        with self.assertRaises(ValueError):
            build.output_path(root, "../escape.html")
        self.assertFalse((self.parent / "escape.html").exists())

    def test_linked_output_is_rejected(self):
        root = self.parent / "preview"
        other = self.parent / "other"
        root.mkdir()
        other.mkdir()
        alias = root / "fr"
        try:
            alias.symlink_to(other, target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) != 1314:
                raise
            import _winapi
            _winapi.CreateJunction(str(other), str(alias))
        with self.assertRaises(ValueError):
            build.preview_root(alias, self.parent / "checkout")
        with self.assertRaises(ValueError):
            build.check_preview(root, {"fr/index.html": b"test"})

    def test_invalid_routes_and_release_values_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            build.read_json(b'{"/faq.html": {}, "/faq.html": {}}')
        pages = json.loads((build.ROOT / "_site_src/pages.json").read_bytes())
        for route in ("/index.html", "/../index.html", "/fr/bots.html", "/FAQ.html"):
            with self.subTest(route=route), self.assertRaises(ValueError):
                build.validate_routes({**pages, route: pages["/"]}, LANGUAGES)
        for route, page_type in (("/", "article"), ("/articles/", "article"), ("/bots.html", "Article")):
            with self.subTest(route=route, page_type=page_type), self.assertRaisesRegex(ValueError, "Invalid page type"):
                build.validate_routes({**pages, route: {**pages[route], "type": page_type}}, LANGUAGES)
        for route in ("/articles/index.html", "/fr/articles/index.html"):
            for entries in ({route: pages["/"], **pages}, {**pages, route: pages["/"]}):
                with self.subTest(route=route), self.assertRaisesRegex(ValueError, "Reserved default-language route"):
                    build.validate_routes(entries, LANGUAGES)
        article = pages["/articles/how-to-practice-poker-offline.html"]
        for lang in build.active_languages(LANGUAGES):
            for field in ("card_title", "card_summary"):
                value = article[lang].pop(field)
                with self.subTest(lang=lang, field=field), self.assertRaisesRegex(ValueError, f"Missing {field}"):
                    build.validate_routes(pages, LANGUAGES)
                article[lang][field] = value
        for url in ("", "http://github.com/download.exe", "https://example.com/v1.7.7/installer.exe"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                build.install_url({"latest_version": "1.7.7", "windows": {"url": url}})

    def test_public_adoption_protects_unrelated_or_edited_existing_files(self):
        source = self.parent / "_site_src"
        source.mkdir()
        legacy = b"reviewed legacy bytes\n"
        (source / "legacy-english.json").write_text(json.dumps({"index.html": build.sha256(legacy).hexdigest()}))
        target = self.parent / "index.html"
        target.write_bytes(legacy.replace(b"\n", b"\r\n"))
        untouched = self.parent / "notes.html"
        untouched.write_bytes(b"unrelated")
        with self.assertRaisesRegex(ValueError, "Refusing to overwrite"):
            build.write_public(self.parent, {"index.html": self.outputs["index.html"]})
        with self.assertRaisesRegex(ValueError, "notes.html"):
            build.write_public(self.parent, {"index.html": self.outputs["index.html"], "notes.html": b"other"}, True)
        self.assertEqual(target.read_bytes().replace(b"\r\n", b"\n"), legacy)
        self.assertEqual(untouched.read_bytes(), b"unrelated")
        self.assertEqual(build.write_public(self.parent, {"index.html": self.outputs["index.html"]}, True), 1)
        self.assertEqual(build.public_plan(self.parent, {"index.html": self.outputs["index.html"]}), [])

    def test_public_check_shows_stale_missing_and_obsolete_outputs(self):
        current = self.outputs["index.html"]
        build.write_public(self.parent, {"index.html": current})
        (self.parent / "index.html").write_bytes(current + b"\n")
        expected = {"index.html": current, "fr/index.html": self.outputs["fr/index.html"]}
        plan = build.public_plan(self.parent, expected)
        self.assertEqual([path.relative_to(self.parent).as_posix() for path, _, _ in plan], list(expected))
        self.assertEqual((self.parent / "index.html").read_bytes(), current + b"\n")
        build.write_public(self.parent, expected)
        with self.assertRaisesRegex(ValueError, "Obsolete generated pages"):
            build.write_public(self.parent, {"index.html": current})
        self.assertTrue((self.parent / "fr/index.html").is_file())

    def test_removed_language_outputs_require_manual_review(self):
        current = self.outputs["index.html"]
        obsolete = self.parent / "retired-language/articles/index.html"
        obsolete.parent.mkdir(parents=True)
        obsolete.write_bytes(current.replace(build.marker("index.html").encode(),
                                             build.marker("retired-language/articles/index.html", "articles/index.html").encode()))
        with self.assertRaisesRegex(ValueError, "Obsolete generated pages.*retired-language/articles/index.html"):
            build.public_plan(self.parent, {"index.html": current})
        self.assertTrue(obsolete.is_file())

    def test_final_link_validator_rejects_bad_fragments_assets_and_locale(self):
        pages = json.loads((build.ROOT / "_site_src/pages.json").read_bytes())
        assets = {name for name in self.outputs if not name.endswith(".html")}
        for old, bad in ((b'href="/fr/#download"', b'href="/fr/#missing"'),
                         (b'href="/fr/#download"', b'href="/#download"'),
                         (b'hreflang="fr" href="https://sparringpoker.com/fr/articles/how-to-practice-poker-offline.html"',
                          b'hreflang="fr" href="https://sparringpoker.com/fr/articles/"'),
                         (b'hreflang="x-default"', b'hreflang="en"'),
                         (b'property="og:locale:alternate" content="en_US"',
                          b'property="og:locale:alternate" content="fr_FR"'),
                         (b'aria-label="English" lang="en"', b'aria-label="" lang="en"'),
                         (b'src="/assets/images/screenshots/tablette/tablet opponent reading-fr.png"',
                          b'src="/assets/images/screenshots/tablette/missing.png"')):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                name = "fr/articles/how-to-practice-poker-offline.html"
                self.assertIn(old, self.outputs[name])
                build.validate_site({**self.outputs, name: self.outputs[name].replace(old, bad)}, assets, pages, LANGUAGES)


if __name__ == "__main__":
    unittest.main()
