import socket
import threading

HOST = "0.0.0.0"
PORT = 5004
clients = {}                      
clients_lock = threading.Lock()

def broadcast(message, sender=None):
    data = (message + "\n").encode("utf-8")
    with clients_lock:
        recipients = [sock for sock in clients if sock is not sender]
    disconnected = []
    for sock in recipients:
        try:
            sock.sendall(data)
        except OSError:
            disconnected.append(sock)
    for sock in disconnected:
        remove_client(sock)

def remove_client(conn):
    with clients_lock:
        username = clients.pop(conn, None)
    if username:
        try:
            conn.close()
        except OSError:
            pass
        broadcast(f"*** {username} покинул(а) чат ***")

def handle_client(conn, address):
    file = conn.makefile("r", encoding="utf-8", newline="\n")
    try:
        conn.sendall("Введите имя: ".encode("utf-8"))
        username = file.readline().strip()
        if not username:
            username = f"{address[0]}:{address[1]}"
        with clients_lock:
            clients[conn] = username
        conn.sendall("Вы подключены. Для выхода введите /quit.\n".encode("utf-8"))
        broadcast(f"*** {username} присоединился(ась) к чату ***", sender=conn)

        for line in file:
            message = line.rstrip("\r\n")
            if message == "/quit":
                break
            if message:
                print(f"{username}: {message}")
                broadcast(f"{username}: {message}", sender=conn)
    except (ConnectionError, OSError):
        pass
    finally:
        try:
            file.close()
        except OSError:
            pass
        remove_client(conn)

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"Чат-сервер запущен на {HOST}:{PORT}")
        while True:
            conn, address = server.accept()
            threading.Thread(target=handle_client, args=(conn, address), daemon=True).start()

if __name__ == "__main__":
    main()
