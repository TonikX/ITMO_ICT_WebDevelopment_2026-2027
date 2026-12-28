# ЛР1. Работа с сокетами

**Веселков Матвей · К3341 · ИТМО**

## Цель

Разобраться, как две программы обмениваются байтами через сокеты, и реализовать клиент и сервер без веб-фреймворка. Все программы работают на одном компьютере по адресу `127.0.0.1`. Порт определяет, к какому серверу подключится клиент.

## Запуск

Команды выполняются из папки `laboratory_work_1`. Сначала запускается сервер, затем в другом окне терминала запускается клиент. В заданиях 3 и 5 роль клиента выполняет браузер. Для остановки сервера используется Ctrl+C.

## 1. Приветствие по UDP

Клиент отправляет одну датаграмму на порт 9001. Метод `recvfrom()` возвращает сообщение и адрес отправителя. Сервер выводит сообщение и передаёт ответ по этому адресу с помощью `sendto()`. Устанавливать соединение не требуется. Если ответ потеряется, через пять секунд клиент сообщит об этом.

Пример в двух терминалах

```text
$ python3 task1/server.py
Hello, server

$ python3 task1/client.py
Hello, client
```

??? info "task1/server.py"

    ```python
    import socket


    def reply(server):
        data, address = server.recvfrom(1024)
        print(data.decode(errors="replace"))
        server.sendto(b"Hello, client", address)


    if __name__ == "__main__":
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(("127.0.0.1", 9001))
            while True:
                reply(server)
    ```

??? info "task1/client.py"

    ```python
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto(b"Hello, server", ("127.0.0.1", 9001))
        try:
            data, address = client.recvfrom(1024)
            print(data.decode())
        except socket.timeout:
            print("Нет ответа. Проверьте, запущен ли сервер.")
    ```

## 2. Площадь трапеции по TCP

Группа К3341, номер в журнале 3. По формуле `(3 - 1) % 4 + 1` получаем вариант 3.

Клиент считывает с клавиатуры основания `a`, `b` и высоту `h`. Через TCP-соединение на порту 9002 он передаёт серверу строку из трёх чисел. TCP передаёт поток байтов, поэтому конец запроса обозначается переводом строки. Метод `readline()` читает до этого разделителя, даже если запрос приходит частями.

Сервер преобразует значения в числа, проверяет, что они конечные и положительные, и вычисляет **S = (a + b) × h / 2**. Для оснований 4 и 6 и высоты 3 получается (4 + 6) × 3 / 2 = 15. Если не хватает числа, сервер возвращает сообщение об ошибке и продолжает принимать подключения.

Пример после запуска `python3 task2/server.py`

```text
$ python3 task2/client.py
Два основания и высота через пробел: 4 6 3
Площадь = 15
```

??? info "task2/server.py"

    ```python
    import math
    import socket


    def calculate(request):
        a, b, h = map(float, request.split())
        if not all(math.isfinite(x) and x > 0 for x in (a, b, h)):
            return "Длины должны быть положительными конечными числами"
        area = (a + b) * h / 2
        if not math.isfinite(area):
            return "Слишком большие числа"
        return f"Площадь = {area:g}"


    def handle(conn):
        with conn.makefile("rb") as stream:
            try:
                result = calculate(stream.readline(1024).decode())
            except ValueError:
                result = "Введите три числа"
            conn.sendall((result + "\n").encode())


    if __name__ == "__main__":
        with socket.create_server(("127.0.0.1", 9002)) as server:
            while True:
                conn, address = server.accept()
                with conn:
                    conn.settimeout(10)
                    try:
                        handle(conn)
                    except OSError:
                        continue
    ```

??? info "task2/client.py"

    ```python
    import socket

    values = input("Два основания и высота через пробел: ").replace(",", ".")
    with socket.create_connection(("127.0.0.1", 9002), timeout=5) as client:
        client.sendall((values + "\n").encode())
        with client.makefile("rb") as stream:
            print(stream.readline().decode().strip())
    ```

