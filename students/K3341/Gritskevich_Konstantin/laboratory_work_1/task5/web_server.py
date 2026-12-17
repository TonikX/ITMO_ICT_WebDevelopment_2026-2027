import html
import json
import socket
import sys
import threading
import urllib.parse
from typing import Dict, List, Optional, Tuple

HOST = "127.0.0.1"
PORT = 9005


class MyHTTPServer:
    """
    HTTP-сервер на сокетах с ручным разбором протокола HTTP/1.1.
    Реализует обработку GET и POST запросов с группировкой оценок по дисциплинам.
    """

    def __init__(self, host: str = HOST, port: int = PORT, name: str = "MyHTTPServer"):
        self.host = host
        self.port = port
        self.name = name
        # Потокобезопасное хранилище: { "Название предмета": [оценка1, оценка2, ...] }
        self.journal_lock = threading.Lock()
        self.journal: Dict[str, List[int]] = {
            "Математика": [5, 4, 5],
            "Информатика": [5, 5],
            "Физика": [4, 5],
        }

    def serve_forever(self):
        """1. Запуск сервера на сокете, обработка входящих соединений."""
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        try:
            server_socket.bind((self.host, self.port))
            server_socket.listen(10)
            print(f"[{self.name}] Сервер запущен на http://{self.host}:{self.port}")
            print(f"[{self.name}] Откройте http://{self.host}:{self.port} в браузере (Ctrl+C для остановки)")

            while True:
                client_conn, client_addr = server_socket.accept()
                client_thread = threading.Thread(
                    target=self.serve_client,
                    args=(client_conn, client_addr),
                    daemon=True,
                )
                client_thread.start()
        except KeyboardInterrupt:
            print(f"\n[{self.name}] Сервер остановлен пользователем.")
        finally:
            server_socket.close()

    def serve_client(self, client_sock: socket.socket, client_addr: tuple):
        """2. Обработка клиентского подключения."""
        try:
            # Создаем файловую обертку вокруг сокета для построчного чтения
            client_file = client_sock.makefile("rb")

            # 3. Разбор строки запроса
            req_line_data = self.parse_request(client_file)
            if not req_line_data:
                return
            method, path, params, version = req_line_data

            # 4. Разбор заголовков
            headers = self.parse_headers(client_file)

            # Чтение тела запроса для POST (если есть Content-Length)
            body = b""
            content_length_str = headers.get("content-length")
            if content_length_str:
                try:
                    content_length = int(content_length_str)
                    body = client_file.read(content_length)
                except ValueError:
                    body = b""

            # 5. Обработка запроса
            status_code, reason, resp_headers, resp_body = self.handle_request(
                method, path, params, headers, body
            )

            # 6. Отправка ответа клиенту
            self.send_response(client_sock, status_code, reason, resp_headers, resp_body)

        except (ConnectionResetError, BrokenPipeError):
            pass
        except Exception as e:
            print(f"[{self.name}] Ошибка при обработке клиента {client_addr}: {e}")
        finally:
            try:
                client_sock.close()
            except OSError:
                pass

    def parse_request(
        self, client_file
    ) -> Optional[Tuple[str, str, Dict[str, List[str]], str]]:
        """
        3. Функция для обработки первой строки HTTP-запроса (request line).
        Разбивает строку на метод, полный URL и версию протокола.
        URL разбивается на путь (path) и параметры запроса (query params).
        """
        raw_line = client_file.readline()
        if not raw_line:
            return None

        line = raw_line.decode("utf-8", errors="replace").strip()
        if not line:
            return None

        parts = line.split()
        if len(parts) < 3:
            return None

        method = parts[0].upper()
        raw_url = parts[1]
        version = parts[2]

        parsed_url = urllib.parse.urlsplit(raw_url)
        path = parsed_url.path
        params = urllib.parse.parse_qs(parsed_url.query)

        return method, path, params, version

    def parse_headers(self, client_file) -> Dict[str, str]:
        """
        4. Функция для обработки headers.
        Читает построчно все заголовки до появления пустой строки.
        Возвращает словарь заголовков в нижнем регистре.
        """
        headers: Dict[str, str] = {}
        while True:
            line_bytes = client_file.readline()
            if not line_bytes or line_bytes in (b"\r\n", b"\n", b""):
                break

            line = line_bytes.decode("utf-8", errors="replace").strip()
            if ":" in line:
                key, val = line.split(":", 1)
                headers[key.strip().lower()] = val.strip()

        return headers

    def handle_request(
        self,
        method: str,
        path: str,
        params: dict,
        headers: dict,
        body: bytes,
    ) -> Tuple[int, str, Dict[str, str], bytes]:
        """
        5. Функция для обработки URL в соответствии с нужным методом.
        GET: возвращает HTML-страницу со списком оценок или JSON.
        POST: сохраняет присланную оценку по дисциплине и группирует по предмету.
        """
        # Маршрутизация GET
        if method == "GET":
            if path in ("/", "/grades", "/index.html"):
                html_page = self.render_html_page()
                body_bytes = html_page.encode("utf-8")
                resp_headers = {
                    "Content-Type": "text/html; charset=UTF-8",
                    "Content-Length": str(len(body_bytes)),
                }
                return 200, "OK", resp_headers, body_bytes

            if path == "/api/grades":
                with self.journal_lock:
                    data = dict(self.journal)
                json_bytes = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
                resp_headers = {
                    "Content-Type": "application/json; charset=UTF-8",
                    "Content-Length": str(len(json_bytes)),
                }
                return 200, "OK", resp_headers, json_bytes

            # 404 Not Found
            error_msg = f"<h1>404 Not Found</h1><p>Страница '{html.escape(path)}' не найдена.</p>"
            err_bytes = error_msg.encode("utf-8")
            return (
                404,
                "Not Found",
                {"Content-Type": "text/html; charset=UTF-8", "Content-Length": str(len(err_bytes))},
                err_bytes,
            )

        # Маршрутизация POST
        if method == "POST":
            if path in ("/", "/grades"):
                # Разбор параметров из тела (application/x-www-form-urlencoded или application/json)
                content_type = headers.get("content-type", "")
                subject, grade = None, None

                if "application/json" in content_type:
                    try:
                        data = json.loads(body.decode("utf-8"))
                        subject = data.get("subject") or data.get("discipline")
                        grade = data.get("grade")
                    except Exception:
                        pass
                else:
                    # По умолчанию разбираем форму urlencoded
                    decoded_body = body.decode("utf-8", errors="replace")
                    form_data = urllib.parse.parse_qs(decoded_body)
                    subject_list = form_data.get("subject") or form_data.get("discipline")
                    grade_list = form_data.get("grade")
                    subject = subject_list[0] if subject_list else None
                    grade = grade_list[0] if grade_list else None

                # Валидация данных
                if not subject or grade is None:
                    err = "<h1>400 Bad Request</h1><p>Необходимо указать предмет и оценку.</p>".encode("utf-8")
                    return 400, "Bad Request", {"Content-Type": "text/html; charset=UTF-8", "Content-Length": str(len(err))}, err

                subject = subject.strip()
                try:
                    grade_val = int(grade)
                except ValueError:
                    err = "<h1>400 Bad Request</h1><p>Оценка должна быть целым числом.</p>".encode("utf-8")
                    return 400, "Bad Request", {"Content-Type": "text/html; charset=UTF-8", "Content-Length": str(len(err))}, err

                # Сохранение с группировкой по предмету
                with self.journal_lock:
                    if subject in self.journal:
                        self.journal[subject].append(grade_val)
                    else:
                        self.journal[subject] = [grade_val]

                print(f"[{self.name}] Добавлена оценка: предмет='{subject}', оценка={grade_val}. Все оценки: {self.journal[subject]}")

                # Post/Redirect/Get паттерн: редирект 303 See Other на главную страницу
                redirect_body = b"Redirecting..."
                resp_headers = {
                    "Location": "/",
                    "Content-Type": "text/plain",
                    "Content-Length": str(len(redirect_body)),
                }
                return 303, "See Other", resp_headers, redirect_body

            # Неизвестный POST эндпоинт
            return 404, "Not Found", {"Content-Length": "0"}, b""

        # Неподдерживаемый HTTP метод
        return 405, "Method Not Allowed", {"Content-Length": "0"}, b""

    def send_response(
        self,
        client_sock: socket.socket,
        status_code: int,
        reason: str,
        headers: Dict[str, str],
        body: bytes,
    ):
        """
        6. Функция для отправки ответа.
        Записывает status line HTTP/1.1 <status_code> <reason>,
        построчно заголовки, пустую строку и тело ответа.
        """
        # Базовые обязательные заголовки
        default_headers = {
            "Server": self.name,
            "Connection": "close",
        }
        all_headers = {**default_headers, **headers}

        status_line = f"HTTP/1.1 {status_code} {reason}\r\n"
        headers_lines = "".join(f"{k}: {v}\r\n" for k, v in all_headers.items())
        head = (status_line + headers_lines + "\r\n").encode("utf-8")

        client_sock.sendall(head + body)

    def render_html_page(self) -> str:
        """Формирование HTML-страницы с формой добавления и журналом оценок."""
        with self.journal_lock:
            rows = []
            for subj, grades in sorted(self.journal.items()):
                grades_str = ", ".join(str(g) for g in grades)
                avg = sum(grades) / len(grades) if grades else 0.0
                rows.append(
                    f"<tr>"
                    f"  <td class='font-bold'>{html.escape(subj)}</td>"
                    f"  <td><span class='grades-list'>{html.escape(grades_str)}</span></td>"
                    f"  <td><span class='badge-count'>{len(grades)}</span></td>"
                    f"  <td><span class='badge-avg'>{avg:.2f}</span></td>"
                    f"</tr>"
                )

        table_rows_html = "\n".join(rows) if rows else "<tr><td colspan='4' class='text-center'>Журнал пока пуст</td></tr>"

        return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Журнал оценок по дисциплинам</title>
    <style>
        :root {{
            --bg: #0f172a;
            --card-bg: #1e293b;
            --primary: #6366f1;
            --primary-hover: #4f46e5;
            --text: #f8fafc;
            --text-muted: #94a3b8;
            --border: #334155;
            --success: #10b981;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg);
            color: var(--text);
            line-height: 1.6;
            padding: 2rem 1rem;
        }}
        .container {{ max-width: 900px; margin: 0 auto; }}
        header {{
            text-align: center;
            margin-bottom: 2rem;
            padding: 1.5rem;
            background: linear-gradient(135deg, #1e1b4b 0%, var(--card-bg) 100%);
            border-radius: 12px;
            border: 1px solid var(--border);
        }}
        h1 {{ font-size: 1.8rem; margin-bottom: 0.5rem; }}
        .card {{
            background-color: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.2);
        }}
        h2 {{ font-size: 1.3rem; margin-bottom: 1rem; color: #e2e8f0; }}
        form {{
            display: grid;
            grid-template-columns: 2fr 1fr 1fr;
            gap: 1rem;
            align-items: end;
        }}
        @media (max-width: 650px) {{
            form {{ grid-template-columns: 1fr; }}
        }}
        label {{ display: block; margin-bottom: 0.35rem; font-size: 0.85rem; color: var(--text-muted); }}
        input, select, button {{
            width: 100%;
            padding: 0.65rem 0.85rem;
            border-radius: 8px;
            border: 1px solid var(--border);
            background: #0f172a;
            color: var(--text);
            font-size: 0.95rem;
        }}
        input:focus, select:focus {{
            outline: 2px solid var(--primary);
            border-color: transparent;
        }}
        button {{
            background-color: var(--primary);
            color: white;
            font-weight: 600;
            border: none;
            cursor: pointer;
            transition: background 0.15s ease;
        }}
        button:hover {{ background-color: var(--primary-hover); }}
        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }}
        th, td {{
            padding: 0.85rem 1rem;
            border-bottom: 1px solid var(--border);
        }}
        th {{
            color: var(--text-muted);
            font-weight: 600;
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        tr:hover td {{ background: rgba(255,255,255,0.02); }}
        .font-bold {{ font-weight: 600; color: #fff; }}
        .grades-list {{
            background: rgba(99, 102, 241, 0.15);
            color: #a5b4fc;
            padding: 0.2rem 0.5rem;
            border-radius: 4px;
            font-family: monospace;
            font-size: 0.95rem;
        }}
        .badge-count {{
            display: inline-block;
            background: #334155;
            padding: 0.15rem 0.5rem;
            border-radius: 9999px;
            font-size: 0.8rem;
        }}
        .badge-avg {{
            font-weight: bold;
            color: var(--success);
        }}
        .text-center {{ text-align: center; color: var(--text-muted); padding: 2rem; }}
        footer {{
            text-align: center;
            color: var(--text-muted);
            font-size: 0.85rem;
            margin-top: 2rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Учебный журнал оценок</h1>
            <p style="color: var(--text-muted); font-size: 0.95rem;">Простой HTTP-сервер на сокетах (GET / POST)</p>
        </header>

        <div class="card">
            <h2>Добавить новую оценку</h2>
            <form method="POST" action="/grades">
                <div>
                    <label for="subject">Название дисциплины:</label>
                    <input type="text" id="subject" name="subject" placeholder="Например, Веб-программирование" required>
                </div>
                <div>
                    <label for="grade">Оценка:</label>
                    <select id="grade" name="grade" required>
                        <option value="5">5 (Отлично)</option>
                        <option value="4">4 (Хорошо)</option>
                        <option value="3">3 (Удовлетворительно)</option>
                        <option value="2">2 (Неудовлетворительно)</option>
                    </select>
                </div>
                <div>
                    <button type="submit">Добавить в журнал</button>
                </div>
            </form>
        </div>

        <div class="card">
            <h2>Журнал успеваемости (сгруппировано по дисциплинам)</h2>
            <table>
                <thead>
                    <tr>
                        <th>Дисциплина</th>
                        <th>Все оценки</th>
                        <th>Кол-во</th>
                        <th>Средний балл</th>
                    </tr>
                </thead>
                <tbody>
{table_rows_html}
                </tbody>
            </table>
        </div>

        <footer>
            <p>ITMO ICT Web Development &bull; Лабораторная работа №1 (Задание 5)</p>
        </footer>
    </div>
</body>
</html>"""


if __name__ == "__main__":
    host_arg = sys.argv[1] if len(sys.argv) > 1 else HOST
    port_arg = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
    serv = MyHTTPServer(host_arg, port_arg)
    serv.serve_forever()
