"""Read and normalize the documented Bing Webmaster JSON API responses."""

from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from http.client import HTTPException
import json
import re
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import unquote_plus, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


ENDPOINT = "https://ssl.bing.com/webmaster/api.svc/json"
TARGET_SITE = "https://sparringpoker.com"
OPERATIONS = {"GetUserSites", "GetKeyword", "GetKeywordStats", "GetRelatedKeywords"}
TIMEOUT = 15
MAX_RESPONSE_BYTES = 2 * 1024 * 1024
DATA_STATUSES = {"data", "zero_impressions"}
TRANSIENT_STATUSES = {"server_error", "network_error", "network_timeout", "rate_limited"}
MAX_RETRY_DELAY = 30
FAULT_STATUSES = {
    1: "server_error",
    3: "authentication_error",
    4: "rate_limited",
    5: "rate_limited",
    6: "permission_error",
    8: "invalid_parameters",
    10: "authentication_error",
    11: "not_found",
    13: "permission_error",
    14: "permission_error",
    16: "unsupported_endpoint",
}
HTTP_STATUSES = {
    400: "invalid_request",
    401: "authentication_error",
    403: "permission_error",
    404: "unsupported_endpoint",
    405: "unsupported_endpoint",
    408: "network_timeout",
    410: "unsupported_endpoint",
    422: "invalid_parameters",
    429: "rate_limited",
    501: "unsupported_endpoint",
}
# Microsoft JSON DateTime carries epoch milliseconds with an optional offset suffix.
MICROSOFT_DATE = re.compile(r"/Date\((-?\d{1,15})(?:[+-]\d{4})?\)/")
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def result(status, http_status=None, bing_error_code=None, data=None):
    return {
        "status": status,
        "http_status": http_status,
        "bing_error_code": bing_error_code,
        "data": data,
    }


def contains_key(value, api_key):
    if not api_key:
        return False
    # Check decoded forms as well in case a returned query contains an encoded URL.
    for _ in range(3):
        if api_key in value:
            return True
        value = unquote_plus(value)
    return False


def observation_date(value):
    if not isinstance(value, str):
        raise ValueError
    match = MICROSOFT_DATE.fullmatch(value)
    if match:
        return (EPOCH + timedelta(milliseconds=int(match[1]))).isoformat()
    return date.fromisoformat(value).isoformat()


def keyword_record(value, api_key, historical=False):
    fields = ("Query", "Impressions", "BroadImpressions")
    if not isinstance(value, dict) or not any(field in value for field in fields):
        return None
    query = value.get("Query")
    impressions = value.get("Impressions")
    broad_impressions = value.get("BroadImpressions")
    counts = [count for count in (impressions, broad_impressions) if count is not None]
    if any(type(count) is not int or count < 0 for count in counts):
        return None
    if query is not None and not isinstance(query, str):
        return None
    if not query or not query.strip() or contains_key(query, api_key):
        query = None
    record = {
        "returned_keyword": query,
        "impressions": impressions,
        "broad_impressions": broad_impressions,
        "status": "unavailable",
    }
    if historical:
        record["observation_date"] = None
        if value.get("Date") is not None:
            try:
                record["observation_date"] = observation_date(value["Date"])
            except (ValueError, OverflowError):
                return None
    if query and counts and (not historical or record["observation_date"]):
        record["status"] = "data" if any(counts) else "zero_impressions"
    return record


