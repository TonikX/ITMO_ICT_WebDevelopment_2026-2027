# Лабораторная работа №1 — Работа с сокетами

**Выполнил:** Дидык Глеб Олегович  
**Дисциплина:** Веб-программирование  
**Вариант задания 2:** №4 — площадь параллелограмма (№12 в журнале)  
**Язык программирования:** Python 3

## Цель работы

Изучить клиент-серверное взаимодействие через сокеты Python, работу с UDP и TCP, передачу HTTP-ответов, многопользовательский чат и обработку GET/POST-запросов.

## Практические задания


### Задание 1. Обмен сообщениями по UDP

#### Задача

Реализовать сервер и клиент на базе библиотеки `socket` с использованием UDP. Клиент передает строку `Hello, server`, сервер выводит ее в консоль и возвращает `Hello, client`.

#### Реализация

Файлы: `task_1_udp/server.py` и `task_1_udp/client.py`.

Сервер создает сокет типа `socket.SOCK_DGRAM`, привязывает его к адресу `127.0.0.1:5000` через `bind()` и принимает датаграммы методом `recvfrom()`. Сервер получает адрес отправителя и отвечает ему с помощью `sendto()`. Клиент использует аналогичный UDP-сокет и после отправки ожидает ответ. Соединение перед передачей датаграммы не устанавливается.

Ключевые операции:

```python
# Сервер
server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind(('127.0.0.1', 5000))
data, address = server.recvfrom(4096)
server.sendto(b'Hello, client', address)

# Клиент
client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client.sendto(b'Hello, server', ('127.0.0.1', 5000))
response, _ = client.recvfrom(4096)
```

#### Проверка

1. Запустить сервер командой `python task_1_udp/server.py` из корня проекта.
2. Запустить клиент командой `python task_1_udp/client.py` в другом терминале.
3. Убедиться, что сервер вывел сообщение клиента, а клиент — ответ сервера.

Ожидаемый результат на сервере: `Hello, server`. На клиенте: `Hello, client`.

#### Результат

Обеспечен двусторонний обмен сообщениями с помощью UDP. Преимуществом метода является отсутствие этапа установления соединения, недостатком — отсутствие гарантии доставки.


#### Исходный код


**Сервер UDP (`task_1_udp/server.py`)**

```python
"""Задание 1: UDP-сервер."""
import os
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5000'))


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((HOST, PORT))
        print(f'UDP-сервер запущен на {HOST}:{PORT}')
        while True:
            data, address = server.recvfrom(4096)
            print(f'От {address}: {data.decode("utf-8", errors="replace")}')
            server.sendto('Hello, client'.encode('utf-8'), address)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nСервер остановлен')
```


**Клиент UDP (`task_1_udp/client.py`)**

```python
"""Задание 1: UDP-клиент."""
import os
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5000'))


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto('Hello, server'.encode('utf-8'), (HOST, PORT))
        try:
            data, address = client.recvfrom(4096)
        except socket.timeout:
            print('Сервер не ответил за 5 секунд')
            return
        print(f'Ответ от {address}: {data.decode("utf-8", errors="replace")}')


if __name__ == '__main__':
    main()
```


### Задание 2. Вычисления через TCP

#### Вариант

Порядковый номер в журнале — **12**. Согласно распределению вариантов задания, выбран **вариант 4 — поиск площади параллелограмма**.

#### Задача

Реализовать TCP-клиент и TCP-сервер. Клиент считывает с клавиатуры основание параллелограмма `a` и высоту `h`, отправляет их серверу. Сервер вычисляет площадь и возвращает результат.

Формула площади:

\[S = a \cdot h\]

Здесь `a` — основание, `h` — высота, `S` — площадь параллелограмма.

#### Реализация

Исходные файлы: `task_2_tcp/server.py` и `task_2_tcp/client.py`.

- Клиент создает TCP-соединение с сервером с помощью `socket.create_connection()` и отправляет введенные значения.
- Сервер создает сокет типа `socket.SOCK_STREAM`, выполняет `bind()`, `listen()`, `accept()` и обрабатывает запрос.
- Параметры передаются в формате JSON в одной строке; в ответ клиент получает JSON с результатом или текстом ошибки.
- Сервер проверяет, что основание и высота положительны и являются конечными числами.

