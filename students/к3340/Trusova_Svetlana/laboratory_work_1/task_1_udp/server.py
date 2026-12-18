import socket

HOST = "127.0.0.1"
PORT = 9101


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((HOST, PORT))
        print(f"UDP-сервер запущен на {HOST}:{PORT}")
        while True:
            data, address = server.recvfrom(1024)
            print(f"{address[0]}:{address[1]} → {data.decode('utf-8', errors='replace')}")
            server.sendto(b"Hello, client", address)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
