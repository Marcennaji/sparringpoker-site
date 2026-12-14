# B3.1 pilot preview

The pilot uses Python's standard library. Run these PowerShell commands from the repository root on the local B3/B4 branch.

```powershell
$preview = Join-Path $env:TEMP ('sparring-b3-pilot-' + [guid]::NewGuid().ToString('N'))
python -B _site_src/build.py --output-dir $preview
python -B _site_src/build.py --output-dir $preview --check
python -B -m http.server 8000 --bind 127.0.0.1 --directory $preview
```

Open `http://127.0.0.1:8000/`, `/fr/`, `/articles/how-to-practice-poker-offline.html`, and `/fr/articles/how-to-practice-poker-offline.html`. The two language links work within each pilot pair. Other page links point to their planned destinations, which are outside this four-page preview.

The preview writer requires a new directory outside the checkout. After editing a source, run the same commands with a fresh directory name. Use `--check` to see whether an existing preview matches its inputs. This mode does not write files. Preview files and the input-hash manifest belong in the temporary directory.

Edit `pages/index.html` or `pages/articles/how-to-practice-poker-offline.html` under this directory for editorial changes. Use `data-lang="en"` and `data-lang="fr"` on paired markup. Unmarked elements are shared. Use complete `data-alt-en` and `data-alt-fr` pairs for localized image text. The same convention applies to `src`, `href`, and `aria-label`. Shared structure lives in `templates/` and metadata in `pages.json`. The installer target comes from `assets/version.json` in the repository root. The preview copies shared assets and uses its own `preview/site.js`.

Run the pilot tests from `_site_src` with `python -B -m unittest discover -s tests`.
