# Исходный код ЛР1

Прель Александр · К3441

## calc_client.py

```python
"""Ввод катетов с клавиатуры; вычисления выполняет сервер."""

import json
import math
import socket
from net_utils import arguments, read_line, send_line


def enter_leg(label):
    while True:
        try:
            value = float(input(label).strip().replace(",", "."))
            if not math.isfinite(value) or value <= 0:
                raise ValueError
            return value
        except ValueError:
            print("Введите конечное положительное число.")


def main(argv=None):
    args = arguments("TCP-клиент: теорема Пифагора", 9002).parse_args(argv)
    try:
        request = {"a": enter_leg("Катет a: "), "b": enter_leg("Катет b: ")}
    except EOFError:
        print("Ввод завершён.")
        return
    with socket.create_connection((args.host, args.port), timeout=5) as client:
        send_line(client, json.dumps(request, allow_nan=False))
        with client.makefile("rb") as stream:
            line = read_line(stream)
        if line is None:
            raise ValueError("Сервер закрыл соединение без ответа")
        response = json.loads(line)
        if response["ok"]:
            print("Гипотенуза c = {:g}".format(response["c"]))
        else:
            print("Ошибка сервера: {}".format(response["error"]))


if __name__ == "__main__":
    main()
```

## calc_server.py

```python
"""Задание 2, вариант 1. Гипотенуза по двум катетам, TCP + JSON Lines."""

import json
import math
from net_utils import arguments, listener, read_line, send_line


def calculate(request):
    if not isinstance(request, dict) or set(request) != {"a", "b"}:
        raise ValueError("Нужен объект JSON с двумя катетами: a и b")
    values = [request["a"], request["b"]]
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Катеты должны быть числами")
        try:
            valid = math.isfinite(value) and value > 0
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError("Катеты должны быть конечными положительными числами")
    result = math.hypot(*values)
    if not math.isfinite(result):
        raise ValueError("Результат слишком велик")
    return result


def handle(connection):
    connection.settimeout(5)
    with connection.makefile("rb") as stream:
        try:
            line = read_line(stream)
            if line is None:
                return
            result = calculate(json.loads(line))
            response = {"ok": True, "c": result}
        except (ValueError, OSError) as error:
            response = {"ok": False, "error": str(error)}
        send_line(connection, json.dumps(response, ensure_ascii=False, allow_nan=False))
        print("Ответ: {}".format(response), flush=True)


def main(argv=None):
    args = arguments("TCP-сервер: теорема Пифагора", 9002).parse_args(argv)
    with listener(args.host, args.port) as server:
        print("TCP-калькулятор {}:{}".format(args.host, args.port), flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                try:
                    handle(connection)
                except OSError as error:
                    print("Клиент отключился: {}".format(error), flush=True)


if __name__ == "__main__":
    main()
```

## chat_client.py

```python
"""Один клиент для любого пользователя. Запускается в нескольких терминалах."""

import json
import socket
import threading
from net_utils import arguments, read_line, send_line


def send_input(connection, stopped):
    while not stopped.is_set():
        try:
            text = input()
        except EOFError:
            text = "/quit"
        try:
            if text == "/quit":
                send_line(connection, json.dumps({"type": "quit"}))
                return
            if not text.strip():
                continue
            if len(text.encode("utf-8")) > 6000 or not all(c.isprintable() for c in text):
                print("Сообщение слишком длинное или содержит управляющие символы.", flush=True)
                continue
            send_line(connection, json.dumps({"type": "message", "text": text}, ensure_ascii=False))
        except (OSError, ValueError):
            return


def main(argv=None):
    parser = arguments("Клиент TCP-чата", 9004)
    parser.add_argument("--name", help="Имя пользователя; если не задано, запросим с клавиатуры")
    args = parser.parse_args(argv)
    try:
        name = args.name if args.name is not None else input("Имя: ")
    except EOFError:
        return
    stopped = threading.Event()
    with socket.create_connection((args.host, args.port), timeout=5) as client:
        try:
            send_line(client, json.dumps({"name": name}, ensure_ascii=False))
            with client.makefile("rb") as stream:
                line = read_line(stream)
                if line is None:
                    raise ValueError("Сервер не ответил")
                event = json.loads(line)
                if event["type"] == "error":
                    print("Ошибка: {}".format(event["text"]))
                    return
                print(
                    "Вы вошли как {}. Пишите сообщения; /quit — выход.".format(event["name"]),
                    flush=True,
                )
                client.settimeout(None)
                threading.Thread(target=send_input, args=(client, stopped), daemon=True).start()
                while True:
                    line = read_line(stream)
                    if line is None:
                        print("Соединение закрыто сервером.", flush=True)
                        break
                    event = json.loads(line)
                    kind = event["type"]
                    if kind == "message":
                        print("{}: {}".format(event["name"], event["text"]), flush=True)
                    elif kind in ("join", "leave"):
                        print(
                            "* {} {}".format(event["name"], "вошёл" if kind == "join" else "вышел"),
                            flush=True,
                        )
                    elif kind == "error":
                        print("Ошибка: {}".format(event["text"]), flush=True)
                    elif kind == "bye":
                        print("Вы вышли из чата.", flush=True)
                        break
        finally:
            stopped.set()
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


if __name__ == "__main__":
    main()
```