## 3. Статическая HTML-страница

Браузер открывает TCP-соединение и запрашивает страницу методом GET. Сервер читает файл `index.html` в байтах. Сначала он отправляет строку статуса и заголовки, затем пустую строку и содержимое файла. Длина в `Content-Length` равна числу байтов. Для русского текста в UTF-8 это число больше количества символов.

Пример после запуска `python3 task3/server.py`

```text
$ curl -s -i http://127.0.0.1:9003/ | head -n 6
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 846
Connection: close

<!doctype html>
```

??? info "task3/server.py"

    ```python
    import socket
    from pathlib import Path


    def handle(conn):
        with conn.makefile("rb") as stream:
            request = stream.readline(4096).split()
            if not request:
                return
            while stream.readline(8192) not in (b"\r\n", b"\n", b""):
                pass
        if request[:2] in ([b"GET", b"/"], [b"GET", b"/index.html"]):
            status = "200 OK"
            body = Path(__file__).with_name("index.html").read_bytes()
        else:
            status = "404 Not Found"
            body = b"Not found"
        header = (f"HTTP/1.1 {status}\r\n"
                  "Content-Type: text/html; charset=utf-8\r\n"
                  f"Content-Length: {len(body)}\r\n"
                  "Connection: close\r\n\r\n")
        conn.sendall(header.encode() + body)


    if __name__ == "__main__":
        with socket.create_server(("127.0.0.1", 9003)) as server:
            print("http://127.0.0.1:9003/")
            while True:
                conn, address = server.accept()
                with conn:
                    conn.settimeout(5)
                    try:
                        handle(conn)
                    except OSError:
                        continue
    ```

??? info "task3/index.html"

    ```html
    <!doctype html>
    <html lang="ru">
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>ЛР1 · HTTP</title>
    <style>
    body{font:18px/1.6 system-ui;background:#f2f6fa;color:#172944;margin:12vh auto;padding:24px;max-width:640px}
    code{color:#026952}h1{line-height:1.15}
    </style>
    <main>
    <code>ЛР 01 &nbsp; / &nbsp; HTTP 200 OK</code>
    <h1>Сервер отправил страницу</h1>
    <p>Браузер запросил <code>GET /</code>. Сервер прочитал файл
    <code>index.html</code> и передал его по TCP вместе с заголовками HTTP.</p>
    <p>Откройте вкладку «Сеть» в инструментах разработчика и обновите страницу, чтобы увидеть запрос и ответ.</p>
    </main>
    </html>
    ```

## 4. Многопользовательский чат

На порту 9004 сервер принимает соединения в цикле. Для каждого участника он запускает отдельный поток. Если один клиент молчит, другие продолжают общаться. Первая строка содержит имя. Сервер отклоняет занятое имя и сохраняет для каждого участника сокет и блокировку отправки.

Общая блокировка защищает словарь при изменениях и копировании списка адресатов. Отправка выполняется после освобождения общей блокировки. Сообщение получают все, кроме автора. При команде `/exit` или разрыве соединения блок `finally` удаляет участника. На клиенте отдельный поток принимает сообщения, пока пользователь набирает текст.

После запуска `python3 task4/server.py` три участника открывают один и тот же клиент в разных терминалах. Пример окна Ани

```text
$ python3 task4/client.py
Имя: Аня
Вы в чате. Для выхода введите /exit
Вход: Борис
Вход: Вера
Борис: Привет!
Выход: Вера
/exit
```

