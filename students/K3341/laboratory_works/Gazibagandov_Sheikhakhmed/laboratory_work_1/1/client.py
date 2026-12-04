import socket

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

server_address = ("127.0.0.1", 5000)

client.sendto("Hello, server".encode("utf-8"), server_address)

data, server_address = client.recvfrom(1024)
print("Сообщение от сервера:", data.decode("utf-8"))

client.close()