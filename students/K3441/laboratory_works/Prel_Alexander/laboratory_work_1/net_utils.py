"""Общие параметры запуска и разделение TCP-потока на строки."""

import argparse
import socket

MAX_LINE = 8192


def arguments(description, port):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--host", default="127.0.0.1", help="Адрес (по умолчанию 127.0.0.1)")
    parser.add_argument("--port", type=int, default=port, help="Порт (по умолчанию %(default)s)")
    return parser


def listener(host, port):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen(16)
    except OSError:
        server.close()
        raise
    return server


def read_line(stream):
    """Возвращает строку, None при EOF; не считает один recv целым сообщением."""
    raw = stream.readline(MAX_LINE + 1)
    if not raw:
        return None
    if len(raw) > MAX_LINE or not raw.endswith(b"\n"):
        raise ValueError("Слишком длинная или незавершённая строка")
    return raw[:-1].decode("utf-8").rstrip("\r")


def send_line(connection, text):
    if "\n" in text or "\r" in text:
        raise ValueError("Сообщение должно занимать одну строку")
    data = (text + "\n").encode("utf-8")
    if len(data) > MAX_LINE:
        raise ValueError("Слишком длинное сообщение")
    connection.sendall(data)
