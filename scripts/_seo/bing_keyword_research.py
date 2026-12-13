"""Collect keyword research from the Bing Webmaster Tools API."""

import argparse
from collections import Counter
import csv
from datetime import date, datetime, timezone
import io
import json
import os
from pathlib import Path
import re
import sys
from tempfile import mkdtemp

from bing_api import BingApi, DATA_STATUSES, ENDPOINT, contains_key
from local_output import KEY_ENV, ROOT, private_report_dir


VERSION = "1.0.0"
SOURCE = "bing_webmaster_keyword_research"
MAX_RETRIES = 2
SUCCESS_STATUSES = DATA_STATUSES | {"unavailable"}
STOP_STATUSES = {"authentication_error", "permission_error", "rate_limited", "redirect_blocked"}
METRICS = ("impressions", "broad_impressions")
PERIOD = ("requested_start_date", "requested_end_date", "actual_start_date", "actual_end_date")
FILTERS = ("country", "language", "scope")
SUMMARY_FIELDS = ("requested_keyword", "returned_keyword", *METRICS, *PERIOD, *FILTERS,
                  "collected_at_utc", "source", "status", "error_code", "error_detail")
RELATED_FIELDS = ("seed_keyword", "related_keyword", *METRICS, *PERIOD, *FILTERS, "source", "status")
HISTORY_FIELDS = ("requested_keyword", "returned_keyword", "observation_date", "interval_start", "interval_end",
                  *METRICS, *FILTERS, "source", "status")


def now():
    return datetime.now(timezone.utc)


def parse_keywords(path):
    unique = {}
    duplicates = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        keyword = line.strip()
        if not keyword or keyword.startswith("#"):
            continue
        key = keyword.casefold()
        if key in unique:
            duplicates += 1
        else:
            unique[key] = keyword
    return list(unique.values()), duplicates


def parse_date(value):
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError:
            pass
    raise argparse.ArgumentTypeError("enter a valid date in YYYY-MM-DD format")


def metrics(record):
    # Keep explicit zeros for valid rows and drop Bing's no-data placeholders.
    return {field: record.get(field) if record["status"] in DATA_STATUSES else None for field in METRICS}


def collect(client, keywords, start, end, locale, related, history):
    filters = {**locale, "scope": "explicit_locale" if locale else "locale_omitted"}
    period = {"requested_start_date": start, "requested_end_date": end}
    common = {**filters, "source": SOURCE}
    methods = ["GetKeyword"]
    if related:
        methods.append("GetRelatedKeywords")
    if history:
        methods.append("GetKeywordStats")

    summary, related_rows, history_rows, outcomes = [], [], [], []
    stop_reason = None
    for keyword in keywords:
        for method in methods:
            parameters = {"q": keyword, **locale}
            if method != "GetKeywordStats":
                parameters.update(startDate=start, endDate=end)
            entry = {"method": method, "parameters": parameters, "retry_count": 0}
            data = None
            if not stop_reason:
                try:
                    response = client.get(method, parameters, retries=MAX_RETRIES)
                except KeyboardInterrupt:
                    stop_reason = "interrupted"
                    entry["status"] = "interrupted"
                else:
                    data = response["data"]
                    entry.update({key: value for key, value in response.items() if key != "data"})
                    entry["collected_at_utc"] = now().isoformat()
                    if entry["status"] in STOP_STATUSES or entry.get("retry_wait_exceeds_limit"):
                        stop_reason = entry["status"]
            status = entry.setdefault("status", "skipped")
            if status == "skipped":
                entry["reason"] = stop_reason
            if method == "GetKeyword":
                summary.append({**common, **period, **metrics(data or {"status": status}), "requested_keyword": keyword,
                                "returned_keyword": (data or {}).get("returned_keyword"), "status": status,
                                "collected_at_utc": entry.get("collected_at_utc"),
                                "error_code": entry.get("bing_error_code") if status not in SUCCESS_STATUSES else None,
                                "error_detail": (entry.get("reason") or status) if status not in SUCCESS_STATUSES else None})
            elif method == "GetRelatedKeywords":
                rows = [{**common, **period, **metrics(row), "seed_keyword": keyword,
                         "related_keyword": row["returned_keyword"], "status": row["status"]}
                        for row in data or [] if row["returned_keyword"]]
                related_rows.extend(rows)
                entry["exported_rows"] = len(rows)
            else:
                rows = [{**common, **metrics(row), "requested_keyword": keyword,
                         "returned_keyword": row["returned_keyword"], "observation_date": row["observation_date"],
                         "status": row["status"]} for row in data or [] if row["observation_date"]]
                history_rows.extend(rows)
                dates = sorted(row["observation_date"] for row in rows)
                entry["exported_rows"] = len(rows)
                entry["observed_history_coverage"] = {"first": dates[0], "last": dates[-1]} if dates else None
            outcomes.append(entry)

    counts = dict(Counter(entry["status"] for entry in outcomes))
    successful = sum(counts.get(status, 0) for status in SUCCESS_STATUSES)
    if stop_reason == "interrupted":
        status = "interrupted"
    elif successful == len(outcomes) and not stop_reason:
        status = "complete"
    elif successful or any(row["status"] in DATA_STATUSES for row in summary + related_rows + history_rows):
        status = "partial"
    else:
        status = "failed"
    return (summary, related_rows, history_rows), {"status": status, "stop_reason": stop_reason,
                                                   "outcome_counts": counts, "requests": outcomes}


