import sqlite3
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

from tcp import serve
from web import http_handler

DB = Path(__file__).with_name("grades.sqlite3")
FORM = """<!doctype html><html lang="ru"><meta charset="utf-8"><title>Журнал</title>
<h1>Журнал оценок</h1><form action="/grades" method="post">
<label>Дисциплина <input name="subject" required maxlength="100"></label>
<label>Оценка <input name="grade" type="number" min="2" max="5" required></label>
<button>Записать</button></form><dl>"""


def route(method, path, headers, body):
    if path not in ("/", "/grades"):
        return 404, b"Not Found", {}
    with sqlite3.connect(DB) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("CREATE TABLE IF NOT EXISTS subjects (id INTEGER PRIMARY KEY, name TEXT UNIQUE)")
        db.execute("CREATE TABLE IF NOT EXISTS grades (subject_id INTEGER REFERENCES subjects, grade INTEGER)")
        if method == "POST":
            if headers.get("content-type", "").split(";")[0].strip() != "application/x-www-form-urlencoded":
                return 415, b"Expected URL-encoded form", {}
            fields = parse_qs(body.decode(), strict_parsing=True, errors="strict")
            subjects, grades = fields.get("subject", []), fields.get("grade", [])
            if len(subjects) != 1 or len(grades) != 1:
                return 400, "Заполните поля «Дисциплина» и «Оценка».".encode(), {}
            name = subjects[0].strip()
            if not 1 <= len(name) <= 100 or grades[0] not in ("2", "3", "4", "5"):
                return 400, "Укажите название до 100 символов и целую оценку от 2 до 5.".encode(), {}
            db.execute("INSERT OR IGNORE INTO subjects(name) VALUES (?)", (name,))
            db.execute("INSERT INTO grades SELECT id, ? FROM subjects WHERE name = ?", (int(grades[0]), name))
            return 303, b"", {"Location": "/"}
        if method != "GET":
            return 405, b"Method Not Allowed", {"Allow": "GET, POST"}
        grouped = {}
        for name, grade in db.execute("SELECT name, grade FROM subjects JOIN grades ON subjects.id = grades.subject_id ORDER BY name, grades.rowid"):
            grouped.setdefault(name, []).append(str(grade))
        rows = "".join(f"<dt>{escape(name)}</dt><dd>{', '.join(values)}</dd>"
                       for name, values in grouped.items())
        return 200, (FORM + rows + "</dl></html>").encode(), {}


if __name__ == "__main__":
    serve(9105, http_handler(route), threaded=True)
