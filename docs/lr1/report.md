# ЛР1. Работа с сокетами

**Студент:** Субагио Сатрио
**Группа:** K3340
**Дисциплина:** Веб-программирование
**Вариант:** 4 — площадь параллелограмма
**Стек:** Python 3.13, только стандартная библиотека (`socket`, `threading`, `pathlib`, `urllib.parse`)

---

## 1. Цель и задачи работы

**Цель работы** — понять принципы межсокетного взаимодействия в вебе, научиться
реализовывать базовую архитектуру «клиент — сервер».

Для достижения цели поставлены пять практических задач:

| № | Задание | Протокол | Ключевые средства |
|---|---------|----------|-------------------|
| 1 | Обмен сообщениями «Hello, server» / «Hello, client» | UDP | `SOCK_DGRAM`, `sendto`, `recvfrom` |
| 2 | Калькулятор площади параллелограмма (вариант 4) | TCP | `SOCK_STREAM`, `connect`, `accept`, `sendall` |
| 3 | Раздача HTML-страницы `index.html` | TCP + HTTP | ручное формирование HTTP-ответа |
| 4 | Многопользовательский чат с идентификацией | TCP | `threading`, `threading.Lock`, `broadcast` |
| 5 | Веб-сервер журнала оценок (GET и POST) | TCP + HTTP | разбор request-line, `Content-Length`, форма |

Работа выполнена индивидуально. Все пять заданий реализованы.

---

## 2. Теория: UDP, TCP и HTTP

### 2.1 UDP — доставка без соединения

UDP — протокол без установления соединения. Отправитель формирует датаграмму и
отправляет её, не дожидаясь подтверждения. Протокол не гарантирует ни доставку,
ни порядок пакетов, но работает быстрее и не требует держать соединение открытым.

В Python UDP реализуется типом сокета `socket.SOCK_DGRAM`. Соединение не
устанавливается, поэтому вместо `connect()` / `accept()` используются
`sendto()` и `recvfrom()`:

```python
server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))                       # занять порт
message, client_address = server_socket.recvfrom(1024)  # адрес приходит вместе с данными
server_socket.sendto(response.encode(), client_address) # ответ по адресу отправителя
```

Ключевая особенность: у UDP-сервера нет отдельного сокета на каждого клиента.
Адрес клиента возвращается прямо из `recvfrom()`, и именно в него отправляется ответ.

### 2.2 TCP — поток байт с гарантией доставки

TCP требует предварительного установления соединения и гарантирует доставку и
порядок байт. Дополнительные накладные расходы окупаются надёжностью: параметры,
введённые пользователем, дойдут до сервера, а результат вычисления — обратно.

В Python TCP реализуется типом сокета `socket.SOCK_STREAM`. Жизненный цикл:

```python
# сервер
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)                                 # очередь подключений
client_connection, client_address = server_socket.accept()  # новое соединение
data = client_connection.recv(1024)                     # чтение
client_connection.sendall(response.encode())            # запись
client_connection.close()

# клиент
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))                     # установка соединения
client_socket.sendall(message.encode())
response = client_socket.recv(1024)
```

Отличие от UDP принципиальное: TCP — это **поток байт**, а не сообщения.
Границы сообщений протоколом не сохраняются, поэтому прикладной код должен сам
определять, где заканчиваются данные (например, по символу перевода строки или
по заголовку `Content-Length`).

### 2.3 Сравнение

| Свойство | UDP (`SOCK_DGRAM`) | TCP (`SOCK_STREAM`) |
|----------|--------------------|---------------------|
| Установка соединения | не требуется | обязательна (`connect` / `accept`) |
| Гарантия доставки | нет | да |
| Порядок пакетов | не гарантируется | сохраняется |
| Границы сообщений | сохраняются (датаграмма) | не сохраняются (поток байт) |
| Адрес клиента | из `recvfrom()` | из `accept()` |
| Используется в работе | задание 1 | задания 2, 3, 4, 5 |

### 2.4 HTTP поверх сокета

HTTP — прикладной протокол, работающий поверх TCP. HTTP-сообщение — это обычный
текст строгого формата:

```text
СТРОКА_СТАТУСА CRLF
Заголовок: значение CRLF
...
CRLF
ТЕЛО
```

Разделителем между заголовками и телом служит пустая строка (`\r\n\r\n`).
В заданиях 3 и 5 HTTP-ответ формируется вручную — именно для того, чтобы
продемонстрировать, что «магия» веб-серверов сводится к формированию текста и
отправке его через обычный TCP-сокет.

---

## 3. Структура проекта

```text
laboratory_work_1/
├── task1_udp/
│   ├── server.py              ← UDP сервер
│   └── client.py              ← UDP клиент
├── task2_tcp_calc/
│   ├── server.py              ← TCP сервер (площадь параллелограмма)
│   └── client.py              ← TCP клиент
├── task3_http_page/
│   ├── server.py              ← HTTP сервер, отдающий страницу
│   └── index.html             ← отдаваемая страница
├── task4_chat/
│   ├── server.py              ← чат-сервер (threading)
│   └── client.py              ← чат-клиент (единый для всех пользователей)
└── task5_web_server/
    └── server.py              ← GET/POST сервер журнала оценок
```

