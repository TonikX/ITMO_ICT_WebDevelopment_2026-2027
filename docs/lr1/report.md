# Лабораторная работа № 1. Работа с сокетами

Грицкевич Константин Олегович, K3341.

В первых двух заданиях я сравнил обмен сообщениями по UDP и TCP. Затем на TCP-сокетах написал два HTTP-сервера и чат. Для проверки запускал сервер и клиент в отдельных терминалах на одном компьютере. Во всех примерах адрес сервера `127.0.0.1`.

## 1. Обмен сообщениями по UDP

Клиент отправляет строку `Hello, server` на порт 9001. В UDP соединение заранее не устанавливается. На сервере `recvfrom` возвращает данные вместе с адресом отправителя. Этот адрес передаю в `sendto`, чтобы ответ `Hello, client` пришел тому же клиенту.

Клиент [`task1/udp_client.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task1/udp_client.py)

```python
client_socket.sendto(message.encode("utf-8"), (host, port))

data, server_address = client_socket.recvfrom(BUFFER_SIZE)
response = data.decode("utf-8")
print(f"[UDP Client] Получен ответ от сервера {server_address}: {response}")
```

Сервер [`task1/udp_server.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task1/udp_server.py)

```python
data, client_address = server_socket.recvfrom(BUFFER_SIZE)
message = data.decode("utf-8")
print(f"[UDP Server] Получено сообщение от {client_address}: {message}")

response = "Hello, client"
server_socket.sendto(response.encode("utf-8"), client_address)
```

### Запуск и результат

```sh
python3 task1/udp_server.py
python3 task1/udp_client.py
```

```text
[UDP Client] Отправка сообщения 'Hello, server' на 127.0.0.1:9001...
[UDP Client] Получен ответ от сервера ('127.0.0.1', 9001): Hello, client
[UDP Client] Сокет закрыт.
```

## 2. Вычисления по TCP

Для вычислений я использовал TCP и передавал параметры в JSON. Клиент подключается к порту 9002. По полю `variant` сервер выбирает формулу, а из `params` берет аргументы. Например, для гипотенузы я передал катеты 3 и 4 и получил 5.

У TCP нет границ сообщений. Поэтому клиент собирает ответ по частям, пока сервер не закроет соединение. На сервере я упростил чтение запроса до одного `recv`. Если запрос придет по частям, сервер может получить неполный JSON.

Клиент [`task2/tcp_client.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task2/tcp_client.py)

```python
payload = json.dumps({"variant": variant, "params": params}, ensure_ascii=False)
client_socket.connect((host, port))
client_socket.sendall(payload.encode("utf-8"))

data = b""
while True:
    chunk = client_socket.recv(BUFFER_SIZE)
    if not chunk:
        break
    data += chunk

result = json.loads(data.decode("utf-8"))
```

Сервер [`task2/tcp_server.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task2/tcp_server.py)

```python
raw_request = data.decode("utf-8")
print(f"[TCP Server] Запрос от {client_addr}: {raw_request.strip()}")

response_dict = process_request(raw_request)
response_json = json.dumps(response_dict, ensure_ascii=False, indent=2)

client_conn.sendall(response_json.encode("utf-8"))
```

### Запуск и результат

```sh
python3 task2/tcp_server.py
python3 task2/tcp_client.py --variant 1 --params '{"a": 3, "b": 4}'
```

```text
--- [Ответ сервера] ---
Операция: Теорема Пифагора
Формула:  c = sqrt(a^2 + b^2)
Детали:   c = sqrt(3.0^2 + 4.0^2) = sqrt(25.0) ≈ 5.0000
Результат: 5.0
-----------------------
```

## 3. Передача HTML по HTTP

В этом задании я отправлял запрос `GET /` на порт 9003 и сравнивал заголовок `Content-Length` с размером полученной страницы. В HTML есть кириллица, поэтому считал длину в байтах после кодирования в UTF-8. У клиента и сервера получилось по 5949 байт. Заголовки от содержимого страницы отделяет пустая строка.

Клиент [`task3/client.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task3/client.py)

```python
request = (
    f"GET / HTTP/1.1\r\n"
    f"Host: {host}:{port}\r\n"
    f"User-Agent: SocketClient/1.0\r\n"
    f"Accept: text/html\r\n"
    f"Connection: close\r\n"
    f"\r\n"
)
client_socket.sendall(request.encode("utf-8"))
```

Сервер [`task3/http_server.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task3/http_server.py)

```python
body_bytes = load_html()

# Формирование HTTP-ответа
headers = [
    "HTTP/1.1 200 OK",
    "Content-Type: text/html; charset=UTF-8",
    f"Content-Length: {len(body_bytes)}",
    "Server: Python-Socket-HTTP-Server",
    "Connection: close",
    "\r\n",
]
response_headers = "\r\n".join(headers).encode("utf-8")
http_response = response_headers + body_bytes

client_conn.sendall(http_response)
```

