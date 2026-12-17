import socket
from http import HTTPStatus


class RequestError(Exception):
    def __init__(self, status):
        self.status = status


def read_request(stream):
    try:
        method, path, version = stream.readline(8192).decode("ascii").split()
        if version not in {"HTTP/1.0", "HTTP/1.1"}:
            raise ValueError
        headers = {}
        for _ in range(100):
            line = stream.readline(8192)
            if line == b"\r\n":
                return method, path, headers
            if not line.endswith(b"\r\n"):
                raise ValueError
            name, value = line.decode("iso-8859-1").split(":", 1)
            name = name.lower()
            if name in {"content-length", "transfer-encoding"} and name in headers:
                raise ValueError
            headers[name] = value.strip()
    except ValueError:
        raise RequestError(HTTPStatus.BAD_REQUEST) from None
    raise RequestError(HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE)


def send_response(connection, status, body, **headers):
    response_headers = {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Length": len(body),
        "Connection": "close",
        **headers,
    }
    lines = [f"HTTP/1.1 {status.value} {status.phrase}"]
    lines.extend(f"{name}: {value}" for name, value in response_headers.items())
    connection.sendall(("\r\n".join(lines) + "\r\n\r\n").encode("ascii") + body)


def serve(port, handle_request):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", port))
        server.listen()
        print(f"HTTP-сервер на http://127.0.0.1:{port}", flush=True)
        try:
            while True:
                connection, _ = server.accept()
                with connection, connection.makefile("rb") as stream:
                    connection.settimeout(5)
                    try:
                        try:
                            method, path, headers = read_request(stream)
                            handle_request(connection, stream, method, path, headers)
                        except RequestError as error:
                            send_response(connection, error.status, error.status.phrase.encode("ascii"))
                    except OSError as error:
                        print(f"Ошибка соединения: {error}")
        except KeyboardInterrupt:
            pass
