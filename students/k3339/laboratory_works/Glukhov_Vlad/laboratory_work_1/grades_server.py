import json
from html import escape
from http import HTTPStatus
from pathlib import Path
from urllib.parse import parse_qs

from http_common import RequestError, send_response, serve


GRADES_FILE = Path(__file__).with_name("grades.json")


def load_grades():
    try:
        return json.loads(GRADES_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def render_page(grades):
    rows = "".join(
        f"<tr><th scope='row'>{escape(subject)}</th><td>{escape(', '.join(values))}</td></tr>"
        for subject, values in grades.items()
    )
    return f"""<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<title>Журнал оценок</title>
<h1>Журнал оценок</h1>
<form method="post" action="/">
  <label>Дисциплина <input name="subject" maxlength="100" required></label>
  <label>Оценка <input name="grade" maxlength="20" required></label>
  <button>Добавить</button>
</form>
<table>
  <thead><tr><th scope="col">Дисциплина</th><th scope="col">Оценки</th></tr></thead>
  <tbody>{rows}</tbody>
</table>
</html>""".encode("utf-8")


def read_grade(stream, headers):
    if "transfer-encoding" in headers:
        raise RequestError(HTTPStatus.NOT_IMPLEMENTED)
    if headers.get("content-type", "").split(";", 1)[0] != "application/x-www-form-urlencoded":
        raise RequestError(HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
    try:
        length = int(headers["content-length"])
        if length <= 0:
            raise ValueError
        if length > 4096:
            raise RequestError(HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
        body = stream.read(length)
        if len(body) != length:
            raise ValueError
        fields = parse_qs(body.decode("ascii"), errors="strict", max_num_fields=10)
        subject = fields["subject"][0].strip()
        grade = fields["grade"][0].strip()
        if not (0 < len(subject) <= 100 and 0 < len(grade) <= 20):
            raise ValueError
    except (KeyError, ValueError):
        raise RequestError(HTTPStatus.BAD_REQUEST) from None
    return subject, grade


def handle_request(connection, stream, method, path, headers):
    if path != "/":
        raise RequestError(HTTPStatus.NOT_FOUND)
    if method == "GET":
        send_response(connection, HTTPStatus.OK, render_page(load_grades()))
    elif method == "POST":
        subject, grade = read_grade(stream, headers)
        grades = load_grades()
        grades.setdefault(subject, []).append(grade)
        pending_file = GRADES_FILE.with_suffix(".tmp")
        pending_file.write_text(json.dumps(grades, ensure_ascii=False, indent=2), encoding="utf-8")
        pending_file.replace(GRADES_FILE)
        send_response(connection, HTTPStatus.SEE_OTHER, b"", Location="/")
    else:
        send_response(connection, HTTPStatus.METHOD_NOT_ALLOWED, b"Use GET or POST", Allow="GET, POST")


if __name__ == "__main__":
    serve(50081, handle_request)
