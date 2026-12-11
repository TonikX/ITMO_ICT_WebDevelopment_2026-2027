"""Задание 2. TCP-клиент для расчета площади параллелограмма (вариант 4)."""
import json
import os
import socket

HOST = os.getenv('HOST', '127.0.0.1')
PORT = int(os.getenv('PORT', '5001'))


def main():
    try:
        a = float(input('Введите основание параллелограмма a: '))
        h = float(input('Введите высоту параллелограмма h: '))

        request = {'a': a, 'h': h}
        with socket.create_connection((HOST, PORT), timeout=5) as client:
            client.settimeout(10)
            message = json.dumps(request, ensure_ascii=False) + '\n'
            client.sendall(message.encode('utf-8'))
            with client.makefile('rb') as stream:
                answer = stream.readline(8193)

        if not answer:
            print('Сервер не отправил ответ')
            return

        response = json.loads(answer.decode('utf-8'))
        if response.get('ok'):
            print(response['result'])
        else:
            print('Ошибка:', response.get('error', 'неизвестная ошибка'))
    except (ValueError, OSError, json.JSONDecodeError, UnicodeError) as error:
        print('Ошибка:', error)


if __name__ == '__main__':
    main()