Пример запроса:

```json
{"a": 5, "h": 3}
```

Пример ответа:

```json
{"ok": true, "result": "Площадь параллелограмма: 15"}
```

#### Проверка

1. Открыть терминал в папке `task_2_tcp` и запустить `py server.py`.
2. Открыть второй терминал в той же папке и запустить `py client.py`.
3. Ввести `a = 5` и `h = 3`.
4. Убедиться, что клиент выводит `Площадь параллелограмма: 15`.
5. Ввести отрицательное значение и проверить сообщение об ошибке.

#### Результат

Реализована передача параметров через TCP, серверный расчет площади параллелограмма по варианту 4 и возврат результата клиенту.


#### Исходный код


**TCP-сервер (`task_2_tcp/server.py`)**

```python
"""Задание 2. TCP-сервер: площадь параллелограмма S = a * h."""
import json
import math
import os
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5001'))


def area_of_parallelogram(request):
    """Вычисляет площадь по основанию a и высоте h."""
    if not isinstance(request, dict):
        raise ValueError('Ожидался JSON-объект с числами a и h')
    try:
        a = float(request['a'])
        h = float(request['h'])
    except (KeyError, ValueError, TypeError, OverflowError) as error:
        raise ValueError('Основание a и высота h должны быть числами') from error
    if not (math.isfinite(a) and math.isfinite(h)):
        raise ValueError('Числа должны быть конечными')
    if a <= 0 or h <= 0:
        raise ValueError('Основание и высота должны быть больше нуля')
    area = a * h
    if not math.isfinite(area):
        raise ValueError('Слишком большие значения')
    return f'Площадь параллелограмма: {area:.6g}'


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f'TCP-сервер запущен на {HOST}:{PORT}')
        print('Вариант 4: площадь параллелограмма S = a * h')

        while True:
            connection, address = server.accept()
            with connection:
                connection.settimeout(10)
                try:
                    with connection.makefile('rb') as stream:
                        request_line = stream.readline(8193)
                    if not request_line or len(request_line) > 8192 or not request_line.endswith(b'\n'):
                        raise ValueError('Неправильный запрос')
                    request = json.loads(request_line.decode('utf-8'))
                    result = area_of_parallelogram(request)
                    response = {'ok': True, 'result': result}
                except (ValueError, KeyError, TypeError, UnicodeError, OSError) as error:
                    response = {'ok': False, 'error': str(error)}
                try:
                    connection.sendall((json.dumps(response, ensure_ascii=False) + '\n').encode('utf-8'))
                except OSError:
                    pass
                print(f'Запрос от {address}: {response}')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nСервер остановлен')
```


**TCP-клиент (`task_2_tcp/client.py`)**

```python
"""Задание 2. TCP-клиент для расчета площади параллелограмма (вариант 4)."""
import json
import os
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5001'))


def main():
    try:
        a = float(input('Введите основание параллелограмма a: '))
        h = float(input('Введите высоту параллелограмма h: '))

        request = {'a': a, 'h': h}
        with socket.create_connection((HOST, PORT), timeout=5) as client:
            client.settimeout(10)
            message = json.dumps(request, ensure_ascii=False) + '\n'
            client.sendall(message.encode('utf-8'))
            with client.makefile('rb') as stream:
                answer = stream.readline(8193)

        if not answer:
            print('Сервер не отправил ответ')
            return

        response = json.loads(answer.decode('utf-8'))
        if response.get('ok'):
            print(response['result'])
        else:
            print('Ошибка:', response.get('error', 'неизвестная ошибка'))
    except (ValueError, OSError, json.JSONDecodeError, UnicodeError) as error:
        print('Ошибка:', error)


if __name__ == '__main__':
    main()
```


### Задание 3. Раздача HTML-страницы по HTTP

#### Задача

Создать сервер на модуле `socket`, который читает файл `index.html` и возвращает его содержимое клиенту в формате HTTP-ответа.

#### Реализация

Файлы: `task_3_http/server.py` и `task_3_http/index.html`.

После принятия TCP-соединения сервер читает строку HTTP-запроса и определяет метод и адрес ресурса. При запросе `GET /` считывается локальный файл `index.html`. Сервер формирует HTTP-ответ со строкой статуса, заголовками, пустой строкой и HTML-телом.

