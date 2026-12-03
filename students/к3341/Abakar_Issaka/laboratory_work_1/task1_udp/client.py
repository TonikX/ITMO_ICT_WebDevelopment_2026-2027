import socket

SERVER = ("127.0.0.1", 9001)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# В UDP connect() не нужен: отправляем сообщение сразу
sock.sendto("Hello, server".encode("utf-8"), SERVER)

data, addr = sock.recvfrom(1024)
print(f"[UDP-КЛИЕНТ] Получено от {addr}: {data.decode('utf-8')}")
sock.close()
