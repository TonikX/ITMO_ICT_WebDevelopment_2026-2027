import socket
import threading

clients = {}
lock = threading.Lock()


def broadcast(message, sender):
    data = (message + "\n").encode()
    with lock:
        recipients = list(clients.items())
    for name, (conn, send_lock) in recipients:
        if name != sender:
            try:
                with send_lock:
                    conn.sendall(data)
            except OSError:
                continue


def handle(conn):
    registered = False
    try:
        with conn, conn.makefile("rb") as stream:
            name = stream.readline(128).decode().strip()
            with lock:
                if not name or len(name) > 24 or name in clients:
                    conn.sendall("Имя занято или некорректно\n".encode())
                    return
                conn.sendall(b"OK\n")
                clients[name] = (conn, threading.Lock())
                registered = True
            broadcast(f"Вход: {name}", name)
            for line in stream:
                text = line.decode().strip()
                if text == "/exit":
                    break
                if text:
                    broadcast(f"{name}: {text}", name)
    except (OSError, UnicodeError):
        pass
    finally:
        if registered:
            with lock:
                del clients[name]
            broadcast(f"Выход: {name}", name)


if __name__ == "__main__":
    with socket.create_server(("127.0.0.1", 9004)) as server:
        print("Чат запущен на порту 9004")
        while True:
            conn, address = server.accept()
            threading.Thread(target=handle, args=(conn,), daemon=True).start()
