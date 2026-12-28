import socket
from pathlib import Path


def handle(conn):
    with conn.makefile("rb") as stream:
        request = stream.readline(4096).split()
        if not request:
            return
        while stream.readline(8192) not in (b"\r\n", b"\n", b""):
            pass
    if request[:2] in ([b"GET", b"/"], [b"GET", b"/index.html"]):
        status = "200 OK"
        body = Path(__file__).with_name("index.html").read_bytes()
    else:
        status = "404 Not Found"
        body = b"Not found"
    header = (f"HTTP/1.1 {status}\r\n"
              "Content-Type: text/html; charset=utf-8\r\n"
              f"Content-Length: {len(body)}\r\n"
              "Connection: close\r\n\r\n")
    conn.sendall(header.encode() + body)


if __name__ == "__main__":
    with socket.create_server(("127.0.0.1", 9003)) as server:
        print("http://127.0.0.1:9003/")
        while True:
            conn, address = server.accept()
            with conn:
                conn.settimeout(5)
                try:
                    handle(conn)
                except OSError:
                    continue
