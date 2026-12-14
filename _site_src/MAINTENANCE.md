# Localized site generation

Run these commands from the repository root on the local B3/B4 branch. Python 3.8 or later is sufficient. The checkout contains the generated English and French HTML.

```powershell
python -B _site_src/build.py
python -B _site_src/build.py --check
```

For the first migration of a clean bilingual checkout only, use `python -B _site_src/build.py --adopt-english`. The generator checks the nine original English files against `legacy-english.json` before replacing them. It refuses to overwrite an unrelated file and reports retired routes for manual review. Keep generated HTML with its inputs when preparing a commit.

## Isolated preview

```powershell
$preview = Join-Path $env:TEMP ('sparring-b3-preview-' + [guid]::NewGuid().ToString('N'))
python -B _site_src/build.py --output-dir $preview
python -B _site_src/build.py --output-dir $preview --check
python -B -m http.server 8001 --bind 127.0.0.1 --directory $preview
```

Open `http://127.0.0.1:8001/` or `/fr/`. The preview contains all 18 localized pages and one copy of their shared assets. It stays outside the checkout.

The preview writer requires a new directory outside the checkout. After editing a source, run the same commands with a fresh directory name. Use `--check` to see whether an existing preview matches its inputs. This mode does not write files. Preview files and the input-hash manifest belong in the temporary directory.

## Edit content and release details

Edit one bilingual fragment under `pages/` for each page. Use `data-lang="en"` and `data-lang="fr"` on paired markup. Unmarked elements are shared. Use complete `data-alt-en` and `data-alt-fr` pairs for localized image text. The same convention applies to `src`, `href`, and `aria-label`. Add screenshots once under `assets/`. Shared structure lives in `templates/`, and metadata and routes live in `pages.json`. For a new release, update `assets/version.json` and the bilingual changelog source. The installer URL in the homepage and its structured data is taken from the release metadata.

When adding an article in a subsequent stage, put its bilingual fragment under `pages/articles/` and record its English route and both metadata sets in `pages.json`. Regenerate and check both outputs.

Run the site tests from `_site_src` with `python -B -m unittest discover -s tests`. Keep the migration local until B3.3 and B4 have been reviewed.
