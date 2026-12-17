import socket


ADDRESS = ("127.0.0.1", 50007)


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(ADDRESS)
        print(f"UDP-сервер запущен на {ADDRESS[0]}:{ADDRESS[1]}", flush=True)
        message, client_address = server.recvfrom(1024)
        print(message.decode("utf-8"))
        server.sendto(b"Hello, client", client_address)


if __name__ == "__main__":
    main()
