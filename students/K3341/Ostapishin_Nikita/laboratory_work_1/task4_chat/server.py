import socket
import threading

clients = {}
lock = threading.Lock()


def broadcast(message, sender):
    with lock:
        for client in list(clients):
            if client != sender:
                try:
                    client.sendall((message + "\n").encode("utf-8"))
                except OSError:
                    pass


def handle_client(client):
    name = ""
    try:
        with client.makefile("r", encoding="utf-8") as stream:
            name = stream.readline().strip()
            with lock:
                if not name or name in clients.values():
                    client.sendall("Имя пустое или уже занято\n".encode("utf-8"))
                    return
                clients[client] = name
                client.sendall(
                    "Вы подключились. Для выхода введите /quit\n".encode("utf-8")
                )
            broadcast(f"{name} подключился", client)
            for line in stream:
                message = line.strip()
                if message == "/quit":
                    break
                if message:
                    broadcast(f"{name}: {message}", client)
    except OSError:
        pass
    finally:
        with lock:
            registered = clients.pop(client, None)
        client.close()
        if registered:
            broadcast(f"{name} вышел", client)


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("127.0.0.1", 9004))
server.listen()
print("Сервер чата запущен")

while True:
    client, address = server.accept()
    thread = threading.Thread(target=handle_client, args=(client,), daemon=True)
    thread.start()

