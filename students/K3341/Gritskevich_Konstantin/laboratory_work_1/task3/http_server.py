import os
import socket
import sys

HOST = "127.0.0.1"
PORT = 9003
BUFFER_SIZE = 4096
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_FILE = os.path.join(BASE_DIR, "index.html")


def load_html() -> bytes:
    """Загрузка HTML-файла с диска."""
    if not os.path.exists(INDEX_FILE):
        return b"<html><body><h1>404 Not Found: index.html missing</h1></body></html>"
    with open(INDEX_FILE, "rb") as f:
        return f.read()


def start_server(host: str = HOST, port: int = PORT):
    """
    Запуск HTTP-сервера на сокетах.
    Принимает подключение, читает запрос, отдает index.html с корректными заголовками.
    """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"[HTTP Server] Сервер запущен на http://{host}:{port}")
        print("[HTTP Server] Откройте страницу в браузере или запустите client.py...")

        while True:
            client_conn, client_addr = server_socket.accept()
            print(f"[HTTP Server] Подключение от {client_addr}")
            try:
                request_data = client_conn.recv(BUFFER_SIZE).decode("utf-8", errors="replace")
                first_line = request_data.split("\r\n")[0] if request_data else ""
                print(f"[HTTP Server] Запрос: {first_line}")

                body_bytes = load_html()

                # Формирование HTTP-ответа
                headers = [
                    "HTTP/1.1 200 OK",
                    "Content-Type: text/html; charset=UTF-8",
                    f"Content-Length: {len(body_bytes)}",
                    "Server: Python-Socket-HTTP-Server",
                    "Connection: close",
                    "\r\n",
                ]
                response_headers = "\r\n".join(headers).encode("utf-8")
                http_response = response_headers + body_bytes

                client_conn.sendall(http_response)
                print(f"[HTTP Server] Отправлен ответ 200 OK ({len(body_bytes)} байт HTML)")
            except Exception as e:
                print(f"[HTTP Server] Ошибка при обработке клиента: {e}")
            finally:
                client_conn.close()
    except KeyboardInterrupt:
        print("\n[HTTP Server] Сервер остановлен пользователем.")
    finally:
        server_socket.close()


if __name__ == "__main__":
    host_arg = sys.argv[1] if len(sys.argv) > 1 else HOST
    port_arg = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
    start_server(host_arg, port_arg)
