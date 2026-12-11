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
