import socket

HOST = "127.0.0.1"
PORT = 9001

# SOCK_DGRAM = UDP (протокол без установления соединения)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((HOST, PORT))
print(f"[UDP-СЕРВЕР] Слушаю {HOST}:{PORT}")

# recvfrom возвращает данные И адрес отправителя
data, client_addr = sock.recvfrom(1024)
print(f"[UDP-СЕРВЕР] Получено от {client_addr}: {data.decode('utf-8')}")

# Отвечаем клиенту по его адресу
sock.sendto("Hello, client".encode("utf-8"), client_addr)
sock.close()
