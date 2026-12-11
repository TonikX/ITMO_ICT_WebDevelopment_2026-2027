import html
import json
import socket
from pathlib import Path
from urllib.parse import parse_qs

HOST = "0.0.0.0"
PORT = 5005
DATA_FILE = Path(__file__).with_name("grades.json")

def load_grades():
    if not DATA_FILE.exists():
        return {}
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}

def save_grades(grades):
    DATA_FILE.write_text(
        json.dumps(grades, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def build_page(grades, notice=""):
    rows = []
    for subject, marks in sorted(grades.items()):
        safe_subject = html.escape(subject)
        safe_marks = ", ".join(html.escape(str(mark)) for mark in marks)
        rows.append(f"<tr><td>{safe_subject}</td><td>{safe_marks}</td></tr>")
    table = "\n".join(rows) or '<tr><td colspan="2">Оценок пока нет</td></tr>'
    safe_notice = html.escape(notice)
    return f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><title>Журнал оценок</title>
<style>body{{font-family:Arial,sans-serif;max-width:760px;margin:40px auto}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #aaa;padding:8px}}
label{{display:block;margin:10px 0}}</style></head>
<body><h1>Журнал оценок</h1><p>{safe_notice}</p>
<form method="POST" action="/">
<label>Дисциплина: <input name="subject" required maxlength="100"></label>
<label>Оценка: <input name="grade" required type="number" min="1" max="5"></label>
<button type="submit">Добавить оценку</button></form>
<h2>Все оценки</h2><table><tr><th>Дисциплина</th><th>Оценки</th></tr>{table}</table>
</body></html>""".encode("utf-8")

def read_request(conn):
    data = bytearray()
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            break
        data.extend(chunk)
        if len(data) > 1_000_000:
            raise ValueError("Слишком большой заголовок")
    if b"\r\n\r\n" not in data:
        raise ValueError("Неполный HTTP-запрос")

    header_bytes, body = bytes(data).split(b"\r\n\r\n", 1)
    headers = {}
    lines = header_bytes.decode("iso-8859-1").split("\r\n")
    method, path, _version = lines[0].split(" ", 2)
    for line in lines[1:]:
        if ":" in line:
            key, value = line.split(":", 1)
            headers[key.strip().lower()] = value.strip()

    content_length = int(headers.get("content-length", "0"))
    while len(body) < content_length:
        chunk = conn.recv(min(4096, content_length - len(body)))
        if not chunk:
            break
        body += chunk
    if len(body) < content_length:
        raise ValueError("Тело запроса получено не полностью")
    return method, path, headers, body[:content_length]

def send_response(conn, status, body, content_type="text/html; charset=utf-8"):
    reason = "OK" if status == 200 else "Bad Request" if status == 400 else "Not Found"
    headers = (
        f"HTTP/1.1 {status} {reason}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n\r\n"
    ).encode("ascii")
    conn.sendall(headers + body)

def handle(conn):
    with conn:
        try:
            method, path, headers, body = read_request(conn)
            if path.split("?", 1)[0] != "/":
                send_response(conn, 404, b"Not found", "text/plain; charset=utf-8")
                return

            grades = load_grades()
            if method == "POST":
                if "application/x-www-form-urlencoded" not in headers.get("content-type", ""):
                    send_response(conn, 400, b"Expected form data", "text/plain; charset=utf-8")
                    return
                form = parse_qs(body.decode("utf-8"), keep_blank_values=True)
                subject = form.get("subject", [""])[0].strip()
                grade_text = form.get("grade", [""])[0].strip()
                try:
                    grade = int(grade_text)
                    if not subject or len(subject) > 100 or not 1 <= grade <= 5:
                        raise ValueError
                except ValueError:
                    send_response(conn, 400, b"Invalid subject or grade (1..5)", "text/plain; charset=utf-8")
                    return
                grades.setdefault(subject, []).append(grade)
                save_grades(grades)
                send_response(conn, 200, build_page(grades, "Оценка успешно добавлена."))
            elif method == "GET":
                send_response(conn, 200, build_page(grades))
            else:
                send_response(conn, 400, b"Only GET and POST are supported", "text/plain; charset=utf-8")
        except (ValueError, UnicodeDecodeError, OSError) as error:
            try:
                send_response(conn, 400, str(error).encode("utf-8"), "text/plain; charset=utf-8")
            except OSError:
                pass

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Веб-сервер запущен: http://127.0.0.1:{PORT}")
        while True:
            conn, address = server.accept()
            print(f"Подключение: {address}")
            handle(conn)

if __name__ == "__main__":
    main()
