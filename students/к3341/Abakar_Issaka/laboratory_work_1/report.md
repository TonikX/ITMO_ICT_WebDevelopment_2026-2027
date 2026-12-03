# ЛР1 — Работа с сокетами

**Студент:** Абакар Иссака Малли **Группа:** К3341  **Вариант (задание 2):** 1 - Теорема Пифагора

## Цель работы

Понять принципы межсокетного взаимодействия в вебе и научиться реализовывать базовую архитектуру «клиент - сервер» на Python с помощью библиотеки `socket`.

## Краткое сравнение UDP и TCP

| | UDP (`SOCK_DGRAM`) | TCP (`SOCK_STREAM`) |
|---|---|---|
| Соединение | Не устанавливается | Устанавливается (`connect` / `accept`) |
| Доставка и порядок пакетов | Не гарантируются | Гарантируются |
| Основные методы | `sendto` / `recvfrom` | `connect`, `listen`, `accept`, `send`, `recv` |

---

## Задание 1. Обмен сообщениями по UDP

**Идея:** клиент отправляет серверу сообщение «Hello, server», сервер выводит его и отвечает сообщением «Hello, client».

1. Сервер создаёт UDP-сокет и привязывает его к адресу методом `bind()`.
2. `recvfrom()` блокируется до получения датаграммы и возвращает данные вместе с адресом клиента.
3. Сервер отвечает методом `sendto()` на этот адрес.
4. Клиенту `connect()` не нужен: он сразу отправляет сообщение методом `sendto()`.

Сервер (`task1_udp/server.py`):

```python
import socket

HOST = "127.0.0.1"
PORT = 9001

# SOCK_DGRAM = UDP (протокол без установления соединения)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((HOST, PORT))
print(f"[UDP-СЕРВЕР] Слушаю {HOST}:{PORT}")

# recvfrom возвращает данные И адрес отправителя
data, client_addr = sock.recvfrom(1024)
print(f"[UDP-СЕРВЕР] Получено от {client_addr}: {data.decode('utf-8')}")

# Отвечаем клиенту по его адресу
sock.sendto("Hello, client".encode("utf-8"), client_addr)
sock.close()
```

Клиент (`task1_udp/client.py`):

```python
import socket

SERVER = ("127.0.0.1", 9001)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# В UDP connect() не нужен: отправляем сообщение сразу
sock.sendto("Hello, server".encode("utf-8"), SERVER)

data, addr = sock.recvfrom(1024)
print(f"[UDP-КЛИЕНТ] Получено от {addr}: {data.decode('utf-8')}")
sock.close()
```

**Результат работы:**

```
[UDP-СЕРВЕР] Получено от ('127.0.0.1', 60791): Hello, server
[UDP-КЛИЕНТ] Получено от ('127.0.0.1', 9001): Hello, client
```
![Сервер UDP](img/task1_server.jpeg)

![Клиент UDP](img/task1_client.jpeg)

---

## Задание 2. Вычисления через TCP (вариант 1 — теорема Пифагора)

**Идея:** клиент вводит с клавиатуры два катета `a` и `b` прямоугольного треугольника и отправляет их серверу в виде строки `a;b`. Сервер вычисляет гипотенузу `c = √(a² + b²)` и возвращает результат клиенту.

- Сервер: `bind()` → `listen()` → `accept()` (блокирующий) → `recv()` → вычисление → `sendall()`.
- Клиент: `connect()` → `sendall()` → `recv()`.
- Обработка ошибок: если введены не числа или число не положительное, клиенту возвращается сообщение об ошибке.

Сервер (`task2_tcp/server.py`):

