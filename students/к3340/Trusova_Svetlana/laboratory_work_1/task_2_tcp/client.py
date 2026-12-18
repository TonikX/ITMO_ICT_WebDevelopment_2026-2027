import socket

from .server import HOST, PORT
from tcp_lines import read_line, send_line


def main():
    try:
        print("Площадь параллелограмма")
        base = input("Основание: ").strip().replace(",", ".")
        height = input("Высота: ").strip().replace(",", ".")
        with socket.create_connection((HOST, PORT), timeout=5) as client:
            with client.makefile("rb") as stream:
                send_line(client, f"{base} {height}")
                result = read_line(stream)
                print(result if result is not None else "Сервер закрыл соединение.")
    except (OSError, EOFError) as error:
        print(f"Обмен прерван: {error}")


if __name__ == "__main__":
    main()
