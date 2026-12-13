# Bing Keyword Research

The batch collector and A2.1 feasibility probe use Python 3.8 or later and the standard library. Both make read-only HTTPS requests to the official Bing Webmaster Tools JSON API.

## Run a batch collection

Edit `scripts/_seo/keywords.txt` or supply another UTF-8 file with one seed per line. Blank lines and lines beginning with `#` after trimming are ignored. Duplicate seeds are counted case-insensitively and the first occurrence determines spelling and order.

Run the following PowerShell commands from the repository root for the first authenticated acceptance run. The masked prompt uses the same account key as the feasibility probe.

```powershell
$bingKey = Read-Host 'Bing Webmaster API key' -AsSecureString
try {
    $env:BING_WEBMASTER_API_KEY = [System.Net.NetworkCredential]::new('', $bingKey).Password
    python -B .\scripts\_seo\bing_keyword_research.py --keywords .\scripts\_seo\keywords.txt --start-date 2026-09-12 --end-date 2026-12-10 --related --output-dir (Join-Path $env:USERPROFILE 'SparringPoker\seo-results')
} finally {
    Remove-Item Env:\BING_WEBMASTER_API_KEY -ErrorAction SilentlyContinue
    $bingKey.Dispose()
}
```

Add `--history` to collect the history available from Bing. Add `--country us` or `--language en-US` independently to filter the requests. Both parameters are omitted by default. This reproduced the global UI results for the A2.1 benchmark, and the metadata records it as `locale_omitted`. Worldwide coverage beyond that benchmark and date boundary inclusivity remain unverified. Bing provides no device filter through these methods. Related results can differ in size from the UI.

The CLI makes one sequential request per enabled method and seed, plus up to two retries for transient failures. The 22-seed acceptance run schedules 44 requests, or 66 with history, before retries. It respects valid `Retry-After` delays of up to 30 seconds. A longer cooldown, persistent throttling, authentication or permission errors, and blocked redirects stop further requests. Keyword-specific failures are logged in metadata and collection continues. Exit `0` means all scheduled requests completed with data or a valid unavailable response, `1` means partial or failed collection, `2` means invalid input or configuration, and `130` means interrupted collection.

### Batch outputs

Each run creates a new `bing-keywords-*` directory under `--output-dir`, which defaults to `SparringPoker/seo-results` under your home directory. The output directory must resolve outside the checkout. CSV files use UTF-8, commas, standard CSV quoting, and CRLF line endings. Collection timestamps are UTC. In CSV, `0` indicates an explicit zero on a valid record, and a blank indicates an unavailable field. Use `impressions` for UI comparisons and retain `broad_impressions` as a separate Bing metric. No-data placeholders are left blank in the batch files.

| File | Columns and contents |
|---|---|
| `keyword_summary.csv` | `requested_keyword`, `returned_keyword`, `impressions`, `broad_impressions`, `requested_start_date`, `requested_end_date`, `actual_start_date`, `actual_end_date`, `country`, `language`, `scope`, `collected_at_utc`, `source`, `status`, `error_code`, `error_detail`. One row per seed, including errors and skipped seeds. |
| `related_keywords.csv` | `seed_keyword`, `related_keyword`, both impression fields, the four requested and actual date fields, `country`, `language`, `scope`, `source`, and `status`. Created with `--related`, with one row per returned seed-to-keyword relationship. |
| `keyword_history.csv` | `requested_keyword`, `returned_keyword`, `observation_date`, `interval_start`, `interval_end`, both impression fields, `country`, `language`, `scope`, `source`, and `status`. Created with `--history` when dated observations are available. Observation gaps are preserved and interval boundaries stay blank. |
| `metadata.json` | Schema and tool versions, actual nonsecret request parameters, scope, requested summary period, per-seed history coverage, duplicate count, per-request statuses and Bing/HTTP error codes, retry counts, output row counts, and overall status. |

Bing supplies no actual date bounds in the verified summary and related responses, so those CSV fields stay blank. History follows the dates returned by Bing and can cover a different period from the summary. Review `metadata.json` first. A directory without that file represents an incomplete write. For acceptance, check the 22 summary rows, compare `impressions` with the A2.1 references, confirm that `offline poker trainer` remains blank if unavailable, and inspect the related file for the `poker trainer` relationships. Share the metadata and relevant CSVs for review.

## Run the feasibility probe

Verify `sparringpoker.com` in Bing Webmaster Tools. Open **Settings → API Access → API Key** and copy your existing key, or follow Bing's prompts to generate one. Enter it only at the masked prompt below. The key belongs to your Bing account and is separate from the public IndexNow key. [Microsoft API access guide](https://learn.microsoft.com/en-us/bingwebmaster/getting-access)

