import socket

HOST = "127.0.0.1"
PORT = 8080

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind((HOST, PORT))

sock.listen(5)

print("Сервер запущен")

while True:
    conn, addr = sock.accept()

    data = conn.recv(1024)
    print(data.decode("utf-8"))

    with open("index.html", "rb") as html_file:
        answer = html_file.read()

    headers = ("HTTP/1.1 200 OK\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(answer)}\r\n"
        "Connection: close\r\n"
        "\r\n").encode("utf-8")

    conn.sendall(headers + answer)
    conn.close()