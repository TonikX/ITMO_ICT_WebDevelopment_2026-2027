import socket
from html import escape
from urllib.parse import parse_qs

HOST = '127.0.0.1'
PORT = 8085

journal = {}

#читаем HTTP-запрос целиком и метод возвращает (метод, путь, тело)
def read_request(conn):
    data = b''
    while b'\r\n\r\n' not in data:
        chunk = conn.recv(1024)
        if not chunk:
            return None
        data += chunk
        if len(data) > 16384:
            raise ValueError('Слишком длинные заголовки')

    headers_part, _, body = data.partition(b'\r\n\r\n')
    lines = headers_part.decode('utf-8').split('\r\n')

    method, path, _ = lines[0].split(' ', 2)

    #ищем Content-Length среди заголовков
    content_length = 0
    for line in lines[1:]:
        if line.lower().startswith('content-length:'):
            content_length = int(line.split(':', 1)[1].strip())
    if not 0 <= content_length <= 16384:
        raise ValueError('Недопустимый размер запроса')

    #дочитываем тело, если оно ещё не пришло полностью
    while len(body) < content_length:
        chunk = conn.recv(min(1024, content_length - len(body)))
        if not chunk:
            raise ValueError('Неполное тело запроса')
        body += chunk

    return method, path, body[:content_length].decode('utf-8')

#HTML-страница со списком дисциплин, оценок и форм
def render_page():
    rows = ''
    if not journal:
        rows = '<tr><td colspan="2"><em>Журнал пуст</em></td></tr>'
    else:
        for subject, grades in journal.items():
            grades_str = ', '.join(str(g) for g in grades)
            rows += f'<tr><td>{escape(subject)}</td><td>{grades_str}</td></tr>'

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Журнал оценок</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 640px;
                margin: 40px auto; padding: 0 20px; }}
        table {{ border-collapse: collapse; width: 100%; margin-bottom: 30px; }}
        th, td {{ border: 1px solid #ccc; padding: 8px 12px; text-align: left; }}
        th {{ background: #f0f4f8; }}
        input, button {{ padding: 6px 10px; margin: 4px 0; }}
    </style>
</head>
<body>
    <h1>Журнал оценок</h1>
    <table>
        <tr><th>Дисциплина</th><th>Оценки</th></tr>
        {rows}
    </table>

    <h2>Добавить оценку</h2>
    <form method="POST" action="/add">
        <label>Дисциплина: <input type="text" name="subject" required></label><br>
        <label>Оценка: <input type="number" name="grade" min="1" max="5" required></label><br>
        <button type="submit">Добавить</button>
    </form>
</body>
</html>"""

#отправляем HTTP-ответ клиенту
def send_response(conn, status, body, content_type='text/html; charset=UTF-8'):
    body_bytes = body.encode('utf-8')
    response = (
        f'HTTP/1.1 {status}\r\n'
        f'Content-Type: {content_type}\r\n'
        f'Content-Length: {len(body_bytes)}\r\n'
        'Connection: close\r\n'
        '\r\n'
    ).encode('utf-8') + body_bytes
    conn.sendall(response)


server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(5)
print(f'Сервер журнала запущен на http://{HOST}:{PORT}')

while True:
    conn, addr = server_socket.accept()
    try:
        conn.settimeout(5)
        try:
            request = read_request(conn)
        except ValueError:
            send_response(conn, '400 Bad Request', '<h1>Некорректный запрос</h1>')
            continue
        if request is None:
            continue

        method, path, body = request
        print(f'{method} {path}')

        if method == 'GET' and path == '/':
            send_response(conn, '200 OK', render_page())

        elif method == 'POST' and path == '/add':
            #пропарсим тело формы
            params = parse_qs(body)
            subject = params.get('subject', [''])[0].strip()
            grade_str = params.get('grade', [''])[0].strip()

            if not subject or grade_str not in {'1', '2', '3', '4', '5'}:
                send_response(conn, '400 Bad Request', '<h1>Укажите дисциплину и оценку от 1 до 5</h1>')
                continue
            journal.setdefault(subject, []).append(int(grade_str))
            print(f'Добавлено: {subject} -> {grade_str}')

            #а после POST редиректим на главную страницу
            conn.sendall(
                b'HTTP/1.1 303 See Other\r\n'
                b'Location: /\r\n'
                b'Content-Length: 0\r\n'
                b'Connection: close\r\n'
                b'\r\n'
            )

        else:
            send_response(conn, '404 Not Found', '<h1>404 Not Found</h1>')

    except OSError as error:
        print(f'Ошибка соединения: {error}')
    finally:
        conn.close()
