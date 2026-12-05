import html
import socket
from urllib.parse import parse_qs

grades = {}


def make_page():
    rows = ""
    for subject, values in grades.items():
        marks = ", ".join(map(str, values))
        rows += f"<tr><td>{html.escape(subject)}</td><td>{marks}</td></tr>"
    return (
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        "<title>Журнал оценок</title><h1>Журнал оценок</h1>"
        '<form method="post">'
        '<input name="subject" placeholder="Дисциплина" required>'
        '<input name="grade" type="number" min="2" max="5" required>'
        "<button>Добавить</button></form>"
        '<table border="1"><tr><th>Дисциплина</th><th>Оценки</th></tr>'
        + rows
        + "</table></html>"
    )


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("127.0.0.1", 9005))
server.listen()
print("http://127.0.0.1:9005/")

while True:
    connection, address = server.accept()
    with connection, connection.makefile("rb") as stream:
        first_line = stream.readline().decode("utf-8").strip()
        if not first_line:
            continue
        method, path, version = first_line.split()
        headers = {}
        while True:
            line = stream.readline()
            if line in (b"\r\n", b""):
                break
            key, value = line.decode("utf-8").split(":", 1)
            headers[key.lower()] = value.strip()

        status = "200 OK"
        extra = ""
        if path != "/":
            status = "404 Not Found"
            page = "Страница не найдена"
        elif method == "GET":
            page = make_page()
        elif method == "POST":
            try:
                length = int(headers.get("content-length", "0"))
                data = parse_qs(stream.read(length).decode("utf-8"))
                subject = data["subject"][0].strip()
                grade = int(data["grade"][0])
                if not subject or grade not in range(2, 6):
                    raise ValueError
                grades.setdefault(subject, []).append(grade)
                status = "303 See Other"
                extra = "Location: /\r\n"
                page = ""
            except (KeyError, ValueError):
                status = "400 Bad Request"
                page = "Проверьте название предмета и оценку от 2 до 5"
        else:
            status = "405 Method Not Allowed"
            page = "Поддерживаются GET и POST"
        body = page.encode("utf-8")
        response = (
            f"HTTP/1.1 {status}\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            f"Content-Length: {len(body)}\r\n" + extra + "Connection: close\r\n\r\n"
        )
        connection.sendall(response.encode("utf-8") + body)

