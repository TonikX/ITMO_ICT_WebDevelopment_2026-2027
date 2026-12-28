from threading import Lock
from tcp import serve

PORT = 9104
members = {}
members_lock = Lock()


class Peer:
    def __init__(self, conn):
        self.conn = conn
        self.lock = Lock()

    def send(self, message):
        with self.lock:
            self.conn.sendall((message + "\n").encode())


def broadcast(sender, message):
    with members_lock:
        others = [peer for name, peer in members.items() if name != sender]
    for peer in others:
        try:
            peer.send(message)
        except OSError:
            pass


def read_line(stream):
    raw = stream.readline(4097)
    if not raw:
        return None
    if len(raw) > 4096 or not raw.endswith(b"\n"):
        raise ValueError
    return raw.decode().rstrip("\r\n")


def handle(conn):
    peer = Peer(conn)
    with conn.makefile("rb") as stream:
        try:
            name = read_line(stream)
            if not name or len(name) > 32 or not name.strip() or not name.isprintable():
                peer.send("Ошибка: укажите имя длиной 1–32 символа")
                return
            name = name.strip()
            with members_lock:
                duplicate = name in members
                if not duplicate:
                    peer.send("OK")
                    members[name] = peer
            if duplicate:
                peer.send("Ошибка: имя занято")
                return
            try:
                broadcast(name, f"{name} вошёл в чат")
                while True:
                    message = read_line(stream)
                    if message is None or message == "/quit":
                        break
                    if message:
                        broadcast(name, f"{name}: {message}")
            finally:
                with members_lock:
                    members.pop(name)
                broadcast(name, f"{name} вышел из чата")
        except ValueError:
            peer.send("Ошибка: ожидается строка UTF-8 длиной до 4096 байт")

if __name__ == "__main__":
    serve(PORT, handle, threaded=True)
