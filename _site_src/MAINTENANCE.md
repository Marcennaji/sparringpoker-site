# Maintaining the localized site

The standard-library Python generator writes the localized HTML. GitHub Pages publishes the committed output through its existing Jekyll build. Run the commands below from the repository root with Python 3.8 or later.

## Authoritative sources

| File | What to edit |
|---|---|
| `_site_src/pages/` | One bilingual editorial fragment per page. Use `data-lang="en"` and `data-lang="fr"` on localized elements. Unmarked elements are shared. |
| `_site_src/pages.json` | English routes, page types, and the English and French title and description for each page. These values also supply social metadata. |
| `_site_src/templates/` | Shared HTML head, header, language links, and footer. |
| `_site_src/pages/software-application.json` | Shared product facts for the homepage structured data. |
| `assets/` | Shared styles, scripts, images, and release data. |

The HTML at the site root, under `articles/`, and under `fr/` and the root `sitemap.xml` are generated. To change them, edit the source and regenerate. Each output identifies its source in a comment.

- **Metadata.** Edit the page's entry in `_site_src/pages.json`. Check the title and description in both languages.
- **Release.** Update `latest_version`, `release_date`, and `windows.url` in `assets/version.json`. Use the version-matched HTTPS installer URL from the SparringPoker downloads repository. Update both language entries in `_site_src/pages/changelog.html`. The homepage installer link and its structured data use that release URL.
- **Screenshots.** Add each image once under `assets/`. Update the image reference and include a complete `data-alt-en` and `data-alt-fr` pair when translating alt text. Use paired `data-src-en` and `data-src-fr` attributes if the image files differ, and `data-href-en` / `data-href-fr` for the matching full-size links. For images with different intrinsic dimensions, supply both `data-width-en` / `data-width-fr` and `data-height-en` / `data-height-fr` with the actual pixel dimensions. The generator emits the localized `src`, `href`, `width` and `height`. Check rendered aspect ratio, image loading and enlargement in both locales. The homepage has five localized screenshot pairs covered by regression tests.
- **Verified article details.** When a guide needs additional metadata, use explicit per-locale manifest fields for the confirmed byline, actual public publication and substantive modification dates in ISO 8601 format, or a representative article-specific image under `assets/`. Extend the Article renderer and its tests when those fields are needed. Confirm dates from publication records and use crawlable image URLs.
- **Sitemap dates.** Each locale in `pages.json` can have a `lastmod` in `YYYY-MM-DD` format. Record the actual date a significant public change went live or a new page first became public. Update only the affected locales. Omit the field when the date is uncertain, as for the initial migration before its release. Confirmed dates can be recorded with the next meaningful update. Generation and routine release checks leave dates alone.

## Add a bilingual guide

1. Choose a stable lowercase, hyphenated slug and create `_site_src/pages/articles/<slug>.html`. Use `<main class="page-main" id="main-content">` for the fragment, a separate H1 for each language and `data-lang="en"` / `data-lang="fr"` on localized content. Follow the French conventions below. Use the English canonical path for links to other site pages. The generator localizes them.
2. Register `/articles/<slug>.html` in `_site_src/pages.json` with `"type": "article"`. Supply a localized SEO `title` and `description`, a short visible `card_title` and a standalone `card_summary` inside each of `en` and `fr`. The hub lists guides in manifest order. The short card title also labels the current breadcrumb. The H1 and SEO description supply the Article JSON-LD headline and description. Check that the shared preview image represents the article and use the guidance above for any verified dates or other article details.
3. Generate and check the site using the commands below. The manifest entry adds the English and French outputs, both hub cards, localized breadcrumbs, Article and BreadcrumbList JSON-LD, language alternates and both sitemap URLs. Review the two guide pages and their cards on both hubs. Follow each card and language link, confirm the breadcrumb links return to the correct localized homepage and hub, and check the layout at phone and desktop widths.
4. Run the tests and packaging check below. Review the source and generated diffs together, including both new article files, both updated hub pages and the sitemap. If preparing an IndexNow batch for review, use `python -B scripts/indexnow.py --all --dry-run` and check for the new canonical URLs.

## Conventions pour les textes français

