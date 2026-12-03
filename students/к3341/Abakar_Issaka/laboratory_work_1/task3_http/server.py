import os
import socket
import threading

HOST = "127.0.0.1"
PORT = 8080

# Путь к index.html берём относительно этого скрипта: так сервер работает
# независимо от рабочей директории ("Working directory") в PyCharm.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "index.html")


def serve(conn, addr):
    """Обслуживает одно подключение в отдельном потоке."""
    with conn:
        conn.settimeout(5)  # «пустое» соединение браузера не повиснет навсегда
        try:
            request = conn.recv(4096)  # читаем запрос (содержимое не используем)
        except OSError:
            return
        if not request:
            return
        first_line = request.split(b"\r\n")[0].decode("utf-8", errors="replace")
        print(f"[HTTP] Запрос от {addr}: {first_line}")

        with open(INDEX_PATH, "rb") as f:
            body = f.read()

        # HTTP-ответ: строка статуса, заголовки, пустая строка, тело
        headers = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            "Content-Length: " + str(len(body)) + "\r\n"
            "Connection: close\r\n"
            "\r\n"
        )
        conn.sendall(headers.encode("utf-8") + body)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[HTTP] Откройте http://{HOST}:{PORT} в браузере")
    while True:
        conn, addr = server.accept()
        # Браузеры открывают «пустые» соединения заранее, поэтому каждое
        # подключение обслуживается в отдельном потоке.
        threading.Thread(target=serve, args=(conn, addr), daemon=True).start()