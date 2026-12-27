import math
import socket


def calculate(request):
    a, b = map(float, request.split())
    if a <= 0 or b <= 0:
        return "Ошибка ввода"
    c = math.sqrt(a**2 + b**2)
    return f"Гипотенуза = {c}"


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind(("127.0.0.1", 5002))
    server.listen()
    print("Сервер слушает порт 5002")
    while True:
        conn, address = server.accept()
        with conn, conn.makefile("r", encoding="utf-8") as stream:
            request = stream.readline()
            try:
                result = calculate(request)
            except (ValueError, OverflowError):
                result = "Ошибка ввода"
            conn.sendall((result + "\n").encode())
