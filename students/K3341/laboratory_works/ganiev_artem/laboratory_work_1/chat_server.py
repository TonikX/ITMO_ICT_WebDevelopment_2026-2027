"""Task 4: one TCP server, many named clients handled by threads."""
import socket
import threading
import time

from socket_tools import FrameReader, TIMEOUT, listen, port_argument, send_line

MAX_CLIENTS = 12
MAX_MESSAGE = 1000


class Member:
    def __init__(self, name, connection):
        self.name = name
        self.connection = connection
        self.send_lock = threading.Lock()

    def send(self, message):
        with self.send_lock:
            send_line(self.connection, message)


class Chat:
    def __init__(self):
        self.members = {}
        self.lock = threading.Lock()
        self.slots = threading.BoundedSemaphore(MAX_CLIENTS)

    def broadcast(self, sender, message):
        with self.lock:
            peers = tuple(member for member in self.members.values() if member is not sender)
        for member in peers:
            try:
                member.send(message)
            except OSError:
                try:
                    member.connection.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def handle(self, connection):
        member = None
        try:
            with connection:
                try:
                    connection.settimeout(TIMEOUT)
                    inbox = FrameReader(connection)
                    name = inbox.read(deadline=time.monotonic() + TIMEOUT).strip()
                    if not 1 <= len(name) <= 24 or not all(c.isalnum() or c in "-_" for c in name):
                        send_line(connection, "ERROR invalid nickname")
                        return
                    key = name.casefold()
                    with self.lock:
                        if key not in self.members:
                            member = Member(name, connection)
                            member.send(f"OK {name}")
                            self.members[key] = member
                    if member is None:
                        send_line(connection, "ERROR nickname is already in use")
                        return

                    self.broadcast(member, f"JOIN {name}")
                    while True:
                        try:
                            message = inbox.read().strip()
                        except TimeoutError:
                            continue
                        if message == "/quit":
                            member.send("BYE")
                            break
                        if not message or not message.isprintable() or len(message.encode("utf-8")) > MAX_MESSAGE:
                            member.send("ERROR invalid message")
                            continue
                        self.broadcast(member, f"{name}: {message}")
                finally:
                    if member is not None:
                        with self.lock:
                            self.members.pop(member.name.casefold(), None)
                        self.broadcast(member, f"LEAVE {member.name}")
        except (EOFError, OSError, ValueError):
            pass
        finally:
            self.slots.release()


def main():
    args = port_argument("Multiplayer TCP chat server", 9014).parse_args()
    chat = Chat()
    with listen(args.port) as server:
        print(f"READY {server.getsockname()[1]}", flush=True)
        while True:
            connection, _ = server.accept()
            if not chat.slots.acquire(blocking=False):
                with connection:
                    try:
                        connection.settimeout(TIMEOUT)
                        send_line(connection, "ERROR chat is full")
                    except OSError:
                        pass
                continue
            threading.Thread(target=chat.handle, args=(connection,), daemon=True).start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
