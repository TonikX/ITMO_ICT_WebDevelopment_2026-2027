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