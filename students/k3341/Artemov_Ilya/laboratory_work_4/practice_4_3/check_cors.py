import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen

API = os.environ.get("SCHOOL_API_URL", "http://127.0.0.1:8004")
ALLOWED = os.environ.get("SCHOOL_FRONTEND_ORIGIN", "http://127.0.0.1:5173")
DENIED = "https://example.invalid"


def response(path, origin, method="GET", **headers):
    request = Request(API + path, method=method, headers={"Origin": origin, **headers})
    try:
        result = urlopen(request, timeout=5)
    except HTTPError as error:
        result = error
    with result:
        return result.status, result.headers


def main():
    preflight_headers = {
        "Access-Control-Request-Method": "PATCH",
        "Access-Control-Request-Headers": "authorization, content-type",
    }
    status, headers = response("/auth/users/me/", ALLOWED, "OPTIONS", **preflight_headers)
    assert status == 200 and headers.get("Access-Control-Allow-Origin") == ALLOWED
    assert "PATCH" in headers["Access-Control-Allow-Methods"]
    assert {"authorization", "content-type"} <= {
        header.strip().lower() for header in headers["Access-Control-Allow-Headers"].split(",")
    }
    print(f"OPTIONS {status}. Разрешённый источник получил разрешение на PATCH и оба заголовка.")

    _, headers = response("/auth/users/me/", DENIED, "OPTIONS", **preflight_headers)
    assert headers.get("Access-Control-Allow-Origin") is None
    print("OPTIONS. Посторонний источник не получил разрешение.")

    status, headers = response("/api/classes/", ALLOWED)
    assert status == 401 and headers.get("Access-Control-Allow-Origin") == ALLOWED
    print(f"GET {status}. Браузер может прочитать ответ API, токен по-прежнему требуется.")


if __name__ == "__main__":
    main()
