from http import HTTPStatus
from pathlib import Path

from http_common import RequestError, send_response, serve


def handle_request(connection, stream, method, path, headers):
    if method != "GET":
        send_response(connection, HTTPStatus.METHOD_NOT_ALLOWED, b"Use GET", Allow="GET")
        return
    if path not in {"/", "/index.html"}:
        raise RequestError(HTTPStatus.NOT_FOUND)
    page = Path(__file__).with_name("index.html").read_bytes()
    send_response(connection, HTTPStatus.OK, page)


if __name__ == "__main__":
    serve(50080, handle_request)
