# ЛР1. Работа с сокетами

**Студент** — Котков Дмитрий Александрович  
**Группа** — K3340  
**Номер в журнале** — 18  
**Вариант** — 2

## Цель

Реализовать клиент-серверные приложения на Python с помощью модуля `socket` и изучить обмен данными по UDP, TCP и HTTP.

## 1. Обмен сообщениями по UDP

Сервер привязывает сокет `SOCK_DGRAM` к порту 9001. Клиент отправляет датаграмму вызовом `sendto()`. Сервер через `recvfrom()` получает сообщение и адрес отправителя, выводит сообщение и отправляет ответ по полученному адресу. Клиент ждёт ответ до пяти секунд.

| Терминал | Вывод |
| --- | --- |
| Сервер | `Hello, server` |
| Клиент | `Hello, client` |

## 2. Решение квадратного уравнения по TCP

Для номера 18 получается вариант 2 по формуле `(18 - 1) % 4 + 1`. Клиент вводит с клавиатуры коэффициенты `a`, `b` и `c` уравнения `ax² + bx + c = 0`, соединяется с сервером на порту 9002 и отправляет запрос вида `{"a": 1, "b": -3, "c": 2}` в JSON. Сервер вычисляет дискриминант `D = b² − 4ac` и возвращает `{"roots": [1.0, 2.0]}` или объект с полем `error`. Каждая запись завершается переводом строки, по которому получатель определяет её границу в TCP-потоке.

| Коэффициенты a, b, c | Результат |
| --- | --- |
| 1, −3, 2 | Два корня — 1 и 2 |
| 1, 2, 1 | Один корень — −1 |
| 1, 0, 1 | Действительных корней нет |
| 0, 1, 2 | Ошибка — у квадратного уравнения a не может быть равно нулю |

## 3. Раздача HTML-страницы

Сервер на порту 8080 принимает `GET /` или `GET /index.html`, читает `task3/index.html` как байты и отправляет ответ `200 OK`. Заголовок `Content-Length` содержит длину тела в байтах, что важно для русскоязычной страницы в UTF-8. Запрос неизвестного пути возвращает `404 Not Found`.

## 4. Многопользовательский TCP-чат

Сервер запускает поток `threading.Thread` на каждое подключение. Клиент передаёт имя при входе. Сервер проверяет уникальность имени без учёта регистра и хранит активных пользователей в словаре, доступ к которому защищён блокировкой. Вторая блокировка на каждого пользователя не даёт двум потокам перемешать данные при записи в один сокет.

Один и тот же скрипт клиента можно запустить несколько раз. Отдельный поток клиента принимает сообщения, пока основной поток ждёт ввод. Сервер рассылает сообщение всем остальным участникам. Команда `/quit` или закрытие сокета освобождает имя. Для проверки можно подключить Анну, Бориса и Веру, отправить сообщение от Анны и увидеть его у Бориса и Веры.

## 5. Журнал оценок

Сервер на порту 8081 читает стартовую строку, заголовки и тело HTTP-запроса из TCP-сокета. `GET /` возвращает HTML с формой и таблицей. `POST /` разбирает поля `subject` и `grade`, добавляет оценку и отвечает `303 See Other` с перенаправлением на `/`. При обновлении страницы браузер повторяет GET.

Журнал хранится в JSON-файле. Ключ словаря — название дисциплины, значение — список её оценок. После добавления оценок 5 и 4 по математике получаем:

```json
{
  "Математика": [5, 4]
}
```

## Примеры запуска

Команды выполняются из каталога лабораторной. Сервер каждого задания запускается в отдельном терминале по команде из `README.md`.

```text
$ python task1/client.py
Hello, client

$ python task2/client.py
Коэффициент a: 1
Коэффициент b: -3
Коэффициент c: 2
Действительные корни: 1, 2
```

У клиента Бориса после отправки сообщения Анной:

```text
Анна: Привет всем
* Анна вышел из чата
```

