import socket


SERVER_ADDRESS = ("127.0.0.1", 50007)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto(b"Hello, server", SERVER_ADDRESS)
        try:
            message, _ = client.recvfrom(1024)
        except socket.timeout:
            raise SystemExit("Сервер не ответил. Запусти udp_server.py и повтори.")
        print(message.decode("utf-8"))


if __name__ == "__main__":
    main()
