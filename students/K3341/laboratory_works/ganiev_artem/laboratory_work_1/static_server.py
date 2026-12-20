"""Task 3: serve the fixed index.html file via a raw TCP socket."""
from pathlib import Path

from http_socket import serve
from socket_tools import port_argument


def application(method, path, headers, body):
    if path not in {"/", "/index.html"}:
        return 404, b"Not found"
    if method not in {"GET", "HEAD"}:
        return 405, b"Method not allowed", {"Allow": "GET, HEAD"}
    page = Path(__file__).with_name("index.html")
    return 200, page.read_bytes()


if __name__ == "__main__":
    args = port_argument("Static HTTP server", 9013).parse_args()
    try:
        serve(args.port, application)
    except KeyboardInterrupt:
        pass
