# Лабораторная работа № 1. Работа с сокетами

**Выполнил:** Зимин Михаил, группа K3341.

**Цель работы:** разобраться, как клиент и сервер обмениваются данными, и реализовать этот обмен с помощью библиотеки socket в Python.

Все программы запускаются на одном компьютере по адресу 127.0.0.1. У каждого задания свой порт.

| Задание | Протокол | Порт |
| --- | --- | --- |
| 1. Обмен сообщениями | UDP | 9090 |
| 2. Вычисление гипотенузы | TCP | 9091 |
| 3. Отправка HTML-страницы | HTTP поверх TCP | 8080 |
| 4. Чат | TCP | 12003 |
| 5. Журнал оценок | HTTP поверх TCP | 8081 |

## Задание 1. Обмен сообщениями по UDP

UDP передаёт отдельные сообщения датаграммы. Для их отправки не нужно устанавливать соединение. Сам протокол не подтверждает доставку и не гарантирует порядок сообщений.

Клиент отправляет сообщение Hello, server через sendto(). Сервер принимает его через recvfrom(). Этот вызов возвращает данные и адрес отправителя. Сервер использует этот адрес, чтобы отправить ответ Hello, client.

??? info "Сервер · server.py"

    ~~~python
    import socket

    HOST = "127.0.0.1"
    PORT = 9090

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    server_socket.bind((HOST, PORT))

    print("UDP сервер запущен")

    data, client_address = server_socket.recvfrom(1024)

    message = data.decode("utf-8")
    print(f"Клиент отправил сообщение: {message}")

    responce = "Hello, client"

    server_socket.sendto(responce.encode("utf-8"), client_address)

    print(f"Отправлено клиенту: {responce}")

    server_socket.close()
    ~~~
??? info "Клиент · klient.py"

    ~~~python
    import socket

    SERVER_HOST = "127.0.0.1"
    SERVER_PORT = 9090

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    message = "Hello, server"

    client_socket.sendto(message.encode("utf-8"), (SERVER_HOST, SERVER_PORT))

    print(f"Отправлено серверу: {message}")

    data, server_address = client_socket.recvfrom(1024)

    response = data.decode("utf-8")
    print(f"Получено от сервера: {response}")

    client_socket.close()
    ~~~

### Проверка

Сначала в папке задания запущен сервер, затем во втором терминале запущен клиент.

Терминал сервера

~~~text
UDP сервер запущен
Клиент отправил сообщение: Hello, server
Отправлено клиенту: Hello, client
~~~

Терминал клиента

~~~text
Отправлено серверу: Hello, server
Получено от сервера: Hello, client
~~~

## Задание 2. Вычисление гипотенузы по TCP

TCP устанавливает соединение и передаёт данные как упорядоченный поток байтов. Клиент подключается через connect(), а сервер принимает соединение через accept().

Вариант 1: теорема Пифагора. Клиент считывает два катета, соединяет их через запятую и отправляет серверу. Сервер разделяет строку, переводит обе части в числа и проверяет, что катеты положительные. Гипотенуза вычисляется по формуле √(a² + b²). Результат возвращается клиенту по тому же соединению.

??? info "Сервер · server.py"

    ~~~python
    import math
    import socket

    HOST = "127.0.0.1"
    PORT = 9091

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((HOST, PORT))
    server_socket.listen(1)

    print("TCP сервер запущен")

    client_socket, client_address = server_socket.accept()

    data = client_socket.recv(1024).decode("utf-8")

    try:
        first_katet, second_katet = map(float, data.split(","))

        if  first_katet <= 0 or second_katet <= 0:
            responce = "Ошибка: длины катетов должны быть больше нуля"
        else:
            gipotenusa = math.sqrt(first_katet**2 + second_katet**2)
            responce = f"Длина гипотенузы: {gipotenusa}"

    except ValueError:
        responce = "Ошибка, некорреткные данные"

    client_socket.sendall(responce.encode("utf-8"))

    print(f"Ответ: {responce}")

    client_socket.close()
    server_socket.close()
    ~~~
