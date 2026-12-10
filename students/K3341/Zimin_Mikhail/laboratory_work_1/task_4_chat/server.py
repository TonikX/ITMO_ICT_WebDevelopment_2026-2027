import socket
import threading

HOST = "127.0.0.1"
PORT = 12003

clients = {}
clients_lock = threading.Lock()

def broadcast(message, author_socket=None):
    data = message.encode("utf-8")

    with clients_lock:
        recipients = []
        for client in clients:
            if client != author_socket:
                recipients.append(client)

    for client in recipients:
        try:
            client.sendall(data)
        except OSError:
            pass


def handle_client(conn, addr):
    name = None

    try:
        name = conn.recv(1024).decode("utf-8")

        with clients_lock:
            clients[conn] = name

        print(f"{name} подключился: {addr}")

        broadcast(f"[!] {name} присоединился к чату", conn)

        while True:
            data = conn.recv(1024)

            if not data:
                break

            message = data.decode("utf-8")

            if message == "/exit":
                break

            full_message = f"{name}: {message}"

            print(full_message)
            broadcast(full_message, conn)

    except OSError:
        pass

    finally:
        with clients_lock:
            clients.pop(conn, None)

        conn.close()

        if name:
            print(f"{name} отключился")

            broadcast(f"[!] {name} покинул чат", conn)

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

server_socket.bind((HOST, PORT))
server_socket.listen()

print(f"Сервер запущен на {HOST}:{PORT}")

while True:
    conn, addr = server_socket.accept()

    client_thread = threading.Thread(target=handle_client, args=(conn, addr))

    client_thread.start()