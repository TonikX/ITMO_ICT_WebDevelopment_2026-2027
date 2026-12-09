"""Задание 5. GET/POST на socket; словарь предмет -> список оценок в JSON."""

import json
import os
import re
import tempfile
from html import escape
from pathlib import Path
from urllib.parse import parse_qs
from http_utils import HTTPError, respond, serve
from net_utils import arguments

DEFAULT_DATA = Path(__file__).resolve().parent / "data/grades.json"


class GradeBook:
    def __init__(self, path):
        self.path = Path(path)
        self.grades = {}
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or not all(
                isinstance(k, str)
                and k.strip()
                and isinstance(v, list)
                and all(type(grade) is int and 2 <= grade <= 5 for grade in v)
                for k, v in data.items()
            ):
                raise ValueError("Некорректный файл журнала: {}".format(self.path))
            self.grades = data

    def add(self, subject, grade):
        # Новый снимок становится текущим только после успешной записи файла.
        updated = self.grades.copy()
        updated[subject] = [*updated.get(subject, []), grade]
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.path.parent,
                prefix="grades-",
                suffix=".tmp",
                delete=False,
            ) as output:
                temporary = output.name
                json.dump(updated, output, ensure_ascii=False, indent=2)
                output.write("\n")
            os.replace(temporary, self.path)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
        self.grades = updated

    def page(self):
        rows = "".join(
            "<tr><td>{}</td><td>{}</td></tr>".format(escape(subject), ", ".join(map(str, grades)))
            for subject, grades in sorted(self.grades.items())
        )
        if not rows:
            rows = '<tr><td colspan="2">Оценок пока нет. Добавьте первую.</td></tr>'
        return (
            """<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ЛР1 · Журнал оценок</title>
<style>
body { margin:0; background:#f0f4f8; color:#183046; font:17px/1.6 system-ui,sans-serif; }
main { max-width:850px; margin:40px auto; padding:32px; background:white; border-radius:16px; }
h1 { line-height:1.2; } .tag { color:#246f67; font-weight:700; }
form { display:flex; flex-wrap:wrap; gap:16px; align-items:end; padding:24px 0; }
label { display:flex; flex-direction:column; gap:6px; }
input,select,button { font:inherit; padding:9px 12px; border:1px solid #8497aa; border-radius:6px; }
input { max-width:100%; box-sizing:border-box; } button { background:#195b53; color:white; cursor:pointer; }
table { width:100%; border-collapse:collapse; } th,td { text-align:left; padding:12px; border-bottom:1px solid #dce4ec; overflow-wrap:anywhere; }
.table-wrap { overflow-x:auto; } .note { font-size:14px; color:#526477; }
@media(max-width:600px) { main { margin:16px; padding:20px; } form,label { width:100%; } }
</style></head><body><main>
<p class="tag">ЛР1 / ЗАДАНИЕ 5</p><h1>Журнал оценок</h1>
<p>Прель Александр · К3441</p>
<form method="post" action="/grades" accept-charset="utf-8">
<label for="subject">Дисциплина<input id="subject" name="subject" maxlength="80" placeholder="Математика" required></label>
<label for="grade">Оценка<select id="grade" name="grade"><option>5</option><option>4</option><option>3</option><option>2</option></select></label>
<button type="submit">Добавить оценку</button></form>
<div class="table-wrap"><table><thead><tr><th>Дисциплина</th><th>Оценки</th></tr></thead>
<tbody>"""
            + rows
            + """</tbody></table></div>
<p class="note">GET / — просмотр · POST /grades — добавление. Оценки сохраняются в JSON-файл.
Для одинакового названия дисциплины оценки объединяются в одну строку; регистр букв учитывается.</p>
</main></body></html>"""
        )

    def handle(self, connection, request):
        path = request.target.partition("?")[0]
        if path not in ("/", "/grades"):
            raise HTTPError(404, "Страница не найдена")
        if request.method == "GET" and path == "/":
            respond(connection, 200, self.page())
            return
        if request.method != "POST" or path != "/grades":
            respond(
                connection,
                405,
                "Метод не поддерживается",
                {"Allow": "GET" if path == "/" else "POST"},
            )
            return
        content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if content_type != "application/x-www-form-urlencoded":
            raise HTTPError(415, "Нужна HTML-форма application/x-www-form-urlencoded")
        try:
            encoded = request.body.decode("utf-8")
            if re.search(r"%(?![0-9a-fA-F]{2})", encoded):
                raise ValueError
            fields = parse_qs(
                encoded,
                keep_blank_values=True,
                strict_parsing=True,
                encoding="utf-8",
                errors="strict",
                max_num_fields=4,
            )
            if set(fields) != {"subject", "grade"} or any(len(v) != 1 for v in fields.values()):
                raise ValueError
            subject = " ".join(fields["subject"][0].split())
            raw_grade = fields["grade"][0]
            if (
                not 1 <= len(subject) <= 80
                or not all(c.isprintable() for c in subject)
                or raw_grade not in ("2", "3", "4", "5")
            ):
                raise ValueError
            grade = int(raw_grade)
        except (ValueError, UnicodeError):
            raise HTTPError(400, "Нужны название дисциплины (1–80 символов) и оценка от 2 до 5")
        try:
            self.add(subject, grade)
        except OSError:
            raise HTTPError(500, "Не удалось сохранить журнал")
        # Перенаправление предотвращает повторный POST при обновлении страницы.
        respond(connection, 303, "Оценка сохранена", {"Location": "/"})


def main(argv=None):
    parser = arguments("HTTP-журнал оценок", 9005)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="Путь к JSON-файлу журнала")
    args = parser.parse_args(argv)
    book = GradeBook(args.data)
    print("Файл данных: {}".format(book.path), flush=True)
    serve(args.host, args.port, book.handle)


if __name__ == "__main__":
    main()
