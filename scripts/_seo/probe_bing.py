"""Run the read-only Bing Keyword Research feasibility check and write a private report."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys

from bing_api import BingApi, DATA_STATUSES, ENDPOINT, TARGET_SITE, contains_key, result


ROOT = Path(__file__).resolve().parents[2]
KEY_ENV = "BING_WEBMASTER_API_KEY"
START_DATE = "2026-09-12"
END_DATE = "2026-12-10"
NARROW_START = "2026-11-12"
SEED = "poker trainer"
METRICS = ("impressions", "broad_impressions")
REFERENCE = {
    SEED: {"global": 398, "us": 142},
    "poker training": {"global": 91, "us": 39},
    "poker simulator": {"global": 2600, "us": 277},
    "offline poker trainer": {"global": None},
}
LOCALE_TRIALS = (
    ("locale_omitted", {}, "global"),
    ("locale_empty", {"country": "", "language": ""}, "global"),
    ("us_language_omitted", {"country": "us"}, "us"),
    ("us_language_empty", {"country": "us", "language": ""}, "us"),
    ("en_us_country_omitted", {"language": "en-US"}, None),
    ("us_en_us", {"country": "us", "language": "en-US"}, "us"),
)
STOP_STATUSES = {"authentication_error", "permission_error", "rate_limited", "redirect_blocked"}


def reference_comparison(keyword, scope, attempt):
    expected = REFERENCE[keyword][scope]
    approximate = (keyword, scope) == ("poker simulator", "global")
    scope_status = "different_language_filter" if attempt["parameters"].get("language") else "scope_unverified"
    comparison = {
        "ui_scope": scope,
        "ui_impressions": expected,
        "reference_status": "unavailable" if expected is None else "approximate" if approximate else "exact",
        "comparability": scope_status,
        "metrics": {},
    }
    if expected is None or attempt["status"] not in DATA_STATUSES or scope_status == "different_language_filter":
        return comparison
    for metric in METRICS:
        value = attempt["data"][metric]
        if value is not None:
            comparison["metrics"][metric] = {
                "difference_if_scope_matches": value - expected,
                "numerical_match": "approximate_reference" if approximate else "equal" if value == expected else "different",
            }
    return comparison


def contrast(label, first, second):
    changes = {}
    if first["status"] in DATA_STATUSES and second["status"] in DATA_STATUSES:
        for metric in METRICS:
            earlier, later = first["data"][metric], second["data"][metric]
            if earlier is not None and later is not None:
                changes[metric] = later - earlier
    return {"varied_parameter": label, "request_ids": [first["id"], second["id"]], "metric_deltas": changes}


def preferred_trial(attempts):
    for status in ("data", "zero_impressions", "unavailable"):
        for attempt in attempts:
            if attempt["status"] == status:
                return attempt
    return None


def reference_coverage(attempts):
    coverage = []
    for keyword, scopes in REFERENCE.items():
        for scope in scopes:
            candidates = [
                attempt["id"] for attempt in attempts
                if attempt["parameters"].get("q") == keyword
                and attempt.get("ui_comparison", {}).get("ui_scope") == scope
                and attempt["ui_comparison"]["comparability"] == "scope_unverified"
            ]
            coverage.append({"keyword": keyword, "ui_scope": scope, "candidate_request_ids": candidates,
                             "status": "scope_unverified" if candidates else "not_attempted_in_candidate_scope"})
    return coverage


def method_findings(attempts):
    findings = {}
    for method in ("GetUserSites", "GetKeyword", "GetRelatedKeywords", "GetKeywordStats"):
        requests = [item for item in attempts if item["method"] == method]
        finding = {
            "observed_statuses": dict(Counter(item["status"] for item in requests)),
            "request_ids": [item["id"] for item in requests],
        }
        if method == "GetRelatedKeywords":
            records = [row for item in requests for row in item["data"] or []]
            finding["returned_keyword_count"] = sum(row["returned_keyword"] is not None for row in records)
            finding["rows_with_impressions"] = sum(row["status"] in DATA_STATUSES and row["impressions"] is not None for row in records)
            finding["rows_with_broad_impressions"] = sum(row["status"] in DATA_STATUSES and row["broad_impressions"] is not None for row in records)
        if method == "GetKeywordStats":
            series = []
            for item in requests:
                dates = sorted({row["observation_date"] for row in item["data"] or [] if row["status"] in DATA_STATUSES})
                if dates:
                    day_labels = sorted({datetime.fromisoformat(value).date() for value in dates})
                    spacings = sorted({(second - first).days for first, second in zip(day_labels, day_labels[1:])})
                    series.append({"request_id": item["id"], "first_date": dates[0], "last_date": dates[-1], "observed_day_spacings": spacings})
            finding["returned_series"] = series
        findings[method] = finding
    return findings


def collect(client, timestamp):
    attempts = []
    checks = []
    stop_reason = None

    def run(method, trial, parameters, ui_scope=None):
        nonlocal stop_reason
        response = client.get(method, parameters) if client is not None else result("missing_api_key")
        attempt = {"id": len(attempts) + 1, "method": method, "trial": trial, "parameters": parameters, **response}
        if ui_scope is not None:
            attempt["ui_comparison"] = reference_comparison(parameters["q"], ui_scope, attempt)
        attempts.append(attempt)
        if response["status"] in STOP_STATUSES:
            stop_reason = response["status"]
        return attempt

    authentication = run("GetUserSites", "authentication", {})
    if authentication["status"] != "authenticated":
        stop_reason = authentication["status"]
    elif not authentication["data"]["target_site_verified"]:
        stop_reason = "target_site_not_verified"

    if not stop_reason:
        base_dates = {"startDate": START_DATE, "endDate": END_DATE}
        seed_attempts = {}
        for trial, locale, ui_scope in LOCALE_TRIALS:
            if stop_reason:
                break
            sample = run("GetKeyword", trial, {"q": SEED, **base_dates, **locale}, ui_scope)
            seed_attempts[trial] = sample
            if sample["status"] == "unsupported_endpoint":
                break
        for label, first, second in (
            ("omitted_vs_empty_locale", "locale_omitted", "locale_empty"),
            ("country_with_language_omitted", "locale_omitted", "us_language_omitted"),
            ("country_with_language_empty", "locale_empty", "us_language_empty"),
            ("country_with_en_US_language", "en_us_country_omitted", "us_en_us"),
            ("language_with_us_country", "us_language_omitted", "us_en_us"),
            ("language_with_country_omitted", "locale_omitted", "en_us_country_omitted"),
        ):
            if first in seed_attempts and second in seed_attempts:
                checks.append(contrast(label, seed_attempts[first], seed_attempts[second]))

        selected = {}
        for scope, trials in (
            ("global", ("locale_omitted", "locale_empty")),
            ("us", ("us_language_omitted", "us_language_empty")),
        ):
            candidates = [seed_attempts[trial] for trial in trials if trial in seed_attempts]
            sample = preferred_trial(candidates)
            if sample is None:
                continue
            selected[scope] = sample
            for keyword in REFERENCE:
                if stop_reason:
                    break
                if keyword != SEED and scope in REFERENCE[keyword]:
                    run("GetKeyword", sample["trial"], {**sample["parameters"], "q": keyword}, scope)

        market = seed_attempts.get("us_en_us")
        country_status = selected.get("us", {}).get("status")
        if not stop_reason and market is not None and market["status"] in DATA_STATUSES and country_status not in DATA_STATUSES:
            for keyword in ("poker training", "poker simulator"):
                if stop_reason:
                    break
                run("GetKeyword", "us_en_us", {**market["parameters"], "q": keyword}, "us")

        sample = preferred_trial(list(selected.values()) + list(seed_attempts.values()))
        locale = {"country": "us", "language": "en-US"}
        if sample is not None and sample["status"] in DATA_STATUSES:
            locale = {key: value for key, value in sample["parameters"].items() if key in {"country", "language"}}
            if not stop_reason:
                narrow = run("GetKeyword", f"{sample['trial']}_narrower_dates", {**sample["parameters"], "startDate": NARROW_START})
                checks.append(contrast("startDate", sample, narrow))
        for method, dates in (("GetKeywordStats", {}), ("GetRelatedKeywords", base_dates)):
            if stop_reason:
                break
            feature = run(method, "feature_check", {"q": SEED, **locale, **dates})
            explicit_market = {"country": "us", "language": "en-US"}
            if (not stop_reason and locale != explicit_market and market is not None and market["status"] in DATA_STATUSES
                    and feature["status"] in {"unavailable", "invalid_parameters", "invalid_request"}):
                run(method, "feature_check_us_en_us", {"q": SEED, **explicit_market, **dates})

    return {
        "report_version": 1,
        "started_at_utc": timestamp.isoformat(),
        "source": ENDPOINT,
        "target_site": TARGET_SITE,
        "stop_reason": stop_reason,
        "manual_reference": {
            "source": "Bing Webmaster Tools Keyword Research UI",
            "start_date": START_DATE,
            "end_date": END_DATE,
            "locales": {
                "global": {"country": "all", "language": "all", "device": "all"},
                "us": {"country": "United States", "language": "all", "device": "all"},
            },
            "impressions": REFERENCE,
            "approximate": [{"keyword": "poker simulator", "scope": "global"}],
        },
        "capabilities": {
            "methods": method_findings(attempts),
            "tested_parameter_changes": checks,
            "global_scope": "unverified",
            "us_all_languages_scope": "unverified",
            "ui_impressions_metric": "unverified",
            "device_filter": "not_exposed_by_documented_methods",
            "ui_features_with_no_documented_public_method": ["question_keywords", "newly_discovered_keywords", "country_breakdown", "top_10_urls"],
        },
        "unresolved_questions": [
            "Do omitted or empty locale parameters return global totals or an implicit market?",
            "Does a US request without a language filter cover all languages?",
            "Which impression field and date boundaries match the UI?",
            "Do the history timestamps label a day or an interval, and what is the available retention?",
            "What rate limits apply to these keyword operations?",
        ],
        "reference_coverage": reference_coverage(attempts),
        "requests": attempts,
    }


def private_report_dir(path):
    directory = path.expanduser().resolve()
    if directory == ROOT or ROOT in directory.parents:
        raise ValueError("The report directory must resolve outside the repository checkout.")
    return directory


def write_report(directory, report, timestamp, api_key):
    directory = private_report_dir(directory)
    directory.mkdir(parents=True, exist_ok=True)
    directory = private_report_dir(directory)
    path = directory / f"bing-feasibility-{timestamp:%Y%m%dT%H%M%S.%fZ}.json"
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if contains_key(payload, api_key):
        raise ValueError("The report could not be sanitized. No report was written.")
    with path.open("x", encoding="utf-8", newline="\n") as output:
        output.write(payload)
    return path


def print_summary(report):
    for attempt in report["requests"]:
        keyword = attempt["parameters"].get("q")
        label = f" | {keyword}" if keyword else ""
        detail = ""
        if attempt["method"] == "GetKeyword" and attempt["status"] in DATA_STATUSES:
            data = attempt["data"]
            impressions = data["impressions"] if data["impressions"] is not None else "unavailable"
            broad = data["broad_impressions"] if data["broad_impressions"] is not None else "unavailable"
            detail = f" (Impressions={impressions}, BroadImpressions={broad})"
        elif isinstance(attempt["data"], list):
            detail = f" ({len(attempt['data'])} normalized rows)"
        print(f"{attempt['method']} | {attempt['trial']}{label} | {attempt['status']}{detail}")
    if report["stop_reason"]:
        print(f"Probe stopped | {report['stop_reason']}")
    print("Review the report to determine scope and which metric matches the UI.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-dir", type=Path, default=Path.home() / "SparringPoker" / "seo-results",
                        help="directory outside the checkout for the sanitized JSON report")
    args = parser.parse_args(argv)
    try:
        directory = private_report_dir(args.report_dir)
    except ValueError:
        parser.error("The report directory must resolve outside the repository checkout.")
    except (OSError, RuntimeError):
        parser.error("The report directory could not be resolved.")

    timestamp = datetime.now(timezone.utc)
    api_key = os.environ.get(KEY_ENV, "").strip()
    report = collect(BingApi(api_key) if api_key else None, timestamp)
    try:
        path = write_report(directory, report, timestamp, api_key)
    except (OSError, ValueError, RuntimeError):
        print("Could not safely write a new feasibility report in the selected directory.", file=sys.stderr)
        return 1
    print_summary(report)
    print(f"Shareable report | {path if not contains_key(str(path), api_key) else path.name}")
    usable_data = any(item["method"] == "GetKeyword" and item["status"] in DATA_STATUSES for item in report["requests"])
    return 0 if usable_data and not report["stop_reason"] else 1


if __name__ == "__main__":
    sys.exit(main())
