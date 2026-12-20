"""Bounded HTTP/1.x subset shared by tasks 3 and 5."""
import re
import time
from http import HTTPStatus

from socket_tools import TIMEOUT, listen

HEADER_LIMIT = 8192
BODY_LIMIT = 2048
HEADER_NAME = re.compile(rb"[!#$%&'*+.^_`|~0-9A-Za-z-]+")


class RequestError(Exception):
    def __init__(self, status):
        self.status = status


def read_request(connection):
    deadline = time.monotonic() + TIMEOUT
    request = bytearray()
    delimiter = b"\r\n\r\n"

    def receive(size):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError
        connection.settimeout(remaining)
        chunk = connection.recv(size)
        if not chunk:
            raise EOFError
        return chunk

    while delimiter not in request:
        if len(request) >= HEADER_LIMIT:
            raise RequestError(431)
        request.extend(receive(min(4096, HEADER_LIMIT - len(request))))
    raw_head, body = request.split(delimiter, 1)
    start_line, *raw_headers = raw_head.split(b"\r\n")
    try:
        method, path, version = start_line.decode("ascii").split(" ")
    except ValueError as error:
        raise RequestError(400) from error
    if version not in {"HTTP/1.0", "HTTP/1.1"} or not path.startswith("/"):
        raise RequestError(400)

    headers = {}
    for line in raw_headers:
        name, sep, value = line.partition(b":")
        if not sep or not HEADER_NAME.fullmatch(name) or b"\r" in value or b"\n" in value:
            raise RequestError(400)
        key = name.decode("ascii").lower()
        if key in headers and key in {"content-length", "host", "origin", "content-type"}:
            raise RequestError(400)
        headers[key] = value.decode("latin-1").strip()
    if "transfer-encoding" in headers:
        raise RequestError(501)
    length = headers.get("content-length")
    if length is None:
        if method == "POST":
            raise RequestError(411)
        length = 0
    else:
        if not length.isascii() or not length.isdecimal() or len(length) > 10:
            raise RequestError(400)
        length = int(length)
        if length > BODY_LIMIT:
            raise RequestError(413)
    while len(body) < length:
        body.extend(receive(length - len(body)))
    return method, path, headers, bytes(body[:length])


def send_response(connection, status, body=b"", headers=None, *, head=False):
    fields = {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Length": str(len(body)),
        "Connection": "close",
        "X-Content-Type-Options": "nosniff",
        **(headers or {}),
    }
    lines = [f"HTTP/1.1 {status} {HTTPStatus(status).phrase}"]
    lines.extend(f"{name}: {value}" for name, value in fields.items())
    message = "\r\n".join(lines).encode("ascii") + b"\r\n\r\n"
    connection.sendall(message if head else message + body)


def serve(port, application):
    with listen(port) as server:
        print(f"READY {server.getsockname()[1]}", flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                try:
                    try:
                        method, path, headers, body = read_request(connection)
                        response = application(method, path, headers, body)
                    except RequestError as error:
                        reason = HTTPStatus(error.status).phrase
                        response = (error.status, reason.encode("ascii"))
                        method = ""
                    connection.settimeout(TIMEOUT)
                    send_response(connection, *response, head=method == "HEAD")
                except (EOFError, OSError):
                    continue
