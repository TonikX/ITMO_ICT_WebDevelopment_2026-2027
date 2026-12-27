import socket
from pathlib import Path

page = Path(__file__).with_name("index.html")

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(("127.0.0.1", 8003))
    server.listen()
    print("http://127.0.0.1:8003/")

    while True:
        conn, address = server.accept()
        with conn, conn.makefile("rb") as stream:
            request = stream.readline()
            if not request:
                continue
            while stream.readline() not in (b"\r\n", b""):
                pass

            body = page.read_bytes()
            headers = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Connection: close\r\n\r\n"
            )
            conn.sendall(headers.encode() + body)
