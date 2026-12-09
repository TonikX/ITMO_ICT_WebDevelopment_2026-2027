"""Задание 4. Многопользовательский TCP-чат: поток на подключение."""

import json
import socket
import threading
from net_utils import arguments, listener, read_line, send_line


class Peer:
    def __init__(self, connection):
        self.connection = connection
        self.name = ""
        # Несколько обработчиков могут одновременно отправлять этому клиенту.
        self.send_lock = threading.Lock()

    def send(self, event):
        with self.send_lock:
            send_line(self.connection, json.dumps(event, ensure_ascii=False))


class Chat:
    def __init__(self):
        self.peers = {}  # имя -> Peer
        self.lock = threading.Lock()

    def broadcast(self, event, exclude=None):
        with self.lock:
            recipients = [peer for peer in self.peers.values() if peer is not exclude]
        # Сетевые операции не удерживают общий lock словаря пользователей.
        for peer in recipients:
            try:
                peer.send(event)
            except OSError:
                try:
                    peer.connection.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def handle(self, connection, address):
        peer = Peer(connection)
        registered = False
        with connection:
            connection.settimeout(30)
            try:
                with connection.makefile("rb") as stream:
                    line = read_line(stream)
                    if line is None:
                        return
                    greeting = json.loads(line)
                    name = greeting.get("name") if isinstance(greeting, dict) else None
                    if not isinstance(name, str):
                        raise ValueError("Первое сообщение должно содержать имя name")
                    name = name.strip()
                    if not 1 <= len(name) <= 32 or not all(c.isprintable() for c in name):
                        raise ValueError("Имя: 1–32 печатных символа")
                    peer.name = name
                    # Welcome должен прийти раньше любых сообщений других клиентов.
                    with peer.send_lock:
                        with self.lock:
                            if name in self.peers:
                                raise ValueError("Имя уже занято")
                            self.peers[name] = peer
                            registered = True
                        send_line(
                            connection,
                            json.dumps({"type": "welcome", "name": name}, ensure_ascii=False),
                        )
                    connection.settimeout(None)
                    print("Вход: {} ({})".format(name, address), flush=True)
                    self.broadcast({"type": "join", "name": name}, exclude=peer)
                    while True:
                        line = read_line(stream)
                        if line is None:
                            break
                        message = json.loads(line)
                        if not isinstance(message, dict):
                            raise ValueError("Нужен объект JSON")
                        if message.get("type") == "quit":
                            peer.send({"type": "bye"})
                            break
                        text = message.get("text")
                        if message.get("type") != "message" or not isinstance(text, str):
                            raise ValueError("Нужно сообщение с type=message и полем text")
                        if (
                            not text.strip()
                            or len(text.encode("utf-8")) > 6000
                            or not all(c.isprintable() for c in text)
                        ):
                            raise ValueError(
                                "Сообщение: непустая строка, до 6000 байт, без управляющих символов"
                            )
                        self.broadcast(
                            {"type": "message", "name": name, "text": text}, exclude=peer
                        )
            except (ValueError, OSError) as error:
                try:
                    peer.send({"type": "error", "text": str(error)})
                except OSError:
                    pass
            finally:
                if registered:
                    with self.lock:
                        self.peers.pop(peer.name, None)
                    print("Выход: {}".format(peer.name), flush=True)
                    self.broadcast({"type": "leave", "name": peer.name}, exclude=peer)

    def close(self):
        with self.lock:
            peers = list(self.peers.values())
        for peer in peers:
            try:
                peer.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def main(argv=None):
    args = arguments("Многопользовательский TCP-чат", 9004).parse_args(argv)
    chat = Chat()
    try:
        with listener(args.host, args.port) as server:
            print("Чат {}:{}".format(args.host, args.port), flush=True)
            while True:
                connection, address = server.accept()
                threading.Thread(
                    target=chat.handle, args=(connection, address), daemon=True
                ).start()
    finally:
        chat.close()


if __name__ == "__main__":
    main()
