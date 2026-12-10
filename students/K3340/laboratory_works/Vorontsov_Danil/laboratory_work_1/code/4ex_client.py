import socket
import threading

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 9095


def receive(sock):
    try:
        with sock.makefile('r', encoding='utf-8') as messages:
            for line in messages:
                print(line, end='')
    except OSError:
        pass
    print('Соединение с чатом закрыто.')


name = input('Введите имя: ').strip()
if not name:
    raise SystemExit('Имя не должно быть пустым.')

with socket.create_connection((SERVER_HOST, SERVER_PORT)) as sock:
    sock.sendall((name + '\n').encode('utf-8'))
    receiver = threading.Thread(target=receive, args=(sock,), daemon=True)
    receiver.start()
    print('Введите сообщение. Для выхода введите exit.')

    try:
        while receiver.is_alive():
            text = input()
            sock.sendall((text + '\n').encode('utf-8'))
            if text == 'exit':
                break
    except (EOFError, KeyboardInterrupt, OSError):
        pass
    finally:
        try:
            sock.shutdown(socket.SHUT_WR)
        except OSError:
            pass
        receiver.join(timeout=2)
