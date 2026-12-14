# Maintaining the localized site

The standard-library Python generator writes the localized HTML. GitHub Pages publishes the committed output through its existing Jekyll build. Run the commands below from the repository root with Python 3.8 or later.

## Authoritative sources

| File | What to edit |
|---|---|
| `_site_src/pages/` | One bilingual editorial fragment per page. Use `data-lang="en"` and `data-lang="fr"` on localized elements. Unmarked elements are shared. |
| `_site_src/pages.json` | English routes and the English and French title and description for each page. These values also supply social metadata. |
| `_site_src/templates/` | Shared HTML head, header, language links, and footer. |
| `_site_src/pages/software-application.json` | Shared product facts for the homepage structured data. |
| `assets/` | Shared styles, scripts, images, and release data. |

The HTML at the site root, under `articles/`, and under `fr/` is generated. To change it, edit the source and regenerate. Each output identifies its source in an HTML comment.

- **Metadata.** Edit the page's entry in `_site_src/pages.json`. Check the title and description in both languages.
- **Release.** Update `latest_version`, `release_date`, and `windows.url` in `assets/version.json`. Use the version-matched HTTPS installer URL from the SparringPoker downloads repository. Update both language entries in `_site_src/pages/changelog.html`. The homepage installer link and its structured data use that release URL.
- **Screenshots.** Add each image once under `assets/`. Update the image reference and include a complete `data-alt-en` and `data-alt-fr` pair when translating alt text. Use paired `data-src-en` and `data-src-fr` attributes if the image files differ, and update any matching full-size link.
- **New article.** Add one bilingual fragment under `_site_src/pages/articles/` with one H1 per language. Add the English route under `/articles/` and both metadata sets to `_site_src/pages.json`. Regenerate and check both URLs, language links, and any new assets or fragments.

## Generate, check, and preview

```powershell
python -B _site_src/build.py
python -B _site_src/build.py --check
```

Routine generation updates recognized outputs and creates missing ones. It reports obsolete routes for manual review. The one-time `--adopt-english` option applies to the original bilingual migration and requires a byte match against the reviewed baseline, allowing for Windows line endings.

```powershell
$preview = Join-Path $env:TEMP ('sparring-b3-preview-' + [guid]::NewGuid().ToString('N'))
python -B _site_src/build.py --output-dir $preview
python -B _site_src/build.py --output-dir $preview --check
python -B -m http.server 8002 --bind 127.0.0.1 --directory $preview
```

Open `http://127.0.0.1:8002/` or `/fr/`. Create a fresh preview directory after editing. Both forms of `--check` are read-only. Keep previews, deployment artifacts, and private SEO exports outside the checkout.

## Test and review

```powershell
Push-Location _site_src
python -B -m unittest discover -s tests
Pop-Location
python -B -m unittest discover -s scripts/_seo
python -B -m unittest discover -s scripts
python -B _site_src/build.py --check
git diff --check
git status --short
```

Review the source edits and generated diff together. Include the affected sources, shared assets and generated HTML in the same commit. For a packaging check, build the checkout root with the Pages-compatible Jekyll environment and serve its output directory locally. B3 uses the Pages `jekyll-build-pages:v1.0.13` image. The artifact excludes `_site_src/`, `scripts/`, and the two raw Keyword Planner CSV exports under `docs/`. Files in the public GitHub repository remain visible on GitHub.

## Before publication and rollback

1. Complete B4 on the local topic branch. Review localized navigation, the 18 canonical sitemap entries and their `lastmod` dates, robots directives, and IndexNow dry runs.
2. Verify the configured Pages publishing source. Review a local artifact with all 18 pages, language links, metadata, assets, and development-file exclusions. Confirm freshness, passing tests, and a clean whitespace check.
3. Keep B3 and B4 reviewable separately and publish the approved result together. Record the last known-good deployed revision before release. Verify the new deployment before considering any search-engine notification.

Before publication, leave the publishing branch at its known-good revision while resolving issues on the topic branch. After publication, a maintainer-approved rollback should revert the B3 and B4 release changes together in one update to the publishing branch. This restores the previous HTML, assets, language switch, sitemap and Pages configuration together. Rebuild and verify the restored artifact and the existing English URLs, then confirm the live deployment before sending notifications.
