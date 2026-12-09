"""Check preflight and authentication on a locally running Lab 4 backend."""
import argparse
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


def request(base, path, method, headers):
    try:
        response = urlopen(Request(base + path, method=method, headers=headers), timeout=5)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.headers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://127.0.0.1:8000")
    parser.add_argument("--origin", default="http://localhost:5173")
    args = parser.parse_args()
    base = args.api.rstrip("/")
    parts = urlsplit(base)
    if parts.scheme != "http" or parts.hostname not in {"localhost", "127.0.0.1", "::1"} or parts.path or parts.query or parts.fragment:
        parser.error("--api должен быть адресом локального тестового backend")
    preflight = {
        "Origin": args.origin,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type",
    }
    try:
        status, headers = request(base, "/api/loans/", "OPTIONS", preflight)
        allowed_headers = {x.strip() for x in headers.get("Access-Control-Allow-Headers", "").lower().split(",")}
        allowed_methods = {x.strip() for x in headers.get("Access-Control-Allow-Methods", "").upper().split(",")}
        checks = {
            "preflight_status_200": status == 200,
            "known_origin_allowed": headers.get("Access-Control-Allow-Origin") == args.origin,
            "authorization_and_json_allowed": {"authorization", "content-type"} <= allowed_headers,
            "post_allowed": "POST" in allowed_methods,
        }
        _, headers = request(base, "/api/loans/", "OPTIONS", {**preflight, "Origin": "https://frontend.invalid"})
        checks["unknown_origin_denied"] = headers.get("Access-Control-Allow-Origin") is None
        status, headers = request(base, "/api/halls/", "GET", {"Origin": args.origin})
        checks["anonymous_get_status_401"] = status == 401
        checks["cors_headers_on_401"] = headers.get("Access-Control-Allow-Origin") == args.origin
    except URLError as error:
        parser.exit(1, f"Тестовый backend недоступен: {error.reason}\n")
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()