| Файл | Ответственность |
|------|-----------------|
| `task1_udp/server.py` | Принимает датаграмму, печатает её, отвечает «Hello, client» |
| `task1_udp/client.py` | Отправляет «Hello, server», печатает ответ |
| `task2_tcp_calc/server.py` | Принимает два числа, вычисляет `S = base * height`, возвращает результат |
| `task2_tcp_calc/client.py` | Запрашивает у пользователя `base` и `height`, выводит результат |
| `task3_http_page/server.py` | Читает `index.html` и отдаёт его как HTTP-ответ с корректными заголовками |
| `task3_http_page/index.html` | Статическая страница, которую получает браузер |
| `task4_chat/server.py` | Держит список подключений, рассылает сообщения всем, кроме отправителя |
| `task4_chat/client.py` | Единый клиент: запрашивает имя, параллельно принимает и отправляет сообщения |
| `task5_web_server/server.py` | Разбирает GET и POST, хранит журнал оценок, группируя их по предмету |

!!! note "Один клиент — не один файл на пользователя"
    В задании 4 используется **один** файл `client.py`. Несколько пользователей
    запускают его как независимые процессы в отдельных терминалах. Роль клиента
    не привязана к личности пользователя: имя вводится при запуске.

---

## 4. Задание 1. Обмен сообщениями по UDP

Клиент отправляет серверу сообщение «Hello, server», сервер его отображает и
отвечает «Hello, client», что должно отобразиться у клиента.

### 4.1 Схема взаимодействия

Последовательность обмена:

| Шаг | Сторона | Действие |
|-----|---------|----------|
| 1 | Сервер | `bind(('localhost', 8080))` — занимает UDP-порт |
| 2 | Клиент | `sendto("Hello, server", (HOST, PORT))` — отправляет датаграмму |
| 3 | Сервер | `recvfrom(1024)` — получает данные **и адрес клиента**, печатает `Received from client: Hello, server` |
| 4 | Сервер | `sendto("Hello, client", client_address)` — отвечает по адресу из шага 3 |
| 5 | Клиент | `recvfrom(1024)` — получает ответ, печатает `Received from server: Hello, client` |

Обратите внимание: сервер не вызывает `accept()`. Адрес клиента приходит вторым
значением из `recvfrom()`, и ответ отправляется именно по этому адресу.

### 4.2 Код сервера

```python title="task1_udp/server.py"
import socket

HOST = 'localhost'
PORT = 8080

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print(f"UDP server listening on {HOST}:{PORT}")

while True:
    message, client_address = server_socket.recvfrom(1024)
    print(f"Received from client: {message.decode()}")
    
    response = "Hello, client"
    server_socket.sendto(response.encode(), client_address)
    print(f"Sent to client: {response}")
```

### 4.3 Код клиента

```python title="task1_udp/client.py"
import socket

HOST = 'localhost'
PORT = 8080

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

message = "Hello, server"
client_socket.sendto(message.encode(), (HOST, PORT))
print(f"Sent to server: {message}")

response, server_address = client_socket.recvfrom(1024)
print(f"Received from server: {response.decode()}")

client_socket.close()
```

### 4.4 Разбор ключевых строк

| Строка | Назначение |
|--------|------------|
| `socket(AF_INET, SOCK_DGRAM)` | Создаёт UDP-сокет в семействе IPv4 |
| `bind((HOST, PORT))` | Закрепляет сокет за адресом и портом (только сервер) |
| `recvfrom(1024)` | Читает до 1024 байт **и** возвращает адрес отправителя |
| `sendto(response, client_address)` | Отправляет датаграмму по конкретному адресу |
| `.encode()` / `.decode()` | Преобразование `str` ↔ `bytes`: сокеты работают с байтами |

### 4.5 Результат работы в терминале

Терминал 1 — сервер:

```text
UDP server listening on localhost:8080
Received from client: Hello, server
Sent to client: Hello, client
```

Терминал 2 — клиент:

```text
Sent to server: Hello, server
Received from server: Hello, client
```

![Рисунок 1 — Вывод UDP-сервера](../images/lr1/lr1-01-udp-server.png)

*Рисунок 1 — Вывод UDP-сервера*

![Рисунок 2 — Вывод UDP-клиента](../images/lr1/lr1-02-udp-client.png)

*Рисунок 2 — Вывод UDP-клиента*

---

## 5. Задание 2. Вычисления через TCP (вариант 4)

Клиент запрашивает выполнение математической операции, параметры вводятся с
клавиатуры, сервер обрабатывает данные и возвращает результат.

**Вариант 4 — площадь параллелограмма:** `S = base * height`.

