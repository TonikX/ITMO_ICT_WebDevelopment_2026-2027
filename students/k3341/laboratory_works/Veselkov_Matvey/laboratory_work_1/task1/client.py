import socket

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
    client.settimeout(5)
    client.sendto(b"Hello, server", ("127.0.0.1", 9001))
    try:
        data, address = client.recvfrom(1024)
        print(data.decode())
    except socket.timeout:
        print("Нет ответа. Проверьте, запущен ли сервер.")
