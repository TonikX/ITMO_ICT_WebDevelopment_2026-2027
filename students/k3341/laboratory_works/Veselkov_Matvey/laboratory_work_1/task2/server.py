import math
import socket


def calculate(request):
    a, b, h = map(float, request.split())
    if not all(math.isfinite(x) and x > 0 for x in (a, b, h)):
        return "Длины должны быть положительными конечными числами"
    area = (a + b) * h / 2
    if not math.isfinite(area):
        return "Слишком большие числа"
    return f"Площадь = {area:g}"


def handle(conn):
    with conn.makefile("rb") as stream:
        try:
            result = calculate(stream.readline(1024).decode())
        except ValueError:
            result = "Введите три числа"
        conn.sendall((result + "\n").encode())


if __name__ == "__main__":
    with socket.create_server(("127.0.0.1", 9002)) as server:
        while True:
            conn, address = server.accept()
            with conn:
                conn.settimeout(10)
                try:
                    handle(conn)
                except OSError:
                    continue