- Écrivez comme à la table, en vouvoyant le lecteur. Gardez les termes courants du poker comme « un bot », « une range », « le board », « les blinds », « un stack », « un leak », « le showdown », « les streets », « un 3-bet », « un c-bet » et « un check-raise ». Préférez « cote du pot », « tirage » et, pour expliquer les règles, « tour d’enchères ». Gardez les noms de profils Ultra-Tight, Tight, Loose et Maniac.
- Reprenez mot pour mot les libellés de la version française de l’application quand vous indiquez une commande ou un écran. « Profils cachés » désigne le mode, « lecture des adversaires » la compétence. En prose, préférez « revoir une main », « coaching personnalisé » et « suivi des progrès ». Dans le changelog, respectez le libellé et le contexte de la version concernée.
- Distinguez les 300 premières mains gratuites avec toutes les fonctionnalités, le jeu gratuit après l’essai sur des tables 6-max et l’achat Premium unique, sans abonnement. L’import et l’export JSON des statistiques personnelles restent accessibles dans les trois cas. Les statistiques avancées et le coaching font partie des outils débloqués pendant l’essai et avec Premium.
- Employez les apostrophes, guillemets et espaces insécables de la typographie française. Pour les captures localisées, utilisez des images de l’application réelle et vérifiez les textes alternatifs dans chaque langue.

## Generate, check, and preview

```powershell
python -B _site_src/build.py
python -B _site_src/build.py --check
```

Routine generation updates recognized outputs and creates missing ones. It reports obsolete routes for manual review. Both `--check` and isolated previews include the sitemap. The one-time `--adopt-english` and `--adopt-sitemap` options apply to the original migration and require a byte match against the reviewed baseline, allowing for Windows line endings.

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

Review the source edits and generated diff together. Include any affected sources, shared assets, generated HTML and sitemap in the same commit. For a packaging check, build the checkout root with the Pages-compatible Jekyll environment and serve its output directory locally. The migration uses the Pages `jekyll-build-pages:v1.0.13` image. The artifact excludes `_site_src/`, `scripts/`, the raw Keyword Planner CSVs, and `docs/SEO_ROADMAP.md` and `docs/SEO_METRICS.md` and their rendered variants. Files in the public GitHub repository remain visible on GitHub.

During L1, the bilingual editorial regression test compares the 26 EN/FR pages against the committed public HTML at `559e97af07750c9212f4746ada5c65c45a920dc0`. It checks the main content, titles, selected SEO and social metadata, and structured data while allowing reviewed changes to shared infrastructure such as the language selector. The test requires the baseline commit in local Git history. A shallow checkout without that commit fails explicitly; obtain the reviewed history before running the suite. Update expectations only for approved content changes, and review the long-term baseline strategy when L1 is complete.

## Publication and rollback

These commands are for the maintainer after review. The last verified Pages workflow built from the root of `main`. Check the saved values in GitHub **Settings → Pages → Build and deployment → Source, Branch, Folder** before using the commands below. They assume **Deploy from a branch**, `main`, and `/(root)`. In Actions, open the last successful **Pages build and deployment** run for the live site and record its full commit SHA as the known-good deployed revision. The local branch tip, the remote branch tip, and the deployed SHA can differ.

For the current four-guide release (26 canonical URLs), follow the publication checklist in `docs/SEO_ROADMAP.md`. The historical migration branch and merge commands below are retained for the B3/B4 release only. If the reviewed release is already on `main`, use the reviewed commit SHA as the intended deployment and revert the relevant release commits individually if rollback is needed. Local packaging could not be repeated during Step 5 because Docker, Jekyll, Ruby and Bundler were unavailable. Verify the Pages workflow success and the actual production artifact against the intended revision, including exclusions, before considering indexing notifications.

1. On `seo/b3-b4-multilingual`, run the suites and freshness check above, verify the local Pages artifact, and commit the reviewed B4 files. Check the 18-entry dry run with `python -B scripts/indexnow.py --all --dry-run`.

