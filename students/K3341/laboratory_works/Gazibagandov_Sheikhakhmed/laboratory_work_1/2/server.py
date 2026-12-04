import socket

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind(('127.0.0.1', 5001))

server_socket.listen()

print('ожидание подключения клиента...')

conection, address = server_socket.accept()
print(f'подключение клиента: {address}')

data = b''

while b'\n' not in data:
    chunk = conection.recv(1024)
    if not chunk:
        raise ConnectionError('Клиент отключился')
    data += chunk

request = data.decode('utf-8')
base_text, height = request.split()

base = float(base_text)
height = float(height)

area =  base * height

respponse = (str(area) + '\n').encode('utf-8')

conection.sendall(respponse)

conection.close()
server_socket.close()