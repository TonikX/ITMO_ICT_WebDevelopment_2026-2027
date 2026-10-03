import socket

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9090

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

message = "Hello, server"

client_socket.sendto(message.encode("utf-8"), (SERVER_HOST, SERVER_PORT))

print(f"Отправлено серверу: {message}")

data, server_address = client_socket.recvfrom(1024)

response = data.decode("utf-8")
print(f"Получено от сервера: {response}")

client_socket.close()