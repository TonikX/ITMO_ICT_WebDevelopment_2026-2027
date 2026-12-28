import socket
import threading

client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('localhost', 14901))

def get_messages():
    while True:
        try:
            message = client_socket.recv(1024).decode()
            print(message)
        except:
            client_socket.close()
            break

nickname = input("Введите ник: ")
recv_thread = threading.Thread(target=get_messages)
recv_thread.daemon = True
recv_thread.start()

while True:
    text = input()
    message = f"От {nickname}: {text}"
    client_socket.sendall(message.encode())