Запросы к HTTP-серверам можно повторить из терминала:

```bash
curl -i http://127.0.0.1:8080/
curl -i --data-urlencode 'subject=Математика' --data 'grade=5' http://127.0.0.1:8081/
curl -i --data-urlencode 'subject=Математика' --data 'grade=4' http://127.0.0.1:8081/
curl -i http://127.0.0.1:8081/
```

Первый запрос возвращает `200 OK` и содержимое `index.html`. Оба POST возвращают `303 See Other`. Последний GET возвращает `200 OK` и строку «Математика» с оценками «5, 4».

## Проверка

Проверены обмен UDP-сообщениями, решение квадратного уравнения с двумя, одним и без действительных корней, а также обработка нулевого коэффициента a, отдача `index.html` и ответ `404`. В TCP-чате проверены рассылка между тремя участниками, отклонение повторного имени и освобождение имени после `/quit`. Для журнала проверены отклонение оценки 9, группировка двух оценок по одной дисциплине и чтение сохранённых данных после перезапуска.

## Вывод

UDP передаёт отдельные датаграммы с адресом отправителя. TCP передаёт поток байтов, поэтому протокол калькулятора и чата выделяет сообщения по переводу строки, а HTTP использует пустую строку после заголовков и длину тела в байтах. Потоки чата позволяют обслуживать несколько TCP-соединений одновременно.

## Источники

