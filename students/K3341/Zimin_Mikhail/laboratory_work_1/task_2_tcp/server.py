import math
import socket

HOST = "127.0.0.1"
PORT = 9091

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(1)

print("TCP сервер запущен")

client_socket, client_address = server_socket.accept()

data = client_socket.recv(1024).decode("utf-8")

try:
    first_katet, second_katet = map(float, data.split(","))

    if  first_katet <= 0 or second_katet <= 0:
        responce = "Ошибка: длины катетов должны быть больше нуля"
    else:
        gipotenusa = math.sqrt(first_katet**2 + second_katet**2)
        responce = f"Длина гипотенузы: {gipotenusa}"

except ValueError:
    responce = "Ошибка, некорреткные данные"

client_socket.sendall(responce.encode("utf-8"))

print(f"Ответ: {responce}")

client_socket.close()
server_socket.close()

