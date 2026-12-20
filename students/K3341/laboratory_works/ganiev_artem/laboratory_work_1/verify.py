"""Functional checks through the five loopback server entry points."""
import contextlib
import http.client
import os
import queue
import socket
import subprocess
import sys
import threading
import unittest
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}


@contextlib.contextmanager
def start(script, *args):
    with subprocess.Popen(
        [sys.executable, "-u", script, *map(str, args)], cwd=ROOT, env=ENV,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        encoding="utf-8",
    ) as process:
        output = queue.Queue()

        def collect():
            for line in process.stdout:
                output.put(line.rstrip())
            output.put("<end of process>")

        reader = threading.Thread(target=collect)
        reader.start()
        try:
            yield process, output
        finally:
            if process.poll() is None:
                process.terminate()
            process.wait(timeout=5)
            reader.join(timeout=5)


def run(script, port, *args, inputs=None):
    return subprocess.run(
        [sys.executable, script, "--port", str(port), *map(str, args)], cwd=ROOT,
        env=ENV, input=inputs, capture_output=True, encoding="utf-8", timeout=8,
    )


def ready(lines):
    line = lines.get(timeout=8)
    if not line.startswith("READY "):
        raise AssertionError(f"server failed to start: {line}")
    return int(line[6:])


def request(port, method="GET", path="/", body=None, headers=None):
    connection = http.client.HTTPConnection(HOST, port, timeout=5)
    try:
        connection.request(method, path, body, headers or {})
        response = connection.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        connection.close()


class LabOne(unittest.TestCase):
    def test_1_udp(self):
        with start("udp_server.py", "--port", 0) as (_, lines):
            port = ready(lines)
            result = run("udp_client.py", port)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), "Hello, client")
            self.assertEqual(lines.get(timeout=5), "Hello, server")

    def test_2_calculator(self):
        cases = (
            (1, "3\n4\n", "5"),
            (2, "1\n-3\n2\n", "1, 2"),
            (2, "1\n2\n1\n", "-1"),
            (2, "1\n0\n1\n", "0+1j, 0-1j"),
            (3, "4\n8\n5\n", "30"),
            (4, "6\n4\n", "24"),
        )
        with start("tcp_server.py", "--port", 0) as (_, lines):
            port = ready(lines)
            for variant, inputs, value in cases:
                with self.subTest(variant=variant, value=value):
                    result = run("tcp_client.py", port, variant, inputs=inputs)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(f"Result: {value}\n", result.stdout)
            invalid = run("tcp_client.py", port, 2, inputs="0\n1\n1\n")
            self.assertEqual(invalid.returncode, 1)
            self.assertIn("ERROR a must", invalid.stdout)
            with socket.create_connection((HOST, port), timeout=5) as client:
                client.sendall(b"1 3")
                client.sendall(b" 4\n")
                with client.makefile("rb") as response:
                    self.assertEqual(response.readline(), b"OK 5\n")

    def test_3_http_page(self):
        with start("static_server.py", "--port", 0) as (_, lines):
            port = ready(lines)
            page = (ROOT / "index.html").read_bytes()
            status, headers, response = request(port)
            self.assertEqual((status, response), (200, page))
            self.assertEqual(int(headers["Content-Length"]), len(page))
            self.assertEqual(request(port, "HEAD", "/index.html")[2], b"")
            self.assertEqual(request(port, path="/missing")[0], 404)

    def test_4_chat_three_clients(self):
        def send(process, text):
            process.stdin.write(text + "\n")
            process.stdin.flush()

        with start("chat_server.py", "--port", 0) as (_, server_lines):
            port = ready(server_lines)
            with start("chat_client.py", "--port", port, "Anna") as (anna, anna_lines):
                self.assertEqual(anna_lines.get(timeout=5), "OK Anna")
                with start("chat_client.py", "--port", port, "Boris") as (boris, boris_lines):
                    self.assertEqual(boris_lines.get(timeout=5), "OK Boris")
                    self.assertEqual(anna_lines.get(timeout=5), "JOIN Boris")
                    with start("chat_client.py", "--port", port, "Vera") as (vera, vera_lines):
                        self.assertEqual(vera_lines.get(timeout=5), "OK Vera")
                        self.assertEqual(anna_lines.get(timeout=5), "JOIN Vera")
                        self.assertEqual(boris_lines.get(timeout=5), "JOIN Vera")
                        duplicate = run("chat_client.py", port, "anna")
                        self.assertEqual(duplicate.returncode, 1)
                        self.assertIn("ERROR nickname is already in use", duplicate.stdout)
                        send(anna, "Привет!")
                        self.assertEqual(boris_lines.get(timeout=5), "Anna: Привет!")
                        self.assertEqual(vera_lines.get(timeout=5), "Anna: Привет!")
                        send(vera, "/quit")
                        self.assertEqual(vera_lines.get(timeout=5), "BYE")
                        self.assertEqual(vera.wait(timeout=5), 0)
                        self.assertEqual(anna_lines.get(timeout=5), "LEAVE Vera")
                        self.assertEqual(boris_lines.get(timeout=5), "LEAVE Vera")
                        send(boris, "Пока!")
                        self.assertEqual(anna_lines.get(timeout=5), "Boris: Пока!")
                        send(boris, "/quit")
                        self.assertEqual(boris_lines.get(timeout=5), "BYE")
                        self.assertEqual(boris.wait(timeout=5), 0)
                        self.assertEqual(anna_lines.get(timeout=5), "LEAVE Boris")
                        send(anna, "/quit")
                        self.assertEqual(anna_lines.get(timeout=5), "BYE")
                        self.assertEqual(anna.wait(timeout=5), 0)

    def test_5_gradebook(self):
        with start("grades_server.py", "--port", 0) as (_, lines):
            port = ready(lines)
            form = {"Content-Type": "application/x-www-form-urlencoded"}
            for subject, grade in (("Математика", "5"), ("математика", "4"), ("Веб", "3"),
                                   ("Веб & сети", "1")):
                status, headers, _ = request(
                    port, "POST", body=urlencode({"subject": subject, "grade": grade}), headers=form,
                )
                self.assertEqual((status, headers["Location"]), (303, "/"))
            self.assertEqual(request(port, "POST", body="subject=Test&grade=9", headers=form)[0], 400)
            other_origin = {**form, "Origin": "https://example.invalid"}
            self.assertEqual(request(port, "POST", body="subject=Test&grade=5", headers=other_origin)[0], 403)
            status, headers, body = request(port)
            page = body.decode("utf-8")
            self.assertEqual(status, 200)
            self.assertEqual(len(body), int(headers["Content-Length"]))
            self.assertEqual(page.count("<th>Математика</th>"), 1)
            self.assertIn("<th>Математика</th><td>5, 4</td>", page)
            self.assertIn("<th>Веб</th><td>3</td>", page)
            self.assertIn("<th>Веб &amp; сети</th><td>1</td>", page)
            self.assertNotIn("<th>Test</th>", page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
