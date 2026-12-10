import socket

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 9090

#создание udp-сокета
client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client_socket.settimeout(5)

#создание и отправка сообщения серверу
message = 'Hello, server'
client_socket.sendto(message.encode('utf-8'), (SERVER_HOST, SERVER_PORT))
print(f'Отправлено сообщение серверу: {message}')

#получение ответа от сервера
data, server_address = client_socket.recvfrom(1024)
response = data.decode('utf-8')
print(f'Ответ от сервера {server_address}: {response}')

#закрытие сокета
client_socket.close()
