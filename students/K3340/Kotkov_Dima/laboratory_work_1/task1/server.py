import socket

ADDRESS = ("127.0.0.1", 9101)

if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(ADDRESS)
        while True:
            data, peer = sock.recvfrom(4096)
            print(data.decode(errors="replace"), flush=True)
            sock.sendto(b"Hello, client", peer)
