import socket
from tcp import HOST

PORT = 9102

if __name__ == "__main__":
    values = [input(f"{name} = ") for name in "abc"]
    with socket.create_connection((HOST, PORT), timeout=10) as conn:
        conn.sendall((" ".join(values) + "\n").encode())
        with conn.makefile("r", encoding="utf-8") as response:
            print(response.readline().rstrip())
