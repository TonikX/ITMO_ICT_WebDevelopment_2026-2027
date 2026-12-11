"""Разбор одного HTTP-запроса и формирование ответа на сокете."""
from http import HTTPStatus


def http_handler(route):
    def handle(conn):
        conn.settimeout(5)
        extra = {}
        try:
            with conn.makefile("rb") as stream:
                try:
                    first_line = stream.readline(8192)
                except TimeoutError:
                    return
                if not first_line:
                    return
                method, path, version = first_line.decode("ascii").split()
                if version not in ("HTTP/1.0", "HTTP/1.1"):
                    raise ValueError
                headers = {}
                for _ in range(100):
                    line = stream.readline(8192)
                    if line == b"\r\n":
                        break
                    if not line.endswith(b"\r\n"):
                        raise ValueError
                    name, value = line.decode("latin1").split(":", 1)
                    name = name.lower()
                    if name in headers and name == "content-length":
                        raise ValueError
                    headers[name] = value.strip()
                else:
                    raise ValueError
                size = int(headers.get("content-length", "0"))
                if not 0 <= size <= 65536 or "transfer-encoding" in headers:
                    raise ValueError
                body = stream.read(size)
                if len(body) != size:
                    raise ValueError
                status, content, extra = route(method, path, headers, body)
        except (ValueError, TimeoutError):
            status, content = 400, b"Bad Request"
        fields = {"Content-Type": "text/html; charset=utf-8",
                  "Content-Length": str(len(content)), "Connection": "close", **extra}
        start = f"HTTP/1.1 {status} {HTTPStatus(status).phrase}\r\n"
        head = "".join(f"{key}: {value}\r\n" for key, value in fields.items())
        conn.sendall((start + head + "\r\n").encode("ascii") + content)
    return handle