Схема ответа:

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: <количество байт HTML>
Connection: close

<содержимое index.html>
```

Значение `Content-Length` вычисляется по количеству байт тела ответа, а не по количеству символов. Для неизвестных путей возвращается `404 Not Found`, а для неподдерживаемых методов — `405 Method Not Allowed`.

#### Проверка

1. Запустить `python task_3_http/server.py`.
2. Открыть страницу http://127.0.0.1:5003/.
3. Убедиться, что браузер показывает заголовок «Лабораторная работа №1» и текст из файла `index.html`.

#### Результат

Реализована передача HTML-страницы по HTTP без применения готового веб-фреймворка или HTTP-сервера.


#### Исходный код


**HTTP-сервер (`task_3_http/server.py`)**

```python
"""Задание 3: HTTP-сервер, отдающий локальный index.html."""
import os
from pathlib import Path
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5003'))
INDEX_PATH = Path(__file__).with_name('index.html')


def response(status, body, content_type='text/html; charset=utf-8'):
    headers = (
        f'HTTP/1.1 {status}\r\n'
        f'Content-Type: {content_type}\r\n'
        f'Content-Length: {len(body)}\r\n'
        'Connection: close\r\n'
        '\r\n'
    )
    return headers.encode('ascii') + body


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f'Откройте http://{HOST}:{PORT}/')
        while True:
            connection, address = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    request = connection.recv(4096)
                    first_line = request.split(b'\r\n', 1)[0]
                    print(f'Запрос от {address}: {first_line.decode("ascii", errors="replace")}')
                    parts = first_line.split(b' ')
                    if len(parts) != 3:
                        data = response('400 Bad Request', b'Bad Request', 'text/plain; charset=utf-8')
                    elif parts[0] != b'GET':
                        data = response('405 Method Not Allowed', b'Method Not Allowed', 'text/plain; charset=utf-8')
                    elif parts[1] != b'/':
                        data = response('404 Not Found', b'Not Found', 'text/plain; charset=utf-8')
                    else:
                        data = response('200 OK', INDEX_PATH.read_bytes())
                    connection.sendall(data)
                except (OSError, ValueError) as error:
                    print('Ошибка обработки:', error)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nСервер остановлен')
