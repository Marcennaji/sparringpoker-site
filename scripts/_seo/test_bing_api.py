from io import BytesIO
import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit

import bing_api


API_KEY = "example-private+key&value"


def normalize(method, data):
    return bing_api.normalize_response(method, 200, json.dumps({"d": data}).encode("utf-8"), API_KEY)


class BingApiTests(unittest.TestCase):
    def test_https_parameters_and_redirect_policy(self):
        params = {"q": "póquer + odds & bets", "country": "", "startDate": "2026-09-12", "endDate": "2026-12-10"}
        with patch.object(bing_api, "build_opener") as opener:
            send = opener.return_value.open
            response = send.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = b'{"d":{"Query":"poker","Impressions":1}}'
            outcome = bing_api.BingApi(API_KEY).get("GetKeyword", params)

        request = send.call_args.args[0]
        self.assertEqual(send.call_args.kwargs, {"timeout": bing_api.TIMEOUT})
        url = urlsplit(request.full_url)
        self.assertEqual((url.scheme, url.netloc, url.path), ("https", "ssl.bing.com", "/webmaster/api.svc/json/GetKeyword"))
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(parse_qs(url.query, keep_blank_values=True), {key: [value] for key, value in {**params, "apikey": API_KEY}.items()})
        self.assertIsNone(opener.call_args.args[0].redirect_request(None, None, 302, None, None, "https://example.com"))
        self.assertEqual(outcome["status"], "data")

    def test_metrics_and_unavailable_values(self):
        for data, status, metrics in (
            ({"Query": "poker", "Impressions": 12, "BroadImpressions": 30}, "data", (12, 30)),
            ({"Query": "poker", "Impressions": 0, "BroadImpressions": 20}, "data", (0, 20)),
            ({"Query": "poker", "Impressions": 0}, "zero_impressions", (0, None)),
            ({"Query": "poker", "BroadImpressions": 20}, "data", (None, 20)),
            ({"Query": "poker"}, "unavailable", (None, None)),
            ({"Query": None, "Impressions": 0, "BroadImpressions": 0}, "unavailable", (0, 0)),
            ({"Impressions": 0, "BroadImpressions": 0}, "unavailable", (0, 0)),
        ):
            with self.subTest(data=data):
                outcome = normalize("GetKeyword", data)
                self.assertEqual(outcome["status"], status)
                self.assertEqual((outcome["data"]["impressions"], outcome["data"]["broad_impressions"]), metrics)
        for method, empty in (("GetKeyword", {}), ("GetRelatedKeywords", []), ("GetKeywordStats", [])):
            for value in (None, empty):
                with self.subTest(method=method, value=value):
                    self.assertEqual(normalize(method, value)["status"], "unavailable")

    def test_lists_preserve_related_metrics_and_history_dates(self):
        related = normalize("GetRelatedKeywords", [
            {"Query": "póquer", "Impressions": 2, "BroadImpressions": 6},
            {"Query": "poker practice"},
        ])
        self.assertEqual(related["status"], "data")
        self.assertEqual(related["data"][0], {"returned_keyword": "póquer", "impressions": 2, "broad_impressions": 6, "status": "data"})
        self.assertEqual(related["data"][1]["status"], "unavailable")
        history = normalize("GetKeywordStats", [
            {"Query": "poker", "BroadImpressions": 8, "Date": "/Date(86400000-0700)/"},
            {"Query": "poker", "Impressions": 0, "Date": "2026-09-19"},
            {"Query": "poker", "Impressions": 3, "Date": "unexpected", "Private": API_KEY},
        ])
        self.assertEqual(history["status"], "unexpected_schema")
        self.assertEqual([row["observation_date"] for row in history["data"]], ["1970-01-02T00:00:00+00:00", "2026-09-19"])
        self.assertEqual([row["broad_impressions"] for row in history["data"]], [8, None])
        self.assertNotIn(API_KEY, json.dumps(history))

    def test_unexpected_schema_is_not_no_data(self):
        for body in (b"", b"not JSON", b"{}", b'{"d":[]}', b'{"d":{"Query":"poker","Impressions":true}}',
                     b'{"d":{"Query":"poker","Impressions":-1}}', b'{"d":{"Query":"poker","Impressions":"0"}}'):
            with self.subTest(body=body):
                self.assertEqual(bing_api.normalize_response("GetKeyword", 200, body, API_KEY)["status"], "unexpected_schema")
        outcome = normalize("GetRelatedKeywords", [{"DelegatedCode": API_KEY, "Email": "owner@example.com"}])
        self.assertEqual(outcome["status"], "unexpected_schema")
        self.assertEqual(outcome["data"], [])

    def test_authentication_exposes_only_verification_boolean(self):
        sites = [
            {"Url": "https://sparringpoker.com/", "IsVerified": True, "AuthenticationCode": "verification-secret"},
            {"Url": "https://unrelated.example/", "IsVerified": True, "DnsVerificationCode": "dns-secret"},
        ]
        self.assertEqual(normalize("GetUserSites", sites), bing_api.result("authenticated", 200, data={"target_site_verified": True}))
        self.assertEqual(normalize("GetUserSites", sites[1:])["data"], {"target_site_verified": False})

    def test_fault_and_http_mapping_never_exports_error_text(self):
        for http_status, fault, status in (
            (400, 3, "authentication_error"), (401, None, "authentication_error"),
            (400, 14, "permission_error"), (403, None, "permission_error"),
            (400, 8, "invalid_parameters"), (400, None, "invalid_request"),
            (404, None, "unsupported_endpoint"), (400, 16, "unsupported_endpoint"), (400, 11, "not_found"),
            (400, 4, "rate_limited"), (400, 5, "rate_limited"), (429, None, "rate_limited"),
            (200, 3, "authentication_error"), (503, None, "server_error"), (302, None, "redirect_blocked"),
        ):
            with self.subTest(http=http_status, fault=fault), patch.object(bing_api, "build_opener") as opener:
                body = BytesIO(json.dumps({"ErrorCode": fault, "Message": API_KEY}).encode("utf-8"))
                send = opener.return_value.open
                send.side_effect = HTTPError(f"https://example.com/?apikey={API_KEY}", http_status, API_KEY, None, body)
                outcome = bing_api.BingApi(API_KEY).get("GetKeyword", {})
                self.assertEqual(outcome, bing_api.result(status, http_status, fault))
                self.assertTrue(body.closed)
                send.assert_called_once()

    def test_network_errors_have_no_diagnostic_text(self):
        for error, status in ((TimeoutError(API_KEY), "network_timeout"),
                              (URLError(TimeoutError(API_KEY)), "network_timeout"),
                              (URLError(API_KEY), "network_error")):
            with self.subTest(status=status), patch.object(bing_api, "build_opener") as opener:
                opener.return_value.open.side_effect = error
                self.assertEqual(bing_api.BingApi(API_KEY).get("GetKeyword", {}), bing_api.result(status))

    def test_echoed_raw_and_encoded_key_is_not_normalized(self):
        for query in (API_KEY, "https://ssl.bing.com/?apikey=example-private%2Bkey%26value",
                      "https://ssl.bing.com/?apikey=example-private%252Bkey%2526value"):
            with self.subTest(query=query):
                outcome = normalize("GetKeyword", {"Query": query, "Impressions": 0, "BroadImpressions": 0})
                self.assertIsNone(outcome["data"]["returned_keyword"])
                self.assertEqual(outcome["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
