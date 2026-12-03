import socket
import threading

HOST = "127.0.0.1"
PORT = 9004


def receive(sock):
    """Поток, который постоянно выводит сообщения от сервера."""
    while True:
        try:
            data = sock.recv(1024)
        except OSError:
            break
        if not data:
            print("\nСоединение закрыто.")
            break
        print(data.decode("utf-8"), end="", flush=True)


sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT))

threading.Thread(target=receive, args=(sock,), daemon=True).start()

try:
    while True:
        message = input()
        sock.sendall(message.encode("utf-8"))
        if message.strip() == "/quit":
            break
except (KeyboardInterrupt, EOFError):
    try:
        sock.sendall(b"/quit")
    except OSError:
        pass
finally:
    sock.close()
