import socket

HOST = 'localhost'
PORT = 8080

server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server_socket.bind((HOST, PORT))

print(f"UDP server listening on {HOST}:{PORT}")

while True:
    message, client_address = server_socket.recvfrom(1024)
    print(f"Received from client: {message.decode()}")
    
    response = "Hello, client"
    server_socket.sendto(response.encode(), client_address)
    print(f"Sent to client: {response}")