```powershell
git switch seo/b3-b4-multilingual
git add -- _config.yml _site_src/MAINTENANCE.md _site_src/build.py _site_src/tests/test_build.py scripts/indexnow.py scripts/test_indexnow.py sitemap.xml
git diff --cached --check
git diff --cached
git commit -m "seo: generate multilingual sitemap and prepare Pages release"
```

2. Before merging, refresh the remote-tracking ref and inspect the branch and deployment differences. Replace the placeholder with the full verified deployment SHA.

```powershell
$deployed = 'KNOWN_GOOD_DEPLOYED_SHA'
git fetch origin main
git status --short --branch
git log --oneline --left-right main...origin/main
git diff --stat $deployed main
git diff --stat $deployed origin/main
git log --oneline main..seo/b3-b4-multilingual
git diff --stat main...seo/b3-b4-multilingual
```

3. Use a clean worktree. Bring local `main` up to date by fast-forward only. If that reports divergence, reconcile the branch changes with the maintainer before release. Review any legitimate changes since the branch split, and check the merge result before publishing.

```powershell
git switch main
git merge --ff-only origin/main
# Continue only if the previous command succeeded.
$preMerge = git rev-parse HEAD
git merge --no-ff --no-commit seo/b3-b4-multilingual
git diff --cached --stat
git diff --cached
```

4. If there are conflicts, resolve them while preserving legitimate changes and rerun the suites, generator check, and local Pages artifact validation on the merged tree. Run the same validation for a conflict-free merge. If the merge is unsuitable, use `git merge --abort` before committing. After publication approval, commit the merge and publish the combined result in one push.

```powershell
git commit -m "Merge B3 and B4 multilingual site migration"
$releaseMerge = git rev-parse HEAD
git push origin main
```

5. In GitHub Actions, confirm that Pages successfully deployed the intended release SHA (`$releaseMerge` for the historical migration). On production, compare the sitemap with the reviewed release (26 expected canonicals for the four-guide release). Fetch all entries and check that each returns HTTP 200 without redirects. Check the English and French homes, hubs and guides for canonical tags, reciprocal hreflang, language links, and required assets. Confirm the existing public IndexNow key and the intended exclusions.

```powershell
[xml]$sitemap = (Invoke-WebRequest -UseBasicParsing https://sparringpoker.com/sitemap.xml).Content
$urls = @($sitemap.SelectNodes('//*[local-name()="loc"]') | ForEach-Object InnerText)
[xml]$expectedSitemap = Get-Content -Raw sitemap.xml
$expectedUrls = @($expectedSitemap.SelectNodes('//*[local-name()="loc"]') | ForEach-Object InnerText)
if ($urls.Count -ne $expectedUrls.Count -or @($urls | Sort-Object -Unique).Count -ne $expectedUrls.Count -or (Compare-Object $expectedUrls $urls)) { throw 'Unexpected production sitemap' }
foreach ($url in $urls) {
    $result = Invoke-WebRequest -UseBasicParsing -Uri $url -MaximumRedirection 0
    if ($result.StatusCode -ne 200) { throw "Unexpected response for $url" }
}
python -B scripts/indexnow.py --all --dry-run
```

6. After production verification and separate notification approval, send one batch with `python -B scripts/indexnow.py --all`. Review the existing `https://sparringpoker.com/sitemap.xml` in Google Search Console and Bing Webmaster Tools. Reserve later notifications for meaningful changes.

### Rollback

Before a push, the deployed site is still the known-good release. After a successful deployment, revert the release merge in a new commit. This reverses B3 and B4 together while preserving published history. Confirm the merge SHA and compare the resulting tree with the known-good deployment before pushing. If other changes have landed, review the differences and preserve unrelated changes. Where the pre-merge branch differed from the deployed site, review any additional restores against the recorded deployment SHA before release.

```powershell
git switch main
git fetch origin main
git merge --ff-only origin/main
# Continue only after a successful fast-forward and verification of the merge SHA.
git revert -m 1 $releaseMerge
git diff --stat $deployed HEAD
git diff $deployed HEAD -- sitemap.xml robots.txt _config.yml CNAME
# Review and verify the restored Pages artifact before publishing the revert.
git push origin main
```

Confirm the rollback deployment and verify the restored English URLs, navigation, sitemap and assets in production before considering notifications.
