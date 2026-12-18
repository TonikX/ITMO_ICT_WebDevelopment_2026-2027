# Лабораторная работа №1: Работа с сокетами в Python

------------------------------------------

## 1. Выполнение заданий

### Задание 1: UDP

#### Описание:
Клиент отправляет серверу строку «Hello, server». Сервер считывает ее через сокет `SOCK_DGRAM` и отправляет клиенту ответ «Hello, client».

#### Исходный код:

`task1/server.py`:
```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(('localhost', 14901))
data, addr = sock.recvfrom(1024)
udata = data.decode('utf-8')
print(udata)
sock.sendto(b'Hello, client!', addr)
sock.close()
```

`task1/client.py`:
```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.sendto(b'Hello, server!', ('localhost', 14901))
data, addr = sock.recvfrom(1024)
print(data.decode('utf-8'))
```

#### Результат работы:
![Результат Задания 1](images/task11.png)
![Результат Задания 1](images/task12.png)

---

### Задание 2. Математические расчеты по TCP (Вариант 3)

#### Описание:
Клиент вводит с клавиатуры параметры для вычисления площади трапеции ($a$, $b$, $h$) и передает их серверу по протоколу TCP. Сервер выполняет вычисления по формуле $S = \frac{a + b}{2} \cdot h$ и возвращает результат клиенту.

#### Исходный код:

`task2/server.py`:
```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind(('localhost', 14901))
sock.listen(10)
client, addr = sock.accept()
data = client.recv(1024).decode('utf-8').split()
response = (int(data[0]) + int(data[1])) * int(data[2]) / 2
print(response)
client.send(str(response).encode('utf-8'))
sock.close()
```

`task2/client.py`:
```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(('localhost', 14901))
task = input('Введите a b h трапеции: ')
sock.send(task.encode('utf-8'))
data = sock.recv(1024).decode('utf-8')
print(data)
sock.close()
```

#### Результат работы:
![Результат Задания 2](images/task2.png)

---

### Задание 3. Отдача файла `index.html` через HTTP-сокет

#### Описание:
Сервер слушает входящие TCP-подключения. При обращении через браузер сервер читает локальный файл `index.html` и возвращает HTTP-ответ с кодом 200 OK.

#### Исходный код:

`task3/index.html`:
```html
<html>
    <body> Страница отправлена и получена </body>
</html>
```

`task3/server.py`:
```python
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind(('localhost', 14901))
sock.listen(10)

print(f"HTTP сервер запущен на http://localhost:14901 ...")

data = open('students/K3340/Suslikova_Veronika/laboratory_work_1/task3/index.html', 'r', encoding='utf-8').read()

while True:
    client, addr = sock.accept()
    response = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html; charset=UTF-8\r\n"
            f"Content-Length: {len(data.encode('utf-8'))}\r\n"
            "\r\n"
            + data
        )
    client.send(response.encode('utf-8'))
    client.close()
```

#### Результат работы:
![Результат Задания 3](images/task31.png)
![Результат Задания 3](images/task32.png)

---

### Задание 4. Многопользовательский чат (TCP + Threading)

#### Описание:
Реализован чат на базе протокола TCP с поддержкой нескольких одновременных подключений. Сервер запускает отдельный поток для каждого подключенного клиента и рассылает сообщения всем остальным участникам (broadcast).

#### Исходный код:

`task4/server.py`:
```python
import socket
import threading

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind(('localhost', 14901))
sock.listen()

clients = []

def send_message(message, sender):
    for c in clients:
        if c != sender:
            try:
                c.sendall(message)
            except:
                clients.remove(c)

def handle_client(client):
    while True:
        message = client.recv(1024)
        if not message:
            break
        send_message(message, client)

    clients.remove(client)
    client.close()

while True:
    client, addr = sock.accept()
    clients.append(client)
    thread = threading.Thread(target=handle_client, args=(client,))
    thread.start()

```

`task4/client.py`:
```python
import socket
import threading

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('localhost', 14901))

def get_messages():
    while True:
        try:
            message = client_socket.recv(1024).decode()
            print(message)
        except:
            client_socket.close()
            break

nickname = input("Введите ник: ")
recv_thread = threading.Thread(target=get_messages)
recv_thread.daemon = True
recv_thread.start()

while True:
    text = input()
    message = f"От {nickname}: {text}"
    client_socket.sendall(message.encode())
```

#### Результат работы:
![Результат Задания 4](images/task41.png)
![Результат Задания 4](images/task42.png)

---

### Задание 5. Веб-сервер обработки GET и POST

