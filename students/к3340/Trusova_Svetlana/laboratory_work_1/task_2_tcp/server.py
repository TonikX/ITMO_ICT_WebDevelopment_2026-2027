import math
import socket

from tcp_lines import read_line, send_line

HOST = "127.0.0.1"
PORT = 9102


def calculate_area(request):
    try:
        base, height = map(float, request.split())
    except ValueError:
        raise ValueError("Введите два числа: основание и высоту.") from None
    if not (math.isfinite(base) and math.isfinite(height) and base > 0 and height > 0):
        raise ValueError("Основание и высота должны быть конечными положительными числами.")
    area = base * height
    if not math.isfinite(area):
        raise ValueError("Площадь выходит за пределы представимых чисел.")
    return area


def handle_client(connection):
    with connection.makefile("rb") as stream:
        try:
            request = read_line(stream)
            if request is None:
                return
            result = f"Площадь = {calculate_area(request):.10g}"
        except ValueError as error:
            result = f"Ошибка: {error}"
        print(f"Результат: {result}")
        send_line(connection, result)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen()
        print(f"TCP-сервер запущен на {HOST}:{PORT}. Вариант 4: площадь параллелограмма.")
        while True:
            connection, address = server.accept()
            with connection:
                connection.settimeout(120)
                try:
                    handle_client(connection)
                except OSError as error:
                    print(f"Соединение с {address} завершено: {error}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