??? info "Клиент · client.py"

    ~~~python
    import socket

    SERVER_HOST = "127.0.0.1"
    SERVER_PORT = 9091

    first_katet = float(input("Первый катет: "))
    second_katet = float(input("Второй катет: "))

    message = f"{first_katet},{second_katet}"

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((SERVER_HOST, SERVER_PORT))

    client_socket.sendall(message.encode("utf-8"))

    data = client_socket.recv(1024)
    responce = data.decode("utf-8")

    print(responce)

    client_socket.close()
    ~~~

### Проверка

Клиенту переданы катеты 3 и 4. Сервер вычислил гипотенузу 5.0 и вернул её клиенту.

Терминал сервера

~~~text
TCP сервер запущен
Ответ: Длина гипотенузы: 5.0
~~~

Фрагмент вывода клиента при проверке с автоматическим вводом

~~~text
Первый катет: Второй катет: Длина гипотенузы: 5.0
~~~

## Задание 3. Отправка HTML-страницы по HTTP

HTTP задаёт формат запросов и ответов. Браузер посылает запрос по TCP, а сервер возвращает строку статуса, заголовки, пустую строку и тело ответа.

Сервер читает index.html как байты, указывает их количество в Content-Length и отправляет их вместе с заголовками. Content-Type сообщает браузеру, что ответ содержит HTML в кодировке UTF-8. После ответа соединение закрывается.

??? info "Сервер · server.py"

    ~~~python
    import socket

    HOST = "127.0.0.1"
    PORT = 8080

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind((HOST, PORT))

    sock.listen(5)

    print("Сервер запущен")

    while True:
        conn, addr = sock.accept()

        data = conn.recv(1024)
        print(data.decode("utf-8"))

        with open("index.html", "rb") as html_file:
            answer = html_file.read()

        headers = ("HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            f"Content-Length: {len(answer)}\r\n"
            "Connection: close\r\n"
            "\r\n").encode("utf-8")

        conn.sendall(headers + answer)
        conn.close()
    ~~~
??? info "Страница для браузера · index.html"

    ~~~html
    <!DOCTYPE html>
    <html lang="ru">
    <head>
        <meta charset="UTF-8">
        <title>Лабораторная работа №1</title>
    </head>

    <body>
        <h1>Лабораторная работа №1</h1>

        <h2>Задание №3</h2>

        <p>
            Эта страница отправлена браузеру с помощью TCP-сокета.
        </p>

        <p>
            Выполнил: Зимин Михаил
        </p>
    </body>
    </html>
    ~~~

### Проверка

Сервер запущен из папки задания, где лежит index.html. При обращении к http://127.0.0.1:8080/ в терминале появилась первая строка запроса.

~~~text
Сервер запущен
GET / HTTP/1.1
~~~

Сервер вернул статус 200 OK. Текст из полученной HTML-страницы

~~~text
Лабораторная работа №1
Задание №3
Эта страница отправлена браузеру с помощью TCP-сокета.
Выполнил: Зимин Михаил
~~~

## Задание 4. Многопользовательский TCP-чат

Сервер принимает TCP-соединения и запускает отдельный поток для каждого клиента. Все участники используют один и тот же client.py, запущенный в отдельных терминалах. Клиент при подключении отправляет имя. Сервер хранит сокеты и имена участников в словаре clients.

Сервер дополняет полученное сообщение именем отправителя и рассылает остальным участникам. Блокировка clients_lock защищает словарь, пока потоки добавляют, удаляют или копируют список подключений. У клиента отдельный поток получает сообщения, пока основной поток ждёт ввода с клавиатуры. После команды /exit соединение закрывается, а остальным участникам приходит сообщение о выходе.

??? info "Сервер · server.py"

    ~~~python
    import socket
    import threading

    HOST = "127.0.0.1"
    PORT = 12003

    clients = {}
    clients_lock = threading.Lock()

    def broadcast(message, author_socket=None):
        data = message.encode("utf-8")

        with clients_lock:
            recipients = []
            for client in clients:
                if client != author_socket:
                    recipients.append(client)

        for client in recipients:
            try:
                client.sendall(data)
            except OSError:
                pass


    def handle_client(conn, addr):
        name = None

        try:
            name = conn.recv(1024).decode("utf-8")

            with clients_lock:
                clients[conn] = name

            print(f"{name} подключился: {addr}")

            broadcast(f"[!] {name} присоединился к чату", conn)

            while True:
                data = conn.recv(1024)

                if not data:
                    break

                message = data.decode("utf-8")

                if message == "/exit":
                    break

                full_message = f"{name}: {message}"

                print(full_message)
                broadcast(full_message, conn)

        except OSError:
            pass

        finally:
            with clients_lock:
                clients.pop(conn, None)

            conn.close()

            if name:
                print(f"{name} отключился")

                broadcast(f"[!] {name} покинул чат", conn)

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server_socket.bind((HOST, PORT))
    server_socket.listen()

    print(f"Сервер запущен на {HOST}:{PORT}")

    while True:
        conn, addr = server_socket.accept()

        client_thread = threading.Thread(target=handle_client, args=(conn, addr))

        client_thread.start()
    ~~~
