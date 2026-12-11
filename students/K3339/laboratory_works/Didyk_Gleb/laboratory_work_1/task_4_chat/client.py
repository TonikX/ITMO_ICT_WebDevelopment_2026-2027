"""Задание 4: запустите этот же файл в нескольких терминалах."""
import json
import os
import socket
import threading

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5004'))


def send_message(connection, message):
    connection.sendall((json.dumps(message, ensure_ascii=False) + '\n').encode('utf-8'))


def receive_messages(connection, stopped):
    try:
        with connection.makefile('rb') as reader:
            while not stopped.is_set():
                line = reader.readline(16385)
                if not line:
                    break
                data = json.loads(line.decode('utf-8'))
                if data.get('type') == 'chat':
                    print(f'\n[{data.get("name", "?")}]: {data.get("text", "")}')
                else:
                    print(f'\n[Система]: {data.get("text", "")}')
                if data.get('type') == 'error':
                    break
    except (OSError, ValueError, UnicodeError):
        pass
    finally:
        if not stopped.is_set():
            print('\n[Система]: соединение с сервером завершено')
        stopped.set()


def main():
    name = input('Ваше имя в чате: ').strip()
    if not name or len(name) > 24 or any(char in name for char in '\r\n\t'):
        print('Имя должно содержать от 1 до 24 символов без переводов строки')
        return
    try:
        with socket.create_connection((HOST, PORT), timeout=5) as connection:
            connection.settimeout(None)
            stopped = threading.Event()
            send_message(connection, {'type': 'join', 'name': name})
            receiver = threading.Thread(target=receive_messages,
                                        args=(connection, stopped), daemon=True)
            receiver.start()
            print('Введите текст и нажмите Enter. Для выхода — /exit')
            try:
                while not stopped.is_set():
                    message = input()
                    if message.strip().lower() == '/exit':
                        break
                    if message.strip():
                        send_message(connection, {'type': 'chat', 'text': message})
            except (EOFError, KeyboardInterrupt):
                pass
            try:
                send_message(connection, {'type': 'exit'})
                connection.shutdown(socket.SHUT_WR)
            except OSError:
                pass
            stopped.set()
    except OSError as error:
        print('Не удалось подключиться:', error)
    print('Вы вышли из чата')


if __name__ == '__main__':
    main()
