"""Задание 4: многопользовательский TCP-чат с потоками."""
import json
import os
import socket
import threading

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5004'))
MAX_LINE = 16384
clients = {}  # имя в нижнем регистре -> ClientSession
clients_lock = threading.Lock()


class ClientSession:
    def __init__(self, connection, name):
        self.connection = connection
        self.name = name
        self.send_lock = threading.Lock()

    def send(self, data):
        payload = (json.dumps(data, ensure_ascii=False) + '\n').encode('utf-8')
        with self.send_lock:
            self.connection.sendall(payload)


def broadcast(data, exclude=None):
    with clients_lock:
        recipients = list(clients.values())
    for recipient in recipients:
        if recipient is exclude:
            continue
        try:
            recipient.send(data)
        except OSError:
            # Клиентский поток удалит оборванное соединение.
            pass


def handle_client(connection, address):
    session = None
    print(f'Новое подключение: {address}')
    with connection:
        connection.settimeout(120)
        try:
            with connection.makefile('rb') as reader:
                join_line = reader.readline(MAX_LINE + 1)
                if not join_line or len(join_line) > MAX_LINE or not join_line.endswith(b'\n'):
                    return
                join_data = json.loads(join_line.decode('utf-8'))
                if not isinstance(join_data, dict) or join_data.get('type') != 'join':
                    return
                name = join_data.get('name')
                if not isinstance(name, str) or not 1 <= len(name.strip()) <= 24:
                    return
                name = name.strip()
                if any(char in name for char in '\r\n\t'):
                    return

                session = ClientSession(connection, name)
                with clients_lock:
                    if name.casefold() in clients:
                        session.send({'type': 'error', 'text': 'Имя уже занято'})
                        session = None
                        return
                    others = [client.name for client in clients.values()]
                    clients[name.casefold()] = session

                session.send({'type': 'system', 'text': 'Вы вошли в чат. Участники: ' +
                              (', '.join(others) if others else 'пока никого нет')})
                broadcast({'type': 'system', 'text': f'{name} вошел в чат'}, exclude=session)
                print(f'{name} подключился')

                while True:
                    line = reader.readline(MAX_LINE + 1)
                    if not line:
                        break
                    if len(line) > MAX_LINE or not line.endswith(b'\n'):
                        session.send({'type': 'error', 'text': 'Слишком длинное сообщение'})
                        break
                    request = json.loads(line.decode('utf-8'))
                    if not isinstance(request, dict):
                        continue
                    if request.get('type') == 'exit':
                        break
                    if request.get('type') != 'chat':
                        continue
                    message = request.get('text')
                    if not isinstance(message, str) or not message.strip():
                        continue
                    if len(message) > 500:
                        session.send({'type': 'error', 'text': 'Максимум 500 символов'})
                        continue
                    print(f'{name}: {message}')
                    broadcast({'type': 'chat', 'name': name, 'text': message}, exclude=session)
        except (OSError, ValueError, UnicodeError, json.JSONDecodeError) as error:
            print(f'Клиент {address} отключен: {error}')
        finally:
            if session is not None:
                with clients_lock:
                    if clients.get(session.name.casefold()) is session:
                        del clients[session.name.casefold()]
                broadcast({'type': 'system', 'text': f'{session.name} вышел из чата'})
                print(f'{session.name} вышел')


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f'Чат-сервер запущен на {HOST}:{PORT}')
        while True:
            connection, address = server.accept()
            threading.Thread(target=handle_client, args=(connection, address), daemon=True).start()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nЧат-сервер остановлен')
