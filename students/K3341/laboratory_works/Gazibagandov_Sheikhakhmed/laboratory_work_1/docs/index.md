# Лабораторная работа 1: работа с сокетами

**Студент:** Газибагандов Шейхахмед  
**Группа:** K3341

## Цель

Изучить клиент-серверное взаимодействие с использованием UDP, TCP и HTTP, а также обработку подключений в потоках.

## Запуск

Нужен Python 3; используются только модули стандартной библиотеки. Команды ниже выполняются из папки лабораторной работы, если не указано иное.

## 1. Обмен сообщениями по UDP

UDP передаёт независимые датаграммы без установления соединения. Сервер слушает `127.0.0.1:5000`, принимает сообщение `Hello, server` и отвечает `Hello, client` отправителю.

### Пример запуска

В одном терминале запусти `python3 1/server.py`, в другом — `python3 1/client.py`. Ожидается вывод полученного сообщения у каждой стороны.

### Код

#### `1/server.py`

```python
import socket 

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind(('127.0.0.1', 5000))

data, client_address = server_socket.recvfrom(1024)

print("Получено:", data.decode("utf-8"))

server_socket.sendto(b"Hello, client", client_address)

server_socket.close()
```

#### `1/client.py`

```python
import socket

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

server_address = ("127.0.0.1", 5000)

client.sendto("Hello, server".encode("utf-8"), server_address)

data, server_address = client.recvfrom(1024)
print("Сообщение от сервера:", data.decode("utf-8"))

client.close()
```

## 2. Вычисление площади по TCP

TCP устанавливает соединение и передаёт поток байтов. Клиент отправляет основание и высоту, разделённые пробелом и завершённые переводом строки; сервер на порту 5001 вычисляет произведение и возвращает результат. Это формула площади параллелограмма.

### Пример запуска

Запусти `python3 2/server.py`, затем в другом терминале `python3 2/client.py`; введи основание `5` и высоту `3`. Ожидаемый результат: `15.0`.

### Код

#### `2/server.py`

```python
import socket

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('127.0.0.1', 5001))

server_socket.listen()

print('ожидание подключения клиента...')

conection, address = server_socket.accept()
print(f'подключение клиента: {address}')

data = b''

while b'\n' not in data:
    chunk = conection.recv(1024)
    if not chunk:
        raise ConnectionError('Клиент отключился')
    data += chunk

request = data.decode('utf-8')
base_text, height = request.split()

base = float(base_text)
height = float(height)

area =  base * height

respponse = (str(area) + '\n').encode('utf-8')

conection.sendall(respponse)

conection.close()
server_socket.close()
```

#### `2/client.py`

```python
import socket

base = input('Введите основание : ')
height = input('Введите высоту : ')

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('127.0.0.1', 5001))

request = f"{base} {height}\n"

client_socket.sendall(request.encode('utf-8'))

data = b''
while b'\n' not in data:
    chunk = client_socket.recv(1024)
    if not chunk:
        raise ConnectionError('Сервер отключился')
    data += chunk

print("Площадь : ", data.decode('utf-8'))
client_socket.close()
```

## 3. HTML-страница по HTTP

Сервер принимает TCP-соединение на порту 8080 и отдаёт `index.html` в HTTP-ответе. В ответе указаны статус, тип содержимого, длина тела и закрытие соединения.

### Пример запуска

Перейди в каталог `3` и запусти `python3 server.py`, затем открой `http://127.0.0.1:8080/` в браузере. Ожидается страница с текстом «Привет!». Сервер обслуживает одно подключение за запуск.

### Код

#### `3/server.py`

```python
import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
    server_socket.bind(('127.0.0.1', 8080))
    server_socket.listen()
    print("Открой http://127.0.0.1:8080/")

    connnection, client_address = server_socket.accept()
    with connnection:
        request = b''
        while b"\r\n\r\n" not in request:
            chunk = connnection.recv(1024)
            if not chunk:
                raise ConnectionError("Клиент отключился")
            request += chunk

            print("Получен запрос от :", client_address)
            print(request.decode("utf-8"))

            with open("index.html", "rb") as file:
                body = file.read()

                headers = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n"
            "\r\n"
            )

            connnection.sendall(headers.encode("utf-8") + body)
```

#### `3/index.html`

```html
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Моя страница</title>
</head>
<body>
  <h1>Привет!</h1>
</body>
</html>
```

## 4. Многопользовательский TCP-чат

Сервер принимает соединения на порту 5002 и создаёт поток для каждого клиента. Имя пользователя отправляется при подключении; сообщения пересылаются другим участникам. Клиент запускает отдельный поток для приёма данных, а основной поток читает ввод. Команда `/quit` завершает клиент.

### Пример запуска

Запусти `python3 4/server.py` и два экземпляра `python3 4/client.py` в отдельных терминалах. Введи разные имена и отправь сообщение из одного клиента: оно должно появиться у другого. Введи `/quit` для выхода.

### Код

#### `4/server.py`

```python
import socket
import threading

HOST = "127.0.0.1"
PORT = 5002
users = []
usernames = {}

def broadcast(message, sender_socket=None):
    for u in users:
        if u != sender_socket:
            u.sendall(message.encode())

def handle_client(client_socket):
    username = client_socket.recv(1024).decode()
    usernames[client_socket] = username

    print(f"{username} вошел в чат")
    broadcast(f"{username} вошел в чат", client_socket)

    while True:
        try:
            data = client_socket.recv(1024)

            if not data:
                break

            message = data.decode()
            print(f"{username}: {message}")
            broadcast(f"{username}: {message}", client_socket)

        except:
            break

    users.remove(client_socket)
    usernames.pop(client_socket)

    client_socket.close()

    print(username + " вышел из чата")
    broadcast(username + " вышел из чата")


server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server_socket.bind((HOST, PORT))
server_socket.listen()
print("Сервер запущен")

while True:
    client_socket, client_address = server_socket.accept()
    print("Подключился клиент:", client_address)

    users.append(client_socket)
    thread = threading.Thread(
        target=handle_client,
        args=(client_socket,)
    )

    thread.start()
```

