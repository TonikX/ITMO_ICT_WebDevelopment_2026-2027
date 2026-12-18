import socket

HOST = "127.0.0.1"
PORT = 8080

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
    server.bind((HOST, PORT))

    print("Server is running")

    data, address = server.recvfrom(1024)
    print(data.decode())

    server.sendto("Hello, client".encode(), address)