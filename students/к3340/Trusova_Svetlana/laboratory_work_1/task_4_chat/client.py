import socket
from threading import Event, Thread

from .server import HOST, PORT
from tcp_lines import read_line, send_line


def receive_messages(stream, disconnected):
    try:
        while (message := read_line(stream)) is not None:
            print(message)
    except (OSError, ValueError):
        pass
    finally:
        disconnected.set()
        print("Соединение с чатом закрыто.")


def main():
    try:
        name = input("Имя: ").strip()
        with socket.create_connection((HOST, PORT), timeout=5) as client:
            with client.makefile("rb") as stream:
                send_line(client, name)
                greeting = read_line(stream)
                if greeting is None:
                    print("Сервер закрыл соединение.")
                    return
                print(greeting)
                if greeting.startswith("Ошибка:"):
                    return

                client.settimeout(None)
                disconnected = Event()
                receiver = Thread(target=receive_messages, args=(stream, disconnected), daemon=True)
                receiver.start()
                try:
                    while not disconnected.is_set():
                        message = input()
                        if disconnected.is_set():
                            break
                        if len(message) > 500:
                            print("Сообщение может содержать до 500 символов.")
                            continue
                        send_line(client, message)
                        if message.strip() == "/exit":
                            break
                finally:
                    try:
                        client.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass
                    receiver.join()
    except (EOFError, KeyboardInterrupt):
        print("\nВыход из чата.")
    except (OSError, ValueError) as error:
        print(f"Обмен прерван: {error}")


if __name__ == "__main__":
    main()
