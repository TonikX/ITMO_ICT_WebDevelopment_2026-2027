import json
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

from http_utils import RequestError, send_response, serve

PORT = 9105
DATA_FILE = Path(__file__).with_name("grades.json")
TEMP_FILE = DATA_FILE.with_name(".grades.tmp")


def load_grades():
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save_grades(journal):
    TEMP_FILE.write_text(
        json.dumps(journal, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    TEMP_FILE.replace(DATA_FILE)


def read_grade(request):
    media_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if media_type != "application/x-www-form-urlencoded":
        raise RequestError(415, "Ожидаются данные HTML-формы.")
    try:
        fields = parse_qs(
            request.body.decode("utf-8"),
            keep_blank_values=True,
            strict_parsing=True,
            errors="strict",
            max_num_fields=2,
        )
        (raw_subject,) = fields["subject"]
        (raw_grade,) = fields["grade"]
        subject = " ".join(raw_subject.split())
        if not subject or len(subject) > 100 or not subject.isprintable():
            raise ValueError
        grade = int(raw_grade)
        if grade <= 0:
            raise ValueError
    except (ValueError, KeyError):
        raise RequestError(400, "Введите дисциплину и положительную целую оценку.") from None
    return subject, grade


def render_page(journal):
    rows = []
    for subject, grades in journal.items():
        grade_list = ", ".join(str(grade) for grade in grades)
        rows.append(f"<tr><th scope='row'>{escape(subject)}</th><td>{grade_list}</td></tr>")
    contents = "\n".join(rows) if rows else '<tr><td colspan="2">Оценок пока нет</td></tr>'
    return f"""<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Журнал оценок</title>
</head>
<body>
  <main>
    <h1>Журнал оценок</h1>
    <form method="post" action="/">
      <label>Дисциплина <input name="subject" required maxlength="100"></label>
      <label>Оценка <input name="grade" type="number" min="1" step="1" required></label>
      <button type="submit">Добавить</button>
    </form>
    <h2>Оценки по дисциплинам</h2>
    <table>
      <thead><tr><th scope="col">Дисциплина</th><th scope="col">Оценки</th></tr></thead>
      <tbody>{contents}</tbody>
    </table>
  </main>
</body>
</html>
"""


def handle_request(connection, request):
    if request.path != "/":
        send_response(connection, 404, b"Not found")
        return
    if request.method not in {"GET", "POST"}:
        send_response(connection, 405, b"Method not allowed", Allow="GET, POST")
        return
    try:
        if request.method == "GET":
            page = render_page(load_grades())
            send_response(connection, 200, page.encode("utf-8"), "text/html; charset=utf-8")
            return

        subject, grade = read_grade(request)
        journal = load_grades()
        key = next((name for name in journal if name.casefold() == subject.casefold()), subject)
        journal.setdefault(key, []).append(grade)
        save_grades(journal)
    except (OSError, ValueError) as error:
        print(f"Ошибка журнала: {error}")
        send_response(connection, 500, "Ошибка при работе с журналом.".encode("utf-8"))
        return
    send_response(connection, 303, Location="/")


if __name__ == "__main__":
    try:
        serve(PORT, handle_request)
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