## chat_server.py

```python
"""Задание 4. Многопользовательский TCP-чат: поток на подключение."""

import json
import socket
import threading
from net_utils import arguments, listener, read_line, send_line


class Peer:
    def __init__(self, connection):
        self.connection = connection
        self.name = ""
        # Несколько обработчиков могут одновременно отправлять этому клиенту.
        self.send_lock = threading.Lock()

    def send(self, event):
        with self.send_lock:
            send_line(self.connection, json.dumps(event, ensure_ascii=False))


class Chat:
    def __init__(self):
        self.peers = {}  # имя -> Peer
        self.lock = threading.Lock()

    def broadcast(self, event, exclude=None):
        with self.lock:
            recipients = [peer for peer in self.peers.values() if peer is not exclude]
        # Сетевые операции не удерживают общий lock словаря пользователей.
        for peer in recipients:
            try:
                peer.send(event)
            except OSError:
                try:
                    peer.connection.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def handle(self, connection, address):
        peer = Peer(connection)
        registered = False
        with connection:
            connection.settimeout(30)
            try:
                with connection.makefile("rb") as stream:
                    line = read_line(stream)
                    if line is None:
                        return
                    greeting = json.loads(line)
                    name = greeting.get("name") if isinstance(greeting, dict) else None
                    if not isinstance(name, str):
                        raise ValueError("Первое сообщение должно содержать имя name")
                    name = name.strip()
                    if not 1 <= len(name) <= 32 or not all(c.isprintable() for c in name):
                        raise ValueError("Имя: 1–32 печатных символа")
                    peer.name = name
                    # Welcome должен прийти раньше любых сообщений других клиентов.
                    with peer.send_lock:
                        with self.lock:
                            if name in self.peers:
                                raise ValueError("Имя уже занято")
                            self.peers[name] = peer
                            registered = True
                        send_line(
                            connection,
                            json.dumps({"type": "welcome", "name": name}, ensure_ascii=False),
                        )
                    connection.settimeout(None)
                    print("Вход: {} ({})".format(name, address), flush=True)
                    self.broadcast({"type": "join", "name": name}, exclude=peer)
                    while True:
                        line = read_line(stream)
                        if line is None:
                            break
                        message = json.loads(line)
                        if not isinstance(message, dict):
                            raise ValueError("Нужен объект JSON")
                        if message.get("type") == "quit":
                            peer.send({"type": "bye"})
                            break
                        text = message.get("text")
                        if message.get("type") != "message" or not isinstance(text, str):
                            raise ValueError("Нужно сообщение с type=message и полем text")
                        if (
                            not text.strip()
                            or len(text.encode("utf-8")) > 6000
                            or not all(c.isprintable() for c in text)
                        ):
                            raise ValueError(
                                "Сообщение: непустая строка, до 6000 байт, без управляющих символов"
                            )
                        self.broadcast(
                            {"type": "message", "name": name, "text": text}, exclude=peer
                        )
            except (ValueError, OSError) as error:
                try:
                    peer.send({"type": "error", "text": str(error)})
                except OSError:
                    pass
            finally:
                if registered:
                    with self.lock:
                        self.peers.pop(peer.name, None)
                    print("Выход: {}".format(peer.name), flush=True)
                    self.broadcast({"type": "leave", "name": peer.name}, exclude=peer)

    def close(self):
        with self.lock:
            peers = list(self.peers.values())
        for peer in peers:
            try:
                peer.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def main(argv=None):
    args = arguments("Многопользовательский TCP-чат", 9004).parse_args(argv)
    chat = Chat()
    try:
        with listener(args.host, args.port) as server:
            print("Чат {}:{}".format(args.host, args.port), flush=True)
            while True:
                connection, address = server.accept()
                threading.Thread(
                    target=chat.handle, args=(connection, address), daemon=True
                ).start()
    finally:
        chat.close()


if __name__ == "__main__":
    main()
```

