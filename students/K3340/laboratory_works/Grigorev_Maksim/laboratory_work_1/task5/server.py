import json
import socket
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

folder = Path(__file__).parent
storage = folder / "grades.json"
grades = {}
if storage.exists():
    grades = json.loads(storage.read_text(encoding="utf-8"))


def save(subject, grade):
    if subject not in grades:
        grades[subject] = []
    grades[subject].append(grade)
    data = json.dumps(grades, ensure_ascii=False, indent=2)
    storage.write_text(data, encoding="utf-8")


def render():
    rows = ""
    for subject, marks in grades.items():
        values = ", ".join(map(str, marks))
        rows += f"<tr><th>{escape(subject)}</th><td>{values}</td></tr>"
    template = (folder / "index.html").read_text(encoding="utf-8")
    return template.replace("<!-- rows -->", rows)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(("127.0.0.1", 8005))
    server.listen()
    print("http://127.0.0.1:8005/")
    while True:
        conn, address = server.accept()
        with conn, conn.makefile("rb") as stream:
            request = stream.readline()
            if not request:
                continue
            method, path, version = request.decode().split()
            length = 0
            for line in stream:
                if line == b"\r\n":
                    break
                if line.lower().startswith(b"content-length:"):
                    length = int(line.split(b":")[1])

            if path != "/":
                conn.sendall(b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\n\r\n")
            elif method == "POST":
                body = stream.read(length).decode()
                form = parse_qs(body)
                try:
                    save(form["subject"][0], int(form["grade"][0]))
                except (KeyError, ValueError):
                    conn.sendall(b"HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\n\r\n")
                    continue
                conn.sendall(b"HTTP/1.1 303 See Other\r\nLocation: /\r\nContent-Length: 0\r\n\r\n")
            elif method == "GET":
                body = render().encode()
                headers = (
                    "HTTP/1.1 200 OK\r\n"
                    "Content-Type: text/html; charset=utf-8\r\n"
                    f"Content-Length: {len(body)}\r\n"
                    "Connection: close\r\n\r\n"
                )
                conn.sendall(headers.encode() + body)
