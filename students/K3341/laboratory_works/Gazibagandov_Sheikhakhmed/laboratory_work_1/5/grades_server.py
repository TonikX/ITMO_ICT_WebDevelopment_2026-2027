import json
import socket
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

HOST = "127.0.0.1"
PORT = 8081
GRADES_FILE = Path(__file__).with_name("grades.json")


def read_request(connection):
    with connection.makefile("rb") as reader:
        method, path, _ = reader.readline().decode("ascii").split()

        length = 0
        for line in reader:
            if line == b"\r\n":
                break
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1])

        body = b""
        if method == "POST":
            if not 0 < length <= 8192:
                raise ValueError("Неверная длина запроса")
            body = reader.read(length)
            if len(body) != length:
                raise ValueError("Тело запроса получено не полностью")
        return method, path, body


def respond(connection, status, page="", extra_header=""):
    body = page.encode("utf-8")
    headers = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n"
        f"{extra_header}\r\n"
    )
    connection.sendall(headers.encode("ascii") + body)


def handle_request(connection):
    try:
        method, path, body = read_request(connection)
        if path != "/" or method not in ("GET", "POST"):
            respond(connection, "404 Not Found", "Страница не найдена")
            return

        if method == "POST":
            fields = parse_qs(body.decode("utf-8"))
            subject = fields["subject"][0].strip()
            grade = int(fields["grade"][0])
            if not subject:
                raise ValueError("Пустое название предмета")
    except (KeyError, ValueError):
        respond(connection, "400 Bad Request", "Проверь предмет и оценку")
        return

    grades = {}
    if GRADES_FILE.exists():
        grades = json.loads(GRADES_FILE.read_text(encoding="utf-8"))

    if method == "POST":
        grades.setdefault(subject, []).append(grade)
        temp_file = GRADES_FILE.with_suffix(".tmp")
        temp_file.write_text(json.dumps(grades, ensure_ascii=False, indent=2), encoding="utf-8")
        temp_file.replace(GRADES_FILE)
        respond(connection, "303 See Other", extra_header="Location: /\r\n")
        return

    items = ""
    for subject, marks in grades.items():
        marks_text = ", ".join(str(mark) for mark in marks)
        items += f"<li>{escape(subject)}: {marks_text}</li>\n"

    page = f"""<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<title>Журнал оценок</title>
<h1>Журнал оценок</h1>
<form method="post" action="/">
    <label>Предмет <input name="subject" required></label>
    <label>Оценка <input name="grade" type="number" required></label>
    <button>Добавить</button>
</form>
<ul>{items}</ul>
</html>"""
    respond(connection, "200 OK", page)


if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Открой http://{HOST}:{PORT}/")

        while True:
            connection, _ = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    handle_request(connection)
                except OSError as error:
                    print(f"Ошибка при обработке запроса: {error}")