### 5.1 Схема взаимодействия

Последовательность обмена:

| Шаг | Сторона | Действие |
|-----|---------|----------|
| 1 | Сервер | `bind(...)` + `listen(5)` — сокет `SOCK_STREAM` готов принимать соединения |
| 2 | Клиент | `connect(('localhost', 8080))` — устанавливает TCP-соединение |
| 3 | Сервер | `accept()` — принимает соединение, получает `client_connection` |
| 4 | Клиент | `sendall("5 3")` — отправляет два числа через пробел |
| 5 | Сервер | `map(float, data.split())` → `area = 5.0 * 3.0 = 15.0` |
| 6 | Сервер | `sendall("Parallelogram area: 15.0")` — возвращает результат |
| 7 | Сервер | `client_connection.close()` в блоке `finally` |

Протокол прикладного уровня предельно простой: два числа, разделённые пробелом.
Сервер разбирает строку через `data.split()` и преобразует части во `float`.

### 5.2 Код сервера

```python title="task2_tcp_calc/server.py"
import socket
import math

HOST = 'localhost'
PORT = 8080

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f"TCP server listening on {HOST}:{PORT}")
print("Variant 4: Parallelogram area (S = base * height)")

while True:
    client_connection, client_address = server_socket.accept()
    print(f"Connection from {client_address}")
    
    try:
        data = client_connection.recv(1024).decode()
        if not data:
            continue
        
        base, height = map(float, data.split())
        area = base * height
        
        response = f"Parallelogram area: {area}"
        client_connection.sendall(response.encode())
        print(f"Calculated area: {area} for base={base}, height={height}")
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        client_connection.sendall(error_msg.encode())
        print(error_msg)
    finally:
        client_connection.close()
```

### 5.3 Код клиента

```python title="task2_tcp_calc/client.py"
import socket

HOST = 'localhost'
PORT = 8080

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

print("Variant 4: Parallelogram area calculator")
base = input("Enter base length: ")
height = input("Enter height: ")

message = f"{base} {height}"
client_socket.sendall(message.encode())

response = client_socket.recv(1024).decode()
print(f"Result: {response}")

client_socket.close()
```

### 5.4 Разбор ключевых строк

| Строка | Назначение |
|--------|------------|
| `listen(5)` | Включает режим ожидания, очередь до 5 подключений |
| `accept()` | Блокируется до подключения, возвращает **новый** сокет для этого клиента |
| `map(float, data.split())` | Разбирает `"5 3"` в пару `(5.0, 3.0)` — поддерживаются дробные значения |
| `sendall()` | Отправляет все байты целиком (в отличие от `send`, который может отправить часть) |
| `finally: close()` | Гарантирует закрытие соединения даже при ошибке разбора |
| `try/except` | Ошибка ввода (например, текст вместо числа) не роняет сервер, а возвращается клиенту |

!!! note "Почему нужен `sendall`, а не `send`"
    `send()` может отправить меньше байт, чем запрошено, и остаток пришлось бы
    досылать вручную. `sendall()` делает это за программиста и возвращает
    управление только после отправки всего буфера.

### 5.5 Результат работы в терминале

Терминал 1 — сервер:

```text
TCP server listening on localhost:8080
Variant 4: Parallelogram area (S = base * height)
Connection from ('127.0.0.1', 61400)
Calculated area: 15.0 for base=5.0, height=3.0
```

Терминал 2 — клиент (`base = 5`, `height = 3`):

```text
Variant 4: Parallelogram area calculator
Enter base length: 5
Enter height: 3
Result: Parallelogram area: 15.0
```

Проверка: `S = 5 × 3 = 15` — результат верный.

![Рисунок 3 — Работа TCP-клиента](../images/lr1/lr1-03-tcp-client.png)

*Рисунок 3 — Работа TCP-клиента*

![Рисунок 4 — Вывод TCP-сервера](../images/lr1/lr1-04-tcp-server.png)

*Рисунок 4 — Вывод TCP-сервера*

---

## 6. Задание 3. Раздача HTML-страницы по HTTP

Сервер отдаёт клиенту HTTP-сообщение, содержащее HTML-страницу, которую он
подгружает из файла `index.html`.

### 6.1 Структура HTTP-ответа

```text
HTTP/1.1 200 OK                        ← строка статуса
Content-Type: text/html; charset=UTF-8  ← тип содержимого
Content-Length: 374                     ← длина тела В БАЙТАХ
Connection: close                       ← закрыть соединение после ответа
                                        ← ПУСТАЯ СТРОКА — разделитель
<!DOCTYPE html>                         ← тело ответа
...
```

Заголовок `Content-Length` обязателен: без него клиент не знает, сколько байт
читать, и будет ждать закрытия соединения. Значение вычисляется как
`len(html_content.encode('utf-8'))` — именно в **байтах**, а не в символах,
поскольку кириллица занимает 2 байта на символ в UTF-8.

### 6.2 Схема взаимодействия

