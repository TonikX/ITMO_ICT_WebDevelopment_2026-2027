import socket

HOST = "127.0.0.1"
PORT = 9002

print("Теорема Пифагора: c = sqrt(a^2 + b^2)")
a = input("Катет a: ").strip()
b = input("Катет b: ").strip()

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    sock.connect((HOST, PORT))  # устанавливаем TCP-соединение
    sock.sendall(f"{a};{b}".encode("utf-8"))
    print("Результат:", sock.recv(1024).decode("utf-8"))
