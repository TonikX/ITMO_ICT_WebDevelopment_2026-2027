import socket

HOST = "127.0.0.1"
PORT = 9090

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

server_socket.bind((HOST, PORT))

print("UDP сервер запущен")

data, client_address = server_socket.recvfrom(1024)

message = data.decode("utf-8")
print(f"Клиент отправил сообщение: {message}")

responce = "Hello, client"

server_socket.sendto(responce.encode("utf-8"), client_address)

print(f"Отправлено клиенту: {responce}")

server_socket.close()