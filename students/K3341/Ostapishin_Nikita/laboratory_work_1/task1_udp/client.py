import socket

client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
client.settimeout(5)
client.sendto("Hello, server".encode("utf-8"), ("127.0.0.1", 9001))
message, address = client.recvfrom(1024)
print(message.decode("utf-8"))
client.close()