## grades_server.py

```python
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
```

## html_server.py

```python
"""Задание 3. Загрузка HTML из файла и ручное формирование HTTP-ответа."""

from pathlib import Path
from http_utils import HTTPError, respond, serve
from net_utils import arguments

PAGE = Path(__file__).resolve().parent / "index.html"


def handle(connection, request):
    if request.method != "GET":
        respond(connection, 405, "Метод не поддерживается", {"Allow": "GET"})
        return
    if request.target.partition("?")[0] not in ("/", "/index.html"):
        raise HTTPError(404, "Страница не найдена")
    try:
        page = PAGE.read_bytes()
    except OSError:
        raise HTTPError(500, "Не удалось прочитать index.html")
    respond(connection, 200, page)


def main(argv=None):
    args = arguments("HTTP-сервер статической страницы", 9003).parse_args(argv)
    serve(args.host, args.port, handle)


if __name__ == "__main__":
    main()
```

## http_utils.py

```python
"""Минимальный HTTP/1.0–1.1 поверх socket. Один запрос на соединение."""

from dataclasses import dataclass
from html import escape
import socket
from net_utils import listener

MAX_HEADERS = 16384
MAX_BODY = 65536
REASONS = {
    200: "OK",
    303: "See Other",
    400: "Bad Request",
    404: "Not Found",
    405: "Method Not Allowed",
    408: "Request Timeout",
    411: "Length Required",
    413: "Content Too Large",
    415: "Unsupported Media Type",
    431: "Request Header Fields Too Large",
    500: "Internal Server Error",
    501: "Not Implemented",
}


class HTTPError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)


@dataclass
class Request:
    method: str
    target: str
    headers: dict
    body: bytes


def read_request(connection):
    data = bytearray()
    while b"\r\n\r\n" not in data:
        chunk = connection.recv(4096)
        if not chunk:
            raise HTTPError(400, "Неполные заголовки")
        data.extend(chunk)
        if len(data) > MAX_HEADERS and b"\r\n\r\n" not in data:
            raise HTTPError(431, "Заголовки слишком большие")
    raw_headers, body = bytes(data).split(b"\r\n\r\n", 1)
    if len(raw_headers) > MAX_HEADERS:
        raise HTTPError(431, "Заголовки слишком большие")
    try:
        lines = raw_headers.decode("ascii").split("\r\n")
        method, target, version = lines[0].split(" ")
        if version not in ("HTTP/1.0", "HTTP/1.1") or not target.startswith("/"):
            raise ValueError
        headers = {}
        for line in lines[1:]:
            key, value = line.split(":", 1)
            key = key.lower()
            if not key or any(c.isspace() for c in key) or key in headers:
                raise ValueError
            headers[key] = value.strip()
    except (ValueError, UnicodeError):
        raise HTTPError(400, "Неверный формат HTTP-запроса")
    if "transfer-encoding" in headers:
        raise HTTPError(501, "Transfer-Encoding не поддерживается; нужен Content-Length")
    if "expect" in headers:
        raise HTTPError(501, "Expect не поддерживается")
    if method == "POST" and "content-length" not in headers:
        raise HTTPError(411, "Для POST нужен Content-Length")
    length_text = headers.get("content-length", "0")
    if not length_text.isascii() or not length_text.isdecimal():
        raise HTTPError(400, "Некорректный Content-Length")
    # Ограничиваем число цифр до int(), в том числе на Python 3.9.
    if len(length_text) > 6:
        raise HTTPError(413, "Тело запроса слишком большое")
    length = int(length_text)
    if length > MAX_BODY:
        raise HTTPError(413, "Тело запроса слишком большое")
    while len(body) < length:
        chunk = connection.recv(min(4096, length - len(body)))
        if not chunk:
            raise HTTPError(400, "Тело короче Content-Length")
        body += chunk
    return Request(method, target, headers, body[:length])


def respond(connection, status, text, extra_headers=None):
    body = text.encode("utf-8") if isinstance(text, str) else text
    headers = {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Length": str(len(body)),
        "Connection": "close",
        "X-Content-Type-Options": "nosniff",
    }
    headers.update(extra_headers or {})
    head = "HTTP/1.1 {} {}\r\n".format(status, REASONS[status])
    head += "".join("{}: {}\r\n".format(k, v) for k, v in headers.items())
    connection.sendall(head.encode("ascii") + b"\r\n" + body)


def error_response(connection, error):
    respond(
        connection,
        error.status,
        '<!doctype html><meta charset="utf-8">'
        '<h1>{}</h1><p>{}</p><a href="/">На главную</a>'.format(error.status, escape(str(error))),
    )


def serve(host, port, handler):
    """Последовательный сервер достаточен для учебных заданий 3 и 5."""
    with listener(host, port) as server:
        print("HTTP-сервер http://{}:{}".format(host, port), flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    request = read_request(connection)
                    print("{} {}".format(request.method, request.target), flush=True)
                    handler(connection, request)
                except (socket.timeout, TimeoutError):
                    try:
                        error_response(connection, HTTPError(408, "Время ожидания истекло"))
                    except OSError:
                        pass
                except HTTPError as error:
                    try:
                        error_response(connection, error)
                    except OSError:
                        pass
                except OSError as error:
                    print("Ошибка соединения или файла: {}".format(error), flush=True)
```