Последовательность обмена:

| Шаг | Сторона | Действие |
|-----|---------|----------|
| 1 | Сервер | При старте один раз читает `index.html` через `Path(__file__).parent` |
| 2 | Браузер | `connect` + отправляет запрос `GET / HTTP/1.1` |
| 3 | Сервер | `accept()`, `recv(1024)` — печатает запрос в лог |
| 4 | Сервер | Формирует ответ: строка статуса + заголовки + `\r\n\r\n` + HTML |
| 5 | Браузер | Получает ответ, `Content-Length` говорит, сколько байт читать |
| 6 | Сервер | `close()` — соединение закрыто (`Connection: close`) |
| 7 | Браузер | Отрисовывает страницу «Hello from HTTP Server!» |

### 6.3 Код сервера

```python title="task3_http_page/server.py"
import socket
from pathlib import Path

HOST = 'localhost'
PORT = 8080

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f"HTTP server listening on http://{HOST}:{PORT}")

html_content = (Path(__file__).parent / 'index.html').read_text(encoding='utf-8')

while True:
    client_connection, client_address = server_socket.accept()
    print(f"Connection from {client_address}")
    
    request = client_connection.recv(1024).decode()
    print(f"Request:\n{request}")
    
    http_response = (
        "HTTP/1.1 200 OK\r\n"
        "Content-Type: text/html; charset=UTF-8\r\n"
        f"Content-Length: {len(html_content.encode('utf-8'))}\r\n"
        "Connection: close\r\n"
        "\r\n"
        + html_content
    )
    
    client_connection.sendall(http_response.encode('utf-8'))
    client_connection.close()
```

### 6.4 Код страницы

```html title="task3_http_page/index.html"
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Lab 1 Task 3</title>
</head>
<body>
    <h1>Hello from HTTP Server!</h1>
    <p>This page is served by a simple Python socket-based HTTP server.</p>
    <p>Lab 1 - Task 3: HTML page delivery over HTTP</p>
</body>
</html>
```

### 6.5 Разбор ключевых строк

| Строка | Назначение |
|--------|------------|
| `Path(__file__).parent / 'index.html'` | Путь считается от расположения скрипта, а не от текущего каталога — сервер запускается из любого места |
| `read_text(encoding='utf-8')` | Файл читается один раз при старте, а не на каждый запрос |
| `"HTTP/1.1 200 OK\r\n"` | Обязательная строка статуса — первая строка ответа |
| `Content-Length: {...}` | Длина тела в байтах; считается через `encode('utf-8')` |
| `"Connection: close\r\n"` | Сервер закрывает соединение после ответа — упрощает клиенту чтение |
| `"\r\n"` (пустая строка) | Разделитель между заголовками и телом |
| `sendall(...encode('utf-8'))` | Вся строка ответа кодируется и отправляется одним вызовом |

!!! note "Исправление в ходе работы"
    В первой версии файл открывался как `open('index.html')`, то есть путь
    считался от **текущего каталога**. При запуске из корня репозитория это
    приводило к `FileNotFoundError`. Путь заменён на
    `Path(__file__).parent / 'index.html'` — теперь команда запуска не зависит
    от того, из какой папки она вызвана.

### 6.6 Результат работы

Лог сервера:

```text
HTTP server listening on http://localhost:8080
Connection from ('127.0.0.1', 53484)
Request:
GET / HTTP/1.1
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...
Host: localhost:8080
Connection: Keep-Alive
```

Ответ, полученный клиентом (заголовки и тело):

```text
STATUS: 200 OK
Content-Type: text/html; charset=UTF-8
Content-Length: 374
Connection: close
```

Проверить заголовки можно также из терминала:

```bash
curl -i http://localhost:8080
```

![Рисунок 5 — Страница в браузере](../images/lr1/lr1-05-http-browser.png)

*Рисунок 5 — Страница в браузере*

![Рисунок 6 — Заголовки ответа через curl](../images/lr1/lr1-06-http-curl.png)

*Рисунок 6 — Заголовки ответа через curl*

---

## 7. Задание 4. Многопользовательский чат

Сервер обслуживает нескольких клиентов одновременно. Каждое подключение
обрабатывается в отдельном потоке, входящие сообщения рассылаются всем, кроме
отправителя.

### 7.1 Архитектура

Структура серверного процесса:

| Компонент | Роль |
|-----------|------|
| Главный цикл `while True` | Ждёт подключения через `accept()` и на каждое создаёт поток |
| Поток `handle_client(conn, addr)` | Обслуживает **одного** клиента: читает имя, затем сообщения |
| `clients = {username: socket}` | Реестр активных пользователей под защитой `threading.Lock` |
| `broadcast(message, sender)` | Рассылает сообщение всем из `clients`, кроме `sender` |

Ключевая идея: главный цикл не обрабатывает клиентов сам, а только принимает
подключения и передаёт их потокам. Поэтому количество одновременных
пользователей ограничено не логикой сервера, а ресурсами машины.

