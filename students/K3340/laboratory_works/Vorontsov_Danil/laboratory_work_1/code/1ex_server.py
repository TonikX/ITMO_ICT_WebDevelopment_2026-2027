import socket

HOST = '127.0.0.1' #локальный адрес
PORT = 9090 #порт приема датаграм

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) #создание сокета

server_socket.bind((HOST, PORT))

print(f'UDP-сервер запущен на {HOST}:{PORT}')

#получаем датаграмму клиента
data, client_address = server_socket.recvfrom(1024)
message = data.decode('utf-8') #декодируем сообщение
print(f'Сообщение от {client_address}: {message}')


response = "Hello, client"
server_socket.sendto(response.encode('utf-8'), client_address)

print(f'Отправлен ответ клиенту: {response}')

#закрываем сокет
server_socket.close()
