import socket
import threading

HOST = "127.0.0.1"
PORT = 8080

clients = {}
lock = threading.Lock()


def broadcast(message, sender):
    with lock:
        for client in clients:
            if client != sender:
                try:
                    client.sendall(f"{message}\n".encode())
                except OSError:
                    pass


def handle_client(conn, address):
    name = None

    try:
        with conn.makefile("r", encoding="utf-8") as reader:
            nickname = reader.readline().strip()

            if not nickname:
                return

            name = f"{nickname}#{address[1]}"

            with lock:
                clients[conn] = name

            print(f"{name} joined the chat")
            broadcast(f"{name} joined the chat", conn)

            for line in reader:
                message = line.rstrip("\n")

                if message == "/exit":
                    break

                print(f"{name}: {message}")
                broadcast(f"{name}: {message}", conn)

    except OSError:
        pass

    finally:
        if name is not None:
            with lock:
                clients.pop(conn, None)

            print(f"{name} left the chat")
            broadcast(f"{name} left the chat", conn)

        conn.close()


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print("Chat server is running")

    while True:
        conn, address = server.accept()

        thread = threading.Thread(
            target=handle_client,
            args=(conn, address),
            daemon=True
        )
        thread.start()