import argparse
import socket
import sys
import threading

HOST = "127.0.0.1"
PORT = 9004
BUFFER_SIZE = 2048


def receive_loop(sock: socket.socket, stop_event: threading.Event):
    """Фоновый поток для непрерывного приема сообщений от сервера."""
    buffer = ""
    while not stop_event.is_set():
        try:
            data = sock.recv(BUFFER_SIZE)
            if not data:
                print("\n[Клиент] Сервер закрыл соединение.")
                stop_event.set()
                break

            buffer += data.decode("utf-8", errors="replace")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                line = line.strip()
                if line:
                    # Печатаем полученное сообщение
                    print(f"\r{line}\n> ", end="", flush=True)
        except OSError:
            break
        except Exception as e:
            if not stop_event.is_set():
                print(f"\n[Клиент] Ошибка приема: {e}")
            break


def main():
    parser = argparse.ArgumentParser(description="Многопользовательский клиент чата на сокетах (TCP)")
    parser.add_argument("--host", default=HOST, help="Хост сервера чата")
    parser.add_argument("--port", type=int, default=PORT, help="Порт сервера чата")
    parser.add_argument("--name", help="Ваш никнейм (если не указан, будет запрошен интерактивно)")

    args = parser.parse_args()

    # Запрос ника, если не передан через аргументы
    nickname = args.name
    if not nickname:
        while not nickname:
            try:
                nickname = input("Введите ваш никнейм для входа в чат: ").strip()
            except (KeyboardInterrupt, EOFError):
                print("\nВыход.")
                return

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((args.host, args.port))
    except Exception as e:
        print(f"[Клиент] Не удалось подключиться к серверу {args.host}:{args.port} -> {e}")
        return

    stop_event = threading.Event()

    try:
        # Рукопожатие: сервер запрашивает ник
        first_msg = client_socket.recv(BUFFER_SIZE).decode("utf-8")
        if "CMD:ENTER_NICKNAME" in first_msg:
            client_socket.sendall((nickname + "\n").encode("utf-8"))

        # Запуск потока приема сообщений
        receiver_thread = threading.Thread(
            target=receive_loop,
            args=(client_socket, stop_event),
            daemon=True,
        )
        receiver_thread.start()

        print(f"[Клиент] Вы успешно подключились к чату как '{nickname}'!")
        print("[Клиент] Введите сообщение и нажмите Enter. Для выхода введите '/exit'.\n")

        # Главный поток: отправка сообщений от пользователя
        while not stop_event.is_set():
            try:
                user_input = input("> ").strip()
            except (KeyboardInterrupt, EOFError):
                user_input = "/exit"

            if not user_input:
                continue

            try:
                client_socket.sendall((user_input + "\n").encode("utf-8"))
            except OSError:
                break

            if user_input in ("/exit", "/quit"):
                stop_event.set()
                break

    finally:
        stop_event.set()
        try:
            client_socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        client_socket.close()
        print("\n[Клиент] Чат завершен. Соединение закрыто.")


if __name__ == "__main__":
    main()