### Запуск и результат

```sh
python3 task3/http_server.py
python3 task3/client.py
```

```text
[HTTP Client] Подключение к 127.0.0.1:9003...
=== [HTTP Headers] ===
HTTP/1.1 200 OK
Content-Type: text/html; charset=UTF-8
Content-Length: 5949
Server: Python-Socket-HTTP-Server
Connection: close
...
=== [Total body size: 5949 bytes] ===
```

## 4. Многопользовательский чат

В чате сервер слушает порт 9004. При подключении он запрашивает ник командой `CMD:ENTER_NICKNAME`. Чтобы несколько человек могли писать одновременно, для каждого клиента я запускал отдельный поток. Общий список подключений защитил блокировкой `RLock`.

Сообщения разделяются переводом строки. Сервер рассылает каждое сообщение всем, кроме отправителя. По команде `/list` можно узнать, кто сейчас в чате.

Клиент [`task4/chat_client.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task4/chat_client.py)

```python
if not user_input:
    continue

try:
    client_socket.sendall((user_input + "\n").encode("utf-8"))
except OSError:
    break
```

Сервер [`task4/chat_server.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task4/chat_server.py)

```python
with clients_lock:
    to_remove = []
    for client_sock, nickname in clients.items():
        if client_sock != sender_socket:
            try:
                client_sock.sendall((message + "\n").encode("utf-8"))
            except (BrokenPipeError, ConnectionResetError, OSError):
                to_remove.append(client_sock)
```

### Запуск и результат

Для проверки нужны три терминала. В первом запускается сервер, в двух других открываются клиенты Alice и Bob. В тесте Alice отправляет `Hello Bob!`, Bob получает сообщение и выходит по команде `/exit`.

```sh
python3 task4/chat_server.py
python3 task4/chat_client.py --name Alice
python3 task4/chat_client.py --name Bob
```

```text
1. Оповещение о входе участника работает: [Система] Bob вошел(ла) в чат.
2. Широковещательная рассылка работает: [Alice]: Hello Bob!
3. Оповещение о выходе участника работает: [Система] Bob покинул(а) чат.
```

## 5. Журнал оценок по HTTP

Для журнала оценок я написал HTTP-сервер на порту 9005. По запросу `GET /` он возвращает страницу с таблицей и формой. При добавлении оценки браузер отправляет название предмета и оценку через `POST /grades`.

После записи оценки сервер отвечает `303 See Other` и указывает `Location: /`. Браузер снова запрашивает страницу через GET. Благодаря этому при обновлении страницы последняя оценка не дублируется.

Клиент [`task5/test_client.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task5/test_client.py)

```python
post_body = urllib.parse.urlencode({"subject": "Веб-программирование", "grade": "5"})
status, headers, _ = raw_http_request(
    "POST", "/grades", post_body, "application/x-www-form-urlencoded"
)
print(f"Статус: {status}")
print(f"Location: {headers.get('location')}")
```

Сервер [`task5/web_server.py`](https://github.com/Kostyamops/ITMO_ICT_WebDevelopment_2026-2027/blob/lab1/students/K3341/Gritskevich_Konstantin/laboratory_work_1/task5/web_server.py)

```python
with self.journal_lock:
    if subject in self.journal:
        self.journal[subject].append(grade_val)
    else:
        self.journal[subject] = [grade_val]
```

### Запуск и результат

```sh
python3 task5/web_server.py
python3 task5/test_client.py
```

```text
--- 2. Тест POST новой дисциплины (Веб-программирование: 5) ---
Статус: 303
Location: /
POST первой оценки успешен!

--- 3. Тест POST второй оценки по той же дисциплине (Веб-программирование: 4) ---
POST второй оценки успешен (должно сгруппироваться в [5, 4])!

--- 4. Тест GET /api/grades (проверка группировки) ---
Статус: 200
```

Для одного и того же предмета я отправил сначала 5, затем 4. Через `GET /api/grades` проверил, что вторая оценка добавилась к первой. В таблице для этого предмета получился средний балл 4,5.

```text
"Веб-программирование": [
  5,
  4
]
```

## Общая проверка

Скрипт `run_all_tests.py` сам запускает серверы на портах с 9001 по 9005. Для второго задания он проверяет все четыре варианта вычислений.

```sh
python3 run_all_tests.py
```

```text
Задание 1 (UDP сообщения)                      [OK] ПРОЙДЕН
Задание 2 (TCP математика, все варианты)       [OK] ПРОЙДЕН
Задание 3 (HTTP раздача HTML)                  [OK] ПРОЙДЕН
Задание 4 (TCP многопользовательский чат)      [OK] ПРОЙДЕН
Задание 5 (HTTP GET/POST веб-сервер)           [OK] ПРОЙДЕН
```
