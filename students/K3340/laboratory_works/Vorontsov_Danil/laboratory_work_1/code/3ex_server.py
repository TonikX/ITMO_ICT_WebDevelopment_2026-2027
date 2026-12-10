import socket
from pathlib import Path

HOST = '127.0.0.1'
PORT = 8082
INDEX_FILE = Path(__file__).with_name('index.html')

#читаем содержимое файла и кодируем его
with open(INDEX_FILE, 'rb') as f:
    html_content = f.read()

#длина тела в байтах
content_length = len(html_content)

#создаем tcp-сокет
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(5)

print(f'HTTP-сервер запущен на http://{HOST}:{PORT}')
print(f'Отдаётся файл {INDEX_FILE} ({content_length} байт)')

while True:
    #принимаем соединение от клиента
    client_connection, client_address = server_socket.accept()
    print(f'Подключение от {client_address}')

    try:
        #читаем HTTP-запрос
        request = client_connection.recv(1024).decode('utf-8', errors='replace')

        #первая строка запроса
        first_line = request.split('\r\n', 1)[0] if request else ''
        print(f'Запрос: {first_line}')

        #формируем HTTP-ответ
        headers = (
            'HTTP/1.1 200 OK\r\n'
            'Content-Type: text/html; charset=UTF-8\r\n'
            f'Content-Length: {content_length}\r\n'
            'Connection: close\r\n'
            '\r\n'
        )

        #отправляем заголовки + тело одним вызовом
        client_connection.sendall(headers.encode('utf-8') + html_content)

    except Exception as e:
        print(f'ошибка при обработке запроса: {e}')

    finally:
        #закрываем соединение с клиентом
        client_connection.close()