Схема обмена между двумя пользователями:

| Шаг | Кто | Действие | Что видит каждый клиент |
|-----|-----|----------|-------------------------|
| 1 | Первый клиент | Отправляет имя пользователя | — |
| 2 | Сервер | Регистрирует сокет в `clients` | — |
| 3 | Второй клиент | Отправляет имя пользователя | — |
| 4 | Сервер | Регистрирует сокет и рассылает `[Server] <имя> joined the chat` | первый клиент видит уведомление |
| 5 | Первый клиент | Отправляет сообщение | — |
| 6 | Сервер | `broadcast(message, sender)` | **отправитель своё сообщение НЕ получает**, второй клиент получает `<имя>: <сообщение>` |
| 7 | Второй клиент | Отправляет сообщение | первый клиент получает его |
| 8 | Второй клиент | Отправляет `/quit` | — |
| 9 | Сервер | Удаляет сокет из `clients`, рассылает `[Server] <имя> left the chat` | первый клиент видит уведомление о выходе |

### 7.2 Код сервера

```python title="task4_chat/server.py"
import socket
import threading

HOST = 'localhost'
PORT = 8080

clients = {}
clients_lock = threading.Lock()

def handle_client(client_socket, address):
    username = None
    try:
        username = client_socket.recv(1024).decode().strip()
        with clients_lock:
            clients[username] = client_socket
        
        broadcast(f"[Server] {username} joined the chat", username)
        print(f"[+] {username} connected from {address}")
        
        while True:
            message = client_socket.recv(1024).decode()
            if not message:
                break
            if message.strip() == "/quit":
                break
            broadcast(f"{username}: {message}", username)
    except Exception as e:
        print(f"[-] Error with {username}: {e}")
    finally:
        if username:
            with clients_lock:
                if username in clients:
                    del clients[username]
            broadcast(f"[Server] {username} left the chat", None)
            print(f"[-] {username} disconnected")
        client_socket.close()

def broadcast(message, sender):
    with clients_lock:
        for name, sock in list(clients.items()):
            if name != sender:
                try:
                    sock.sendall(message.encode())
                except Exception:
                    pass

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen()

print(f"Chat server listening on {HOST}:{PORT}")

while True:
    client_connection, client_address = server_socket.accept()
    thread = threading.Thread(target=handle_client, args=(client_connection, client_address))
    thread.start()
```

### 7.3 Код клиента

```python title="task4_chat/client.py"
import socket
import threading

HOST = 'localhost'
PORT = 8080

def receive_messages(client_socket):
    while True:
        try:
            message = client_socket.recv(1024).decode()
            if not message:
                break
            print(message)
        except Exception:
            break
    print("Disconnected from server.")

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

username = input("Enter your username: ")
client_socket.sendall(username.encode())

receive_thread = threading.Thread(target=receive_messages, args=(client_socket,))
receive_thread.daemon = True
receive_thread.start()

print("Connected to chat. Type /quit to exit.")
while True:
    message = input()
    if message.strip() == "/quit":
        client_socket.sendall("/quit".encode())
        break
    client_socket.sendall(message.encode())

client_socket.close()
print("You left the chat.")
```

### 7.4 Разбор ключевых решений

| Решение | Зачем нужно |
|---------|-------------|
| `threading.Thread(target=handle_client)` на каждое подключение | Один медленный клиент не блокирует остальных: `recv()` в главном цикле ждал бы вечно |
| `clients = {username: socket}` | Позволяет идентифицировать пользователя и адресно рассылать сообщения |
| `threading.Lock` + `with clients_lock:` | Словарь читают и изменяют несколько потоков одновременно — без блокировки возможно повреждение структуры |
| `broadcast(message, sender)` с условием `if name != sender` | Отправитель не получает собственное сообщение обратно |
| `list(clients.items())` в `broadcast` | Снимок словаря: рассылка не падает, если другой поток изменит словарь во время перебора |
| `try/except` вокруг `sock.sendall` | Отвалившийся клиент не должен прерывать рассылку остальным |
| `finally` в `handle_client` | Удаление из словаря и оповещение остальных при любом способе выхода |
| `receive_thread.daemon = True` в клиенте | Поток приёма не мешает завершению процесса по `/quit` |
| Два действия в клиенте одновременно | `input()` блокирует поток, поэтому приём вынесен в отдельный поток |

!!! note "Почему один файл клиента, а не три"
    Многопользовательский чат — это **одно** клиентское приложение, которое
    пользователи запускают как независимые процессы. Вариант с `client1.py`,
    `client2.py` и захардкоженными именами не соответствует заданию: роль
    клиента не должна быть жёстко привязана к личности пользователя.

### 7.5 Результат работы

Ниже приведены результаты работы чата: лог сервера и терминалы двух
подключённых клиентов.

![Рисунок 7 — Лог чат-сервера](../images/lr1/lr1-07-chat-server.png)

