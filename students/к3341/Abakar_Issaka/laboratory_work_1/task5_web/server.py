import html
import socket
import threading
from urllib.parse import parse_qs

HOST = "127.0.0.1"
PORT = 8081

# Структура данных: { "Математика": ["5", "4"], "Физика": ["3"] }
# Словарь «дисциплина -> список оценок»: на каждый предмет одна запись
grades = {}
grades_lock = threading.Lock()  # потоки не должны менять словарь одновременно

FORM = """
<h2>Добавить оценку</h2>
<form method="POST" action="/">
  <input name="subject" placeholder="Дисциплина" required>
  <input name="grade" placeholder="Оценка" required>
  <button type="submit">Отправить</button>
</form>
"""


def render_page():
    rows = ""
    with grades_lock:
        for subject, marks in grades.items():
            rows += (
                f"<tr><td>{html.escape(subject)}</td>"
                f"<td>{html.escape(', '.join(marks))}</td></tr>"
            )
    table = (
        "<table border='1' cellpadding='6'>"
        f"<tr><th>Дисциплина</th><th>Оценки</th></tr>{rows}</table>"
    )
    return (
        "<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'>"
        "<title>Журнал</title></head><body><h1>Журнал оценок</h1>"
        f"{table}{FORM}</body></html>"
    )


def make_response(status, body, extra_headers=""):
    body_bytes = body.encode("utf-8")
    head = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        f"{extra_headers}"
        "Connection: close\r\n\r\n"
    )
    return head.encode("utf-8") + body_bytes


def read_request(conn):
    """Читает заголовки, затем тело запроса (по Content-Length)."""
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            break
        data += chunk
    head, _, body = data.partition(b"\r\n\r\n")
    lines = head.decode("utf-8", errors="replace").split("\r\n")
    request_line = lines[0]
    length = 0
    for line in lines[1:]:
        if line.lower().startswith("content-length:"):
            length = int(line.split(":", 1)[1].strip())
    while len(body) < length:
        chunk = conn.recv(4096)
        if not chunk:
            break
        body += chunk
    return request_line, body.decode("utf-8", errors="replace")


def handle(conn):
    request_line, body = read_request(conn)
    if not request_line:
        return  # пустое соединение браузера
    print(f"[ВЕБ] {request_line}")
    parts = request_line.split()
    if len(parts) < 2:
        conn.sendall(make_response("400 Bad Request", "<h1>400</h1>"))
        return
    method, path = parts[0], parts[1]

    if method == "GET" and path == "/":
        conn.sendall(make_response("200 OK", render_page()))
    elif method == "POST" and path == "/":
        fields = parse_qs(body)
        subject = fields.get("subject", [""])[0].strip()
        grade = fields.get("grade", [""])[0].strip()
        if not subject or not grade:
            conn.sendall(make_response("400 Bad Request", "<h1>Нужны дисциплина и оценка</h1>"))
            return
        with grades_lock:
            grades.setdefault(subject, []).append(grade)  # группировка по предмету
        # Редирект 303: браузер сам сделает GET (чтобы форма не отправлялась повторно)
        conn.sendall(make_response("303 See Other", "", "Location: /\r\n"))
    else:
        conn.sendall(make_response("404 Not Found", "<h1>404 Not Found</h1>"))


def serve(conn):
    """Обслуживает одно подключение в отдельном потоке."""
    with conn:
        conn.settimeout(5)  # «пустое» соединение браузера не повиснет навсегда
        try:
            handle(conn)
        except socket.timeout:
            pass
        except Exception as e:
            print("[ВЕБ] Ошибка:", e)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[ВЕБ] Откройте http://{HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        # Браузеры открывают «пустые» соединения заранее. Если обрабатывать
        # подключения по очереди, такое соединение заблокирует весь сервер,
        # поэтому каждое подключение обслуживается в своём потоке.
        threading.Thread(target=serve, args=(conn,), daemon=True).start()