import json
import math
import socket


ADDRESS = ("127.0.0.1", 50008)


def calculate_area(request):
    a, b, height = map(float, (request["a"], request["b"], request["height"]))
    if any(not math.isfinite(value) or value <= 0 for value in (a, b, height)):
        raise ValueError("Все размеры должны быть положительными конечными числами.")
    area = (a / 2 + b / 2) * height
    if not math.isfinite(area) or area <= 0:
        raise ValueError("Площадь выходит за пределы точности вычислений.")
    return area


def handle_connection(connection):
    connection.settimeout(5)
    with connection.makefile("rb") as stream:
        line = stream.readline(4097)
    if not line.endswith(b"\n") or len(line) > 4096:
        response = {"error": "Ожидается строка JSON размером до 4096 байт."}
    else:
        try:
            request = json.loads(line)
            response = {"area": calculate_area(request)}
        except (KeyError, TypeError, OverflowError):
            response = {"error": "Укажи два основания и высоту числами."}
        except (ValueError, UnicodeError) as error:
            response = {"error": str(error)}
    connection.sendall((json.dumps(response, ensure_ascii=False) + "\n").encode("utf-8"))


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(ADDRESS)
        server.listen()
        print(f"TCP-калькулятор на {ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                try:
                    handle_connection(connection)
                except OSError as error:
                    print(f"Ошибка соединения: {error}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
