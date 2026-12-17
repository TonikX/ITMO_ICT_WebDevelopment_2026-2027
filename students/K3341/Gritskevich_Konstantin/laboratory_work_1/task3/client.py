import socket
import sys

HOST = "127.0.0.1"
PORT = 9003
BUFFER_SIZE = 4096


def fetch_page(host: str = HOST, port: int = PORT):
    """
    Отправка GET-запроса через TCP-сокет и получение HTML-ответа.
    """
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        print(f"[HTTP Client] Подключение к {host}:{port}...")
        client_socket.connect((host, port))

        request = (
            f"GET / HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"User-Agent: SocketClient/1.0\r\n"
            f"Accept: text/html\r\n"
            f"Connection: close\r\n"
            f"\r\n"
        )
        client_socket.sendall(request.encode("utf-8"))

        raw_response = b""
        while True:
            chunk = client_socket.recv(BUFFER_SIZE)
            if not chunk:
                break
            raw_response += chunk

        response_str = raw_response.decode("utf-8", errors="replace")
        header_part, _, body_part = response_str.partition("\r\n\r\n")

        print("=== [HTTP Headers] ===")
        print(header_part)
        print("=== [HTML Body Preview (first 300 chars)] ===")
        print(body_part[:300] + ("..." if len(body_part) > 300 else ""))
        print(f"=== [Total body size: {len(body_part.encode('utf-8'))} bytes] ===")
        return header_part, body_part
    finally:
        client_socket.close()


if __name__ == "__main__":
    host_arg = sys.argv[1] if len(sys.argv) > 1 else HOST
    port_arg = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
    fetch_page(host_arg, port_arg)
