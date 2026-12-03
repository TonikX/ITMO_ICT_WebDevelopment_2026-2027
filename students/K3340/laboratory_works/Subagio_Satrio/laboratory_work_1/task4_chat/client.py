import socket
import threading

HOST = 'localhost'
PORT = 8080

def receive_messages(client_socket):
    while True:
        try:
            message = client_socket.recv(1024).decode()
            if not message:
                break
            print(message)
        except Exception:
            break
    print("Disconnected from server.")

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((HOST, PORT))

username = input("Enter your username: ")
client_socket.sendall(username.encode())

receive_thread = threading.Thread(target=receive_messages, args=(client_socket,))
receive_thread.daemon = True
receive_thread.start()

print("Connected to chat. Type /quit to exit.")
while True:
    message = input()
    if message.strip() == "/quit":
        client_socket.sendall("/quit".encode())
        break
    client_socket.sendall(message.encode())

client_socket.close()
print("You left the chat.")
