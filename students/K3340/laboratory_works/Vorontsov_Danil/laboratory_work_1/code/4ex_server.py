import socket
import threading

HOST = '127.0.0.1'
PORT = 9095

clients = {}
clients_lock = threading.Lock()
broadcast_lock = threading.Lock()


def broadcast(message, sender):
    data = (message + '\n').encode('utf-8')
    with broadcast_lock:
        with clients_lock:
            recipients = [conn for conn in clients if conn is not sender]
        for conn in recipients:
            try:
                conn.sendall(data)
            except OSError:
                continue


def handle_client(conn):
    name = None
    try:
        with conn.makefile('r', encoding='utf-8') as messages:
            requested_name = messages.readline().strip()
            with clients_lock:
                if requested_name and requested_name not in clients.values():
                    name = requested_name
                    clients[conn] = name
            if name is None:
                conn.sendall('Имя пустое или уже используется.\n'.encode('utf-8'))
                return

            print(f'Пользователь {name} подключился')
            broadcast(f'[чат] {name} присоединился', sender=conn)

            for line in messages:
                text = line.rstrip('\r\n')
                if text == 'exit':
                    break
                if text:
                    broadcast(f'{name}: {text}', sender=conn)
    except (OSError, UnicodeError) as error:
        print(f'Соединение прервано: {error}')
    finally:
        if name is not None:
            with clients_lock:
                del clients[conn]
        conn.close()
        if name is not None:
            print(f'Пользователь {name} вышел')
            broadcast(f'[чат] {name} вышел', sender=conn)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PORT))
    server_socket.listen(10)
    print(f'Чат-сервер запущен на {HOST}:{PORT}')

    while True:
        conn, _ = server_socket.accept()
        threading.Thread(target=handle_client, args=(conn,), daemon=True).start()