*Рисунок 7 — Лог чат-сервера*

![Рисунок 8 — Терминал первого клиента](../images/lr1/lr1-08-chat-client1.png)

*Рисунок 8 — Терминал первого клиента*

![Рисунок 9 — Терминал второго клиента получает сообщение](../images/lr1/lr1-09-chat-client2.png)

*Рисунок 9 — Терминал второго клиента получает сообщение*

---

## 8. Задание 5. Простой веб-сервер (GET/POST)

Сервер принимает и записывает информацию о дисциплине и оценке по дисциплине,
а также отдаёт информацию обо всех оценках в виде HTML-страницы.

### 8.1 Структура данных

Оценки хранятся в словаре, где **ключ — название предмета**, а **значение — список оценок**:

```python
grades = {
    "Math": ["5", "4"],
    "Physics": ["3"],
    "Computer Science": ["5"],
}
```

Это принципиальное решение: журнал группируется по предмету. Если по математике
пришло две оценки, в хранилище **одна** запись с названием предмета и списком из
двух оценок — а не две отдельные строки с одинаковым названием дисциплины.
При выводе список склеивается через `', '.join(grade_list)`.

| Альтернатива | Почему хуже |
|--------------|-------------|
| `grades = [("Math", "5"), ("Math", "4")]` | Требует ручной группировки при каждом выводе |
| `grades = {"Math": "5, 4"}` (строка) | Неудобно добавлять оценку: нужно разбирать строку обратно в список |

### 8.2 Обработка запроса

Порядок обработки одного подключения:

| Шаг | Функция | Что происходит |
|-----|---------|----------------|
| 1 | `accept()` | Принимается TCP-соединение от браузера |
| 2 | `recv_request()` | Читает данные, пока не найден разделитель `\r\n\r\n` |
| 3 | `recv_request()` | Если есть заголовок `Content-Length` — дочитывает тело до нужного числа байт; если нет — тело пустое |
| 4 | `parse_request()` | Разбирает request-line на метод, путь и тело |
| 5 | — | Ветвление по методу (см. ниже) |
| 6 | `send_response()` | Формирует строку статуса, заголовки и `Content-Length`, отправляет |
| 7 | `finally: close()` | Соединение закрывается в любом случае |

Ветвление по методу:

| Метод | Действие |
|-------|----------|
| `GET` | `render_grades_page()` → таблица оценок и форма добавления |
| `POST` | `parse_post_body()` (с `unquote_plus`) → `grades[subject].append(grade)` → `render_grades_page()` |
| любой другой | Ответ `405 Method Not Allowed` |

### 8.3 Код сервера

```python title="task5_web_server/server.py"
import socket
from urllib.parse import unquote_plus

HOST = 'localhost'
PORT = 8080

grades = {}

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f"Web server listening on http://{HOST}:{PORT}")

def recv_request(client_socket):
    """Прочитать запрос целиком: заголовки и тело согласно Content-Length."""
    data = b''
    while b'\r\n\r\n' not in data:
        chunk = client_socket.recv(4096)
        if not chunk:
            break
        data += chunk

    if b'\r\n\r\n' not in data:
        return data.decode('utf-8', errors='replace')

    raw_headers, raw_body = data.split(b'\r\n\r\n', 1)

    content_length = 0
    for line in raw_headers.decode('utf-8', errors='replace').split('\r\n')[1:]:
        if ':' in line:
            name, value = line.split(':', 1)
            if name.strip().lower() == 'content-length':
                try:
                    content_length = int(value.strip())
                except ValueError:
                    content_length = 0
                break

    while len(raw_body) < content_length:
        chunk = client_socket.recv(4096)
        if not chunk:
            break
        raw_body += chunk

    return (raw_headers + b'\r\n\r\n' + raw_body).decode('utf-8', errors='replace')

def parse_request(request):
    lines = request.split('\r\n')
    request_line = lines[0]
    parts = request_line.split(' ')
    method = parts[0]
    path = parts[1] if len(parts) > 1 else '/'
    
    body = ''
    if '\r\n\r\n' in request:
        body = request.split('\r\n\r\n', 1)[1]
    
    return method, path, body

def render_grades_page():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Grade Journal</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 40px auto; padding: 0 20px; }
        h1 { color: #333; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 8px 12px; text-align: left; }
        th { background-color: #4CAF50; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
        .empty { color: #999; font-style: italic; }
        form { margin-top: 30px; }
        label { display: block; margin-top: 10px; font-weight: bold; }
        input { padding: 6px; width: 250px; margin-top: 4px; }
        button { margin-top: 15px; padding: 8px 20px; background: #4CAF50; color: white; border: none; cursor: pointer; }
        button:hover { background: #45a049; }
    </style>
</head>
<body>
    <h1>Grade Journal</h1>
"""
    if not grades:
        html += '    <p class="empty">No grades yet.</p>\n'
    else:
        html += '    <table>\n        <tr><th>Subject</th><th>Grades</th></tr>\n'
        for subject, grade_list in grades.items():
            grades_str = ', '.join(grade_list)
            html += f'        <tr><td>{subject}</td><td>{grades_str}</td></tr>\n'
        html += '    </table>\n'
    
    html += """
    <form method="POST" action="/">
        <label>Subject: <input type="text" name="subject" required></label>
        <label>Grade: <input type="text" name="grade" required></label>
        <button type="submit">Add Grade</button>
    </form>
</body>
</html>"""
    return html

def send_response(client_socket, status_code, status_text, body, content_type='text/html; charset=UTF-8'):
    body_bytes = body.encode('utf-8')
    response = (
        f"HTTP/1.1 {status_code} {status_text}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    )
    client_socket.sendall(response.encode('utf-8') + body_bytes)

def parse_post_body(body):
    params = {}
    for pair in body.split('&'):
        if '=' in pair:
            key, value = pair.split('=', 1)
            params[unquote_plus(key)] = unquote_plus(value)
    return params

while True:
    client_connection, client_address = server_socket.accept()
    try:
        request = recv_request(client_connection)
        method, path, body = parse_request(request)
        
        if method == 'GET':
            html = render_grades_page()
            send_response(client_connection, 200, 'OK', html)
        
        elif method == 'POST':
            params = parse_post_body(body)
            subject = params.get('subject', '').strip()
            grade = params.get('grade', '').strip()
            
            if subject and grade:
                if subject not in grades:
                    grades[subject] = []
                grades[subject].append(grade)
                print(f"Added grade: {subject} -> {grade}")
            
            html = render_grades_page()
            send_response(client_connection, 200, 'OK', html)
        
        else:
            send_response(client_connection, 405, 'Method Not Allowed', '<h1>405 Method Not Allowed</h1>')
    
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client_connection.close()
```

