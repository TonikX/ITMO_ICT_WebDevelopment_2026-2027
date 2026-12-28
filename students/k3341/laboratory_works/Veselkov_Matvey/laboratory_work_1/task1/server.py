import socket


def reply(server):
    data, address = server.recvfrom(1024)
    print(data.decode(errors="replace"))
    server.sendto(b"Hello, client", address)


if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(("127.0.0.1", 9001))
        while True:
            reply(server)