```python
import math
import socket

HOST = "127.0.0.1"
PORT = 9002


def pythagoras(a, b):
    """Вычисляет гипотенузу c = sqrt(a^2 + b^2)."""
    return math.sqrt(a ** 2 + b ** 2)


def handle(conn):
    # Формат запроса: "a;b" (два катета прямоугольного треугольника)
    raw = conn.recv(1024).decode("utf-8").strip()
    print(f"[TCP-СЕРВЕР] Запрос: {raw}")
    try:
        parts = raw.split(";")
        if len(parts) != 2:
            raise ValueError("нужно передать два числа через ';'")
        try:
            a, b = float(parts[0]), float(parts[1])
        except ValueError:
            raise ValueError("катеты должны быть числами")
        if a <= 0 or b <= 0:
            raise ValueError("катеты должны быть положительными")
        result = f"Гипотенуза c = {pythagoras(a, b):.4f}"
    except ValueError as e:
        result = f"Ошибка: {e}"
    conn.sendall(result.encode("utf-8"))


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[TCP-СЕРВЕР] Слушаю {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()  # ждём подключения клиента
        with conn:
            print(f"[TCP-СЕРВЕР] Подключение от {addr}")
            handle(conn)
```

Клиент (`task2_tcp/client.py`):

```python
import socket

HOST = "127.0.0.1"
PORT = 9002

print("Теорема Пифагора: c = sqrt(a^2 + b^2)")
a = input("Катет a: ").strip()
b = input("Катет b: ").strip()

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.connect((HOST, PORT))  # устанавливаем TCP-соединение
    sock.sendall(f"{a};{b}".encode("utf-8"))
    print("Результат:", sock.recv(1024).decode("utf-8"))
```

**Результаты проверки:** (3, 4) → `c = 5.0000`; (5, 12) → `c = 13.0000`; («abc», 4) → `Ошибка: катеты должны быть числами`.

![Клиент TCP](img/task2_client.jpeg)

![Сервер TCP](img/task2_server.jpeg)

---

## Задание 3. Раздача HTML-страницы по HTTP

**Идея:** HTTP-ответ — это текст в строгом формате: строка статуса, заголовки, пустая строка и тело. Сервер читает файл `index.html` в виде байтов, считает его длину для заголовка `Content-Length` и отправляет заголовки вместе с телом через тот же сокет, который принял подключение.

Сервер (`task3_http/server.py`):

```python
import os
import socket

HOST = "127.0.0.1"
PORT = 8080

# Путь к index.html берём относительно этого скрипта: так сервер работает
# независимо от рабочей директории ("Working directory") в PyCharm.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(BASE_DIR, "index.html")

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[HTTP] Откройте http://{HOST}:{PORT} в браузере")
    while True:
        conn, addr = server.accept()
        with conn:
            request = conn.recv(4096)  # читаем запрос (содержимое не используем)
            first_line = request.split(b"\r\n")[0].decode("utf-8", errors="replace")
            print(f"[HTTP] Запрос от {addr}: {first_line}")

            with open(INDEX_PATH, "rb") as f:
                body = f.read()

            # HTTP-ответ: строка статуса, заголовки, пустая строка, тело
            headers = (
                "HTTP/1.1 200 OK\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                "Content-Length: " + str(len(body)) + "\r\n"
                "Connection: close\r\n"
                "\r\n"
            )
            conn.sendall(headers.encode("utf-8") + body)
```

Страница (`task3_http/index.html`):

```html
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <title>Сервер на сокетах</title>
</head>
<body>
    <h1>Привет от моего HTTP-сервера!</h1>
    <p>Эта страница отдаётся сервером, написанным с помощью библиотеки socket.</p>
</body>
</html>
```

**Проверка:** открыть `http://127.0.0.1:8080` в браузере (или выполнить `curl -i http://127.0.0.1:8080`). Сервер отвечает `HTTP/1.1 200 OK`, и страница отображается.

![Страница в браузере](img/task3_browser.jpeg)

---

## Задание 4. Многопользовательский чат (TCP + threading)

**Идея:**

