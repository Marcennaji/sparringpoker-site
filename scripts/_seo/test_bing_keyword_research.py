from contextlib import redirect_stderr, redirect_stdout
import csv
from email.message import Message
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

import bing_api
import bing_keyword_research as batch


KEY = "test-key+private/value"
START, END = "2026-09-12", "2026-12-10"


def reply(method, data):
    return bing_api.normalize_response(method, 200, json.dumps({"d": data}), KEY)


class BatchTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name).resolve()
        self.repo = self.parent / "repo"
        self.repo.mkdir()
        self.output = self.parent / "datasets"
        self.input = self.repo / "keywords.txt"
        self.input.write_text('# example\n Póquer, "trainer" \nPÓQUER, "TRAINER"\n\n poker training\n',
                              encoding="utf-8-sig")
        self.args = ["--keywords", str(self.input), "--start-date", START, "--end-date", END,
                     "--output-dir", str(self.output)]

    def run_batch(self, args=None, responder=None):
        stdout, stderr = StringIO(), StringIO()
        with patch.object(batch, "ROOT", self.repo), patch.dict(os.environ, {batch.KEY_ENV: KEY}), \
                patch.object(batch, "BingApi") as factory, redirect_stdout(stdout), redirect_stderr(stderr):
            client = factory.return_value
            client.get.side_effect = responder
            try:
                status = batch.main(self.args if args is None else args)
            except SystemExit as exc:
                status = exc.code
        self.assertNotIn(KEY, stdout.getvalue() + stderr.getvalue())
        return status, client.get.call_args_list

    def read_rows(self, path):
        with path.open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))

    def test_batch_default_scope_utf8_deduplication_and_both_metrics(self):
        def responder(method, params, retries):
            if method == "GetKeyword":
                row = {"Query": None, "Impressions": 0, "BroadImpressions": 0}
                if params["q"] == "poker training":
                    row = {"Query": params["q"], "Impressions": 0, "BroadImpressions": 0, "Code": KEY}
                return reply(method, row)
            if method == "GetRelatedKeywords":
                broad = 12 if params["q"] == "poker training" else 22
                return reply(method, [{"Query": "associated póquer", "Impressions": 7, "BroadImpressions": broad},
                                      {"Query": "unknown counts"}, {"Query": "test-key%2Bprivate%2Fvalue", "Impressions": 2}])
            return reply(method, [{"Query": params["q"], "Date": "2026-11-14", "Impressions": 4, "BroadImpressions": 6},
                                  {"Query": params["q"], "Date": "2026-11-28", "Impressions": 0}])

        status, calls = self.run_batch([*self.args, "--related", "--history"], responder)
        self.assertEqual(status, 0)
        self.assertEqual(len(calls), 6)
        for call in calls:
            method, parameters = call.args
            self.assertEqual(call.kwargs, {"retries": 2})
            self.assertNotIn("country", parameters)
            self.assertNotIn("language", parameters)
            self.assertEqual("startDate" in parameters, method != "GetKeywordStats")
        directory, = self.output.iterdir()
        summary = self.read_rows(directory / "keyword_summary.csv")
        self.assertEqual([row["requested_keyword"] for row in summary], ['Póquer, "trainer"', "poker training"])
        self.assertEqual([(row["status"], row["impressions"], row["broad_impressions"]) for row in summary],
                         [("unavailable", "", ""), ("zero_impressions", "0", "0")])
        self.assertEqual(summary[0]["actual_start_date"], "")
        related = self.read_rows(directory / "related_keywords.csv")
        pairs = [(row["seed_keyword"], row["broad_impressions"]) for row in related
                 if row["related_keyword"] == "associated póquer"]
        self.assertEqual(pairs, [('Póquer, "trainer"', "22"), ("poker training", "12")])
        self.assertEqual(len(related), 4)
        history = self.read_rows(directory / "keyword_history.csv")
        self.assertEqual([row["observation_date"] for row in history[:2]], ["2026-11-14", "2026-11-28"])
        self.assertEqual(history[1]["interval_end"], "")
        self.assertEqual(history[1]["broad_impressions"], "")
        self.assertEqual(history[1]["impressions"], "0")
        manifest = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["requested_locale"], {})
        self.assertEqual(manifest["omitted_locale_parameters"], ["country", "language"])
        self.assertEqual(manifest["duplicate_seed_count"], 1)
        self.assertEqual(manifest["requests"][2]["observed_history_coverage"],
                         {"first": "2026-11-14", "last": "2026-11-28"})
        for file in directory.iterdir():
            contents = file.read_text(encoding="utf-8")
            self.assertNotIn(KEY, contents)
            self.assertNotIn("test-key%2Bprivate%2Fvalue", contents)

    def test_market_parameters_are_independent_and_outputs_are_unique(self):
        for flag, value in (("country", "us"), ("language", "en-US")):
            status, calls = self.run_batch([*self.args, f"--{flag}", value], lambda *args, **kwargs: reply("GetKeyword", None))
            self.assertEqual(status, 0)
            self.assertEqual(calls[0].args[1], {"q": 'Póquer, "trainer"', flag: value, "startDate": START, "endDate": END})
        directories = list(self.output.iterdir())
        self.assertEqual(len(directories), 2)
        for directory in directories:
            self.assertEqual({path.name for path in directory.iterdir()}, {"metadata.json", "keyword_summary.csv"})

    def test_partial_failures_continue_and_history_is_omitted_if_empty(self):
        def responder(method, params, retries):
            if params["q"] == "poker training" or method == "GetKeywordStats":
                return reply(method, None)
            return bing_api.result("server_error", 503)

        status, calls = self.run_batch([*self.args, "--history"], responder)
        self.assertEqual(status, 1)
        self.assertEqual(len(calls), 4)
        directory, = self.output.iterdir()
        self.assertFalse((directory / "keyword_history.csv").exists())
        manifest = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "partial")
        self.assertEqual(manifest["requests"][0]["http_status"], 503)

    def test_authentication_throttling_and_interrupt_mark_remaining_calls_skipped(self):
        for event, expected_status, stop in (
            (bing_api.result("authentication_error", 400, 3), 1, "authentication_error"),
            (bing_api.result("rate_limited", 429), 1, "rate_limited"),
            (KeyboardInterrupt(), 130, "interrupted"),
        ):
            with self.subTest(stop=stop):
                def responder(*args, **kwargs):
                    if isinstance(event, KeyboardInterrupt):
                        raise event
                    return event
                output = self.parent / stop
                status, calls = self.run_batch([*self.args, "--output-dir", str(output), "--related"], responder)
                self.assertEqual((status, len(calls)), (expected_status, 1))
                directory, = output.iterdir()
                manifest = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["stop_reason"], stop)
                self.assertEqual(manifest["outcome_counts"]["skipped"], 3)

    def test_invalid_inputs_and_unsafe_paths_precede_network(self):
        for flags in (["--start-date", "2026-02-29"], ["--end-date", "2026-09-11"],
                      ["--country", ""], ["--language", "en US"], ["--output-dir", str(self.repo / "sub")]):
            with self.subTest(flags=flags):
                self.assertEqual(self.run_batch([*self.args, *flags]), (2, []))
        self.input.write_text(KEY, encoding="utf-8")
        self.assertEqual(self.run_batch(), (2, []))
        self.assertFalse(self.output.exists())

    def test_output_path_resolves_directory_links_before_network(self):
        alias = self.parent / "alias"
        try:
            alias.symlink_to(self.repo, target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) != 1314:
                raise
            import _winapi
            _winapi.CreateJunction(str(self.repo), str(alias))
        self.assertEqual(self.run_batch([*self.args, "--output-dir", str(alias / "sub")]), (2, []))


