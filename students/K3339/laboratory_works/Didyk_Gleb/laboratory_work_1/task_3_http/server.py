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
