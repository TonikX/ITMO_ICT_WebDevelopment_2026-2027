import socket

server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server.bind(("127.0.0.1", 9001))
print("UDP-сервер запущен")

while True:
    message, address = server.recvfrom(1024)
    print(message.decode("utf-8"))
    server.sendto("Hello, client".encode("utf-8"), address)

