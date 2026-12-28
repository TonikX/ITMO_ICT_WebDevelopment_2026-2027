import json
import socket
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

file = Path(__file__).with_name("grades.json")
template = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
grades = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


def page():
    rows = ""
    for subject, marks in grades.items():
        values = ", ".join(map(str, marks))
        rows += f"<tr><td>{escape(subject)}</td><td>{values}</td></tr>"
    return template.replace("<!--rows-->", rows or '<tr><td colspan="2">Пока нет оценок</td></tr>')


def process(stream):
    method, path, version = stream.readline(4096).decode().split()
    headers = {}
    while True:
        line = stream.readline(8192)
        if line == b"\r\n":
            break
        key, value = line.decode("latin1").split(":", 1)
        headers[key.lower()] = value.strip()
    if path != "/":
        return "404 Not Found", "Страница не найдена"
    if method == "GET":
        return "200 OK", page()
    if method != "POST":
        return "405 Method Not Allowed", "Разрешены GET и POST"
    size = int(headers.get("content-length", "0"))
    if not 0 < size <= 8192:
        raise ValueError
    body = stream.read(size)
    if len(body) != size:
        raise ValueError
    form = parse_qs(body.decode(), errors="strict")
    subject = " ".join(form["subject"][0].split())
    mark = int(form["grade"][0])
    if not 1 <= len(subject) <= 80 or not 1 <= mark <= 5:
        raise ValueError
    subject = next((s for s in grades if s.casefold() == subject.casefold()), subject)
    updated = {**grades, subject: grades.get(subject, []) + [mark]}
    file.write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
    grades.update(updated)
    return "303 See Other", ""


def handle(conn):
    with conn.makefile("rb") as stream:
        try:
            status, text = process(stream)
        except (ValueError, KeyError):
            status, text = "400 Bad Request", "Проверьте название предмета и оценку от 1 до 5"
        except OSError:
            status, text = "500 Internal Server Error", "Ошибка чтения или записи"
    body = text.encode()
    extra = {"303": "Location: /\r\n", "405": "Allow: GET, POST\r\n"}.get(status[:3], "")
    header = (f"HTTP/1.1 {status}\r\n{extra}"
              "Content-Type: text/html; charset=utf-8\r\n"
              f"Content-Length: {len(body)}\r\n"
              "Connection: close\r\n\r\n")
    conn.sendall(header.encode() + body)


if __name__ == "__main__":
    with socket.create_server(("127.0.0.1", 9005)) as server:
        print("http://127.0.0.1:9005/")
        while True:
            conn, address = server.accept()
            with conn:
                conn.settimeout(5)
                try:
                    handle(conn)
                except OSError:
                    continue