??? info "Клиент · client.py"

    ~~~python
    import socket
    import threading

    SERVER_HOST = "127.0.0.1"
    SERVER_PORT = 12003

    def receive_messages():
        while True:
            try:
                data = client_socket.recv(1024)

                if not data:
                    break

                message = data.decode("utf-8")

                print(f"\n{message}")

            except OSError:
                break

    name = input("Введите имя: ")

    client_socket = socket.socket(socket.AF_INET,socket.SOCK_STREAM)

    client_socket.connect((SERVER_HOST, SERVER_PORT))

    client_socket.sendall(name.encode("utf-8"))

    print("Вы подключились к чату")
    print("Для выхода введите /exit")

    receive_thread = threading.Thread(target=receive_messages, daemon=True)

    receive_thread.start()

    while True:
        message = input()

        client_socket.sendall(message.encode("utf-8"))

        if message == "/exit":
            break

    client_socket.close()

    print("Вы вышли из чата")
    ~~~

### Проверка

Подключены два клиента. Михаил отправил «Привет», Анна ответила «Привет!» и ввела /exit. Ниже приведены фрагменты вывода обоих клиентов.

Терминал Михаила

~~~text
[!] Анна присоединился к чату

Анна: Привет!

[!] Анна покинул чат
~~~

Терминал Анны

~~~text
Михаил: Привет
Вы вышли из чата
~~~

## Задание 5. Журнал оценок

Сервер читает HTTP-запрос из TCP-сокета. В первой строке он определяет метод и адрес, затем читает заголовки до пустой строки. Для POST сервер по Content-Length узнаёт размер тела запроса и извлекает из него дисциплину и оценку.

Оценки хранятся в словаре self.grades. Ключ это название дисциплины, значение - список её оценок. При повторном вводе предмета новая оценка добавляется в его список. При GET сервер собирает HTML-страницу с формой и журналом.

| Метод | Путь | Результат |
| --- | --- | --- |
| GET | / | Возвращает форму и журнал |
| GET | /grades | Возвращает форму и все оценки по дисциплинам |
| POST | /grades | Принимает поля discipline и grade, добавляет оценку и возвращает обновлённую страницу |

Клиентом служит браузер. HTML формы находится в методе create_page(). Оценки хранятся в памяти до остановки сервера.

