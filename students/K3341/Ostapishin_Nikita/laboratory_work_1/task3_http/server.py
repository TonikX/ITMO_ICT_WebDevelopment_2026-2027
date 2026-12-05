import socket
from pathlib import Path

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("127.0.0.1", 9003))
server.listen()
print("http://127.0.0.1:9003/")

while True:
    connection, address = server.accept()
    with connection, connection.makefile("rb") as stream:
        request = stream.readline().decode("utf-8")
        if not request:
            continue
        while stream.readline() not in (b"\r\n", b""):
            pass
        if request.startswith("GET / HTTP/"):
            body = Path(__file__).with_name("index.html").read_bytes()
            status = "200 OK"
        else:
            body = b"Not found"
            status = "404 Not Found"
        headers = (
            f"HTTP/1.1 {status}\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n\r\n"
        )
        connection.sendall(headers.encode("utf-8") + body)

