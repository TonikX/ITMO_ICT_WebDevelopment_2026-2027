import socket

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9091

first_katet = float(input("Первый катет: "))
second_katet = float(input("Второй катет: "))

message = f"{first_katet},{second_katet}"

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((SERVER_HOST, SERVER_PORT))

client_socket.sendall(message.encode("utf-8"))

data = client_socket.recv(1024)
responce = data.decode("utf-8")

print(responce)

client_socket.close()