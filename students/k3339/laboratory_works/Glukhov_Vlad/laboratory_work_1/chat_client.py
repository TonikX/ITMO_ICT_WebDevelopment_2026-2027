import socket
import threading


ADDRESS = ("127.0.0.1", 50009)


def receive_messages(stream):
    try:
        for line in stream:
            print(line.rstrip(), flush=True)
    except (OSError, UnicodeError) as error:
        print(f"Не удалось прочитать сообщение: {error}")


def main():
    name = input("Имя: ").strip()
    with socket.create_connection(ADDRESS, timeout=5) as connection:
        with connection.makefile("r", encoding="utf-8") as stream:
            connection.sendall((name + "\n").encode("utf-8"))
            greeting = stream.readline()
            if not greeting:
                raise SystemExit("Сервер закрыл соединение.")
            print(greeting.rstrip(), flush=True)
            if greeting.startswith("Ошибка:"):
                return

            connection.settimeout(None)
            receiver = threading.Thread(target=receive_messages, args=(stream,))
            receiver.start()
            try:
                while True:
                    try:
                        message = input().strip()
                    except (EOFError, KeyboardInterrupt):
                        message = "/exit"
                    data = (message + "\n").encode("utf-8")
                    if len(data) > 4096:
                        print("Сообщение слишком длинное.")
                        continue
                    connection.sendall(data)
                    if message == "/exit":
                        break
            finally:
                try:
                    connection.shutdown(socket.SHUT_WR)
                finally:
                    receiver.join()


if __name__ == "__main__":
    try:
        main()
    except (OSError, EOFError) as error:
        raise SystemExit(f"Соединение завершено: {error}")