def csv_text(fields, rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def write_exports(directory, datasets, metadata, api_key):
    summary, related, history = datasets
    files = {"keyword_summary.csv": csv_text(SUMMARY_FIELDS, summary)}
    if metadata["optional_collections"]["related"]:
        files["related_keywords.csv"] = csv_text(RELATED_FIELDS, related)
    if metadata["optional_collections"]["history"] and history:
        files["keyword_history.csv"] = csv_text(HISTORY_FIELDS, history)
    row_counts = {"keyword_summary.csv": len(summary), "related_keywords.csv": len(related),
                  "keyword_history.csv": len(history)}
    metadata["exports"] = {name: row_counts[name] for name in files}
    manifest = json.dumps(metadata, ensure_ascii=False, indent=2) + "\n"
    if any(contains_key(payload, api_key) for payload in (*files.values(), manifest)):
        raise ValueError("An export could not be sanitized")
    directory = private_report_dir(directory, ROOT)
    for name, payload in files.items():
        with (directory / name).open("x", encoding="utf-8", newline="") as output:
            output.write(payload)
    temporary = directory / "metadata.json.tmp"
    with temporary.open("x", encoding="utf-8", newline="\n") as output:
        output.write(manifest)
    temporary.rename(directory / "metadata.json")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keywords", type=Path, required=True, help="UTF-8 keyword list")
    parser.add_argument("--start-date", type=parse_date, required=True)
    parser.add_argument("--end-date", type=parse_date, required=True)
    parser.add_argument("--country", help="two-letter country code such as us")
    parser.add_argument("--language", help="language tag such as en-US")
    parser.add_argument("--related", action="store_true", help="collect related keywords for each seed")
    parser.add_argument("--history", action="store_true", help="collect the available history for each seed")
    parser.add_argument("--output-dir", type=Path, default=Path.home() / "SparringPoker" / "seo-results",
                        help="parent directory outside the checkout for each new dataset")
    args = parser.parse_args(argv)
    if args.start_date > args.end_date:
        parser.error("--start-date must be on or before --end-date")
    if args.country is not None and not re.fullmatch(r"[A-Za-z]{2}", args.country):
        parser.error("--country must be a two-letter code")
    if args.language is not None and not re.fullmatch(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", args.language):
        parser.error("--language must be a language tag such as en-US")
    locale = {key: value for key, value in {"country": args.country, "language": args.language}.items() if value is not None}
    try:
        output_dir = private_report_dir(args.output_dir, ROOT)
    except (OSError, RuntimeError, ValueError):
        parser.error("--output-dir must resolve to a directory outside the checkout")
    try:
        keywords, duplicates = parse_keywords(args.keywords)
    except (OSError, UnicodeError):
        parser.error("--keywords must be a readable UTF-8 file")
    if not keywords:
        parser.error("--keywords must contain at least one keyword")
    api_key = os.environ.get(KEY_ENV, "").strip()
    if not api_key:
        parser.error(f"set {KEY_ENV} in the local process environment")
    if any(contains_key(value, api_key) for value in [*keywords, str(output_dir), *locale.values()]):
        parser.error("credential text is present in a collection input")

    started = now()
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        output_dir = private_report_dir(output_dir, ROOT)
        directory = Path(mkdtemp(prefix=f"bing-keywords-{started:%Y%m%dT%H%M%SZ}-", dir=output_dir))
    except (OSError, RuntimeError, ValueError):
        print("Could not create a private collection directory.", file=sys.stderr)
        return 1
    print(f"Dataset directory | {directory}", flush=True)
    datasets, outcomes = collect(BingApi(api_key), keywords, args.start_date, args.end_date,
                                 locale, args.related, args.history)
    metadata = {
        "schema_version": 1,
        "tool_version": VERSION,
        "source": SOURCE,
        "endpoint": ENDPOINT,
        "started_at_utc": started.isoformat(),
        "finished_at_utc": now().isoformat(),
        "requested_summary_period": {"start_date": args.start_date, "end_date": args.end_date},
        "requested_locale": locale,
        "omitted_locale_parameters": [name for name in ("country", "language") if name not in locale],
        "supported_filters": ["country", "language"],
        "unsupported_filters": ["device"],
        "date_range_methods": ["GetKeyword", "GetRelatedKeywords"],
        "optional_collections": {"related": args.related, "history": args.history},
        "unique_seed_count": len(keywords),
        "duplicate_seed_count": duplicates,
        **outcomes,
    }
    try:
        write_exports(directory, datasets, metadata, api_key)
    except (OSError, RuntimeError, ValueError):
        print("Could not finish writing the dataset safely. Treat the directory as incomplete.", file=sys.stderr)
        return 1
    print(f"Collection {metadata['status']} | {len(keywords)} seeds, {duplicates} duplicate lines skipped")
    print("Request outcomes | " + ", ".join(f"{key}={value}" for key, value in sorted(metadata["outcome_counts"].items())))
    return {"complete": 0, "interrupted": 130}.get(metadata["status"], 1)


if __name__ == "__main__":
    sys.exit(main())
