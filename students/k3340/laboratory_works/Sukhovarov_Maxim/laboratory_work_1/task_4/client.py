import socket
import threading

HOST = "127.0.0.1"
PORT = 8080


def receive_messages(client):
    try:
        with client.makefile("r", encoding="utf-8") as reader:
            for line in reader:
                print(line.rstrip("\n"))
    except OSError:
        pass


name = input("Enter your name: ").strip() or "Guest"

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect((HOST, PORT))
    client.sendall(f"{name}\n".encode())

    print("Connected to chat. Type /exit to leave.")

    thread = threading.Thread(
        target=receive_messages,
        args=(client,),
        daemon=True
    )
    thread.start()

    try:
        while True:
            message = input()
            client.sendall(f"{message}\n".encode())

            if message == "/exit":
                break

    except (KeyboardInterrupt, EOFError, OSError):
        pass

    finally:
        try:
            client.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

        thread.join()