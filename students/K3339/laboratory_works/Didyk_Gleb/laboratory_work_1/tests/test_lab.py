"""Интеграционные проверки пяти заданий через реальные локальные сокеты."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]


def free_port(sock_type=socket.SOCK_STREAM):
    with socket.socket(socket.AF_INET, sock_type) as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]


@contextmanager
def server_process(task, port, extra_env=None):
    env = os.environ.copy()
    env.update({'HOST': '127.0.0.1', 'PORT': str(port), 'PYTHONUNBUFFERED': '1'})
    if extra_env:
        env.update(extra_env)
    proc = subprocess.Popen([sys.executable, '-u', 'server.py'], cwd=ROOT / task,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env)
    try:
        time.sleep(1.5)
        if proc.poll() is not None:
            raise AssertionError(f'Сервер {task} завершился до начала проверки: {proc.stderr.read()}')
        yield
    finally:
        proc.terminate()
        try:
            proc.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate(timeout=3)


def json_read(reader):
    line = reader.readline()
    if not line:
        raise AssertionError('Пустой ответ сервера')
    return json.loads(line.decode('utf-8'))


def json_send(sock, payload):
    sock.sendall((json.dumps(payload, ensure_ascii=False) + '\n').encode('utf-8'))


def http_call(port, request_bytes):
    with socket.create_connection(('127.0.0.1', port), timeout=5) as sock:
        sock.settimeout(5)
        sock.sendall(request_bytes)
        response = bytearray()
        while True:
            packet = sock.recv(16384)
            if not packet:
                break
            response.extend(packet)
    return bytes(response)


class LaboratoryWorkTests(unittest.TestCase):
    def test_1_udp(self):
        port = free_port(socket.SOCK_DGRAM)
        with server_process('task_1_udp', port):
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                client.settimeout(3)
                client.sendto(b'Hello, server', ('127.0.0.1', port))
                data, _ = client.recvfrom(4096)
                self.assertEqual(data, b'Hello, client')

    def test_2_tcp_parallelogram(self):
        port = free_port()
        with server_process('task_2_tcp', port):
            with socket.create_connection(('127.0.0.1', port), timeout=3) as client:
                client.settimeout(3)
                json_send(client, {'a': 5, 'h': 3})
                with client.makefile('rb') as reader:
                    response = json_read(reader)
            self.assertTrue(response['ok'])
            self.assertEqual(response['result'], 'Площадь параллелограмма: 15')
            with socket.create_connection(('127.0.0.1', port), timeout=3) as client:
                client.settimeout(3)
                json_send(client, {'a': -2, 'h': 3})
                with client.makefile('rb') as reader:
                    response = json_read(reader)
            self.assertFalse(response['ok'])
            self.assertIn('больше нуля', response['error'])

    def test_3_http_html(self):
        port = free_port()
        with server_process('task_3_http', port):
            response = http_call(port, b'GET / HTTP/1.1\r\nHost: localhost\r\n\r\n')
            self.assertTrue(response.startswith(b'HTTP/1.1 200 OK\r\n'))
            headers, body = response.split(b'\r\n\r\n', 1)
            self.assertIn(b'Content-Type: text/html', headers)
            self.assertIn(f'Content-Length: {len(body)}'.encode('ascii'), headers)
            self.assertIn('Лабораторная работа'.encode('utf-8'), body)
            self.assertIn(b'404 Not Found', http_call(port, b'GET /missing HTTP/1.1\r\n\r\n'))

    def test_4_chat_two_clients(self):
        port = free_port()
        with server_process('task_4_chat', port):
            with socket.create_connection(('127.0.0.1', port), timeout=3) as alice:
                alice.settimeout(3)
                with alice.makefile('rb') as alice_reader:
                    json_send(alice, {'type': 'join', 'name': 'Алиса'})
                    self.assertEqual(json_read(alice_reader)['type'], 'system')
                    with socket.create_connection(('127.0.0.1', port), timeout=3) as bob:
                        bob.settimeout(3)
                        with bob.makefile('rb') as bob_reader:
                            json_send(bob, {'type': 'join', 'name': 'Боб'})
                            self.assertEqual(json_read(bob_reader)['type'], 'system')
                            self.assertIn('вошел', json_read(alice_reader)['text'])
                            json_send(alice, {'type': 'chat', 'text': 'Привет, Боб!'})
                            message = json_read(bob_reader)
                            self.assertEqual(message['name'], 'Алиса')
                            self.assertEqual(message['text'], 'Привет, Боб!')
                            json_send(bob, {'type': 'chat', 'text': 'Привет, Алиса!'})
                            self.assertEqual(json_read(alice_reader)['name'], 'Боб')
                            json_send(bob, {'type': 'exit'})
                            self.assertIn('вышел', json_read(alice_reader)['text'])

    def test_5_http_grades(self):
        port = free_port()
        with tempfile.TemporaryDirectory() as folder:
            storage = str(Path(folder) / 'grades.json')
            with server_process('task_5_http_grades', port, {'GRADES_FILE': storage}):
                for discipline, mark in [('Математика', '5'), ('Математика', '4'), ('Физика', '3')]:
                    body = urlencode({'discipline': discipline, 'grade': mark}).encode('utf-8')
                    request = (b'POST /grades HTTP/1.1\r\nHost: localhost\r\n'
                               b'Content-Type: application/x-www-form-urlencoded\r\n'
                               + f'Content-Length: {len(body)}\r\n'.encode('ascii')
                               + b'\r\n' + body)
                    response = http_call(port, request)
                    self.assertIn(b'HTTP/1.1 303 See Other', response)
                saved = json.loads(Path(storage).read_text(encoding='utf-8'))
                self.assertEqual(saved, {'Математика': [5, 4], 'Физика': [3]})
                response = http_call(port, b'GET / HTTP/1.1\r\nHost: localhost\r\n\r\n')
                self.assertIn('Математика'.encode('utf-8'), response)
                self.assertIn(b'5, 4', response)
                self.assertIn('Физика'.encode('utf-8'), response)


if __name__ == '__main__':
    unittest.main()
