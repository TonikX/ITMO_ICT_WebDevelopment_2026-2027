"""Интеграционные проверки: запускают настоящие серверы и обмениваются по сети."""

import concurrent.futures
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "run.py"


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class LiveServer:
    def __init__(self, command, directory, *extra):
        self.port = free_port()
        self.log = Path(directory) / (command + "-" + str(self.port) + ".log")
        self.output = self.log.open("w", encoding="utf-8")
        self.process = subprocess.Popen(
            [sys.executable, "-u", str(RUN), command, "--port", str(self.port), *map(str, extra)],
            cwd=ROOT,
            stdout=self.output,
            stderr=subprocess.STDOUT,
        )
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                self.output.close()
                raise RuntimeError(self.log.read_text())
            if str(self.port) in self.log.read_text():
                return
            time.sleep(0.01)
        self.close()
        raise RuntimeError("Сервер не запустился: " + self.log.read_text())

    def connect(self):
        return socket.create_connection(("127.0.0.1", self.port), timeout=3)

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=3)
        self.output.close()


def http_exchange(server, request, fragmented=False, eof=False):
    with server.connect() as sock:
        if fragmented:
            for start in range(0, len(request), 7):
                sock.sendall(request[start : start + 7])
        else:
            sock.sendall(request)
        if eof:
            sock.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
    header, body = b"".join(chunks).split(b"\r\n\r\n", 1)
    lines = header.decode("ascii").split("\r\n")
    headers = dict(line.split(": ", 1) for line in lines[1:])
    assert int(headers["Content-Length"]) == len(body), "Неверная длина HTTP-тела"
    return int(lines[0].split()[1]), headers, body


def post_form(server, subject, grade, fragmented=False):
    body = urlencode({"subject": subject, "grade": grade}).encode()
    head = (
        (
            "POST /grades HTTP/1.1\r\nHost: localhost\r\n"
            "Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {}\r\n\r\n"
        )
        .format(len(body))
        .encode()
    )
    return http_exchange(server, head + body, fragmented)


class ChatPeer:
    def __init__(self, server, name):
        self.sock = server.connect()
        self.stream = self.sock.makefile("rb")
        self.send({"name": name})
        self.welcome = self.receive()

    def send(self, event):
        self.sock.sendall((json.dumps(event, ensure_ascii=False) + "\n").encode())

    def receive(self):
        line = self.stream.readline()
        if not line:
            raise EOFError("Нет сообщения от чата")
        return json.loads(line)

    def until(self, kind):
        for _ in range(30):
            event = self.receive()
            if event["type"] == kind:
                return event
        raise AssertionError("Не получено событие " + kind)

    def close(self):
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.stream.close()
        self.sock.close()


class LabTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="lr1-test-")
        self.addCleanup(self.temp.cleanup)

    def server(self, command, *extra):
        result = LiveServer(command, self.temp.name, *extra)
        self.addCleanup(result.close)
        return result

    def peer(self, server, name):
        result = ChatPeer(server, name)
        self.addCleanup(result.close)
        return result

    def test_udp_real_client_and_server(self):
        server = self.server("udp-server")
        result = subprocess.run(
            [sys.executable, str(RUN), "udp-client", "--port", str(server.port)],
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "Hello, client")
        self.assertIn("Hello, server", server.log.read_text())

    def test_udp_server_survives_invalid_utf8(self):
        server = self.server("udp-server")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(2)
            for data, expected in [
                (b"\xff", b"Invalid UTF-8"),
                (b"Hello, server", b"Hello, client"),
            ]:
                sock.sendto(data, ("127.0.0.1", server.port))
                self.assertEqual(sock.recvfrom(4096)[0], expected)

    def calc(self, server, payload, fragmented=False):
        with server.connect() as sock:
            if fragmented:
                for byte in payload:
                    sock.sendall(bytes([byte]))
            else:
                sock.sendall(payload)
            with sock.makefile("rb") as stream:
                return json.loads(stream.readline())

    def test_pythagoras_fragmented_tcp(self):
        server = self.server("calc-server")
        self.assertEqual(self.calc(server, b'{"a":3,"b":4}\n', True), {"ok": True, "c": 5.0})

    def test_calculator_real_keyboard_client(self):
        server = self.server("calc-server")
        result = subprocess.run(
            [sys.executable, str(RUN), "calc-client", "--port", str(server.port)],
            input="oops\n-1\n3\n4\n",
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Гипотенуза c = 5", result.stdout)
        self.assertEqual(result.stdout.count("Введите конечное положительное число"), 2)

    def test_calculator_rejects_invalid_input_and_keeps_running(self):
        server = self.server("calc-server")
        for payload in [
            b"[]\n",
            b'{"a":-1,"b":4}\n',
            b'{"a":true,"b":4}\n',
            b'{"a":0,"b":4}\n',
            b'{"a":"3","b":4}\n',
            b"bad\n",
            b'{"a":NaN,"b":4}\n',
            b'{"a":1e309,"b":4}\n',
        ]:
            with self.subTest(payload=payload):
                self.assertFalse(self.calc(server, payload)["ok"])
        self.assertEqual(self.calc(server, b'{"a":5,"b":12}\n')["c"], 13)

    def test_calculator_large_finite_values(self):
        server = self.server("calc-server")
        self.assertTrue(self.calc(server, b'{"a":1e200,"b":1e200}\n')["ok"])
        self.assertFalse(self.calc(server, b'{"a":1.7e308,"b":1.7e308}\n')["ok"])

    def test_static_html_from_disk_and_byte_length(self):
        server = self.server("html-server")
        status, headers, body = http_exchange(
            server, b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n", True
        )
        self.assertEqual(status, 200)
        path = ROOT / "index.html"
        self.assertEqual(body, path.read_bytes())
        self.assertIn("charset=utf-8", headers["Content-Type"])

    def test_static_unknown_path_and_method(self):
        server = self.server("html-server")
        for request, expected in [
            (b"GET /missing HTTP/1.1\r\n\r\n", 404),
            (b"DELETE / HTTP/1.1\r\n\r\n", 405),
            (b"GET /../../README.md HTTP/1.1\r\n\r\n", 404),
        ]:
            self.assertEqual(http_exchange(server, request)[0], expected)

    def test_http_invalid_headers(self):
        server = self.server("html-server")
        for request in [
            b"broken\r\n\r\n",
            b"GET / HTTP/1.1\r\nContent-Length: -1\r\n\r\n",
            b"GET / HTTP/1.1\r\nContent-Length: 0\r\nContent-Length: 1\r\n\r\n",
        ]:
            self.assertEqual(http_exchange(server, request)[0], 400)

    def test_http_request_limits(self):
        server = self.server("grades-server", "--data", Path(self.temp.name) / "grades.json")
        cases = [
            (b"POST /grades HTTP/1.1\r\n\r\n", 411),
            (b"POST /grades HTTP/1.1\r\nContent-Length: 100000\r\n\r\n", 413),
            (b"POST /grades HTTP/1.1\r\nTransfer-Encoding: chunked\r\n\r\n", 501),
        ]
        for request, expected in cases:
            self.assertEqual(http_exchange(server, request)[0], expected)

    def test_http_partial_body_rejected(self):
        server = self.server("grades-server", "--data", Path(self.temp.name) / "grades.json")
        response = http_exchange(
            server, b"POST /grades HTTP/1.1\r\nContent-Length: 10\r\n\r\nx", eof=True
        )
        self.assertEqual(response[0], 400)

    def test_chat_three_clients_unicode_and_sender_identity(self):
        server = self.server("chat-server")
        a = self.peer(server, "Александр")
        b = self.peer(server, "Борис")
        c = self.peer(server, "Вера")
        a.send({"type": "message", "text": "Привет, мир 👋", "name": "Подмена"})
        for peer in [b, c]:
            event = peer.until("message")
            self.assertEqual(
                event, {"type": "message", "name": "Александр", "text": "Привет, мир 👋"}
            )

    def test_chat_duplicate_name_and_quit(self):
        server = self.server("chat-server")
        a = self.peer(server, "Александр")
        duplicate = self.peer(server, "Александр")
        self.assertEqual(duplicate.welcome["type"], "error")
        b = self.peer(server, "Борис")
        a.send({"type": "quit"})
        self.assertEqual(a.until("bye")["type"], "bye")
        self.assertEqual(b.until("leave")["name"], "Александр")
        replacement = self.peer(server, "Александр")
        self.assertEqual(replacement.welcome["type"], "welcome")

    def test_chat_abrupt_disconnect(self):
        server = self.server("chat-server")
        a = self.peer(server, "Александр")
        b = self.peer(server, "Борис")
        a.close()
        self.assertEqual(b.until("leave")["name"], "Александр")
        c = self.peer(server, "Вера")
        c.send({"type": "message", "text": "Чат работает"})
        self.assertEqual(b.until("message")["text"], "Чат работает")

    def test_chat_parallel_messages_are_not_mixed(self):
        server = self.server("chat-server")
        a = self.peer(server, "A")
        b = self.peer(server, "B")
        c = self.peer(server, "C")

        def send_many(peer, prefix):
            for i in range(10):
                peer.send({"type": "message", "text": prefix + str(i)})

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(send_many, a, "A"), pool.submit(send_many, b, "B")]
            for future in futures:
                future.result(timeout=3)
        messages = [c.until("message")["text"] for _ in range(20)]
        self.assertEqual(set(messages), {prefix + str(i) for prefix in "AB" for i in range(10)})

    def test_chat_fragmented_and_combined_frames(self):
        server = self.server("chat-server")
        a = self.peer(server, "A")
        b = self.peer(server, "B")
        payload = (
            '{"type":"message","text":"Привет"}\n' + '{"type":"message","text":"Второе"}\n'
        ).encode()
        for byte in payload:
            a.sock.sendall(bytes([byte]))
        self.assertEqual(b.until("message")["text"], "Привет")
        self.assertEqual(b.until("message")["text"], "Второе")

    def test_chat_real_client(self):
        server = self.server("chat-server")
        observer = self.peer(server, "Наблюдатель")
        result = subprocess.run(
            [
                sys.executable,
                str(RUN),
                "chat-client",
                "--port",
                str(server.port),
                "--name",
                "Александр",
            ],
            input="Проверка клиента\n/quit\n",
            text=True,
            capture_output=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Вы вышли из чата", result.stdout)
        self.assertEqual(observer.until("message")["text"], "Проверка клиента")

    def test_grades_grouping_redirect_and_persistence(self):
        data = Path(self.temp.name) / "grades.json"
        server = self.server("grades-server", "--data", data)
        for subject, grade in [("Математика", 5), ("Математика", 4), ("Физика", 3)]:
            status, headers, _ = post_form(server, subject, grade, True)
            self.assertEqual(status, 303)
            self.assertEqual(headers["Location"], "/")
        self.assertEqual(json.loads(data.read_text()), {"Математика": [5, 4], "Физика": [3]})
        server.close()
        restarted = self.server("grades-server", "--data", data)
        status, _, body = http_exchange(restarted, b"GET / HTTP/1.1\r\n\r\n")
        self.assertEqual(status, 200)
        self.assertIn("5, 4", body.decode())
        self.assertEqual(body.decode().count("<td>Математика</td>"), 1)

    def test_grades_validation_and_html_escaping(self):
        data = Path(self.temp.name) / "grades.json"
        server = self.server("grades-server", "--data", data)
        for subject, grade in [("", 5), ("Математика", 6), ("Математика", "abc"), ("x" * 81, 5)]:
            self.assertEqual(post_form(server, subject, grade)[0], 400)
        self.assertFalse(data.exists())
        self.assertEqual(post_form(server, "<script>alert(1)</script>", 5)[0], 303)
        body = http_exchange(server, b"GET / HTTP/1.1\r\n\r\n")[2].decode()
        self.assertNotIn("<script>", body)
        self.assertIn("&lt;script&gt;", body)

    def test_grades_content_type_and_duplicate_fields(self):
        server = self.server("grades-server", "--data", Path(self.temp.name) / "grades.json")
        body = b"subject=Math&grade=5&grade=4"
        head = b"POST /grades HTTP/1.1\r\nContent-Type: application/x-www-form-urlencoded\r\nContent-Length: "
        self.assertEqual(
            http_exchange(server, head + str(len(body)).encode() + b"\r\n\r\n" + body)[0], 400
        )
        self.assertEqual(
            http_exchange(
                server,
                b"POST /grades HTTP/1.1\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n{}",
            )[0],
            415,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