### 8.4 Разбор ключевых решений

| Решение | Зачем нужно |
|---------|-------------|
| `recv_request()` — цикл до `\r\n\r\n` | Заголовки могут прийти не одним пакетом: `recv(4096)` один раз недостаточно |
| Дочитывание тела до `Content-Length` | **Критично:** TCP — поток байт, тело POST приходит отдельным пакетом и иначе будет потеряно |
| `parse_request()` → `split(' ')` | Разбор request-line `GET / HTTP/1.1` на метод и путь |
| `split('\r\n\r\n', 1)` | Деление сообщения на заголовки и тело ровно по разделителю |
| `unquote_plus()` | Декодирует `%20` и `+` → пробел: `"Computer+Science"` → `"Computer Science"` |
| `grades[subject] = []` при отсутствии ключа | Инициализация списка перед первым `append` — иначе `KeyError` |
| `send_response()` — единая функция | Заголовки формируются в одном месте, `Content-Length` всегда верный |
| `405 Method Not Allowed` | Корректная реакция на методы кроме GET и POST |
| `except Exception` в главном цикле | Ошибка одного запроса не роняет сервер |
| CSS внутри `render_grades_page()` | Минимальная стилизация: голый HTML без оформления выглядит непрофессионально |

!!! note "Исправление в ходе работы"
    В первой версии запрос читался одним вызовом `recv(4096)`. При отправке
    заголовков и тела **разными пакетами** (так делают браузер, `curl`,
    `Postman` и `urllib`) тело не попадало в запрос, а необработанные байты
    приводили к `ConnectionAbortedError [WinError 10053]`. Добавлена функция
    `recv_request()`, которая дочитывает тело согласно `Content-Length`.

### 8.5 Результат работы

GET-запрос к пустому журналу (фрагмент тела):

```html
<h1>Grade Journal</h1>
<p class="empty">No grades yet.</p>
<form method="POST" action="/">
    <label>Subject: <input type="text" name="subject" required></label>
    <label>Grade: <input type="text" name="grade" required></label>
    <button type="submit">Add Grade</button>
</form>
```

Лог сервера после четырёх POST-запросов:

```text
Web server listening on http://localhost:8080
Added grade: Math -> 5
Added grade: Math -> 4
Added grade: Computer Science -> 5
Added grade: Physics -> 3
```

Итоговая таблица после GET (проверка группировки по предмету):

| Subject | Grades |
|---------|--------|
| Math | 5, 4 |
| Computer Science | 5 |
| Physics | 3 |

Две оценки по математике находятся в **одной** строке — группировка работает.

![Рисунок 10 — Пустой журнал (GET)](../images/lr1/lr1-10-grades-get.png)

*Рисунок 10 — Пустой журнал (GET)*

![Рисунок 11 — Журнал после POST](../images/lr1/lr1-11-grades-post.png)

*Рисунок 11 — Журнал после POST*

---

## 9. Структура проекта в файловой системе

![Рисунок 12 — Структура проекта](../images/lr1/lr1-12-structure.png)

*Рисунок 12 — Структура проекта*

---

## 10. Как запустить

