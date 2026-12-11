import socket

ADDRESS = ("127.0.0.1", 9101)

if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(5)
        sock.sendto(b"Hello, server", ADDRESS)
        data, _ = sock.recvfrom(4096)
        print(data.decode())