## index.html

```html
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ЛР1 · HTTP на сокетах</title>
  <style>
    body { margin: 0; background: #f0f4f8; color: #183046; font: 18px/1.65 system-ui, sans-serif; }
    main { max-width: 760px; margin: 8vh auto; padding: 40px; background: white; border-radius: 16px; }
    .tag { color: #246f67; font-weight: 700; letter-spacing: .05em; }
    h1 { font-size: 36px; line-height: 1.2; }
    code { background: #edf3f6; padding: 3px 6px; border-radius: 4px; }
    @media (max-width: 600px) { main { margin: 20px; padding: 24px; } h1 { font-size: 28px; } }
  </style>
</head>
<body><main>
  <p class="tag">ЛР1 / ЗАДАНИЕ 3</p>
  <h1>Страница получена через сокет</h1>
  <p>Прель Александр · К3441</p>
  <p>Браузер отправил HTTP-запрос. Python-сервер прочитал файл <code>index.html</code>
     и вернул ответ со статусом <code>200 OK</code>.</p>
  <p>HTML передан в UTF-8. Заголовок <code>Content-Length</code> содержит длину тела
     в байтах, включая русские символы.</p>
  <p>Сервер написан на стандартной библиотеке <code>socket</code>.</p>
</main></body>
</html>
```

## net_utils.py

```python
"""Общие параметры запуска и разделение TCP-потока на строки."""

import argparse
import socket

MAX_LINE = 8192


def arguments(description, port):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--host", default="127.0.0.1", help="Адрес (по умолчанию 127.0.0.1)")
    parser.add_argument("--port", type=int, default=port, help="Порт (по умолчанию %(default)s)")
    return parser


def listener(host, port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(16)
    except OSError:
        server.close()
        raise
    return server


def read_line(stream):
    """Возвращает строку, None при EOF; не считает один recv целым сообщением."""
    raw = stream.readline(MAX_LINE + 1)
    if not raw:
        return None
    if len(raw) > MAX_LINE or not raw.endswith(b"\n"):
        raise ValueError("Слишком длинная или незавершённая строка")
    return raw[:-1].decode("utf-8").rstrip("\r")


def send_line(connection, text):
    if "\n" in text or "\r" in text:
        raise ValueError("Сообщение должно занимать одну строку")
    data = (text + "\n").encode("utf-8")
    if len(data) > MAX_LINE:
        raise ValueError("Слишком длинное сообщение")
    connection.sendall(data)
```

## run.py

```python
"""Единая точка запуска ЛР1: python3 run.py <команда> [параметры]."""

import argparse
import importlib
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
COMMANDS = {
    "udp-server": "udp_server",
    "udp-client": "udp_client",
    "calc-server": "calc_server",
    "calc-client": "calc_client",
    "html-server": "html_server",
    "chat-server": "chat_server",
    "chat-client": "chat_client",
    "grades-server": "grades_server",
}


def main():
    parser = argparse.ArgumentParser(description="ЛР1 — Прель Александр, К3441")
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    sys.path.insert(0, str(LAB))
    importlib.import_module(COMMANDS[args.command]).main(args.args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nРабота завершена.")
    except (OSError, ValueError) as error:
        print("Ошибка: {}".format(error), file=sys.stderr)
        sys.exit(1)
```

## tests/test_lab.py