- [Socket Programming HOWTO](https://docs.python.org/3/howto/sockets.html)
- [Примеры реализации к лабораторной](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab1/practice1/)

## Листинги Python

### `task1/server.py`

```python
import socket

ADDRESS = ("127.0.0.1", 9001)

if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(ADDRESS)
        print(f"UDP-сервер на {ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            message, client = server.recvfrom(4096)
            print(message.decode("utf-8", errors="replace"), flush=True)
            server.sendto(b"Hello, client", client)
```

### `task1/client.py`

```python
import socket
from server import ADDRESS

if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto(b"Hello, server", ADDRESS)
        try:
            response, _ = client.recvfrom(4096)
            print(response.decode("utf-8"))
        except TimeoutError:
            raise SystemExit("Сервер не ответил за 5 секунд.")
```

### `task2/server.py`

```python
import json
import math
import socket

ADDRESS = ("127.0.0.1", 9002)


def solve(a, b, c):
    if not all(math.isfinite(value) for value in (a, b, c)):
        raise ValueError("Коэффициенты должны быть конечными числами.")
    if a == 0:
        raise ValueError("У квадратного уравнения a не может быть равно нулю.")
    # Масштабируем коэффициенты общей степенью двойки, чтобы уменьшить
    # риск переполнения при вычислении дискриминанта.
    _, exponent = math.frexp(max(abs(a), abs(b), abs(c)))
    a, b, c = (math.ldexp(value, -exponent) for value in (a, b, c))
    if a == 0:
        raise ValueError("Коэффициенты слишком сильно различаются по величине.")
    discriminant = b * b - 4 * a * c
    if discriminant < 0:
        return []
    if discriminant == 0:
        return [-0.5 * b / a]
    # Выбираем знак, при котором сложение сохраняет точность.
    q = -0.5 * (b + math.copysign(math.sqrt(discriminant), b))
    return sorted([q / a, c / q])


def respond(line):
    try:
        request = json.loads(line)
        a, b, c = (float(request[name]) for name in ("a", "b", "c"))
        roots = solve(a, b, c)
        if not all(map(math.isfinite, roots)):
            raise ValueError("Результат выходит за диапазон чисел Python float.")
        result = {"roots": roots}
    except (KeyError, TypeError, OverflowError, ZeroDivisionError, json.JSONDecodeError):
        result = {"error": "Ожидается JSON с тремя числовыми коэффициентами a, b и c."}
    except ValueError as error:
        result = {"error": str(error)}
    return json.dumps(result, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    with socket.socket() as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(ADDRESS)
        server.listen()
        print(f"TCP-калькулятор на {ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            client, _ = server.accept()
            with client, client.makefile("rb") as stream:
                client.settimeout(5)
                try:
                    line = stream.readline(4097)
                    if not line:
                        continue
                    if len(line) > 4096 or not line.endswith(b"\n"):
                        result = json.dumps({"error": "Ожидается строка до 4096 байт с переводом строки."},
                                            ensure_ascii=False)
                    else:
                        result = respond(line)
                    client.sendall((result + "\n").encode("utf-8"))
                except OSError as error:
                    print(f"Соединение закрыто: {error}", flush=True)
```

### `task2/client.py`

```python
import json
import math
import socket

from server import ADDRESS


def read_coefficient(name):
    while True:
        try:
            value = float(input(f"Коэффициент {name}: ").replace(",", "."))
            if math.isfinite(value):
                return value
        except ValueError:
            pass
        print("Введите конечное число.")


def main():
    try:
        coefficients = {name: read_coefficient(name) for name in ("a", "b", "c")}
        request = (json.dumps(coefficients) + "\n").encode("utf-8")
        with socket.create_connection(ADDRESS, timeout=5) as client, client.makefile("rb") as stream:
            client.sendall(request)
            result = json.loads(stream.readline())
    except (OSError, EOFError, ValueError) as error:
        raise SystemExit(f"Ошибка: {error}")
    if "error" in result:
        raise SystemExit(result["error"])
    roots = result["roots"]
    formatted = ", ".join(f"{root:.12g}" for root in roots)
    print("Действительные корни:", formatted or "нет")


if __name__ == "__main__":
    main()
```

### `task3/server.py`

```python
from pathlib import Path

from web_http import serve

INDEX = Path(__file__).with_name("index.html")


def handle(method, path, headers, body):
    if method != "GET":
        return 405, b"Method Not Allowed", {"Allow": "GET"}
    if path not in ("/", "/index.html"):
        return 404, b"Not Found"
    try:
        return 200, INDEX.read_bytes()
    except OSError:
        return 500, b"Cannot read index.html"


if __name__ == "__main__":
    serve(8080, handle)
```

### `task4/server.py`

```python
import socket
import threading

ADDRESS = ("127.0.0.1", 9004)
MAX_LINE = 4096
users = {}
users_lock = threading.Lock()


class User:
    def __init__(self, connection):
        self.connection = connection
        self.write_lock = threading.Lock()

    def send(self, message):
        with self.write_lock:
            self.connection.sendall((message + "\n").encode("utf-8"))


def read_line(stream):
    line = stream.readline(MAX_LINE + 1)
    if not line:
        return None
    if len(line) > MAX_LINE or not line.endswith(b"\n"):
        raise ValueError("Слишком длинная или незавершённая строка.")
    return line.decode("utf-8").rstrip("\r\n")


def broadcast(sender, message):
    with users_lock:
        recipients = [user for user in users.values() if user is not sender]
    for user in recipients:
        try:
            user.send(message)
        except OSError:
            # Поток этого клиента удалит его из списка при закрытии соединения.
            pass


def handle(connection):
    user = User(connection)
    name = None
    with connection, connection.makefile("rb") as stream:
        try:
            candidate = read_line(stream)
            if candidate is None:
                return
            candidate = candidate.strip()
            if not 1 <= len(candidate) <= 24 or not candidate.isprintable():
                user.send("ERR Имя должно содержать от 1 до 24 печатных символов.")
                return
            with users_lock:
                key = candidate.casefold()
                if key not in users:
                    user.send(f"OK Вы вошли как {candidate}. Для выхода введите /quit.")
                    users[key] = user
                    name = candidate
            if name is None:
                user.send("ERR Имя уже занято.")
                return
            broadcast(user, f"* {name} вошёл в чат")
            while True:
                message = read_line(stream)
                if message is None or message == "/quit":
                    break
                if message.strip():
                    broadcast(user, f"{name}: {message}")
        except ValueError as error:
            try:
                user.send(f"ERR {error}")
            except OSError:
                pass
        except OSError:
            pass
        finally:
            if name is not None:
                with users_lock:
                    del users[name.casefold()]
                broadcast(user, f"* {name} вышел из чата")


if __name__ == "__main__":
    with socket.socket() as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(ADDRESS)
        server.listen()
        print(f"Чат на {ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            connection, _ = server.accept()
            threading.Thread(target=handle, args=(connection,), daemon=True).start()
```

### `task4/client.py`

```python
import argparse
import socket
import threading

from server import ADDRESS, MAX_LINE


def receive(stream, finished):
    try:
        for line in stream:
            print(line.decode("utf-8").rstrip("\r\n"), flush=True)
    except OSError:
        pass
    finally:
        finished.set()
        print("Соединение закрыто.", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Клиент TCP-чата")
    parser.add_argument("name", nargs="?", help="имя в чате")
    name = parser.parse_args().name
    try:
        if name is None:
            name = input("Имя: ").strip()
        if not 1 <= len(name) <= 24 or not name.isprintable():
            raise SystemExit("Имя должно содержать от 1 до 24 печатных символов.")
        with socket.create_connection(ADDRESS, timeout=5) as client, client.makefile("rb") as stream:
            client.sendall((name + "\n").encode("utf-8"))
            greeting = stream.readline().decode("utf-8").rstrip()
            if not greeting.startswith("OK "):
                raise SystemExit(greeting.removeprefix("ERR ") or "Сервер закрыл соединение.")
            print(greeting[3:], flush=True)
            client.settimeout(None)
            finished = threading.Event()
            receiver = threading.Thread(target=receive, args=(stream, finished), daemon=True)
            receiver.start()
            while not finished.is_set():
                try:
                    message = input()
                except (EOFError, KeyboardInterrupt):
                    message = "/quit"
                if finished.is_set():
                    break
                line = (message + "\n").encode("utf-8")
                if len(line) > MAX_LINE:
                    print(f"Сообщение должно занимать не более {MAX_LINE - 1} байт.")
                    continue
                client.sendall(line)
                if message == "/quit":
                    break
            client.shutdown(socket.SHUT_WR)
            receiver.join(timeout=5)
            if receiver.is_alive():
                client.shutdown(socket.SHUT_RD)
                receiver.join()
    except (EOFError, KeyboardInterrupt):
        pass
    except OSError as error:
        raise SystemExit(f"Ошибка соединения: {error}")


if __name__ == "__main__":
    main()
```

### `task5/server.py`

```python
import json
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

from web_http import serve

DATA = Path(__file__).with_name("grades.json")


def load_grades():
    try:
        return json.loads(DATA.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def save_grades(grades):
    temporary = DATA.with_suffix(".tmp")
    temporary.write_text(json.dumps(grades, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(DATA)


def render(grades):
    rows = "".join(
        f"<tr><th scope='row'>{escape(subject)}</th><td>{', '.join(map(str, marks))}</td></tr>"
        for subject, marks in grades.items()
    )
    if not rows:
        rows = '<tr><td colspan="2">Оценок пока нет.</td></tr>'
    return f"""<!doctype html>
<html lang="ru">
<head><meta charset="utf-8"><title>Журнал оценок</title></head>
<body>
<h1>Журнал оценок</h1>
<form action="/" method="post">
  <label>Дисциплина <input name="subject" required maxlength="120"></label>
  <label>Оценка <input name="grade" type="number" min="1" max="5" required></label>
  <button>Добавить</button>
</form>
<table>
  <thead><tr><th>Дисциплина</th><th>Оценки</th></tr></thead>
  <tbody>{rows}</tbody>
</table>
</body>
</html>""".encode("utf-8")


def handle(method, path, headers, body):
    if path != "/":
        return 404, b"Not Found"
    if method not in ("GET", "POST"):
        return 405, b"Method Not Allowed", {"Allow": "GET, POST"}
    if method == "POST":
        content_type = headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if content_type != "application/x-www-form-urlencoded":
            return 415, b"Unsupported Media Type"
        try:
            fields = parse_qs(body.decode("utf-8"), keep_blank_values=True,
                              errors="strict", max_num_fields=10)
            subject, = fields["subject"]
            grade, = fields["grade"]
            subject = subject.strip()
            if not 1 <= len(subject) <= 120 or grade not in ("1", "2", "3", "4", "5"):
                raise ValueError
        except (KeyError, ValueError):
            return 400, "Укажите дисциплину и оценку от 1 до 5.".encode("utf-8")
    try:
        grades = load_grades()
        if method == "GET":
            return 200, render(grades)
        grades.setdefault(subject, []).append(int(grade))
        save_grades(grades)
    except (OSError, ValueError):
        return 500, b"Cannot access the grade journal"
    return 303, b"", {"Location": "/"}


if __name__ == "__main__":
    serve(8081, handle)
```

### `web_http.py`

```python
"""Чтение одного HTTP-запроса и отправка одного ответа поверх TCP."""

import socket
from http import HTTPStatus

MAX_LINE = 8192
MAX_BODY = 65536


class RequestError(Exception):
    pass


def read_request(stream):
    line = stream.readline(MAX_LINE + 1)
    if not line:
        return None
    parts = line.split()
    if len(parts) != 3 or len(line) > MAX_LINE or not line.endswith(b"\r\n"):
        raise RequestError(400)
    method, target, version = (part.decode("ascii") for part in parts)
    if version not in ("HTTP/1.0", "HTTP/1.1") or not target.startswith("/"):
        raise RequestError(400)
    headers = {}
    for _ in range(100):
        line = stream.readline(MAX_LINE + 1)
        if line == b"\r\n":
            break
        name, separator, value = line.partition(b":")
        if not separator or len(line) > MAX_LINE or not line.endswith(b"\r\n"):
            raise RequestError(400)
        name = name.decode("ascii").lower()
        if not name or name != name.strip() or (name == "content-length" and name in headers):
            raise RequestError(400)
        headers[name] = value.decode("iso-8859-1").strip()
    else:
        raise RequestError(431)
    if "transfer-encoding" in headers:
        raise RequestError(501)
    if method == "POST" and "content-length" not in headers:
        raise RequestError(411)
    size = headers.get("content-length", "0")
    if not size.isascii() or not size.isdecimal():
        raise RequestError(400)
    size = size.lstrip("0") or "0"
    if len(size) > len(str(MAX_BODY)) or int(size) > MAX_BODY:
        raise RequestError(413)
    body = stream.read(int(size))
    if len(body) != int(size):
        raise RequestError(400)
    return method, target.partition("?")[0], headers, body


def send_response(client, status, body, headers=None):
    response_headers = {
        "Content-Type": "text/html; charset=utf-8",
        "Content-Length": str(len(body)),
        "Connection": "close",
        **(headers or {}),
    }
    lines = [f"HTTP/1.1 {status} {HTTPStatus(status).phrase}"]
    lines.extend(f"{name}: {value}" for name, value in response_headers.items())
    client.sendall(("\r\n".join(lines) + "\r\n\r\n").encode("ascii") + body)


def serve(port, handle):
    with socket.socket() as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("127.0.0.1", port))
        server.listen()
        print(f"http://127.0.0.1:{port}/", flush=True)
        while True:
            client, _ = server.accept()
            with client, client.makefile("rb") as stream:
                client.settimeout(5)
                try:
                    try:
                        request = read_request(stream)
                        if request is None:
                            continue
                        response = handle(*request)
                    except (UnicodeError, RequestError) as error:
                        status = error.args[0] if isinstance(error, RequestError) else 400
                        response = status, HTTPStatus(status).phrase.encode("ascii")
                    send_response(client, *response)
                except OSError as error:
                    print(f"Соединение закрыто: {error}", flush=True)
```
