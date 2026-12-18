import socket

HOST = "127.0.0.1"
PORT = 8080

a = float(input("Enter a: "))
b = float(input("Enter b: "))
c = float(input("Enter c: "))

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
    client.connect((HOST, PORT))

    client.sendall(f"{a} {b} {c}".encode())

    data = client.recv(1024)
    print(data.decode())