### PowerShell

Run from the repository root.

```powershell
$bingKey = Read-Host 'Bing Webmaster API key' -AsSecureString
try {
    $env:BING_WEBMASTER_API_KEY = [System.Net.NetworkCredential]::new('', $bingKey).Password
    python -B .\scripts\_seo\probe_bing.py --report-dir (Join-Path $env:USERPROFILE 'SparringPoker\seo-results')
} finally {
    Remove-Item Env:\BING_WEBMASTER_API_KEY -ErrorAction SilentlyContinue
    $bingKey.Dispose()
}
```

Use `py -3 -B` or the full path to an installed `python.exe` if the `python` command is unavailable.

### Bash

Run from the repository root.

```bash
(
    read -rsp 'Bing Webmaster API key: ' BING_WEBMASTER_API_KEY
    printf '\n'
    export BING_WEBMASTER_API_KEY
    python3 -B scripts/_seo/probe_bing.py --report-dir "$HOME/SparringPoker/seo-results"
)
```

`--report-dir` defaults to `SparringPoker/seo-results` beneath your home directory. The supplied path must resolve outside the repository checkout. Each run creates a new UTF-8 `bing-feasibility-<UTC timestamp>.json`. Share the file named on the `Shareable report` line. The JSON contains keyword data and the exact nonsecret query parameters, including whether filters were omitted or passed as empty strings. Report diagnostics use HTTP statuses and recognized Bing fault codes. The authenticated request URL, raw error text, raw account response, verification tokens, and unrelated account properties are excluded.

GitHub Pages uses Jekyll, which excludes `scripts/_seo/` from the generated site by default. Files committed to the public GitHub repository are visible on GitHub. Keep all reports and credentials outside the checkout. [Jekyll file filter](https://github.com/jekyll/jekyll/blob/v3.10.0/lib/jekyll/entry_filter.rb)

## Read the report

- `manual_reference` records the global and US UI figures with all languages and devices. The seeded trials include omitted locale parameters, explicitly empty parameters, US with language omitted or empty, and `en-US` with and without an explicit US country. `reference_coverage` lists trials eligible for a tentative comparison. `ui_comparison` reports a difference for each impression metric when the candidate scope could match. US plus `en-US` is a filtered control and is labeled `different_language_filter`. An accepted query or a numerical match alone cannot establish the API's default geographical or language scope.
- `impressions` and `broad_impressions` retain Bing's two fields separately. `data` means a keyword record has at least one usable positive metric. A valid record with only explicit zero counts is `zero_impressions`. A legitimate zero in one field remains zero even when the other field is positive. `unavailable` can reflect a null or empty result, a missing count, or a no-data record that lacks a keyword. Numeric placeholders are retained for diagnosis on such rows but excluded from UI comparisons.
- `capabilities` records the status of each tested method, the narrower date-window comparison, and the changes observed when varying country or language. A nonzero delta shows different returned counts under the tested requests. Effective market coverage and date inclusivity require separate evidence. `GetKeywordStats` supplies the dates available from Bing. The report lists observed coverage and date spacing. The documented methods expose no device filter, question keywords, newly discovered keywords, global country breakdown, or top 10 ranking URLs. [Bing API interface](https://learn.microsoft.com/en-us/dotnet/api/microsoft.bing.webmaster.api.interfaces.iwebmasterapi) · [Keyword Research UI](https://www.bing.com/webmasters/help/keyword-research-628070b6)
- The exported impressions concern Bing keyword demand. Bing's separate Search Performance report measures impressions generated by pages on the verified site. [Bing Search Performance](https://www.bing.com/webmasters/help/search-performance-c680da36)

The probe uses a 15-second request timeout and makes one attempt per trial. It stops on authentication or permission errors, throttling, or redirects. A missing key or an unverified target site also stops collection before keyword requests. Check the key and verified site in Bing Webmaster Tools for authentication errors. For throttling, review the API Access guidance and try again later. Exit `0` means at least one `GetKeyword` request returned a usable result and the probe ran to completion. Exit `1` indicates a blocked or inconclusive run, and exit `2` indicates a command-line or report-directory error. Review the report for the evidence about global scope, individual failures, and unresolved questions. [Bing fault codes](https://learn.microsoft.com/en-us/dotnet/api/microsoft.bing.webmaster.api.interfaces.apierrorcode?view=bing-webmaster-dotnet)

## Run offline tests

```text
python -B -m unittest discover -s scripts/_seo
python -B -m unittest discover -s scripts
```
