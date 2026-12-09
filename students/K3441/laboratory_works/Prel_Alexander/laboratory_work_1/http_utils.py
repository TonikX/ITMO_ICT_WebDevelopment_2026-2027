"""Минимальный HTTP/1.0–1.1 поверх socket. Один запрос на соединение."""

from dataclasses import dataclass
from html import escape
import socket
from net_utils import listener

MAX_HEADERS = 16384
MAX_BODY = 65536
REASONS = {
    200: "OK",
    303: "See Other",
    400: "Bad Request",
    404: "Not Found",
    405: "Method Not Allowed",
    408: "Request Timeout",
    411: "Length Required",
    413: "Content Too Large",
    415: "Unsupported Media Type",
    431: "Request Header Fields Too Large",
    500: "Internal Server Error",
    501: "Not Implemented",
}


class HTTPError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


@dataclass
class Request:
    method: str
    target: str
    headers: dict
    body: bytes


def read_request(connection):
    data = bytearray()
    while b"\r\n\r\n" not in data:
        chunk = connection.recv(4096)
        if not chunk:
            raise HTTPError(400, "Неполные заголовки")
        data.extend(chunk)
        if len(data) > MAX_HEADERS and b"\r\n\r\n" not in data:
            raise HTTPError(431, "Заголовки слишком большие")
    raw_headers, body = bytes(data).split(b"\r\n\r\n", 1)
    if len(raw_headers) > MAX_HEADERS:
        raise HTTPError(431, "Заголовки слишком большие")
    try:
        lines = raw_headers.decode("ascii").split("\r\n")
        method, target, version = lines[0].split(" ")
        if version not in ("HTTP/1.0", "HTTP/1.1") or not target.startswith("/"):
            raise ValueError
        headers = {}
        for line in lines[1:]:
            key, value = line.split(":", 1)
            key = key.lower()
            if not key or any(c.isspace() for c in key) or key in headers:
                raise ValueError
            headers[key] = value.strip()
    except (ValueError, UnicodeError):
        raise HTTPError(400, "Неверный формат HTTP-запроса")
    if "transfer-encoding" in headers:
        raise HTTPError(501, "Transfer-Encoding не поддерживается; нужен Content-Length")
    if "expect" in headers:
        raise HTTPError(501, "Expect не поддерживается")
    if method == "POST" and "content-length" not in headers:
        raise HTTPError(411, "Для POST нужен Content-Length")
    length_text = headers.get("content-length", "0")
    if not length_text.isascii() or not length_text.isdecimal():
        raise HTTPError(400, "Некорректный Content-Length")
    # Ограничиваем число цифр до int(), в том числе на Python 3.9.
    if len(length_text) > 6:
        raise HTTPError(413, "Тело запроса слишком большое")
    length = int(length_text)
    if length > MAX_BODY:
        raise HTTPError(413, "Тело запроса слишком большое")
    while len(body) < length:
        chunk = connection.recv(min(4096, length - len(body)))
        if not chunk:
            raise HTTPError(400, "Тело короче Content-Length")
        body += chunk
    return Request(method, target, headers, body[:length])


def respond(connection, status, text, extra_headers=None):
    body = text.encode("utf-8") if isinstance(text, str) else text
    headers = {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Length": str(len(body)),
        "Connection": "close",
        "X-Content-Type-Options": "nosniff",
    }
    headers.update(extra_headers or {})
    head = "HTTP/1.1 {} {}\r\n".format(status, REASONS[status])
    head += "".join("{}: {}\r\n".format(k, v) for k, v in headers.items())
    connection.sendall(head.encode("ascii") + b"\r\n" + body)


def error_response(connection, error):
    respond(
        connection,
        error.status,
        '<!doctype html><meta charset="utf-8">'
        '<h1>{}</h1><p>{}</p><a href="/">На главную</a>'.format(error.status, escape(str(error))),
    )


def serve(host, port, handler):
    """Последовательный сервер достаточен для учебных заданий 3 и 5."""
    with listener(host, port) as server:
        print("HTTP-сервер http://{}:{}".format(host, port), flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    request = read_request(connection)
                    print("{} {}".format(request.method, request.target), flush=True)
                    handler(connection, request)
                except (socket.timeout, TimeoutError):
                    try:
                        error_response(connection, HTTPError(408, "Время ожидания истекло"))
                    except OSError:
                        pass
                except HTTPError as error:
                    try:
                        error_response(connection, error)
                    except OSError:
                        pass
                except OSError as error:
                    print("Ошибка соединения или файла: {}".format(error), flush=True)
