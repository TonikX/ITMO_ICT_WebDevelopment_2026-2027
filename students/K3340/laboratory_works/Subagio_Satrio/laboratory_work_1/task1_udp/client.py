import socket

HOST = 'localhost'
PORT = 8080

client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

message = "Hello, server"
client_socket.sendto(message.encode(), (HOST, PORT))
print(f"Sent to server: {message}")

response, server_address = client_socket.recvfrom(1024)
print(f"Received from server: {response.decode()}")

client_socket.close()
