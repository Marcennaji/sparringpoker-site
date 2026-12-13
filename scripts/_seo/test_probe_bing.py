from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import bing_api
import probe_bing as probe


NOW = datetime(2026, 12, 13, tzinfo=timezone.utc)
API_KEY = "example-private+key&value"


def fake_bing_reply(method, parameters):
    keyword = parameters.get("q")
    if method == "GetUserSites":
        value = [
            {"Url": "https://sparringpoker.com/", "IsVerified": True, "AuthenticationCode": "verification-secret"},
            {"Url": "https://other.example/", "IsVerified": True, "DnsVerificationCode": "dns-secret"},
        ]
    elif method == "GetKeyword" and parameters.get("country") == "":
        return bing_api.result("invalid_parameters", 400, 8)
    elif method == "GetKeyword":
        impressions = probe.REFERENCE[keyword].get("us" if parameters.get("country") else "global")
        if parameters.get("language"):
            impressions = 100
        if parameters["startDate"] == probe.NARROW_START:
            impressions = 50
        value = {"Query": keyword if impressions is not None else None, "Impressions": impressions or 0,
                 "BroadImpressions": impressions * 2 if impressions is not None else 0}
    elif method == "GetKeywordStats":
        value = [{"Query": keyword, "Date": day, "Impressions": 11, "BroadImpressions": 22}
                 for day in ("2026-09-12", "2026-09-19")]
    else:
        value = [{"Query": "póquer", "Impressions": 12, "BroadImpressions": 34}, {"Query": API_KEY}]
    return bing_api.normalize_response(method, 200, json.dumps({"d": value}), API_KEY)


class ProbeTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.parent = Path(temporary.name).resolve()
        self.repo = self.parent / "repository"
        self.repo.mkdir()
        override = patch.object(probe, "ROOT", self.repo)
        override.start()
        self.addCleanup(override.stop)
        self.output = self.parent / "reports"

    def run_cli(self, environment, *args):
        output, error = StringIO(), StringIO()
        with patch.dict(os.environ, {probe.KEY_ENV: "", **environment}), redirect_stdout(output), redirect_stderr(error):
            try:
                status = probe.main(list(args))
            except SystemExit as exc:
                status = exc.code
        return status, output.getvalue(), error.getvalue()

    def test_report_contains_both_metrics_and_distinguishes_scope(self):
        with patch.object(probe, "BingApi") as client:
            client.return_value.get.side_effect = fake_bing_reply
            status, stdout, stderr = self.run_cli({probe.KEY_ENV: API_KEY}, "--report-dir", str(self.output))
        self.assertEqual(status, 0)
        self.assertFalse(stderr)
        path, = self.output.glob("*.json")
        self.assertIn(str(path), stdout)
        payload = path.read_text(encoding="utf-8")
        self.assertIn("póquer", payload)
        for secret in (API_KEY, "verification-secret", "dns-secret", "other.example", "apikey=", str(self.output)):
            self.assertNotIn(secret, payload)
            self.assertNotIn(secret, stderr)
        self.assertNotIn(API_KEY, stdout)

        report = json.loads(payload)
        self.assertEqual(report["capabilities"]["global_scope"], "unverified")
        self.assertEqual(report["capabilities"]["us_all_languages_scope"], "unverified")
        self.assertEqual(report["capabilities"]["ui_impressions_metric"], "unverified")
        attempts = {(row["trial"], row["parameters"].get("q")): row for row in report["requests"]}
        self.assertNotIn("country", attempts["locale_omitted", probe.SEED]["parameters"])
        self.assertEqual(attempts["locale_empty", probe.SEED]["parameters"]["language"], "")
        self.assertNotIn("country", attempts["en_us_country_omitted", probe.SEED]["parameters"])
        self.assertNotIn("language", attempts["us_language_omitted", probe.SEED]["parameters"])
        self.assertEqual(attempts["us_language_empty", probe.SEED]["parameters"]["language"], "")
        self.assertEqual(attempts["us_en_us", probe.SEED]["ui_comparison"]["comparability"], "different_language_filter")
        self.assertEqual(attempts["us_en_us", probe.SEED]["ui_comparison"]["metrics"], {})

        global_result = attempts["locale_omitted", probe.SEED]
        self.assertEqual(global_result["data"]["impressions"], 398)
        self.assertEqual(global_result["data"]["broad_impressions"], 796)
        self.assertEqual(global_result["ui_comparison"]["metrics"]["broad_impressions"]["difference_if_scope_matches"], 398)
        self.assertEqual(attempts["us_language_omitted", "poker training"]["ui_comparison"]["ui_impressions"], 39)
        nd = attempts["locale_omitted", "offline poker trainer"]
        self.assertEqual(nd["status"], "unavailable")
        self.assertEqual(nd["ui_comparison"]["metrics"], {})
        self.assertEqual(attempts["locale_omitted", "poker simulator"]["ui_comparison"]["reference_status"], "approximate")
        date_check = next(entry for entry in report["capabilities"]["tested_parameter_changes"] if entry["varied_parameter"] == "startDate")
        self.assertEqual(date_check["metric_deltas"], {"impressions": -348, "broad_impressions": -696})
        history = next(row for row in report["requests"] if row["method"] == "GetKeywordStats")
        self.assertEqual(history["parameters"], {"q": probe.SEED})
        self.assertEqual(report["capabilities"]["methods"]["GetKeywordStats"]["returned_series"][0]["observed_day_spacings"], [7])
        self.assertEqual(report["capabilities"]["methods"]["GetRelatedKeywords"]["rows_with_broad_impressions"], 1)

    def test_usable_empty_locale_is_selected_after_omitted_locale_lacks_data(self):
        def responder(method, parameters):
            if method == "GetKeyword" and parameters.get("country") is None:
                return bing_api.result("unavailable", 200)
            if method == "GetKeyword" and parameters.get("country") == "":
                return bing_api.result("data", 200, data={"returned_keyword": parameters["q"],
                    "impressions": 4, "broad_impressions": 8, "status": "data"})
            return fake_bing_reply(method, parameters)

        with patch.object(probe, "BingApi") as client:
            client.return_value.get.side_effect = responder
            report = probe.collect(client.return_value, NOW)
        coverage = next(row for row in report["reference_coverage"] if row["ui_scope"] == "global" and row["keyword"] == "poker training")
        follow_up = report["requests"][coverage["candidate_request_ids"][0] - 1]
        self.assertEqual(follow_up["parameters"]["country"], "")
        self.assertEqual(follow_up["parameters"]["language"], "")

    def test_market_only_results_are_never_reported_as_global(self):
        def responder(method, parameters):
            if method == "GetKeyword" and (parameters.get("country"), parameters.get("language")) != ("us", "en-US"):
                return bing_api.result("invalid_parameters", 400, 8)
            return fake_bing_reply(method, parameters)

        with patch.object(probe, "BingApi") as client:
            client.return_value.get.side_effect = responder
            report = probe.collect(client.return_value, NOW)
        market_rows = [row for row in report["requests"] if row["trial"] == "us_en_us"]
        self.assertEqual(len(market_rows), 3)
        self.assertTrue(all(row["ui_comparison"]["comparability"] == "different_language_filter" for row in market_rows))
        self.assertEqual(report["capabilities"]["global_scope"], "unverified")

    def test_missing_key_and_failed_authentication_stop_before_keyword_calls(self):
        with patch.object(probe, "BingApi") as client:
            status, stdout, stderr = self.run_cli({}, "--report-dir", str(self.output))
        client.assert_not_called()
        self.assertEqual(status, 1)
        self.assertFalse(stderr)
        self.assertIn("missing_api_key", stdout)
        path, = self.output.glob("*.json")
        report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(len(report["requests"]), 1)

        for auth_result, reason in ((bing_api.result("authentication_error", 400, 3), "authentication_error"),
                                    (bing_api.result("authenticated", 200, data={"target_site_verified": False}), "target_site_not_verified")):
            with self.subTest(reason=reason), patch.object(probe, "BingApi") as client:
                client.return_value.get.return_value = auth_result
                report = probe.collect(client.return_value, NOW)
                self.assertEqual(report["stop_reason"], reason)
                client.return_value.get.assert_called_once_with("GetUserSites", {})

    def test_throttling_is_reported_without_more_calls(self):
        with patch.object(probe, "BingApi") as client:
            client.return_value.get.side_effect = [fake_bing_reply("GetUserSites", {}), bing_api.result("rate_limited", 429)]
            report = probe.collect(client.return_value, NOW)
        self.assertEqual(report["stop_reason"], "rate_limited")
        self.assertEqual(len(report["requests"]), 2)

    def test_report_path_inside_checkout_is_rejected_before_network(self):
        relative = Path(os.path.relpath(self.repo / "nested" / "report", Path.cwd()))
        for directory in (self.repo, relative, self.parent / "reports" / ".." / "repository" / "nested"):
            with self.subTest(directory=directory), patch.object(probe, "BingApi") as client:
                status, _, error = self.run_cli({probe.KEY_ENV: API_KEY}, "--report-dir", str(directory))
                self.assertEqual(status, 2)
                self.assertIn("outside the repository checkout", error)
                client.assert_not_called()
        self.assertEqual(list(self.repo.iterdir()), [])

    def test_report_path_through_directory_symlink_is_rejected(self):
        alias = self.parent / "alias"
        try:
            alias.symlink_to(self.repo, target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) != 1314:
                raise
            # Windows junctions also exercise resolution without symlink privileges.
            import _winapi
            _winapi.CreateJunction(str(self.repo), str(alias))
        status, _, error = self.run_cli({}, "--report-dir", str(alias / "nested"))
        self.assertEqual(status, 2)
        self.assertIn("outside the repository checkout", error)
        self.assertEqual(list(self.repo.iterdir()), [])

    def test_report_writes_are_exclusive_and_redaction_fails_closed(self):
        path = probe.write_report(self.output, {"example": "póquer"}, NOW, API_KEY)
        with self.assertRaises(FileExistsError):
            probe.write_report(self.output, {"example": "other"}, NOW, API_KEY)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), {"example": "póquer"})
        with self.assertRaisesRegex(ValueError, "could not be sanitized"):
            probe.write_report(self.output, {"example": API_KEY}, NOW, API_KEY)


if __name__ == "__main__":
    unittest.main()
