"""TCP-клиент квадратного уравнения для варианта №2 задания №2."""

from __future__ import annotations

import argparse
import socket

from .math_server import DEFAULT_HOST, DEFAULT_PORT
from .protocol import receive_line, send_line


def request_quadratic_roots(
    host: str,
    port: int,
    a: float,
    b: float,
    c: float,
) -> str:
    """Передать коэффициенты TCP-серверу и вернуть его ответ."""
    with socket.create_connection((host, port)) as connection:
        send_line(connection, f"{a} {b} {c}")
        response = receive_line(connection)

    if response is None:
        raise ConnectionError("Сервер закрыл соединение без ответа")
    return response


def main() -> None:
    """Запросить коэффициенты уравнения и вывести результат сервера."""
    parser = argparse.ArgumentParser(
        description="TCP-клиент квадратного уравнения, вариант №2"
    )
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    try:
        a = float(input("Введите коэффициент a: "))
        b = float(input("Введите коэффициент b: "))
        c = float(input("Введите коэффициент c: "))
        response = request_quadratic_roots(args.host, args.port, a, b, c)
    except ValueError:
        parser.exit(status=1, message="Коэффициенты должны быть числами.\n")
    except OSError as error:
        parser.exit(status=1, message=f"Ошибка TCP-соединения: {error}\n")

    print(response)


if __name__ == "__main__":
    main()
