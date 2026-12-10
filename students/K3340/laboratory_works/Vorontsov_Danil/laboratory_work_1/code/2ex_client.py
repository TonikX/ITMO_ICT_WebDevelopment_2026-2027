import socket

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 8081

#создаем tcp-сокет
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

#подключаемся к серверу
client_socket.connect((SERVER_HOST, SERVER_PORT))
print(f'Подключено к серверу {SERVER_HOST}:{SERVER_PORT}')

a = input('Введите длину первого катета a: ').strip()
b = input('Введите длину второго катета b: ').strip()

#отправляем запрос на сервер
request = f'{a} {b}'
client_socket.sendall((request + '\n').encode('utf-8'))
print(f'отправлен запрос: "{request}"')

#получем ответ
with client_socket.makefile('r', encoding='utf-8') as replies:
    response = replies.readline().rstrip('\n')
print(f'Ответ от сервера: {response}')

#закрываем соединение
client_socket.close()
