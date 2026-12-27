import socket

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
    server.bind(("127.0.0.1", 5001))
    print("UDP-сервер слушает порт 5001")
    while True:
        data, address = server.recvfrom(1024)
        print(data.decode())
        server.sendto(b"Hello, client", address)