class RetryTests(unittest.TestCase):
    def test_retry_after_is_honored_and_wait_is_bounded(self):
        for wait, expected_attempts in ((4, 3), (120, 1)):
            with self.subTest(wait=wait), patch.object(bing_api, "build_opener") as opener, patch.object(bing_api, "sleep") as sleep:
                headers = Message()
                headers["Retry-After"] = str(wait)
                opener.return_value.open.side_effect = [
                    HTTPError(f"https://example.org/?apikey={KEY}", 429, KEY, headers, BytesIO(b""))
                    for _ in range(3)
                ]
                outcome = bing_api.BingApi(KEY).get("GetKeyword", {}, retries=2)
                self.assertEqual(outcome["status"], "rate_limited")
                self.assertEqual(outcome["retry_count"], expected_attempts - 1)
                self.assertEqual(opener.return_value.open.call_count, expected_attempts)
                self.assertEqual([call.args[0] for call in sleep.call_args_list], [4, 4] if wait == 4 else [])

    def test_timeouts_are_retried_and_invalid_parameters_are_not(self):
        with patch.object(bing_api, "build_opener") as opener, patch.object(bing_api, "sleep") as sleep:
            send = opener.return_value.open
            send.side_effect = [URLError(TimeoutError(KEY)), HTTPError("https://example.org/", 400, KEY, None,
                                BytesIO(b'{"ErrorCode":8}'))]
            outcome = bing_api.BingApi(KEY).get("GetKeyword", {}, retries=2)
            self.assertEqual(outcome["status"], "invalid_parameters")
            self.assertEqual(outcome["retry_count"], 1)
            sleep.assert_called_once_with(1)


if __name__ == "__main__":
    unittest.main()
