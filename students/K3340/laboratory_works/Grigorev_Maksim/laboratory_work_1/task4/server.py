import socket
import threading

users = {}
lock = threading.Lock()
send_lock = threading.Lock()


def broadcast(text, sender):
    with lock:
        clients = list(users.values())
    for client in clients:
        if client != sender:
            try:
                with send_lock:
                    client.sendall((text + "\n").encode())
            except OSError:
                continue


def handle(conn):
    with conn, conn.makefile("r", encoding="utf-8") as stream:
        name = stream.readline().strip()
        with lock:
            if not name or name in users:
                conn.sendall("Ошибка: имя пустое или уже занято\n".encode())
                return
            conn.sendall(f"Вы вошли как {name}\n".encode())
            users[name] = conn

        try:
            broadcast(f"{name} входит в чат", conn)
            for line in stream:
                message = line.strip()
                if message == "/exit":
                    break
                broadcast(f"{name}: {message}", conn)
        finally:
            with lock:
                del users[name]
            broadcast(f"{name} выходит из чата", conn)


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(("127.0.0.1", 5004))
    server.listen()
    print("Чат на порту 5004")
    while True:
        conn, address = server.accept()
        threading.Thread(target=handle, args=(conn,), daemon=True).start()
