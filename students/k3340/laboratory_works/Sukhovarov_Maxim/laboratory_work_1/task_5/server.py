import socket
import json
from pathlib import Path
from urllib.parse import parse_qs
from html import escape

HOST = "127.0.0.1"
PORT = 8080
FILE = Path(__file__).with_name("grades.json")

grades = json.loads(FILE.read_text()) if FILE.exists() else {}


def render_page():
    rows = ""

    for subject, marks in grades.items():
        rows += (
            f"<tr><td>{escape(subject)}</td>"
            f"<td>{escape(', '.join(marks))}</td></tr>"
        )

    return f"""
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Журнал оценок</title>
    </head>
    <body>
        <h1>Журнал оценок</h1>

        <form method="POST" action="/">
            <input name="subject" placeholder="Дисциплина" required>
            <input name="grade" placeholder="Оценка" required>
            <button type="submit">Добавить</button>
        </form>

        <h2>Все оценки</h2>

        <table border="1" cellpadding="8">
            <tr>
                <th>Дисциплина</th>
                <th>Оценки</th>
            </tr>
            {rows}
        </table>
    </body>
    </html>
    """


def send_response(conn, status, body="", extra_headers=""):
    body = body.encode("utf-8")

    headers = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n"
        f"{extra_headers}"
        "\r\n"
    )

    conn.sendall(headers.encode() + body)


def handle_client(conn):
    with conn.makefile("rb") as reader:
        request_line = reader.readline().decode().strip()

        if not request_line:
            return

        method, path, version = request_line.split()

        headers = {}

        while True:
            line = reader.readline().decode().strip()

            if not line:
                break

            key, value = line.split(":", 1)
            headers[key.lower()] = value.strip()

        length = int(headers.get("content-length", 0))
        body = reader.read(length).decode()

        print(f"{method} {path}")

        if path != "/":
            send_response(conn, "404 Not Found")

        elif method == "GET":
            send_response(conn, "200 OK", render_page())

        elif method == "POST":
            data = parse_qs(body)

            subject = data.get("subject", [""])[0].strip()
            grade = data.get("grade", [""])[0].strip()

            if not subject or not grade:
                send_response(conn, "400 Bad Request")
                return

            grades.setdefault(subject, []).append(grade)

            FILE.write_text(
                json.dumps(grades, ensure_ascii=False, indent=4),
                encoding="utf-8"
            )

            print(f"Added: {subject} — {grade}")

            send_response(
                conn,
                "303 See Other",
                extra_headers="Location: /\r\n"
            )

        else:
            send_response(conn, "405 Method Not Allowed")


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print(f"Server is running at http://{HOST}:{PORT}")

    while True:
        conn, address = server.accept()

        with conn:
            handle_client(conn)