- Сервер хранит словарь `clients` («сокет → ник»). Доступ к нему защищён блокировкой `Lock`, потому что с ним одновременно работают несколько потоков.
- Каждый подключившийся клиент обслуживается в **отдельном потоке** (`handle_client`).
- Функция `broadcast()` рассылает сообщение всем клиентам, кроме отправителя.
- **Идентификация пользователей:** первое сообщение клиента — его ник.
- **Выход из чата:** команда `/quit` корректно закрывает соединение, остальные участники получают уведомление.
- **Один клиентский файл** `client.py` запускается в нескольких терминалах: никакие имена в коде не зашиты. На клиенте отдельный поток принимает сообщения, пока главный поток читает ввод с клавиатуры.

Сервер (`task4_chat/server.py`):

```python
import socket
import threading

HOST = "127.0.0.1"
PORT = 9004

clients = {}  # сокет -> никнейм
lock = threading.Lock()  # защищает словарь от одновременного доступа потоков


def broadcast(message, sender=None):
    """Отправляет сообщение всем клиентам, кроме отправителя."""
    with lock:
        for conn in list(clients):
            if conn is not sender:
                try:
                    conn.sendall(message.encode("utf-8"))
                except OSError:
                    pass


def handle_client(conn, addr):
    try:
        conn.sendall("Введите ваш ник: ".encode("utf-8"))
        nickname = conn.recv(1024).decode("utf-8").strip() or f"{addr[0]}:{addr[1]}"
        with lock:
            clients[conn] = nickname
        print(f"[ЧАТ] {nickname} подключился ({addr})")
        broadcast(f"*** {nickname} вошёл в чат ***\n", sender=conn)
        conn.sendall("Добро пожаловать! Введите /quit, чтобы выйти.\n".encode("utf-8"))

        while True:
            data = conn.recv(1024)
            if not data:
                break
            text = data.decode("utf-8").strip()
            if text == "/quit":
                break
            if text:
                broadcast(f"[{nickname}] {text}\n", sender=conn)
    except OSError:
        pass
    finally:
        with lock:
            nickname = clients.pop(conn, None)
        conn.close()
        if nickname:
            print(f"[ЧАТ] {nickname} отключился")
            broadcast(f"*** {nickname} покинул чат ***\n")


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[ЧАТ] Сервер слушает {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        # отдельный поток для каждого клиента
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
```

Клиент (`task4_chat/client.py`):

```python
import socket
import threading

HOST = "127.0.0.1"
PORT = 9004


def receive(sock):
    """Поток, который постоянно выводит сообщения от сервера."""
    while True:
        try:
            data = sock.recv(1024)
        except OSError:
            break
        if not data:
            print("\nСоединение закрыто.")
            break
        print(data.decode("utf-8"), end="", flush=True)


sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT))

threading.Thread(target=receive, args=(sock,), daemon=True).start()

try:
    while True:
        message = input()
        sock.sendall(message.encode("utf-8"))
        if message.strip() == "/quit":
            break
except (KeyboardInterrupt, EOFError):
    try:
        sock.sendall(b"/quit")
    except OSError:
        pass
finally:
    sock.close()
```

**Результат проверки (два клиента):**

```
Alice видит:  *** Bob вошёл в чат ***   /   [Bob] здравствуй
Bob видит:    [Alice] привет            /   *** Alice покинул чат ***
```
![Клиент Abakar](img/task4_abakar.jpeg)

![Клиент merab](img/task4_merab.jpeg)

![Сервер чата](img/task4_server.jpeg)

---

## Задание 5. Простой веб-сервер (GET/POST)

**Идея:** сервер разбирает HTTP-запрос вручную:

