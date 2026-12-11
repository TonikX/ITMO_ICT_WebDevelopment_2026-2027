"""Задание 1: UDP-клиент."""
import os
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5000'))


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)
        client.sendto('Hello, server'.encode('utf-8'), (HOST, PORT))
        try:
            data, address = client.recvfrom(4096)
        except socket.timeout:
            print('Сервер не ответил за 5 секунд')
            return
        print(f'Ответ от {address}: {data.decode("utf-8", errors="replace")}')


if __name__ == '__main__':
    main()
