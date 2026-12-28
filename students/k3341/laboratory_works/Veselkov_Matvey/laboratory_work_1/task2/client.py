import socket

values = input("Два основания и высота через пробел: ").replace(",", ".")
with socket.create_connection(("127.0.0.1", 9002), timeout=5) as client:
    client.sendall((values + "\n").encode())
    with client.makefile("rb") as stream:
        print(stream.readline().decode().strip())
