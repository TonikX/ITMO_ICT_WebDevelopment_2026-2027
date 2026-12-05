import math
import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("127.0.0.1", 9002))
server.listen()
print("TCP-сервер запущен")

while True:
    connection, address = server.accept()
    with connection, connection.makefile("r", encoding="utf-8") as stream:
        try:
            a, h = map(float, stream.readline().split())
            if not math.isfinite(a * h) or a <= 0 or h <= 0:
                raise ValueError
            answer = str(a * h)
        except ValueError:
            answer = "Основание и высота должны быть положительными числами"
        connection.sendall((answer + "\n").encode("utf-8"))