```python
"""Интеграционные проверки: запускают настоящие серверы и обмениваются по сети."""

import concurrent.futures
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "run.py"


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class LiveServer:
    def __init__(self, command, directory, *extra):
        self.port = free_port()
        self.log = Path(directory) / (command + "-" + str(self.port) + ".log")
        self.output = self.log.open("w", encoding="utf-8")
        self.process = subprocess.Popen(
            [sys.executable, "-u", str(RUN), command, "--port", str(self.port), *map(str, extra)],
            cwd=ROOT,
            stdout=self.output,
            stderr=subprocess.STDOUT,
        )
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                self.output.close()
                raise RuntimeError(self.log.read_text())
            if str(self.port) in self.log.read_text():
                return
            time.sleep(0.01)
        self.close()
        raise RuntimeError("Сервер не запустился: " + self.log.read_text())

    def connect(self):
        return socket.create_connection(("127.0.0.1", self.port), timeout=3)

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=3)
        self.output.close()


def http_exchange(server, request, fragmented=False, eof=False):
    with server.connect() as sock:
        if fragmented:
            for start in range(0, len(request), 7):
                sock.sendall(request[start : start + 7])
        else:
            sock.sendall(request)
        if eof:
            sock.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
    header, body = b"".join(chunks).split(b"\r\n\r\n", 1)
    lines = header.decode("ascii").split("\r\n")
    headers = dict(line.split(": ", 1) for line in lines[1:])
    assert int(headers["Content-Length"]) == len(body), "Неверная длина HTTP-тела"
    return int(lines[0].split()[1]), headers, body


def post_form(server, subject, grade, fragmented=False):
    body = urlencode({"subject": subject, "grade": grade}).encode()
    head = (
        (
            "POST /grades HTTP/1.1\r\nHost: localhost\r\n"
            "Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {}\r\n\r\n"
        )
        .format(len(body))
        .encode()
    )
    return http_exchange(server, head + body, fragmented)


class ChatPeer:
    def __init__(self, server, name):
        self.sock = server.connect()
        self.stream = self.sock.makefile("rb")
        self.send({"name": name})
        self.welcome = self.receive()

    def send(self, event):
        self.sock.sendall((json.dumps(event, ensure_ascii=False) + "\n").encode())

    def receive(self):
        line = self.stream.readline()
        if not line:
            raise EOFError("Нет сообщения от чата")
        return json.loads(line)

    def until(self, kind):
        for _ in range(30):
            event = self.receive()
            if event["type"] == kind:
                return event
        raise AssertionError("Не получено событие " + kind)

    def close(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.stream.close()
        self.sock.close()


class LabTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="lr1-test-")
        self.addCleanup(self.temp.cleanup)

    def server(self, command, *extra):
        result = LiveServer(command, self.temp.name, *extra)
        self.addCleanup(result.close)
        return result

    def peer(self, server, name):
        result = ChatPeer(server, name)
        self.addCleanup(result.close)
        return result

    def test_udp_real_client_and_server(self):
        server = self.server("udp-server")
        result = subprocess.run(
            [sys.executable, str(RUN), "udp-client", "--port", str(server.port)],
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Hello, client")
        self.assertIn("Hello, server", server.log.read_text())

    def test_udp_server_survives_invalid_utf8(self):
        server = self.server("udp-server")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(2)
            for data, expected in [
                (b"\xff", b"Invalid UTF-8"),
                (b"Hello, server", b"Hello, client"),
            ]:
                sock.sendto(data, ("127.0.0.1", server.port))
                self.assertEqual(sock.recvfrom(4096)[0], expected)

    def calc(self, server, payload, fragmented=False):
        with server.connect() as sock:
            if fragmented:
                for byte in payload:
                    sock.sendall(bytes([byte]))
            else:
                sock.sendall(payload)
            with sock.makefile("rb") as stream:
                return json.loads(stream.readline())

    def test_pythagoras_fragmented_tcp(self):
        server = self.server("calc-server")
        self.assertEqual(self.calc(server, b'{"a":3,"b":4}\n', True), {"ok": True, "c": 5.0})

    def test_calculator_real_keyboard_client(self):
        server = self.server("calc-server")
        result = subprocess.run(
            [sys.executable, str(RUN), "calc-client", "--port", str(server.port)],
            input="oops\n-1\n3\n4\n",
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Гипотенуза c = 5", result.stdout)
        self.assertEqual(result.stdout.count("Введите конечное положительное число"), 2)

    def test_calculator_rejects_invalid_input_and_keeps_running(self):
        server = self.server("calc-server")
        for payload in [
            b"[]\n",
            b'{"a":-1,"b":4}\n',
            b'{"a":true,"b":4}\n',
            b'{"a":0,"b":4}\n',
            b'{"a":"3","b":4}\n',
            b"bad\n",
            b'{"a":NaN,"b":4}\n',
            b'{"a":1e309,"b":4}\n',
        ]:
            with self.subTest(payload=payload):
                self.assertFalse(self.calc(server, payload)["ok"])
        self.assertEqual(self.calc(server, b'{"a":5,"b":12}\n')["c"], 13)

    def test_calculator_large_finite_values(self):
        server = self.server("calc-server")
        self.assertTrue(self.calc(server, b'{"a":1e200,"b":1e200}\n')["ok"])
        self.assertFalse(self.calc(server, b'{"a":1.7e308,"b":1.7e308}\n')["ok"])

    def test_static_html_from_disk_and_byte_length(self):
        server = self.server("html-server")
        status, headers, body = http_exchange(
            server, b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n", True
        )
        self.assertEqual(status, 200)
        path = ROOT / "index.html"
        self.assertEqual(body, path.read_bytes())
        self.assertIn("charset=utf-8", headers["Content-Type"])

    def test_static_unknown_path_and_method(self):
        server = self.server("html-server")
        for request, expected in [
            (b"GET /missing HTTP/1.1\r\n\r\n", 404),
            (b"DELETE / HTTP/1.1\r\n\r\n", 405),
            (b"GET /../../README.md HTTP/1.1\r\n\r\n", 404),
        ]:
            self.assertEqual(http_exchange(server, request)[0], expected)

    def test_http_invalid_headers(self):
        server = self.server("html-server")
        for request in [
            b"broken\r\n\r\n",
            b"GET / HTTP/1.1\r\nContent-Length: -1\r\n\r\n",
            b"GET / HTTP/1.1\r\nContent-Length: 0\r\nContent-Length: 1\r\n\r\n",
        ]:
            self.assertEqual(http_exchange(server, request)[0], 400)

    def test_http_request_limits(self):
        server = self.server("grades-server", "--data", Path(self.temp.name) / "grades.json")
        cases = [
            (b"POST /grades HTTP/1.1\r\n\r\n", 411),
            (b"POST /grades HTTP/1.1\r\nContent-Length: 100000\r\n\r\n", 413),
            (b"POST /grades HTTP/1.1\r\nTransfer-Encoding: chunked\r\n\r\n", 501),
        ]
        for request, expected in cases:
            self.assertEqual(http_exchange(server, request)[0], expected)

    def test_http_partial_body_rejected(self):
        server = self.server("grades-server", "--data", Path(self.temp.name) / "grades.json")
        response = http_exchange(
            server, b"POST /grades HTTP/1.1\r\nContent-Length: 10\r\n\r\nx", eof=True
        )
        self.assertEqual(response[0], 400)

    def test_chat_three_clients_unicode_and_sender_identity(self):
        server = self.server("chat-server")
        a = self.peer(server, "Александр")
        b = self.peer(server, "Борис")
        c = self.peer(server, "Вера")
        a.send({"type": "message", "text": "Привет, мир 👋", "name": "Подмена"})
        for peer in [b, c]:
            event = peer.until("message")
            self.assertEqual(
                event, {"type": "message", "name": "Александр", "text": "Привет, мир 👋"}
            )

    def test_chat_duplicate_name_and_quit(self):
        server = self.server("chat-server")
        a = self.peer(server, "Александр")
        duplicate = self.peer(server, "Александр")
        self.assertEqual(duplicate.welcome["type"], "error")
        b = self.peer(server, "Борис")
        a.send({"type": "quit"})
        self.assertEqual(a.until("bye")["type"], "bye")
        self.assertEqual(b.until("leave")["name"], "Александр")
        replacement = self.peer(server, "Александр")
        self.assertEqual(replacement.welcome["type"], "welcome")

    def test_chat_abrupt_disconnect(self):
        server = self.server("chat-server")
        a = self.peer(server, "Александр")
        b = self.peer(server, "Борис")
        a.close()
        self.assertEqual(b.until("leave")["name"], "Александр")
        c = self.peer(server, "Вера")
        c.send({"type": "message", "text": "Чат работает"})
        self.assertEqual(b.until("message")["text"], "Чат работает")

    def test_chat_parallel_messages_are_not_mixed(self):
        server = self.server("chat-server")
        a = self.peer(server, "A")
        b = self.peer(server, "B")
        c = self.peer(server, "C")

        def send_many(peer, prefix):
            for i in range(10):
                peer.send({"type": "message", "text": prefix + str(i)})

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(send_many, a, "A"), pool.submit(send_many, b, "B")]
            for future in futures:
                future.result(timeout=3)
        messages = [c.until("message")["text"] for _ in range(20)]
        self.assertEqual(set(messages), {prefix + str(i) for prefix in "AB" for i in range(10)})

    def test_chat_fragmented_and_combined_frames(self):
        server = self.server("chat-server")
        a = self.peer(server, "A")
        b = self.peer(server, "B")
        payload = (
            '{"type":"message","text":"Привет"}\n' + '{"type":"message","text":"Второе"}\n'
        ).encode()
        for byte in payload:
            a.sock.sendall(bytes([byte]))
        self.assertEqual(b.until("message")["text"], "Привет")
        self.assertEqual(b.until("message")["text"], "Второе")

    def test_chat_real_client(self):
        server = self.server("chat-server")
        observer = self.peer(server, "Наблюдатель")
        result = subprocess.run(
            [
                sys.executable,
                str(RUN),
                "chat-client",
                "--port",
                str(server.port),
                "--name",
                "Александр",
            ],
            input="Проверка клиента\n/quit\n",
            text=True,
            capture_output=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Вы вышли из чата", result.stdout)
        self.assertEqual(observer.until("message")["text"], "Проверка клиента")

    def test_grades_grouping_redirect_and_persistence(self):
        data = Path(self.temp.name) / "grades.json"
        server = self.server("grades-server", "--data", data)
        for subject, grade in [("Математика", 5), ("Математика", 4), ("Физика", 3)]:
            status, headers, _ = post_form(server, subject, grade, True)
            self.assertEqual(status, 303)
            self.assertEqual(headers["Location"], "/")
        self.assertEqual(json.loads(data.read_text()), {"Математика": [5, 4], "Физика": [3]})
        server.close()
        restarted = self.server("grades-server", "--data", data)
        status, _, body = http_exchange(restarted, b"GET / HTTP/1.1\r\n\r\n")
        self.assertEqual(status, 200)
        self.assertIn("5, 4", body.decode())
        self.assertEqual(body.decode().count("<td>Математика</td>"), 1)

    def test_grades_validation_and_html_escaping(self):
        data = Path(self.temp.name) / "grades.json"
        server = self.server("grades-server", "--data", data)
        for subject, grade in [("", 5), ("Математика", 6), ("Математика", "abc"), ("x" * 81, 5)]:
            self.assertEqual(post_form(server, subject, grade)[0], 400)
        self.assertFalse(data.exists())
        self.assertEqual(post_form(server, "<script>alert(1)</script>", 5)[0], 303)
        body = http_exchange(server, b"GET / HTTP/1.1\r\n\r\n")[2].decode()
        self.assertNotIn("<script>", body)
        self.assertIn("&lt;script&gt;", body)

    def test_grades_content_type_and_duplicate_fields(self):
        server = self.server("grades-server", "--data", Path(self.temp.name) / "grades.json")
        body = b"subject=Math&grade=5&grade=4"
        head = b"POST /grades HTTP/1.1\r\nContent-Type: application/x-www-form-urlencoded\r\nContent-Length: "
        self.assertEqual(
            http_exchange(server, head + str(len(body)).encode() + b"\r\n\r\n" + body)[0], 400
        )
        self.assertEqual(
            http_exchange(
                server,
                b"POST /grades HTTP/1.1\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n{}",
            )[0],
            415,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

## tools/verify.py

```python
"""Тесты + настоящая сетевая демонстрация. Записывает docs/evidence.md."""

