import socket
import threading

HOST = "127.0.0.1"
PORT = 9004

clients = {}  # сокет -> никнейм
lock = threading.Lock()  # защищает словарь от одновременного доступа потоков


def broadcast(message, sender=None):
    """Отправляет сообщение всем клиентам, кроме отправителя."""
    with lock:
        for conn in list(clients):
            if conn is not sender:
                try:
                    conn.sendall(message.encode("utf-8"))
                except OSError:
                    pass


def handle_client(conn, addr):
    try:
        conn.sendall("Введите ваш ник: ".encode("utf-8"))
        nickname = conn.recv(1024).decode("utf-8").strip() or f"{addr[0]}:{addr[1]}"
        with lock:
            clients[conn] = nickname
        print(f"[ЧАТ] {nickname} подключился ({addr})")
        broadcast(f"*** {nickname} вошёл в чат ***\n", sender=conn)
        conn.sendall("Добро пожаловать! Введите /quit, чтобы выйти.\n".encode("utf-8"))

        while True:
            data = conn.recv(1024)
            if not data:
                break
            text = data.decode("utf-8").strip()
            if text == "/quit":
                break
            if text:
                broadcast(f"[{nickname}] {text}\n", sender=conn)
    except OSError:
        pass
    finally:
        with lock:
            nickname = clients.pop(conn, None)
        conn.close()
        if nickname:
            print(f"[ЧАТ] {nickname} отключился")
            broadcast(f"*** {nickname} покинул чат ***\n")


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[ЧАТ] Сервер слушает {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        # отдельный поток для каждого клиента
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()