#### Описание:
Реализован веб-сервер на базе класса `MyHTTPServer`:
* Сервер считывает запросы построчно `conn.makefile()`;
* Обрабатывает метод **GET**, считывая шаблон `index.html` и отображая таблицу накопленных оценок;
* Обрабатывает метод **POST**, считывая тело запроса, декодируя URL-параметры формы (`unquote`) и сохраняя пару «Дисциплина - Оценка» в список.

#### Исходный код:

`task5/index.html`:
```html
<html lang="ru">
<body>
    <h1>Oценки</h1>

    <h2>Добавить оценку:</h2>
    <form method="POST">
        <label>Предмет:</label><br>
        <input type="text" name="subject" required><br><br>

        <label>Оценка:</label><br>
        <input type="number" name="mark" min="1" max="5" required><br><br>

        <input type="submit" value="Сохранить запись">
    </form>

    <h3>Журнал:</h3>
    <table>
        <tr>
            <th>Дисциплина</th>
            <th>Оценка</th>
        </tr>
        {{ marks_table }}
    </table>
</body>
</html>
```

`task5/server.py`:
```python
import socket
import sys
from urllib.parse import unquote

class MyHTTPServer:

    def __init__(self, host, port, name):
        self.host = host
        self.port = port
        self.name = name
        self.marks = []

    def serve(self):
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen()
        print(f"Сервер запущен на http://{self.host}:{self.port}")

        while True:
            conn, _ = server_socket.accept()
            self.serve_client(conn)

    def serve_client(self, conn):
        rfile = conn.makefile("r", encoding="utf-8")

        method, url = self.parse_request(rfile)
        if not method:
            conn.close()
            return

        headers = self.parse_headers(rfile)

        body = ""
        if method == "POST":
            content_length = int(headers.get("Content-Length", 0))
            if content_length > 0:
                body = rfile.read(content_length)

        status_code, reason, response_body = self.handle_request(
            method, url, body
        )
        self.send_response(conn, status_code, reason, response_body)
        conn.close()

    def parse_request(self, rfile):
        line = rfile.readline()
        if not line:
            return None, None

        words = line.split()
        return words[0], words[1]

    def parse_headers(self, rfile):
        headers = {}
        while True:
            line = rfile.readline()
            if line in ("\r\n", "\n", ""):
                break
            key, value = line.split(":", 1)
            headers[key.strip()] = value.strip()
        return headers

    def handle_request(self, method, url, body):
        if method == "POST":
            subject, mark = "", ""
            pairs = body.split("&")
            for pair in pairs:
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    if k == "subject":
                        # Раскодируем русские буквы
                        subject = unquote(v.replace("+", " "))
                    elif k == "mark":
                        mark = v

            if subject and mark:
                self.marks.append({"subject": subject, "mark": mark})
                print(f"[POST] {subject} -> {mark}")

        rows = ""
        for item in self.marks:
            rows += f"<tr><td>{item['subject']}</td><td>{item['mark']}</td></tr>"

        if not rows:
            rows = "<tr><td colspan='2'>Записей пока нет</td></tr>"

        with open("students/K3340/Suslikova_Veronika/laboratory_work_1/task5/journal.html", "r", encoding="utf-8") as f:
            template = f.read()

        html_body = template.replace("{{ marks_table }}", rows)
        return 200, "OK", html_body

    def send_response(self, conn, status_code, reason, body):
        status_line = f"HTTP/1.1 {status_code} {reason}\r\n"
        headers = (
            f"Content-Type: text/html; charset=UTF-8\r\n"
            f"Content-Length: {len(body.encode('utf-8'))}\r\n"
            f"Connection: close\r\n"
        )
        conn.sendall(status_line.encode("utf-8"))
        conn.sendall(headers.encode("utf-8"))
        conn.sendall(b"\r\n")
        conn.sendall(body.encode("utf-8"))


if __name__ == "__main__":
    host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 14901
    name = sys.argv[3] if len(sys.argv) > 3 else "MyHTTPServer"
    serv = MyHTTPServer(host, port, name)
    serv.serve()
```

#### Результат работы:
![Результат Задания 5](images/task51.png)
![Результат Задания 5](images/task52.png)

---

## 3. Вывод
В ходе выполнения лабораторной работы №1 были практически освоены принципы работы с сетевыми сокетами в Python:
1. Изучены протоколы транспортного уровня UDP и TCP, реализована надежная передача данных и неблокирующая многопоточная обработка запросов на базе библиотеки `threading`.
2. Реализована обработка протокола HTTP/1.1 на низком уровне без использования веб-фреймворков.
3. Разработан веб-сервер на базе класса `MyHTTPServer`, корректно обрабатывающий HTTP-методы GET и POST.