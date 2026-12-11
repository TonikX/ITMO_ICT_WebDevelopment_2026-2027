import socket

HOST = "127.0.0.1"
PORT = 8080

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
    client.sendto("Hello, server".encode(), (HOST, PORT))

    data, address = client.recvfrom(1024)
    print(data.decode())