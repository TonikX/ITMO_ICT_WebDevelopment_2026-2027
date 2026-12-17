import socket
import threading


ADDRESS = ("127.0.0.1", 50009)
participants = {}
participants_lock = threading.Lock()


class Participant:
    def __init__(self, connection):
        self.connection = connection
        self.send_lock = threading.Lock()

    def send(self, message):
        with self.send_lock:
            self.connection.sendall((message + "\n").encode("utf-8"))


def broadcast(message, sender):
    with participants_lock:
        recipients = list(participants.values())
    for recipient in recipients:
        if recipient is not sender:
            try:
                recipient.send(message)
            except OSError:
                pass


def read_line(stream):
    line = stream.readline(4097)
    if not line:
        return None
    if len(line) > 4096 or not line.endswith(b"\n"):
        raise ValueError("Сообщение должно заканчиваться переводом строки и занимать до 4096 байт.")
    return line.decode("utf-8").strip()


def handle_client(connection):
    participant = Participant(connection)
    name = None
    with connection, connection.makefile("rb") as stream:
        try:
            candidate = read_line(stream)
            if not candidate or len(candidate) > 32 or not candidate.isprintable():
                participant.send("Ошибка: имя должно содержать от 1 до 32 печатных символов.")
                return
            with participants_lock:
                if candidate not in participants:
                    name = candidate
                    participants[name] = participant
            if name is None:
                participant.send("Ошибка: это имя уже занято.")
                return

            participant.send(f"Подключение установлено, {name}. Для выхода введи /exit.")
            broadcast(f"{name} вошёл в чат.", participant)
            while True:
                message = read_line(stream)
                if message is None:
                    break
                if message == "/exit":
                    participant.send("Вы вышли из чата.")
                    break
                if message:
                    broadcast(f"{name}: {message}", participant)
        except ValueError as error:
            try:
                participant.send(f"Ошибка: {error}")
            except OSError:
                pass
        except OSError:
            pass
        finally:
            if name is not None:
                with participants_lock:
                    del participants[name]
                broadcast(f"{name} вышел из чата.", participant)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(ADDRESS)
        server.listen()
        print(f"TCP-чат на {ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            connection, _ = server.accept()
            threading.Thread(target=handle_client, args=(connection,), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
