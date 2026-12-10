import socket
import math

HOST = '127.0.0.1'
PORT = 8081

#создание tcp-токена
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

#разрешаем повторное использование адреса
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

server_socket.bind((HOST, PORT))
server_socket.listen(1)
print(f'TCP-сервер запущен на {HOST}:{PORT}...')

while True:
    #принимаем соединение
    client_connection, client_address = server_socket.accept()
    print(f'Подключение от {client_address}')

    try:
        #получаем данные от клиента
        client_connection.settimeout(5)
        with client_connection.makefile('r', encoding='utf-8', errors='replace') as requests:
            request = requests.readline(1024).strip()
        print(f'Получен запрос: "{request}"')

        parts = request.split()
        if len(parts) != 2:
            response = 'ошибка: нужно передать два числа через пробел'
        else:
            try:
                a = float(parts[0])
                b = float(parts[1])
                if not (math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0):
                    response = 'ошибка: длины катетов должны быть конечными и положительными'
                else:
                    c = math.hypot(a, b)
                    response = f'гипотенуза c = {c:.6f}' if math.isfinite(c) else 'ошибка: результат вне диапазона'
            except ValueError:
                response = 'ошибка: параметры должны быть числами'

        print(f'Ответ: {response}')

        #отправляем ответ
        client_connection.sendall((response + '\n').encode('utf-8'))

    except OSError as error:
        print(f'Ошибка соединения: {error}')
    finally:
        #закрываем соединение
        client_connection.close()