??? info "task4/server.py"

    ```python
    import socket
    import threading

    clients = {}
    lock = threading.Lock()


    def broadcast(message, sender):
        data = (message + "\n").encode()
        with lock:
            recipients = list(clients.items())
        for name, (conn, send_lock) in recipients:
            if name != sender:
                try:
                    with send_lock:
                        conn.sendall(data)
                except OSError:
                    continue


    def handle(conn):
        registered = False
        try:
            with conn, conn.makefile("rb") as stream:
                name = stream.readline(128).decode().strip()
                with lock:
                    if not name or len(name) > 24 or name in clients:
                        conn.sendall("Имя занято или некорректно\n".encode())
                        return
                    conn.sendall(b"OK\n")
                    clients[name] = (conn, threading.Lock())
                    registered = True
                broadcast(f"Вход: {name}", name)
                for line in stream:
                    text = line.decode().strip()
                    if text == "/exit":
                        break
                    if text:
                        broadcast(f"{name}: {text}", name)
        except (OSError, UnicodeError):
            pass
        finally:
            if registered:
                with lock:
                    del clients[name]
                broadcast(f"Выход: {name}", name)


    if __name__ == "__main__":
        with socket.create_server(("127.0.0.1", 9004)) as server:
            print("Чат запущен на порту 9004")
            while True:
                conn, address = server.accept()
                threading.Thread(target=handle, args=(conn,), daemon=True).start()
    ```

??? info "task4/client.py"

    ```python
    import socket
    import threading


    def receive(stream):
        try:
            for line in stream:
                print(line.decode().rstrip(), flush=True)
        except OSError:
            pass


    name = input("Имя: ").strip()
    with socket.create_connection(("127.0.0.1", 9004)) as client:
        with client.makefile("rb") as stream:
            client.sendall((name + "\n").encode())
            answer = stream.readline().decode().strip()
            if answer != "OK":
                raise SystemExit(answer or "Нет ответа")
            print("Вы в чате. Для выхода введите /exit")
            reader = threading.Thread(target=receive, args=(stream,))
            reader.start()
            try:
                while reader.is_alive():
                    text = input().strip()
                    client.sendall((text + "\n").encode())
                    if text == "/exit":
                        break
            except (EOFError, KeyboardInterrupt, OSError):
                pass
            finally:
                try:
                    client.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                reader.join()
    ```

## 5. Журнал оценок

| Метод | Путь | Результат |
|---|---|---|
| GET | `/` | Форма и таблица всех оценок |
| POST | `/` | Чтение полей `subject` и `grade`, сохранение и переход на GET |

Сервер читает строку запроса, затем заголовки до пустой строки. Для POST он считывает ровно столько байтов, сколько указано в `Content-Length`. Функция `parse_qs` разбирает данные формы. Пустое название или оценка вне диапазона 1–5 приводят к ответу 400.

Ключ словаря — дисциплина, значение — список оценок. После записи в `grades.json` сервер возвращает 303, поэтому обновление страницы не повторяет POST. При следующем запуске данные загружаются из файла. Перед вставкой названия в HTML функция `escape` экранирует специальные символы.

Пример для пустого журнала после запуска `python3 task5/server.py`

```bash
for grade in 5 4; do
  curl -s --data-urlencode "subject=Математика" -d "grade=$grade" http://127.0.0.1:9005/
done
curl -s http://127.0.0.1:9005/ | grep Математика
```

```html
<tbody><tr><td>Математика</td><td>5, 4</td></tr></tbody>
```