def normalize_response(method, http_status, body, api_key):
    try:
        payload = json.loads(body) if len(body) <= MAX_RESPONSE_BYTES else None
    except (ValueError, RecursionError):
        payload = None

    fault = payload.get("ErrorCode") if isinstance(payload, dict) else None
    fault = fault if type(fault) is int and 1 <= fault <= 16 else None
    if fault is not None or not 200 <= http_status < 300:
        if 300 <= http_status < 400:
            return result("redirect_blocked", http_status)
        default = "server_error" if 500 <= http_status <= 599 else "http_error"
        status = HTTP_STATUSES.get(http_status, default)
        # A proxy or server can throttle with a status alone. Bing can instead
        # report throttling and credential failures inside an HTTP 400 fault.
        if http_status != 429:
            status = FAULT_STATUSES.get(fault, status if http_status >= 400 else "api_error")
        return result(status, http_status, fault)

    if not isinstance(payload, dict) or "d" not in payload:
        return result("unexpected_schema", http_status)
    data = payload["d"]
    if method == "GetUserSites":
        if not isinstance(data, list) or any(
            not isinstance(site, dict)
            or not isinstance(site.get("Url"), str)
            or type(site.get("IsVerified")) is not bool
            for site in data
        ):
            return result("unexpected_schema", http_status)
        verified = any(site["Url"].rstrip("/").lower() == TARGET_SITE and site["IsVerified"] for site in data)
        return result("authenticated", http_status, data={"target_site_verified": verified})

    if data is None or data == ({} if method == "GetKeyword" else []):
        return result("unavailable", http_status)
    if method == "GetKeyword":
        record = keyword_record(data, api_key)
        if record is None:
            return result("unexpected_schema", http_status)
        return result(record["status"], http_status, data=record)
    if not isinstance(data, list):
        return result("unexpected_schema", http_status)
    records = [keyword_record(item, api_key, historical=method == "GetKeywordStats") for item in data]
    valid_records = [record for record in records if record is not None]
    status = "unavailable"
    for candidate in ("zero_impressions", "data"):
        if any(record["status"] == candidate for record in valid_records):
            status = candidate
    if len(valid_records) != len(records):
        status = "unexpected_schema"
    return result(status, http_status, data=valid_records)


class BingApi:
    def __init__(self, api_key):
        self.api_key = api_key
        self.opener = build_opener(NoRedirect())

    def get(self, method, parameters, retries=0):
        if method not in OPERATIONS:
            raise ValueError("Unknown Bing Webmaster operation")
        query = urlencode({**parameters, "apikey": self.api_key})
        request = Request(f"{ENDPOINT}/{method}?{query}", headers={"Accept": "application/json"}, method="GET")
        attempts = 0
        while True:
            outcome, retry_after = self._send(method, request)
            delay = retry_delay(retry_after, attempts)
            if outcome["status"] not in TRANSIENT_STATUSES or attempts >= retries or delay > MAX_RETRY_DELAY:
                if retries:
                    outcome["retry_count"] = attempts
                    outcome["retry_wait_exceeds_limit"] = outcome["status"] in TRANSIENT_STATUSES and delay > MAX_RETRY_DELAY
                return outcome
            sleep(delay)
            attempts += 1

    def _send(self, method, request):
        retry_after = None
        try:
            with self.opener.open(request, timeout=TIMEOUT) as response:
                status = response.status
                body = response.read(MAX_RESPONSE_BYTES + 1)
                retry_after = response.headers.get("Retry-After")
        except HTTPError as error:
            status = error.code
            if error.headers is not None:
                retry_after = error.headers.get("Retry-After")
            try:
                body = error.read(MAX_RESPONSE_BYTES + 1) if error.fp is not None else b""
            except (OSError, HTTPException):
                body = b""
            finally:
                error.close()
        except TimeoutError:
            return result("network_timeout"), None
        except URLError as error:
            return result("network_timeout" if isinstance(error.reason, TimeoutError) else "network_error"), None
        except (OSError, HTTPException):
            return result("network_error"), None
        return normalize_response(method, status, body, self.api_key), retry_after


def retry_delay(header, attempt):
    if isinstance(header, str) and header:
        try:
            seconds = int(header)
            if seconds >= 0:
                return seconds
        except ValueError:
            try:
                retry_at = parsedate_to_datetime(header)
                if retry_at.tzinfo is not None:
                    return max(0, (retry_at - datetime.now(timezone.utc)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                pass
    return 2 ** attempt
