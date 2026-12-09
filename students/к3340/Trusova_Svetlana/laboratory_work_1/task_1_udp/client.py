import socket

from .server import HOST, PORT


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(3)
        client.sendto(b"Hello, server", (HOST, PORT))
        print("Отправлено: Hello, server")
        try:
            data, address = client.recvfrom(1024)
        except TimeoutError:
            print("Сервер не ответил за 3 секунды.")
            return
        print(f"Ответ от {address[0]}:{address[1]}: {data.decode('utf-8')}")


if __name__ == "__main__":
    main()
