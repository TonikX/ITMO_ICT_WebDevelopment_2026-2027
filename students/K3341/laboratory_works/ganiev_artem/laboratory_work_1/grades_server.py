"""Task 5: add grades by POST and read the grouped gradebook by GET."""
from html import escape
from urllib.parse import parse_qs

from http_socket import serve
from socket_tools import port_argument

MAX_GRADES = 500
TEMPLATE = """<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<title>Журнал оценок</title>
<h1>Журнал оценок</h1>
<form method="post" action="/">
  <label>Дисциплина <input name="subject" maxlength="80" required></label>
  <label>Оценка <input name="grade" type="number" min="1" max="5" required></label>
  <button>Добавить</button>
</form>
<table>
  <caption>Оценки по дисциплинам</caption>
  <thead><tr><th>Дисциплина</th><th>Оценки</th></tr></thead>
  <tbody>{rows}</tbody>
</table>
</html>
"""


class Gradebook:
    def __init__(self):
        self.grades = {}
        self.count = 0

    def __call__(self, method, path, headers, body):
        host = headers.get("host", "")
        hostname, _, port = host.partition(":")
        if hostname not in {"localhost", "127.0.0.1"} or (port and not port.isdecimal()):
            return 400, b"Expected a loopback Host header"
        if path != "/":
            return 404, b"Not found"
        if method in {"GET", "HEAD"}:
            rows = "\n".join(
                f"<tr><th>{escape(subject)}</th><td>{', '.join(grades)}</td></tr>"
                for subject, grades in sorted(self.grades.values())
            )
            return 200, TEMPLATE.format(rows=rows).encode("utf-8"), {"Cache-Control": "no-store"}
        if method != "POST":
            return 405, b"Method not allowed", {"Allow": "GET, HEAD, POST"}
        if headers.get("sec-fetch-site") in {"cross-site", "same-site"}:
            return 403, b"Cross-origin form disabled"
        if "origin" in headers:
            if headers["origin"] != f"http://{host}":
                return 403, b"Cross-origin form disabled"
        if headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/x-www-form-urlencoded":
            return 415, b"Expected an HTML form"
        try:
            fields = parse_qs(body.decode("ascii"), keep_blank_values=True,
                              strict_parsing=True, max_num_fields=2, errors="strict")
            subject, = fields["subject"]
            grade, = fields["grade"]
        except (KeyError, ValueError):
            return 400, b"Expected exactly one subject and one grade"
        subject = " ".join(subject.split())
        if not subject or len(subject) > 80 or not subject.isprintable() or grade not in "12345" or len(grade) != 1:
            return 400, "Укажите дисциплину и оценку от 1 до 5.".encode("utf-8")
        if self.count >= MAX_GRADES:
            return 409, b"Gradebook is full"
        _, grades = self.grades.setdefault(subject.casefold(), (subject, []))
        grades.append(grade)
        self.count += 1
        return 303, b"", {"Location": "/"}


if __name__ == "__main__":
    args = port_argument("HTTP gradebook server", 9015).parse_args()
    try:
        serve(args.port, Gradebook())
    except KeyboardInterrupt:
        pass
