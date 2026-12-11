"""TCP-сервер квадратного уравнения для варианта №2 задания №2."""

from __future__ import annotations

import argparse
import math
import socket

from .protocol import receive_line, send_line


DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8002


def solve_quadratic(a: float, b: float, c: float) -> tuple[float, ...]:
    """Найти действительные корни квадратного уравнения с конечными коэффициентами."""
    if not all(math.isfinite(value) for value in (a, b, c)):
        raise ValueError("Коэффициенты должны быть конечными числами")
    if a == 0:
        raise ValueError("Коэффициент a не должен быть равен нулю")

    # Степень двойки меняет масштаб без лишнего округления двоичных float.
    exponent = math.frexp(max(abs(a), abs(b), abs(c)))[1]
    a, b, c = (math.ldexp(value, -exponent) for value in (a, b, c))
    if a == 0:
        raise ValueError("Разница порядков коэффициентов слишком велика для float")

    discriminant = b * b - 4 * a * c
    if not math.isfinite(discriminant):
        raise ValueError("Дискриминант выходит за диапазон float")
    if discriminant < 0:
        return ()
    if discriminant == 0:
        roots = (-b / (2 * a),)
    else:
        # Эта форма уменьшает потерю точности при вычитании близких чисел.
        numerator = -0.5 * (b + math.copysign(math.sqrt(discriminant), b))
        roots = tuple(sorted((numerator / a, c / numerator)))

    if not all(math.isfinite(root) for root in roots):
        raise ValueError("Корни выходят за диапазон float")
    return roots


def process_request(request: str) -> str:
    """Преобразовать строку ``a b c`` в ответ о действительных корнях."""
    parts = request.split()
    if len(parts) != 3:
        return "ERROR: введите три коэффициента a b c через пробел"

    try:
        a, b, c = map(float, parts)
        roots = solve_quadratic(a, b, c)
    except ValueError as error:
        return f"ERROR: {error}"

    if not roots:
        return "Действительных корней нет"
    if len(roots) == 1:
        return f"Корень: x = {roots[0]:g}"
    return f"Корни: x1 = {roots[0]:g}; x2 = {roots[1]:g}"


def handle_client(connection: socket.socket) -> None:
    """Принять один запрос клиента и отправить результат вычисления."""
    request = receive_line(connection)
    if request is not None:
        send_line(connection, process_request(request))


def serve(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> None:
    """Принимать TCP-подключения и вычислять корни для каждого клиента."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port))
        server.listen()
        print(f"TCP-сервер варианта №2 запущен: {host}:{port}")

        while True:
            connection, _ = server.accept()
            with connection:
                try:
                    handle_client(connection)
                except (OSError, UnicodeDecodeError, ValueError):
                    # Некорректный или оборванный запрос завершает это подключение.
                    continue


def main() -> None:
    """Прочитать адрес из аргументов и запустить TCP-сервер."""
    parser = argparse.ArgumentParser(
        description="TCP-сервер квадратного уравнения, вариант №2"
    )
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()

    try:
        serve(args.host, args.port)
    except KeyboardInterrupt:
        print("\nСервер остановлен.")


if __name__ == "__main__":
    main()
