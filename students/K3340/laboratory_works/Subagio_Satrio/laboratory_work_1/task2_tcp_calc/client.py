import socket

HOST = 'localhost'
PORT = 8080

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

print("Variant 4: Parallelogram area calculator")
base = input("Enter base length: ")
height = input("Enter height: ")

message = f"{base} {height}"
client_socket.sendall(message.encode())

response = client_socket.recv(1024).decode()
print(f"Result: {response}")

client_socket.close()
