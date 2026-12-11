"""Задание 1: UDP-сервер."""
import os
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5000'))


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((HOST, PORT))
        print(f'UDP-сервер запущен на {HOST}:{PORT}')
        while True:
            data, address = server.recvfrom(4096)
            print(f'От {address}: {data.decode("utf-8", errors="replace")}')
            server.sendto('Hello, client'.encode('utf-8'), address)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nСервер остановлен')
