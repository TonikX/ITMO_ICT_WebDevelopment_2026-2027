import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
    server_socket.bind(('127.0.0.1', 8080))
    server_socket.listen()
    print("Открой http://127.0.0.1:8080/")

    connnection, client_address = server_socket.accept()
    with connnection:
        request = b''
        while b"\r\n\r\n" not in request:
            chunk = connnection.recv(1024)
            if not chunk:
                raise ConnectionError("Клиент отключился")
            request += chunk

            print("Получен запрос от :", client_address)
            print(request.decode("utf-8"))

            with open("index.html", "rb") as file:
                body = file.read()

                headers = (
            "HTTP/1.1 200 OK\r\n"
            "Content-Type: text/html; charset=utf-8\r\n"
            f"Content-Length: {len(body)}\r\n"
            "Connection: close\r\n"
            "\r\n"
            )

            connnection.sendall(headers.encode("utf-8") + body) 
