import socket
import threading


def receive(stream):
    for line in stream:
        print(line.strip())


name = input("Имя: ")
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect(("127.0.0.1", 5004))
    client.sendall((name + "\n").encode())
    with client.makefile("r", encoding="utf-8") as stream:
        reply = stream.readline()
        print(reply.strip())
        if reply.startswith("Вы вошли"):
            reader = threading.Thread(target=receive, args=(stream,))
            reader.start()
            while reader.is_alive():
                text = input()
                client.sendall((text + "\n").encode())
                if text.strip() == "/exit":
                    break
            reader.join()
