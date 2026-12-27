import socket

a = input("Первый катет: ")
b = input("Второй катет: ")

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect(("127.0.0.1", 5002))
    client.sendall(f"{a} {b}\n".encode())
    with client.makefile("r", encoding="utf-8") as stream:
        print(stream.readline().strip())
