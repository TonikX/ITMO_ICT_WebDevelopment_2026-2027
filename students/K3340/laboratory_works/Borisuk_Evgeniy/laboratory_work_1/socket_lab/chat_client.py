"""Консольный клиент многопользовательского TCP-чата."""

from __future__ import annotations

import argparse
import os
import select
import socket
import sys
import threading
from typing import TextIO

from .chat_server import DEFAULT_HOST, DEFAULT_PORT
from .protocol import receive_line, send_line


def _receive_messages(
    connection: socket.socket,
    stopped: threading.Event,
) -> None:
    """Получать сообщения сервера, пока соединение не будет закрыто."""
    try:
        while (message := receive_line(connection)) is not None:
            print(message)
    except (OSError, UnicodeDecodeError, ValueError):
        # Закрытый сокет и некорректные данные означают завершение сессии.
        pass
    finally:
        stopped.set()


def _send_messages(
    connection: socket.socket,
    stopped: threading.Event,
    input_stream: TextIO,
) -> None:
    """Передавать строки ввода, периодически проверяя закрытие соединения."""
    try:
        input_descriptor = input_stream.fileno()
    except (OSError, ValueError):
        # Поток ввода мог быть закрыт вместе с родительским процессом.
        return

    pending_data = bytearray()
    while not stopped.is_set():
        if b"\n" in pending_data:
            raw_message, _, remaining_data = pending_data.partition(b"\n")
            pending_data = bytearray(remaining_data)
            try:
                message = raw_message.decode("utf-8").rstrip("\r")
            except UnicodeDecodeError:
                print("Сообщение не отправлено: некорректная кодировка ввода")
                continue
            if _send_message(connection, message):
                return
            continue

        try:
            readable, _, _ = select.select([input_descriptor], [], [], 0.1)
        except (OSError, ValueError):
            # Поток ввода мог быть закрыт вместе с родительским процессом.
            return
        if not readable:
            continue

        try:
            chunk = os.read(input_descriptor, 4096)
        except OSError:
            # Поток ввода мог быть закрыт вместе с родительским процессом.
            return
        if not chunk:
            if pending_data:
                try:
                    message = pending_data.decode("utf-8")
                except UnicodeDecodeError:
                    print("Сообщение не отправлено: некорректная кодировка ввода")
                    return
                _send_message(connection, message)
            return
        pending_data.extend(chunk)


def _send_message(connection: socket.socket, message: str) -> bool:
    """Отправить строку и вернуть ``True``, если сессию нужно завершить."""
    try:
        send_line(connection, message)
    except ValueError as error:
        print(f"Сообщение не отправлено: {error}")
        return False
    except OSError:
        # Сервер мог закрыть сокет до отправки строки.
        return True

    return message == "/quit"


def run_client(
    host: str,
    port: int,
    *,
    input_stream: TextIO | None = None,
) -> None:
    """Подключиться к серверу и передавать ему строки из консоли."""
    source = sys.stdin if input_stream is None else input_stream
    with socket.create_connection((host, port)) as connection:
        stopped = threading.Event()
        listener = threading.Thread(
            target=_receive_messages,
            args=(connection, stopped),
            daemon=True,
        )
        listener.start()
        try:
            _send_messages(connection, stopped, source)
        finally:
            stopped.set()
            try:
                connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                # Сокет уже мог быть закрыт сервером или потоком приёма.
                pass
            listener.join(timeout=1)


def main() -> None:
    """Прочитать адрес сервера и запустить консольный клиент."""
    parser = argparse.ArgumentParser(description="Клиент TCP-чата")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    try:
        run_client(args.host, args.port)
    except OSError as error:
        parser.exit(status=1, message=f"Не удалось подключиться: {error}\n")
    except KeyboardInterrupt:
        parser.exit(status=130, message="Клиент остановлен.\n")


if __name__ == "__main__":
    main()