#### `4/client.py`

```python
import socket
import threading

HOST = "127.0.0.1"
PORT = 5002


def receive_messages(client_socket):
    try:
        while True:
            data = client_socket.recv(1024)
            if not data:
                print("\nСервер закрыл соединение.")
                break
            print(data.decode("utf-8", errors="replace"))
    except OSError:
        return


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
    username = input("Твоё имя: ").strip() or "Гость"

    client_socket.connect((HOST, PORT))
    client_socket.sendall(username.encode("utf-8"))

    thread = threading.Thread(
        target=receive_messages,
        args=(client_socket,),
        daemon=True,
    )
    thread.start()

    print("Ты в чате. Для выхода введи /quit.")

    while True:
        message = input("> ")
        if message == "/quit":
            break
        if message:
            client_socket.sendall(message.encode("utf-8"))
```

## 5. Журнал оценок: HTTP GET и POST

Сервер на порту 8081 обрабатывает запросы `GET /` и `POST /`. Форма отправляет поля `subject` и `grade`. Сервер хранит данные в `grades.json`: ключ — дисциплина, значение — список оценок. После POST возвращается перенаправление на главную страницу.

### Пример запуска

Запусти `python3 5/grades_server.py` и открой `http://127.0.0.1:8081/`. Добавь две оценки к одному предмету: они должны отображаться рядом в одной записи. Файл `grades.json` создаётся при сохранении и не включён в Git.

### Код

#### `5/grades_server.py`

```python
import json
import socket
from html import escape
from pathlib import Path
from urllib.parse import parse_qs

HOST = "127.0.0.1"
PORT = 8081
GRADES_FILE = Path(__file__).with_name("grades.json")


def read_request(connection):
    with connection.makefile("rb") as reader:
        method, path, _ = reader.readline().decode("ascii").split()

        length = 0
        for line in reader:
            if line == b"\r\n":
                break
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1])

        body = b""
        if method == "POST":
            if not 0 < length <= 8192:
                raise ValueError("Неверная длина запроса")
            body = reader.read(length)
            if len(body) != length:
                raise ValueError("Тело запроса получено не полностью")
        return method, path, body


def respond(connection, status, page="", extra_header=""):
    body = page.encode("utf-8")
    headers = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Connection: close\r\n"
        f"{extra_header}\r\n"
    )
    connection.sendall(headers.encode("ascii") + body)


def handle_request(connection):
    try:
        method, path, body = read_request(connection)
        if path != "/" or method not in ("GET", "POST"):
            respond(connection, "404 Not Found", "Страница не найдена")
            return

        if method == "POST":
            fields = parse_qs(body.decode("utf-8"))
            subject = fields["subject"][0].strip()
            grade = int(fields["grade"][0])
            if not subject:
                raise ValueError("Пустое название предмета")
    except (KeyError, ValueError):
        respond(connection, "400 Bad Request", "Проверь предмет и оценку")
        return

    grades = {}
    if GRADES_FILE.exists():
        grades = json.loads(GRADES_FILE.read_text(encoding="utf-8"))

    if method == "POST":
        grades.setdefault(subject, []).append(grade)
        temp_file = GRADES_FILE.with_suffix(".tmp")
        temp_file.write_text(json.dumps(grades, ensure_ascii=False, indent=2), encoding="utf-8")
        temp_file.replace(GRADES_FILE)
        respond(connection, "303 See Other", extra_header="Location: /\r\n")
        return

    items = ""
    for subject, marks in grades.items():
        marks_text = ", ".join(str(mark) for mark in marks)
        items += f"<li>{escape(subject)}: {marks_text}</li>\n"

    page = f"""<!doctype html>
<html lang="ru">
<meta charset="utf-8">
<title>Журнал оценок</title>
<h1>Журнал оценок</h1>
<form method="post" action="/">
    <label>Предмет <input name="subject" required></label>
    <label>Оценка <input name="grade" type="number" required></label>
    <button>Добавить</button>
</form>
<ul>{items}</ul>
</html>"""
    respond(connection, "200 OK", page)


if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Открой http://{HOST}:{PORT}/")

        while True:
            connection, _ = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    handle_request(connection)
                except OSError as error:
                    print(f"Ошибка при обработке запроса: {error}")
```

## Проверка работы

При проверке получены следующие результаты:

| Задание | Результат |
| --- | --- |
| UDP | Клиент получил `Hello, client`, сервер — `Hello, server`. |
| TCP | При основании 5 и высоте 3 клиент получил `15.0`. |
| HTTP | Браузерный запрос получил HTML с текстом «Привет!». |
| Чат | Сообщение `Bob: Hello` получено вторым подключением. |
| Журнал оценок | Две оценки одного предмета сохранены как `{"Math": [4, 5]}` и отображены вместе. |

Чат и журнал проверялись на временных копиях кода с изменёнными портами, чтобы не мешать уже запущенным серверам. Для журнала использовалось временное хранилище.

## Вывод

В работе представлены обмен датаграммами UDP, соединение TCP для вычислений, HTTP-ответ с HTML, многопользовательский чат с потоками и HTTP-сервер журнала оценок.
