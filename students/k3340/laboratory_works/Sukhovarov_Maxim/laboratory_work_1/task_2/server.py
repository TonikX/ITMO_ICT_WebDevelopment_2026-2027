import socket
import math

HOST = "127.0.0.1"
PORT = 8080


def solve(a, b, c):
    if a == 0:
        return "Not a quadratic equation"

    d = b ** 2 - 4 * a * c

    if d < 0:
        return "No real roots"
    elif d == 0:
        x = -b / (2 * a)
        return f"x = {x}"
    else:
        x1 = (-b + math.sqrt(d)) / (2 * a)
        x2 = (-b - math.sqrt(d)) / (2 * a)
        return f"x1 = {x1}, x2 = {x2}"


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.bind((HOST, PORT))
    server.listen()

    print("Server is running")

    conn, address = server.accept()

    with conn:
        data = conn.recv(1024).decode()
        a, b, c = map(float, data.split())

        result = solve(a, b, c)
        print(result)

        conn.sendall(result.encode())