```


**HTML-страница (`task_3_http/index.html`)**

```html
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ЛР1 — HTML через сокет</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 700px; margin: 60px auto; padding: 24px; background: #f7f8fa; }
        main { background: white; padding: 32px; border-radius: 14px; box-shadow: 0 5px 20px #0001; }
    </style>
</head>
<body>
    <main>
        <h1>Лабораторная работа №1</h1>
        <h2>Практическое задание 3</h2>
        <p>Эта HTML-страница загружена из файла <code>index.html</code>
           и отправлена браузеру через TCP-сокет средствами Python.</p>
    </main>
</body>
</html>
```


### Задание 4. Многопользовательский чат на сокетах

#### Задача

Создать TCP-чат для нескольких пользователей, используя `socket` и `threading`. Поддержать выбор имени пользователя, получение чужих сообщений и выход из чата.

#### Реализация

Файлы: `task_4_chat/server.py`, `task_4_chat/client.py`.

Сервер использует `socket.SOCK_STREAM` и слушает порт `5004`. Для каждого подключения создается отдельный поток `threading.Thread`, который принимает сообщения соответствующего пользователя. Словарь `clients` содержит подключенные клиентские сеансы и их уникальные имена. Доступ к словарю синхронизирован `threading.Lock`.

Взаимодействие использует текстовые JSON-сообщения, разделенные символом новой строки. Клиент первым сообщением отправляет имя:

```json
{"type": "join", "name": "Анна"}
```

Затем он может отправлять сообщения:

```json
{"type": "chat", "text": "Привет!"}
```

На стороне другого клиента отображается имя отправителя и сообщение. Сервер рассылает сообщения всем подключенным участникам, кроме отправителя. Команда `/exit` приводит к отправке служебного сообщения `exit`, отключению клиента и уведомлению остальных участников.

Для всех пользователей используется **один и тот же клиентский файл** `client.py`. Не требуется создавать отдельные файлы под каждого участника.

#### Проверка

1. Запустить `python task_4_chat/server.py`.
2. Запустить `python task_4_chat/client.py` в двух независимых терминалах.
3. В первом терминале указать имя `Анна`, во втором — `Борис`.
4. Написать сообщение от имени `Анна` и проверить его получение в терминале `Борис`.
5. Ответить от имени `Борис`; убедиться, что ответ получил клиент `Анна`.
6. В одном клиенте ввести `/exit` и проверить уведомление о выходе в другом терминале.

#### Результат

Реализован многопользовательский TCP-чат с независимыми потоками для сетевых подключений и приема сообщений клиентом, идентификацией пользователей и корректным выходом.


#### Исходный код


**Сервер чата (`task_4_chat/server.py`)**

```python
"""Задание 4: многопользовательский TCP-чат с потоками."""
import json
import os
import socket
import threading

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5004'))
MAX_LINE = 16384
clients = {}  # имя в нижнем регистре -> ClientSession
clients_lock = threading.Lock()


class ClientSession:
    def __init__(self, connection, name):
        self.connection = connection
        self.name = name
        self.send_lock = threading.Lock()

    def send(self, data):
        payload = (json.dumps(data, ensure_ascii=False) + '\n').encode('utf-8')
        with self.send_lock:
            self.connection.sendall(payload)


def broadcast(data, exclude=None):
    with clients_lock:
        recipients = list(clients.values())
    for recipient in recipients:
        if recipient is exclude:
            continue
        try:
            recipient.send(data)
        except OSError:
            # Клиентский поток удалит оборванное соединение.
            pass


def handle_client(connection, address):
    session = None
    print(f'Новое подключение: {address}')
    with connection:
        connection.settimeout(120)
        try:
            with connection.makefile('rb') as reader:
                join_line = reader.readline(MAX_LINE + 1)
                if not join_line or len(join_line) > MAX_LINE or not join_line.endswith(b'\n'):
                    return
                join_data = json.loads(join_line.decode('utf-8'))
                if not isinstance(join_data, dict) or join_data.get('type') != 'join':
                    return
                name = join_data.get('name')
                if not isinstance(name, str) or not 1 <= len(name.strip()) <= 24:
                    return
                name = name.strip()
                if any(char in name for char in '\r\n\t'):
                    return

                session = ClientSession(connection, name)
                with clients_lock:
                    if name.casefold() in clients:
                        session.send({'type': 'error', 'text': 'Имя уже занято'})
                        session = None
                        return
                    others = [client.name for client in clients.values()]
                    clients[name.casefold()] = session

                session.send({'type': 'system', 'text': 'Вы вошли в чат. Участники: ' +
                              (', '.join(others) if others else 'пока никого нет')})
                broadcast({'type': 'system', 'text': f'{name} вошел в чат'}, exclude=session)
                print(f'{name} подключился')

                while True:
                    line = reader.readline(MAX_LINE + 1)
                    if not line:
                        break
                    if len(line) > MAX_LINE or not line.endswith(b'\n'):
                        session.send({'type': 'error', 'text': 'Слишком длинное сообщение'})
                        break
                    request = json.loads(line.decode('utf-8'))
                    if not isinstance(request, dict):
                        continue
                    if request.get('type') == 'exit':
                        break
                    if request.get('type') != 'chat':
                        continue
                    message = request.get('text')
                    if not isinstance(message, str) or not message.strip():
                        continue
                    if len(message) > 500:
                        session.send({'type': 'error', 'text': 'Максимум 500 символов'})
                        continue
                    print(f'{name}: {message}')
                    broadcast({'type': 'chat', 'name': name, 'text': message}, exclude=session)
        except (OSError, ValueError, UnicodeError, json.JSONDecodeError) as error:
            print(f'Клиент {address} отключен: {error}')
        finally:
            if session is not None:
                with clients_lock:
                    if clients.get(session.name.casefold()) is session:
                        del clients[session.name.casefold()]
                broadcast({'type': 'system', 'text': f'{session.name} вышел из чата'})
                print(f'{session.name} вышел')


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f'Чат-сервер запущен на {HOST}:{PORT}')
        while True:
            connection, address = server.accept()
            threading.Thread(target=handle_client, args=(connection, address), daemon=True).start()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nЧат-сервер остановлен')
