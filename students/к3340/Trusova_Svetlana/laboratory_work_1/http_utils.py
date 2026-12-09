import socket
from dataclasses import dataclass
from http import HTTPStatus
from urllib.parse import urlsplit

HOST = "127.0.0.1"
MAX_LINE_BYTES = 8192
MAX_HEADER_BYTES = 32768
MAX_BODY_BYTES = 8192


class RequestError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


@dataclass
class Request:
    method: str
    path: str
    headers: dict
    body: bytes


def read_http_line(stream):
    line = stream.readline(MAX_LINE_BYTES + 1)
    if len(line) > MAX_LINE_BYTES:
        raise RequestError(431, "Слишком длинная строка запроса.")
    if not line.endswith(b"\r\n"):
        raise RequestError(400, "Неполная строка HTTP-запроса.")
    return line


def read_request(stream):
    try:
        method, target, version = read_http_line(stream).decode("ascii").split()
        if not target.startswith("/") or target.startswith("//"):
            raise ValueError
        path = urlsplit(target).path
    except ValueError:
        raise RequestError(400, "Некорректная стартовая строка.") from None
    if version not in {"HTTP/1.0", "HTTP/1.1"}:
        raise RequestError(505, "Поддерживаются HTTP/1.0 и HTTP/1.1.")

    headers = {}
    header_bytes = 0
    while True:
        line = read_http_line(stream)
        if line == b"\r\n":
            break
        header_bytes += len(line)
        if header_bytes > MAX_HEADER_BYTES:
            raise RequestError(431, "Слишком много данных в заголовках.")
        name, separator, value = line[:-2].decode("iso-8859-1").partition(":")
        if not separator or not name or name != name.strip():
            raise RequestError(400, "Некорректный заголовок HTTP.")
        name = name.lower()
        if name in {"content-length", "host"} and name in headers:
            raise RequestError(400, "Повторяется заголовок HTTP.")
        headers[name] = value.strip()

    if version == "HTTP/1.1" and not headers.get("host"):
        raise RequestError(400, "Для HTTP/1.1 нужен заголовок Host.")
    if "transfer-encoding" in headers:
        raise RequestError(501, "Поддерживается передача тела по Content-Length.")
    if method == "POST" and "content-length" not in headers:
        raise RequestError(411, "Для POST нужен заголовок Content-Length.")
    length = headers.get("content-length", "0")
    if not length.isascii() or not length.isdecimal():
        raise RequestError(400, "Некорректный Content-Length.")
    length = length.lstrip("0") or "0"
    if len(length) > len(str(MAX_BODY_BYTES)) or int(length) > MAX_BODY_BYTES:
        raise RequestError(413, "Слишком большое тело запроса.")
    size = int(length)
    body = stream.read(size)
    if len(body) != size:
        raise RequestError(400, "Тело запроса получено не полностью.")
    return Request(method, path, headers, body)


def send_response(connection, status, body=b"", content_type="text/plain; charset=utf-8", **headers):
    lines = [
        f"HTTP/1.1 {status} {HTTPStatus(status).phrase}",
        f"Content-Type: {content_type}",
        f"Content-Length: {len(body)}",
        "Connection: close",
    ]
    lines.extend(f"{name.replace('_', '-')}: {value}" for name, value in headers.items())
    header = ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")
    connection.sendall(header + body)


def serve(port, handle_request):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, port))
        server.listen()
        print(f"HTTP-сервер запущен на http://{HOST}:{port}/")
        while True:
            connection, _ = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    with connection.makefile("rb") as stream:
                        try:
                            request = read_request(stream)
                            print(f"{request.method} {request.path}")
                            handle_request(connection, request)
                        except RequestError as error:
                            send_response(connection, error.status, str(error).encode("utf-8"))
                        except TimeoutError:
                            send_response(connection, 408, "Истекло время ожидания.".encode("utf-8"))
                except OSError as error:
                    print(f"Ошибка соединения: {error}")
