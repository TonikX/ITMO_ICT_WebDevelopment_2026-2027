import socket

a = input("Основание параллелограмма: ")
h = input("Высота: ")

with socket.create_connection(("127.0.0.1", 9002)) as client:
    client.sendall(f"{a} {h}\n".encode("utf-8"))
    with client.makefile("r", encoding="utf-8") as stream:
        print("Ответ сервера:", stream.readline().strip())