from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_lab import LiveServer, ChatPeer, http_exchange, post_form


def main():
    check = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    print(check.stdout + check.stderr)
    if check.returncode:
        raise SystemExit(check.returncode)
    samples = []
    with tempfile.TemporaryDirectory(prefix="lr1-demo-") as temporary, ExitStack() as stack:

        def server(command, *args):
            instance = LiveServer(command, temporary, *args)
            stack.callback(instance.close)
            return instance

        udp = server("udp-server")
        result = subprocess.run(
            [sys.executable, str(ROOT / "run.py"), "udp-client", "--port", str(udp.port)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        samples.append(
            "## 1. UDP\n\nСервер:\n\n```text\n{}\n```\n\nКлиент:\n\n```text\n{}\n```".format(
                udp.log.read_text().strip(), result.stdout.strip()
            )
        )
        calc = server("calc-server")
        result = subprocess.run(
            [sys.executable, str(ROOT / "run.py"), "calc-client", "--port", str(calc.port)],
            cwd=ROOT,
            input="3\n4\n",
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        samples.append(
            "## 2. Пифагор\n\nВвод: `3`, затем `4`.\n\n```text\n{}\n```".format(
                result.stdout.strip()
            )
        )
        html = server("html-server")
        status, headers, body = http_exchange(html, b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n")
        assert status == 200 and "Прель Александр" in body.decode()
        samples.append(
            "## 3. HTML\n\n```text\nHTTP status: {}\nContent-Type: {}\nContent-Length: {}\nПолучено байт: {}\nПрель Александр присутствует в HTML: True\n```".format(
                status, headers["Content-Type"], headers["Content-Length"], len(body)
            )
        )
        chat = server("chat-server")
        peers = [ChatPeer(chat, name) for name in ["Александр", "Борис", "Вера"]]
        for peer in peers:
            stack.callback(peer.close)
        peers[0].send({"type": "message", "text": "Привет, участники!"})
        events = [peers[1].until("message"), peers[2].until("message")]
        peers[2].send({"type": "quit"})
        bye = peers[2].until("bye")
        leave = peers[1].until("leave")
        samples.append(
            "## 4. Три клиента чата\n\n```text\nБорис получил: {}\nВера получила: {}\nВера вышла: {}\nБорис увидел выход: {}\n```".format(
                *(json.dumps(event, ensure_ascii=False) for event in events + [bye, leave])
            )
        )
        data = Path(temporary) / "grades.json"
        grades = server("grades-server", "--data", data)
        statuses = [post_form(grades, "Математика", grade)[0] for grade in (5, 4)]
        grades.close()
        restarted = server("grades-server", "--data", data)
        status, _, body = http_exchange(restarted, b"GET / HTTP/1.1\r\n\r\n")
        grouped = body.decode().count("<td>Математика</td>") == 1 and "5, 4" in body.decode()
        assert statuses == [303, 303] and grouped
        samples.append(
            "## 5. Журнал оценок\n\n```text\nСтатусы двух POST: {}\nGET после перезапуска: {}\nОдна строка Математика с оценками 5, 4: {}\n```\n\nСохранённый файл:\n\n```json\n{}\n```".format(
                statuses, status, grouped, data.read_text().strip()
            )
        )
    report = (
        "# Протокол проверки\n\nПрель Александр · К3441.\n\n"
        "Запуск: {} (Москва). Python {}.\n\n"
        "Результаты ниже получены программой `python3 tools/verify.py` через реальные локальные соединения. "
        "Тестовые серверы работают на свободных портах и завершаются после проверки. "
        "Журнал демонстрации временный, пользовательские оценки не изменяются.\n\n"
        "## Автоматические тесты\n\n```text\n{}\n```\n\n{}"
    ).format(
        datetime.now(ZoneInfo("Europe/Moscow")).strftime("%Y-%m-%d %H:%M"),
        sys.version.split()[0],
        (check.stdout + check.stderr).strip(),
        "\n\n".join(samples),
    )
    (ROOT / "docs/evidence.md").write_text(report + "\n", encoding="utf-8")
    print("Протокол сохранён: docs/evidence.md")


if __name__ == "__main__":
    main()
```

## udp_client.py

```python
"""Задание 1. Отправка Hello, server и ожидание ответа с тайм-аутом."""

import socket
from net_utils import arguments


def main(argv=None):
    args = arguments("UDP-клиент приветствий", 9001).parse_args(argv)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(3)
        client.sendto(b"Hello, server", (args.host, args.port))
        data, _ = client.recvfrom(4096)
        print(data.decode("utf-8"))


if __name__ == "__main__":
    main()
```

## udp_server.py

```python
"""Задание 1. UDP: одна датаграмма запроса — одна датаграмма ответа."""

import socket
from net_utils import arguments


def main(argv=None):
    args = arguments("UDP-сервер приветствий", 9001).parse_args(argv)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((args.host, args.port))
        print("UDP-сервер {}:{}".format(args.host, args.port), flush=True)
        while True:
            data, address = server.recvfrom(4096)
            try:
                message = data.decode("utf-8")
            except UnicodeDecodeError:
                server.sendto(b"Invalid UTF-8", address)
                continue
            print("{}: {}".format(address, message), flush=True)
            server.sendto(b"Hello, client", address)


if __name__ == "__main__":
    main()
```
