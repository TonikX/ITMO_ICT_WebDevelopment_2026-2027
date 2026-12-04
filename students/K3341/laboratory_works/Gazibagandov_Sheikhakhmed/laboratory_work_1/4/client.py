import socket
import threading

HOST = "127.0.0.1"
PORT = 5002


def receive_messages(client_socket):
    try:
        while True:
            data = client_socket.recv(1024)
            if not data:
                print("\nСервер закрыл соединение.")
                break
            print(data.decode("utf-8", errors="replace"))
    except OSError:
        return


with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
    username = input("Твоё имя: ").strip() or "Гость"

    client_socket.connect((HOST, PORT))
    client_socket.sendall(username.encode("utf-8"))

    thread = threading.Thread(
        target=receive_messages,
        args=(client_socket,),
        daemon=True,
    )
    thread.start()

    print("Ты в чате. Для выхода введи /quit.")

    while True:
        message = input("> ")
        if message == "/quit":
            break
        if message:
            client_socket.sendall(message.encode("utf-8"))