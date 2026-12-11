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
