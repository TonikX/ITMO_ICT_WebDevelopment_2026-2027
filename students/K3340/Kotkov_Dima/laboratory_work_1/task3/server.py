from pathlib import Path
from tcp import serve
from web import http_handler


def route(method, path, headers, body):
    if path not in ("/", "/index.html"):
        return 404, b"Not Found", {}
    if method != "GET":
        return 405, b"Method Not Allowed", {"Allow": "GET"}
    return 200, Path(__file__).with_name("index.html").read_bytes(), {}


if __name__ == "__main__":
    serve(9103, http_handler(route))