1. Читает данные до `\r\n\r\n` (конец заголовков), затем тело запроса согласно `Content-Length`.
2. Первая строка запроса (`GET / HTTP/1.1`) определяет метод и путь.
3. **GET /** — сервер формирует HTML-страницу с журналом оценок и формой.
4. **POST /** — тело запроса (`subject=...&grade=...`) разбирается функцией `parse_qs`, оценка сохраняется, затем сервер делает редирект `303` на `/`.
5. Любой другой путь — ответ `404`.

**Структура данных:** словарь `{дисциплина: [оценки]}`. Поэтому две оценки по математике дают **одну** запись `"Математика": ["5", "4"]`, а не две отдельные строки (`setdefault(subject, []).append(grade)`).

Значения экранируются функцией `html.escape`, чтобы в страницу нельзя было внедрить HTML-код.

Сервер (`task5_web/server.py`):

```python
import html
import socket
from urllib.parse import parse_qs

HOST = "127.0.0.1"
PORT = 8081

# Структура данных: { "Математика": ["5", "4"], "Физика": ["3"] }
# Словарь «дисциплина -> список оценок»: на каждый предмет одна запись
grades = {}

FORM = """
<h2>Добавить оценку</h2>
<form method="POST" action="/">
  <input name="subject" placeholder="Дисциплина" required>
  <input name="grade" placeholder="Оценка" required>
  <button type="submit">Отправить</button>
</form>
"""


def render_page():
    rows = ""
    for subject, marks in grades.items():
        rows += (
            f"<tr><td>{html.escape(subject)}</td>"
            f"<td>{html.escape(', '.join(marks))}</td></tr>"
        )
    table = (
        "<table border='1' cellpadding='6'>"
        f"<tr><th>Дисциплина</th><th>Оценки</th></tr>{rows}</table>"
    )
    return (
        "<!DOCTYPE html><html lang='ru'><head><meta charset='utf-8'>"
        "<title>Журнал</title></head><body><h1>Журнал оценок</h1>"
        f"{table}{FORM}</body></html>"
    )


def make_response(status, body, extra_headers=""):
    body_bytes = body.encode("utf-8")
    head = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        f"{extra_headers}"
        "Connection: close\r\n\r\n"
    )
    return head.encode("utf-8") + body_bytes


def read_request(conn):
    """Читает заголовки, затем тело запроса (по Content-Length)."""
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            break
        data += chunk
    head, _, body = data.partition(b"\r\n\r\n")
    lines = head.decode("utf-8", errors="replace").split("\r\n")
    request_line = lines[0]
    length = 0
    for line in lines[1:]:
        if line.lower().startswith("content-length:"):
            length = int(line.split(":", 1)[1].strip())
    while len(body) < length:
        chunk = conn.recv(4096)
        if not chunk:
            break
        body += chunk
    return request_line, body.decode("utf-8", errors="replace")


def handle(conn):
    request_line, body = read_request(conn)
    print(f"[ВЕБ] {request_line}")
    parts = request_line.split()
    if len(parts) < 2:
        conn.sendall(make_response("400 Bad Request", "<h1>400</h1>"))
        return
    method, path = parts[0], parts[1]

    if method == "GET" and path == "/":
        conn.sendall(make_response("200 OK", render_page()))
    elif method == "POST" and path == "/":
        fields = parse_qs(body)
        subject = fields.get("subject", [""])[0].strip()
        grade = fields.get("grade", [""])[0].strip()
        if not subject or not grade:
            conn.sendall(make_response("400 Bad Request", "<h1>Нужны дисциплина и оценка</h1>"))
            return
        grades.setdefault(subject, []).append(grade)  # группировка по предмету
        # Редирект 303: браузер сам сделает GET (чтобы форма не отправлялась повторно)
        conn.sendall(make_response("303 See Other", "", "Location: /\r\n"))
    else:
        conn.sendall(make_response("404 Not Found", "<h1>404 Not Found</h1>"))


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[ВЕБ] Откройте http://{HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        with conn:
            try:
                handle(conn)
            except Exception as e:
                print("[ВЕБ] Ошибка:", e)
```

**Результат проверки:** после отправки «Математика — 5», «Математика — 4», «Физика — 3» страница показывает:

![Журнал после добавления оценок](img/task5_result.jpeg)

---

## Вывод

В работе реализованы: обмен сообщениями по UDP, вычисления клиент-сервер по TCP, раздача HTML-страницы по HTTP, многопользовательский чат с потоками и простой веб-сервер с обработкой GET и POST. Всё сделано только с помощью библиотеки `socket`. UDP прост и не требует соединения, но не гарантирует доставку; TCP гарантирует доставку и порядок байт, поэтому подходит для чата и HTTP.