Все команды выполняются из корня репозитория. Используется `py` (Python 3.13).

!!! warning "Важно: порт 8080"
    Задания 2, 3, 4 и 5 используют **один и тот же TCP-порт 8080**, а задание 1 —
    UDP-порт 8080 (UDP и TCP не конфликтуют между собой). Поэтому TCP-задания
    запускаются **по одному**. Если порт занят, появится ошибка
    `OSError: [WinError 10048]`. Освободить порт:

    ```powershell
    Get-NetTCPConnection -LocalPort 8080 -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty OwningProcess -Unique |
        ForEach-Object { Stop-Process -Id $_ -Force }
    ```

### Задание 1 — UDP

```powershell
# Терминал 1
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task1_udp\server.py

# Терминал 2
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task1_udp\client.py
```

Ожидаемый результат: сервер печатает `Received from client: Hello, server`,
клиент — `Received from server: Hello, client`.

### Задание 2 — TCP калькулятор (вариант 4)

```powershell
# Терминал 1
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task2_tcp_calc\server.py

# Терминал 2
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task2_tcp_calc\client.py
```

Ввести `base` и `height` (например `5` и `3`) → `Parallelogram area: 15.0`.

### Задание 3 — HTTP-сервер

```powershell
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task3_http_page\server.py
```

Открыть в браузере <http://localhost:8080>. Команда работает из любого каталога,
так как путь к `index.html` вычисляется от расположения скрипта.

### Задание 4 — Чат

```powershell
# Терминал 1 — сервер
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task4_chat\server.py

# Терминалы 2, 3, ... — клиенты (каждый в своём терминале)
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task4_chat\client.py
```

Каждый клиент вводит имя. Сообщения видны всем, кроме отправителя.
Команда `/quit` — выход из чата.

### Задание 5 — Веб-сервер журнала оценок

```powershell
py students\K3340\laboratory_works\Subagio_Satrio\laboratory_work_1\task5_web_server\server.py
```

Открыть в браузере <http://localhost:8080>:

- **GET** `/` — HTML-страница с таблицей оценок и формой добавления;
- **POST** `/` — принимает поля `subject` и `grade`, добавляет оценку в словарь
  `dict[str, list[str]]`, возвращает обновлённую страницу.

### Зависимости

Внешних зависимостей нет. Используется только стандартная библиотека Python:

| Модуль | Назначение |
|--------|------------|
| `socket` | Сетевое взаимодействие во всех заданиях |
| `threading` | Потоки и блокировки в чате (задание 4) |
| `pathlib` | Путь к `index.html` независимо от текущего каталога (задание 3) |
| `urllib.parse` | Декодирование тела POST-формы (задание 5) |

---

## 11. Выводы

В ходе лабораторной работы были получены следующие результаты.

1. **Разница между UDP и TCP** проверена на практике. UDP (`SOCK_DGRAM`) не
   устанавливает соединение и возвращает адрес отправителя прямо из
   `recvfrom()`. TCP (`SOCK_STREAM`) требует `connect()` на клиенте и
   `accept()` на сервере, а также даёт поток байт с гарантией доставки.

2. **TCP — это поток, а не сообщения.** Это главный практический вывод работы.
   В задании 5 первая версия сервера читала запрос одним вызовом `recv(4096)` и
   теряла тело POST, если оно приходило отдельным пакетом. Пришлось реализовать
   `recv_request()`, дочитывающий тело согласно заголовку `Content-Length`.
   Аналогично в задании 3 длина тела считается в **байтах** (`encode('utf-8')`),
   а не в символах.

3. **HTTP — это текст поверх TCP.** Формирование ответа вручную (задания 3 и 5)
   показало, что «магия» веб-серверов сводится к строке статуса, заголовкам,
   пустой строке и телу. Понимание этого формата объясняет, откуда берутся
   `Content-Length` и почему без него клиент не может корректно прочитать ответ.

4. **Многопоточность необходима для одновременного обслуживания клиентов.**
   Без `threading` вызов `recv()` в главном цикле блокировал бы сервер на одном
   клиенте. Разделяемый словарь `clients` потребовал `threading.Lock`, а
   рассылка — снимка `list(clients.items())`, чтобы не падать при изменении
   словаря другим потоком.

5. **Правильный выбор структуры данных упрощает логику.** Хранение оценок в
   `dict[str, list[str]]` вместо списка кортежей дало группировку по предмету
   «бесплатно»: добавление — это `grades[subject].append(grade)`, а вывод —
   `', '.join(grade_list)`.

6. **Пути к файлам не должны зависеть от текущего каталога.** Замена
   `open('index.html')` на `Path(__file__).parent / 'index.html'` сделала
   команду запуска задания 3 независимой от того, из какой папки она вызвана.

Освоенные на практике механизмы — сокеты, ручной разбор HTTP, потоки и
блокировки — составляют основу, на которой работают веб-фреймворки, изучаемые
в следующих лабораторных работах.