??? info "Сервер и HTML-форма · server.py"

    ~~~python
    import socket
    from html import escape
    from urllib.parse import parse_qs, urlparse

    class Request:
        def __init__(self, method, target, version, headers, body):
            self.method = method
            self.target = target
            self.version = version
            self.headers = headers
            self.body = body

            url = urlparse(target)

            self.path = url.path
            self.query = parse_qs(url.query)


    class Response:
        def __init__(self, status, reason, body):
            self.status = status
            self.reason = reason
            self.body = body


    class MyHTTPServer:
        def __init__(self, host, port, server_name):
            self.host = host
            self.port = port
            self.server_name = server_name

            self.grades = {}

        def serve_forever(self):
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            server_socket.bind((self.host, self.port))
            server_socket.listen(5)

            print(f"Сервер запущен: http://{self.host}:{self.port}")

            try:
                while True:
                    conn, addr = server_socket.accept()

                    print(f"Подключение от: {addr}")

                    self.serve_client(conn)

            finally:
                server_socket.close()

        def serve_client(self, conn):
            try:
                request = self.parse_request(conn)

                if request is None:
                    return

                response = self.handle_request(request)

                self.send_response(conn, response)

            finally:
                conn.close()

        def parse_request(self, conn):
            rfile = conn.makefile("rb")

            request_line = rfile.readline()

            if not request_line:
                return None

            request_line = request_line.decode("iso-8859-1").rstrip("\r\n")

            method, target, version = request_line.split()

            headers = self.parse_headers(rfile)

            body = ""

            if method == "POST":
                content_length = int(headers.get("Content-Length", 0))

                body = rfile.read(content_length).decode("utf-8")

            return Request(method, target, version, headers, body)

        def parse_headers(self, rfile):
            headers = {}

            while True:
                header_line = rfile.readline()

                if header_line in (b"\r\n", b"\n", b""):
                    break

                header_line = header_line.decode("iso-8859-1").rstrip("\r\n")

                name, value = header_line.split(":", 1)

                headers[name] = value.strip()

            return headers

        def handle_request(self, request):
            if request.method == "GET" and request.path in ("/", "/grades"):
                page = self.create_page()

                return Response(200, "OK", page)

            if request.method == "POST" and request.path == "/grades":
                form_data = parse_qs(request.body)

                discipline = form_data.get("discipline", [""])[0].strip()
                grade = form_data.get("grade", [""])[0].strip()

                if not discipline or not grade:
                    page = self.create_page("Заполните оба поля")

                    return Response(400, "Bad Request", page)

                if discipline not in self.grades:
                    self.grades[discipline] = []

                self.grades[discipline].append(grade)

                print(f"Добавлена оценка: {discipline} - {grade}")

                page = self.create_page("Оценка добавлена")

                return Response(200, "OK", page)

            page = self.create_page("Страница не найдена")

            return Response(404, "Not Found", page)

        def create_page(self, message=""):
            grades_html = ""

            for discipline in self.grades:
                discipline_grades = ", ".join(self.grades[discipline])

                grades_html += (
                    "<li>"
                    f"<b>{escape(discipline)}</b>: "
                    f"{escape(discipline_grades)}"
                    "</li>"
                )

            if not grades_html:
                grades_html = "<li>Оценок пока нет</li>"

            message_html = ""

            if message:
                message_html = f"<p>{escape(message)}</p>"

            return f"""
                        <!DOCTYPE html>
                        <html lang="ru">
                        <head>
                            <meta charset="UTF-8">
                            <title>Журнал оценок</title>
                        </head>

                        <body>
                            <h1>Журнал оценок</h1>

                            {message_html}

                            <form method="POST" action="/grades">
                                <label>
                                    Дисциплина:
                                    <input type="text" name="discipline" required>
                                </label>

                                <br><br>

                                <label>
                                    Оценка:
                                    <input type="text" name="grade" required>
                                </label>

                                <br><br>

                                <button type="submit">Добавить оценку</button>
                            </form>

                            <h2>Все оценки</h2>

                            <ul>
                                {grades_html}
                            </ul>
                        </body>
                        </html>
                    """

        def send_response(self, conn, response):
            body = response.body.encode("utf-8")

            status_line = f"HTTP/1.1 {response.status} {response.reason}\r\n"

            headers = (
                f"Server: {self.server_name}\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Connection: close\r\n"
                "\r\n"
            )

            conn.sendall(status_line.encode("iso-8859-1") + headers.encode("iso-8859-1") + body)


    if __name__ == "__main__":
        host = "127.0.0.1"
        port = 8081
        name = "MyHTTPServer"

        server = MyHTTPServer(host, port, name)

        try:
            server.serve_forever()

        except KeyboardInterrupt:
            print("\nСервер остановлен")
    ~~~

### Проверка

На http://127.0.0.1:8081/ первый GET вернул пустой журнал. Затем отправлены три POST-запроса. Терминал сервера показал, что три оценки добавлены.

~~~text
Сервер запущен: http://127.0.0.1:8081
Добавлена оценка: Математика - 5
Добавлена оценка: Физика - 3
Добавлена оценка: Математика - 4
~~~

Отдельный запрос GET /grades вернул страницу со списком. У математики одна строка с двумя оценками, у физики - своя строка.

~~~text
Математика: 5, 4
Физика: 3
~~~

## Вывод

В первой части работы проверен обмен сообщениями без соединения по UDP. В заданиях с TCP выполнены вычисления на сервере и обмен сообщениями между несколькими клиентами. В двух заданиях с HTTP сервер сначала вернул страницу из файла, а затем сам сформировал страницу со сгруппированными оценками на основе данных из POST-запросов.
