import socket
import threading

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 12003

def receive_messages():
    while True:
        try:
            data = client_socket.recv(1024)

            if not data:
                break

            message = data.decode("utf-8")

            print(f"\n{message}")

        except OSError:
            break

name = input("Введите имя: ")

client_socket = socket.socket(socket.AF_INET,socket.SOCK_STREAM)

client_socket.connect((SERVER_HOST, SERVER_PORT))

client_socket.sendall(name.encode("utf-8"))

print("Вы подключились к чату")
print("Для выхода введите /exit")

receive_thread = threading.Thread(target=receive_messages, daemon=True)

receive_thread.start()

while True:
    message = input()

    client_socket.sendall(message.encode("utf-8"))

    if message == "/exit":
        break

client_socket.close()

print("Вы вышли из чата")