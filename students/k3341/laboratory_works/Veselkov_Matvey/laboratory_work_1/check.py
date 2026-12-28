"""python3 check.py — проверка на свободных локальных портах."""
import json
import socket
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlencode

from task1 import server as udp
from task2 import server as math
from task3 import server as static
from task4 import server as chat
from task5 import server as journal

local = "--socketpair" in sys.argv


def connect(module):
    if local:
        client, conn = socket.socketpair()
    else:
        with socket.create_server(("127.0.0.1", 0)) as listener:
            client = socket.create_connection(listener.getsockname())
            conn, _ = listener.accept()
    client.settimeout(3)

    def serve():
        with conn:
            module.handle(conn)

    threading.Thread(target=serve, daemon=True).start()
    return client


def request(module, text):
    with connect(module) as client, client.makefile("rb") as stream:
        client.sendall(text.encode())
        data = stream.read()
        if module == math:
            return data.decode().strip()
        head, body = data.split(b"\r\n\r\n", 1)
        assert f"Content-Length: {len(body)}".encode() in head.split(b"\r\n")
        return int(head.split()[1]), body.decode()


def check_udp():
    if local:
        from unittest.mock import Mock
        client, server = socket.socketpair(type=socket.SOCK_DGRAM)
        wrapper = Mock()
        wrapper.recvfrom.side_effect = lambda size: (server.recv(size), "peer")
        wrapper.sendto.side_effect = lambda data, addr: server.send(data)
        with client, server:
            client.settimeout(3)
            client.send(b"Hello, server")
            udp.reply(wrapper)
            assert client.recv(1024) == b"Hello, client"
    else:
        with socket.socket(type=socket.SOCK_DGRAM) as server, socket.socket(type=socket.SOCK_DGRAM) as client:
            server.settimeout(3)
            client.settimeout(3)
            server.bind(("127.0.0.1", 0))
            client.sendto(b"Hello, server", server.getsockname())
            udp.reply(server)
            assert client.recvfrom(1024)[0] == b"Hello, client"


def join(name):
    client = connect(chat)
    stream = client.makefile("rb")
    client.sendall((name + "\n").encode())
    answer = stream.readline().decode().strip()
    if answer != "OK":
        stream.close()
        client.close()
        return answer
    return client, stream


def check_chat():
    a, first = join("Аня")
    b, second = join("Борис")
    assert "Вход:" in first.readline().decode()
    c, third = join("Вера")
    assert first.readline() == second.readline() == "Вход: Вера\n".encode()
    assert "занято" in join("Вера")
    a.sendall("Привет!\nКак дела?\n".encode())
    for line in ["Аня: Привет!\n", "Аня: Как дела?\n"]:
        assert second.readline() == third.readline() == line.encode()
    c.sendall(b"/exit\n")
    assert first.readline() == second.readline() == "Выход: Вера\n".encode()
    d, fourth = join("Вера")
    for client, stream in [(a, first), (b, second), (c, third), (d, fourth)]:
        stream.close()
        client.close()


def post(subject, grade):
    data = urlencode({"subject": subject, "grade": grade})
    return request(journal, f"POST / HTTP/1.1\r\nContent-Length: {len(data)}\r\n\r\n{data}")[0]


get = "GET / HTTP/1.1\r\nHost: localhost\r\n\r\n"
check_udp()
print("1. Обмен приветствиями — OK")
for query, expected in [
    ("4 6 3", "Площадь = 15"),
    ("2.5 4 2", "Площадь = 6.5"),
    ("1 -1 4", "Длины должны быть положительными конечными числами"),
    ("1 2 0", "Длины должны быть положительными конечными числами"),
    ("nan 3 4", "Длины должны быть положительными конечными числами"),
    ("1 a", "Введите три числа"), ("1 2", "Введите три числа")
]:
    assert request(math, query + "\n") == expected
print("2. Вычисления — OK")
assert request(static, get) == (200, Path(static.__file__).with_name("index.html").read_text())
assert request(static, get.replace("/", "/none", 1))[0] == 404
print("3. Страница и длина ответа — OK")
check_chat()
print("4. Чат — OK")
with tempfile.TemporaryDirectory() as folder:
    journal.file = Path(folder) / "grades.json"
    journal.grades = {}
    assert post("Математика", 5) == post(" математика ", 4) == 303
    assert post("Физика", 6) == 400
    assert json.loads(journal.file.read_text()) == {"Математика": [5, 4]}
    assert post("<test>", 3) == 303
    status, page = request(journal, get)
    assert status == 200 and page.count("Математика") == 1 and "5, 4" in page
    assert "&lt;test&gt;" in page
print("5. Журнал — OK")
