import socket
from pathlib import Path

HOST = "0.0.0.0"
PORT = 5003
HTML_FILE = Path(__file__).with_name("index.html")

def main():
    body = HTML_FILE.read_bytes()
    response_headers = (
        b"HTTP/1.1 200 OK\r\n"
        b"Content-Type: text/html; charset=utf-8\r\n"
        + f"Content-Length: {len(body)}\r\n".encode("ascii")
        + b"Connection: close\r\n\r\n"
    )
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"HTTP-сервер: http://127.0.0.1:{PORT}")
        while True:
            conn, address = server.accept()
            with conn:
                request = conn.recv(4096)
                print(f"Запрос от {address}: {request.splitlines()[0] if request else b''}")
                conn.sendall(response_headers + body)

if __name__ == "__main__":
    main()