```


**Клиент чата (`task_4_chat/client.py`)**

```python
"""Задание 4: запустите этот же файл в нескольких терминалах."""
import json
import os
import socket
import threading

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5004'))


def send_message(connection, message):
    connection.sendall((json.dumps(message, ensure_ascii=False) + '\n').encode('utf-8'))


def receive_messages(connection, stopped):
    try:
        with connection.makefile('rb') as reader:
            while not stopped.is_set():
                line = reader.readline(16385)
                if not line:
                    break
                data = json.loads(line.decode('utf-8'))
                if data.get('type') == 'chat':
                    print(f'\n[{data.get("name", "?")}]: {data.get("text", "")}')
                else:
                    print(f'\n[Система]: {data.get("text", "")}')
                if data.get('type') == 'error':
                    break
    except (OSError, ValueError, UnicodeError):
        pass
    finally:
        if not stopped.is_set():
            print('\n[Система]: соединение с сервером завершено')
        stopped.set()


def main():
    name = input('Ваше имя в чате: ').strip()
    if not name or len(name) > 24 or any(char in name for char in '\r\n\t'):
        print('Имя должно содержать от 1 до 24 символов без переводов строки')
        return
    try:
        with socket.create_connection((HOST, PORT), timeout=5) as connection:
            connection.settimeout(None)
            stopped = threading.Event()
            send_message(connection, {'type': 'join', 'name': name})
            receiver = threading.Thread(target=receive_messages,
                                        args=(connection, stopped), daemon=True)
            receiver.start()
            print('Введите текст и нажмите Enter. Для выхода — /exit')
            try:
                while not stopped.is_set():
                    message = input()
                    if message.strip().lower() == '/exit':
                        break
                    if message.strip():
                        send_message(connection, {'type': 'chat', 'text': message})
            except (EOFError, KeyboardInterrupt):
                pass
            try:
                send_message(connection, {'type': 'exit'})
                connection.shutdown(socket.SHUT_WR)
            except OSError:
                pass
            stopped.set()
    except OSError as error:
        print('Не удалось подключиться:', error)
    print('Вы вышли из чата')


if __name__ == '__main__':
    main()
```


### Задание 5. Веб-сервер для учета оценок (GET/POST)

#### Задача

Реализовать веб-сервер средствами `socket`, который принимает дисциплины и оценки через POST и показывает все накопленные оценки через GET в виде HTML-страницы.

#### Реализация

Файлы: `task_5_http_grades/server.py`, `task_5_http_grades/grades.json`.

Сервер слушает TCP-порт `5005`, самостоятельно разбирает HTTP-запрос, получает метод, путь, заголовки и тело. Запрос `GET /` возвращает HTML-страницу со списком оценок и формой ввода. При `POST /grades` сервер принимает данные HTML-формы (`application/x-www-form-urlencoded`), проверяет значения и сохраняет их в JSON-файл. После сохранения браузер перенаправляется на страницу журнала ответом `303 See Other`.

Структура хранения — словарь, где ключом является название дисциплины, а значением — список ее оценок:

```json
{
  "Математика": [5, 4],
  "Физика": [3]
}
```

При получении новой оценки применяется операция:

```python
grades.setdefault(discipline, []).append(grade)
```

Таким образом, две оценки одного предмета попадают в **один список**, а не создают две строки с повторяющейся дисциплиной. После изменения структуры данные записываются в `grades.json`, поэтому сохраняются между перезапусками сервера.

Для обработки HTML-формы используется `urllib.parse.parse_qs`. Названия дисциплин экранируются методом `html.escape` для безопасного вывода в HTML. Допускаются оценки от 2 до 5.

#### Проверка

1. Запустить `python task_5_http_grades/server.py`.
2. Открыть http://127.0.0.1:5005/.
3. Ввести дисциплину `Математика` и оценку `5`.
4. Повторно ввести `Математика` и оценку `4`.
5. Ввести дисциплину `Физика` и оценку `3`.
6. Проверить, что в журнале одна строка для математики со списком `5, 4` и одна строка для физики с оценкой `3`.
7. Перезапустить сервер и убедиться, что данные сохранились.

#### Результат

Реализован простой HTTP-сервер с методами GET/POST, группировкой данных по дисциплинам и постоянным хранением оценок в структурированном JSON-файле.


#### Исходный код


**HTTP-сервер журнала (`task_5_http_grades/server.py`)**

```python
"""Задание 5: HTTP GET/POST на обычных сокетах, журнал оценок по предметам."""
import html
import json
import os
from pathlib import Path
import socket
from urllib.parse import parse_qs

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5005'))
DATA_PATH = Path(os.getenv('GRADES_FILE', str(Path(__file__).with_name('grades.json'))))
MAX_HEADERS = 16384
MAX_BODY = 8192


