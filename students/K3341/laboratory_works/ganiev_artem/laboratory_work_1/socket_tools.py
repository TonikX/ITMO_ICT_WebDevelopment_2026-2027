"""Shared settings and bounded line framing for the TCP exercises."""
import argparse
import socket
import time

HOST = "127.0.0.1"
LINE_LIMIT = 4096
TIMEOUT = 4


class FrameReader:
    """Read UTF-8 lines while retaining bytes beyond the first newline."""

    def __init__(self, connection):
        self.connection = connection
        self.buffer = bytearray()

    def read(self, *, deadline=None):
        original_timeout = self.connection.gettimeout()
        try:
            while b"\n" not in self.buffer:
                capacity = LINE_LIMIT - len(self.buffer)
                if capacity == 0:
                    raise ValueError("oversized message")
                if deadline is not None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError("deadline elapsed before a complete message")
                    self.connection.settimeout(remaining)
                chunk = self.connection.recv(capacity)
                if not chunk:
                    raise EOFError
                self.buffer.extend(chunk)
        finally:
            if deadline is not None:
                self.connection.settimeout(original_timeout)
        end = self.buffer.index(b"\n")
        line = bytes(self.buffer[:end]).decode("utf-8")
        del self.buffer[:end + 1]
        return line


def port_argument(description, default):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--port", type=int, default=default)
    return parser


def listen(port):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        listener.bind((HOST, port))
        listener.listen()
    except OSError:
        listener.close()
        raise
    return listener


def receive_line(stream):
    line = stream.readline(LINE_LIMIT + 1)
    if not line:
        raise EOFError
    if len(line) > LINE_LIMIT or not line.endswith(b"\n"):
        raise ValueError("incomplete or oversized message")
    return line[:-1].decode("utf-8")


def send_line(connection, message):
    frame = message.encode("utf-8") + b"\n"
    if len(frame) > LINE_LIMIT:
        raise ValueError("oversized message")
    connection.sendall(frame)
