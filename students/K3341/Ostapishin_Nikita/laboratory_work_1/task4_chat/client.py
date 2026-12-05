import socket
import threading


def receive_messages(stream):
    try:
        for line in stream:
            print(line.strip())
    except OSError:
        pass


client = socket.create_connection(("127.0.0.1", 9004))
name = input("Ваше имя: ").strip()
client.sendall((name + "\n").encode("utf-8"))
stream = client.makefile("r", encoding="utf-8")
answer = stream.readline().strip()
print(answer)

if answer.startswith("Вы подключились"):
    thread = threading.Thread(target=receive_messages, args=(stream,), daemon=True)
    thread.start()
    try:
        while True:
            message = input()
            client.sendall((message + "\n").encode("utf-8"))
            if message == "/quit":
                break
    except (EOFError, KeyboardInterrupt, OSError):
        pass
    try:
        client.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
    thread.join()
stream.close()
client.close()