??? info "task5/server.py"

    ```python
    import json
    import socket
    from html import escape
    from pathlib import Path
    from urllib.parse import parse_qs

    file = Path(__file__).with_name("grades.json")
    template = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
    grades = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


    def page():
        rows = ""
        for subject, marks in grades.items():
            values = ", ".join(map(str, marks))
            rows += f"<tr><td>{escape(subject)}</td><td>{values}</td></tr>"
        return template.replace("<!--rows-->", rows or '<tr><td colspan="2">Пока нет оценок</td></tr>')


    def process(stream):
        method, path, version = stream.readline(4096).decode().split()
        headers = {}
        while True:
            line = stream.readline(8192)
            if line == b"\r\n":
                break
            key, value = line.decode("latin1").split(":", 1)
            headers[key.lower()] = value.strip()
        if path != "/":
            return "404 Not Found", "Страница не найдена"
        if method == "GET":
            return "200 OK", page()
        if method != "POST":
            return "405 Method Not Allowed", "Разрешены GET и POST"
        size = int(headers.get("content-length", "0"))
        if not 0 < size <= 8192:
            raise ValueError
        body = stream.read(size)
        if len(body) != size:
            raise ValueError
        form = parse_qs(body.decode(), errors="strict")
        subject = " ".join(form["subject"][0].split())
        mark = int(form["grade"][0])
        if not 1 <= len(subject) <= 80 or not 1 <= mark <= 5:
            raise ValueError
        subject = next((s for s in grades if s.casefold() == subject.casefold()), subject)
        updated = {**grades, subject: grades.get(subject, []) + [mark]}
        file.write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
        grades.update(updated)
        return "303 See Other", ""


    def handle(conn):
        with conn.makefile("rb") as stream:
            try:
                status, text = process(stream)
            except (ValueError, KeyError):
                status, text = "400 Bad Request", "Проверьте название предмета и оценку от 1 до 5"
            except OSError:
                status, text = "500 Internal Server Error", "Ошибка чтения или записи"
        body = text.encode()
        extra = {"303": "Location: /\r\n", "405": "Allow: GET, POST\r\n"}.get(status[:3], "")
        header = (f"HTTP/1.1 {status}\r\n{extra}"
                  "Content-Type: text/html; charset=utf-8\r\n"
                  f"Content-Length: {len(body)}\r\n"
                  "Connection: close\r\n\r\n")
        conn.sendall(header.encode() + body)


    if __name__ == "__main__":
        with socket.create_server(("127.0.0.1", 9005)) as server:
            print("http://127.0.0.1:9005/")
            while True:
                conn, address = server.accept()
                with conn:
                    conn.settimeout(5)
                    try:
                        handle(conn)
                    except OSError:
                        continue
    ```

??? info "task5/index.html"

    ```html
    <!doctype html>
    <html lang="ru">
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Журнал оценок</title>
    <style>
    body{font:17px/1.5 system-ui;color:#192f48;background:#f2f6fa;max-width:760px;margin:8vh auto;padding:20px}
    form,table{background:white;border-radius:14px;width:100%;box-sizing:border-box}
    form{display:flex;align-items:end;gap:14px;flex-wrap:wrap;padding:22px;margin-bottom:32px}
    label:first-child{flex:1;min-width:160px}
    input,select,button{display:block;font:inherit;width:100%;border:1px solid #acbac6;border-radius:8px;padding:10px;box-sizing:border-box;margin-top:6px}
    button{background:#076553;color:white;width:auto;border:0;padding:11px 22px;cursor:pointer}
    th,td{text-align:left;padding:14px 20px;overflow-wrap:anywhere}
    th{color:#076553;border-bottom:1px solid #dae2eb}
    td:last-child{font-weight:600}
    </style>
    <main>
    <h1>Журнал оценок</h1>
    <form method="post" action="/">
    <label>Дисциплина<input name="subject" required maxlength="80" placeholder="Например, математика"></label>
    <label>Оценка<select name="grade"><option>5</option><option>4</option><option>3</option><option>2</option><option>1</option></select></label>
    <button>Добавить</button>
    </form>
    <table>
    <thead><tr><th>Дисциплина</th><th>Оценки</th></tr></thead>
    <tbody><!--rows--></tbody>
    </table>
    </main>
    </html>
    ```

## Вывод

UDP сохраняет границы отдельных сообщений, но не гарантирует доставку. В TCP порядок байтов сохраняется, а границы сообщений задаёт приложение. В чате для этого используется перевод строки, в HTTP для тела запроса — длина в байтах. Один и тот же TCP-сокет позволяет передавать как строки чата, так и HTML, если обе стороны соблюдают выбранный формат.
