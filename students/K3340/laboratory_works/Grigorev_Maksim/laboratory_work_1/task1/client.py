import socket

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
    client.sendto(b"Hello, server", ("127.0.0.1", 5001))
    data, address = client.recvfrom(1024)
    print(data.decode())
