import socket
from threading import Lock, Thread

from tcp_lines import read_line, send_line

HOST = "127.0.0.1"
PORT = 9104
clients = {}
clients_lock = Lock()


class ChatClient:
    def __init__(self, connection, name):
        self.connection = connection
        self.name = name
        self.send_lock = Lock()

    def send(self, message):
        with self.send_lock:
            send_line(self.connection, message)


def broadcast(message, sender):
    with clients_lock:
        recipients = list(clients.values())
    for recipient in recipients:
        if recipient is sender:
            continue
        try:
            recipient.send(message)
        except OSError:
            try:
                recipient.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def handle_client(connection):
    joined_client = None
    with connection, connection.makefile("rb") as stream:
        try:
            name = read_line(stream)
            if name is None:
                return
            name = name.strip()
            if not name or len(name) > 24 or not name.isprintable():
                send_line(connection, "Ошибка: введи имя длиной от 1 до 24 видимых символов.")
                return

            key = name.casefold()
            with clients_lock:
                if key in clients:
                    send_line(connection, "Ошибка: это имя уже занято.")
                    return
                send_line(connection, f"Ты в чате, {name}. Для выхода введи /exit.")
                joined_client = ChatClient(connection, name)
                clients[key] = joined_client

            print(f"{name} вошёл в чат.")
            broadcast(f"* {name} вошёл в чат.", joined_client)
            while True:
                message = read_line(stream)
                if message is None or message.strip() == "/exit":
                    break
                if len(message) > 500 or not message.isprintable():
                    if message:
                        joined_client.send("Ошибка: сообщение должно содержать до 500 видимых символов.")
                    continue
                if message.strip():
                    print(f"{name}: {message}")
                    broadcast(f"{name}: {message}", joined_client)
        except (OSError, ValueError):
            pass
        finally:
            if joined_client is not None:
                with clients_lock:
                    del clients[key]
                print(f"{name} вышел из чата.")
                broadcast(f"* {name} вышел из чата.", joined_client)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen()
        print(f"TCP-чат запущен на {HOST}:{PORT}")
        while True:
            connection, _ = server.accept()
            Thread(target=handle_client, args=(connection,), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nЧат остановлен.")
