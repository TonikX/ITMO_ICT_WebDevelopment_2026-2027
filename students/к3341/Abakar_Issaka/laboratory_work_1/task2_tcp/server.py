import math
import socket

HOST = "127.0.0.1"
PORT = 9002


def pythagoras(a, b):
    """Вычисляет гипотенузу c = sqrt(a^2 + b^2)."""
    return math.sqrt(a ** 2 + b ** 2)


def handle(conn):
    # Формат запроса: "a;b" (два катета прямоугольного треугольника)
    raw = conn.recv(1024).decode("utf-8").strip()
    print(f"[TCP-СЕРВЕР] Запрос: {raw}")
    try:
        parts = raw.split(";")
        if len(parts) != 2:
            raise ValueError("нужно передать два числа через ';'")
        try:
            a, b = float(parts[0]), float(parts[1])
        except ValueError:
            raise ValueError("катеты должны быть числами")
        if a <= 0 or b <= 0:
            raise ValueError("катеты должны быть положительными")
        result = f"Гипотенуза c = {pythagoras(a, b):.4f}"
    except ValueError as e:
        result = f"Ошибка: {e}"
    conn.sendall(result.encode("utf-8"))


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[TCP-СЕРВЕР] Слушаю {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()  # ждём подключения клиента
        with conn:
            print(f"[TCP-СЕРВЕР] Подключение от {addr}")
            handle(conn)
