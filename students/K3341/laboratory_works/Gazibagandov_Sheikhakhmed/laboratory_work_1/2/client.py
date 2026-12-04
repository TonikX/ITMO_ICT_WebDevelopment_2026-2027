import socket

base = input('Введите основание : ')
height = input('Введите высоту : ')

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('127.0.0.1', 5001))

request = f"{base} {height}\n"

client_socket.sendall(request.encode('utf-8'))

data = b''
while b'\n' not in data:
    chunk = client_socket.recv(1024)
    if not chunk:
        raise ConnectionError('Сервер отключился')
    data += chunk

print("Площадь : ", data.decode('utf-8'))
client_socket.close()