def load_grades():
    if not DATA_PATH.exists():
        return {}
    with DATA_PATH.open('r', encoding='utf-8') as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError('grades.json должен хранить словарь')
    return data


def save_grades(grades):
    temporary = DATA_PATH.with_suffix('.tmp')
    temporary.write_text(json.dumps(grades, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(DATA_PATH)


def http_response(status, body, content_type='text/html; charset=utf-8', extra_headers=''):
    if isinstance(body, str):
        body = body.encode('utf-8')
    header = (
        f'HTTP/1.1 {status}\r\n'
        f'Content-Type: {content_type}\r\n'
        f'Content-Length: {len(body)}\r\n'
        f'{extra_headers}'
        'Connection: close\r\n'
        '\r\n'
    )
    return header.encode('ascii') + body


def render_html(grades):
    rows = []
    for discipline, marks in sorted(grades.items(), key=lambda item: item[0].casefold()):
        escaped_name = html.escape(discipline)
        marks_text = ', '.join(str(mark) for mark in marks)
        rows.append(f'<tr><td>{escaped_name}</td><td>{marks_text}</td><td>{len(marks)}</td></tr>')
    table_rows = '\n'.join(rows) or '<tr><td colspan="3">Оценок пока нет</td></tr>'
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Журнал оценок — ЛР1</title>
<style>
  body {{ font-family: Arial, sans-serif; background: #f6f7fa; margin: 0; color: #243044; }}
  main {{ max-width: 780px; margin: 50px auto; padding: 28px; background: white; border-radius: 12px; box-shadow: 0 4px 20px #0001; }}
  input, button {{ font: inherit; padding: 9px; margin: 4px; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 24px; }}
  th, td {{ padding: 10px; border: 1px solid #ddd; text-align: left; }}
  th {{ background: #f0f2f5; }}
</style>
</head>
<body><main>
<h1>Журнал оценок</h1>
<p>Добавьте оценку. Несколько оценок одной дисциплины сохраняются в общем списке.</p>
<form method="POST" action="/grades">
  <label>Дисциплина <input name="discipline" required maxlength="100" placeholder="Математика"></label>
  <label>Оценка <input name="grade" type="number" required min="2" max="5"></label>
  <button type="submit">Сохранить</button>
</form>
<table><thead><tr><th>Дисциплина</th><th>Оценки</th><th>Количество</th></tr></thead>
<tbody>{table_rows}</tbody></table>
</main></body></html>'''


def read_request(connection):
    buffer = bytearray()
    while b'\r\n\r\n' not in buffer:
        chunk = connection.recv(4096)
        if not chunk:
            raise ValueError('Неполные HTTP-заголовки')
        buffer.extend(chunk)
        if len(buffer) > MAX_HEADERS + MAX_BODY:
            raise ValueError('Слишком большой запрос')
    header_bytes, initial_body = bytes(buffer).split(b'\r\n\r\n', 1)
    if len(header_bytes) > MAX_HEADERS:
        raise ValueError('Слишком большие заголовки')
    header_lines = header_bytes.decode('iso-8859-1').split('\r\n')
    parts = header_lines[0].split(' ')
    if len(parts) != 3 or parts[2] not in ('HTTP/1.0', 'HTTP/1.1'):
        raise ValueError('Неверная строка HTTP-запроса')
    method, path, _ = parts
    headers = {}
    for line in header_lines[1:]:
        if ':' not in line:
            raise ValueError('Некорректный HTTP-заголовок')
        key, value = line.split(':', 1)
        key = key.strip().lower()
        if key in headers and key == 'content-length':
            raise ValueError('Дублированный Content-Length')
        headers[key] = value.strip()
    if headers.get('transfer-encoding'):
        raise ValueError('Transfer-Encoding не поддерживается')
    if method == 'POST' and 'content-length' not in headers:
        raise ValueError('Укажите Content-Length')
    try:
        length = int(headers.get('content-length', '0'))
    except ValueError as error:
        raise ValueError('Неверный Content-Length') from error
    if not 0 <= length <= MAX_BODY:
        raise ValueError('Слишком большое тело запроса')
    body = bytearray(initial_body[:length])
    while len(body) < length:
        chunk = connection.recv(length - len(body))
        if not chunk:
            raise ValueError('Неполное тело запроса')
        body.extend(chunk)
    return method, path.split('?', 1)[0], headers, bytes(body)


def process_request(connection, grades):
    try:
        method, path, headers, body = read_request(connection)
        if method == 'GET' and path == '/':
            return http_response('200 OK', render_html(grades))
        if method == 'POST' and path == '/grades':
            if headers.get('content-type', '').split(';', 1)[0].strip().lower() != 'application/x-www-form-urlencoded':
                return http_response('415 Unsupported Media Type', 'Ожидается HTML-форма')
            try:
                fields = parse_qs(body.decode('utf-8'), keep_blank_values=True, strict_parsing=True)
                discipline = fields['discipline'][0].strip()
                grade_text = fields['grade'][0]
                if len(fields.get('discipline', [])) != 1 or len(fields.get('grade', [])) != 1:
                    raise ValueError('Укажите по одному значению предмета и оценки')
                if not 1 <= len(discipline) <= 100:
                    raise ValueError('Название дисциплины: от 1 до 100 символов')
                grade = int(grade_text)
                if grade not in (2, 3, 4, 5):
                    raise ValueError('Оценка должна быть от 2 до 5')
            except (KeyError, ValueError, UnicodeError) as error:
                return http_response('400 Bad Request', f'<h1>Ошибка ввода</h1><p>{html.escape(str(error))}</p>')
            # Ключом словаря является дисциплина, значением — список оценок.
            grades.setdefault(discipline, []).append(grade)
            save_grades(grades)
            return http_response('303 See Other', b'', extra_headers='Location: /\r\n')
        if path in ('/', '/grades'):
            return http_response('405 Method Not Allowed', '<h1>Метод не поддерживается</h1>')
        return http_response('404 Not Found', '<h1>Страница не найдена</h1>')
    except (ValueError, UnicodeError, socket.timeout) as error:
        return http_response('400 Bad Request', f'<h1>Некорректный запрос</h1><p>{html.escape(str(error))}</p>')


def main():
    grades = load_grades()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f'Журнал оценок: http://{HOST}:{PORT}/')
        while True:
            connection, address = server.accept()
            with connection:
                connection.settimeout(5)
                try:
                    connection.sendall(process_request(connection, grades))
                    print(f'Обработан запрос: {address}')
                except (OSError, ValueError) as error:
                    print(f'Ошибка {address}: {error}')


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nСервер остановлен')
```


## Результаты проверки

На компьютере автора команда `py -m unittest discover -s tests -v` выполнила 5 тестов успешно (`OK`). Во втором задании проверено вычисление площади: `a = 5`, `h = 4`, результат — `20`.


## Вывод

В ходе выполнения лабораторной работы изучены принципы клиент-серверной архитектуры и обмена данными с использованием сетевых сокетов Python.

Реализованы UDP-обмен сообщениями, TCP-сервис математических вычислений, отправка HTML-страницы по HTTP, многопользовательский TCP-чат с потоками, а также HTTP-сервер, принимающий и отображающий оценки по дисциплинам. Многопользовательский чат использует один клиентский файл для всех участников, а журнал оценок хранит списки оценок по названию предмета.

Практические задания позволяют сравнить модели UDP и TCP, изучить роль HTTP-заголовков и освоить параллельную обработку клиентских соединений. Исходный код и проверочные тесты находятся в папках проекта; отчет оформлен в Markdown и подготовлен для MkDocs.
