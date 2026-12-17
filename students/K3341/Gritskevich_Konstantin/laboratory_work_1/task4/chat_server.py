import socket
import sys
import threading
from typing import Dict

HOST = "127.0.0.1"
PORT = 9004
BUFFER_SIZE = 2048

# Потокобезопасное хранилище активных клиентов: socket -> nickname
# Используем RLock (re-entrant lock), чтобы исключить дедлок при вызове broadcast из критической секции
clients_lock = threading.RLock()
clients: Dict[socket.socket, str] = {}


def broadcast(message: str, sender_socket: socket.socket = None):
    """
    Рассылка сообщения всем подключенным клиентам, кроме sender_socket.
    Если sender_socket is None, сообщение отправляется вообще всем (системное оповещение).
    """
    with clients_lock:
        to_remove = []
        for client_sock, nickname in clients.items():
            if client_sock != sender_socket:
                try:
                    client_sock.sendall((message + "\n").encode("utf-8"))
                except (BrokenPipeError, ConnectionResetError, OSError):
                    to_remove.append(client_sock)

        # Удаление отключившихся клиентов
        for broken_sock in to_remove:
            broken_nick = clients.pop(broken_sock, "Неизвестный")
            try:
                broken_sock.close()
            except OSError:
                pass
            print(f"[Chat Server] Соединение с {broken_nick} оборвалось и удалено.")


def handle_client(client_socket: socket.socket, client_address: tuple):
    """
    Обработка отдельного клиента в отдельном потоке:
    регистрация никнейма, чтение сообщений, широковещательная рассылка, выход.
    """
    nickname = None
    try:
        # Шаг 1: Запрос и валидация никнейма
        client_socket.sendall(b"CMD:ENTER_NICKNAME\n")
        raw_nick = client_socket.recv(BUFFER_SIZE).decode("utf-8").strip()

        if not raw_nick:
            raw_nick = f"User_{client_address[1]}"

        # Проверка уникальности ника
        with clients_lock:
            existing_nicks = set(clients.values())
            candidate_nick = raw_nick
            counter = 1
            while candidate_nick in existing_nicks:
                candidate_nick = f"{raw_nick}_{counter}"
                counter += 1
            nickname = candidate_nick
            clients[client_socket] = nickname

        print(f"[Chat Server] {client_address} зарегистрирован как '{nickname}'")

        # Приветствие и оповещение всех в чате
        welcome_msg = (
            f"[Система] Добро пожаловать в чат, {nickname}!\n"
            f"[Система] Команды: '/exit' для выхода, '/list' для списка участников."
        )
        client_socket.sendall((welcome_msg + "\n").encode("utf-8"))
        broadcast(f"[Система] {nickname} вошел(ла) в чат.", sender_socket=client_socket)

        # Шаг 2: Цикл приема сообщений
        buffer = ""
        while True:
            data = client_socket.recv(BUFFER_SIZE)
            if not data:
                break

            buffer += data.decode("utf-8", errors="replace")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                line = line.strip()
                if not line:
                    continue

                if line in ("/exit", "/quit"):
                    print(f"[Chat Server] Клиент {nickname} запросил выход.")
                    client_socket.sendall("[Система] Вы вышли из чата. До свидания!\n".encode("utf-8"))
                    return

                if line == "/list":
                    with clients_lock:
                        user_list = ", ".join(clients.values())
                    client_socket.sendall(f"[Система] Участники в сети: {user_list}\n".encode("utf-8"))
                    continue

                # Обычное текстовое сообщение -> рассылаем всем остальным
                print(f"[Chat Server] [{nickname}]: {line}")
                broadcast(f"[{nickname}]: {line}", sender_socket=client_socket)

    except (ConnectionResetError, BrokenPipeError, OSError):
        pass
    except Exception as e:
        print(f"[Chat Server] Ошибка при работе с клиентом {nickname}: {e}")
    finally:
        with clients_lock:
            if client_socket in clients:
                left_nickname = clients.pop(client_socket)
                print(f"[Chat Server] Пользователь {left_nickname} отключился.")
                broadcast(f"[Система] {left_nickname} покинул(а) чат.", sender_socket=None)

        try:
            client_socket.close()
        except OSError:
            pass


def start_server(host: str = HOST, port: int = PORT):
    """Основной поток сервера: слушает сокет и запускает потоки для новых клиентов."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((host, port))
        server_socket.listen(10)
        print(f"[Chat Server] Многопользовательский TCP-чат запущен на {host}:{port}")
        print("[Chat Server] Ожидание участников (Ctrl+C для остановки сервера)...")

        while True:
            client_sock, client_addr = server_socket.accept()
            print(f"[Chat Server] Новое TCP-подключение от {client_addr}")
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_sock, client_addr),
                daemon=True,
            )
            client_thread.start()
    except KeyboardInterrupt:
        print("\n[Chat Server] Остановка сервера...")
    finally:
        server_socket.close()
        print("[Chat Server] Серверный сокет закрыт.")


if __name__ == "__main__":
    host_arg = sys.argv[1] if len(sys.argv) > 1 else HOST
    port_arg = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
    start_server(host_arg, port_arg)
