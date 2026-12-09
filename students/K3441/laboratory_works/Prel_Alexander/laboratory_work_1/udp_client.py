"""Задание 1. Отправка Hello, server и ожидание ответа с тайм-аутом."""

import socket
from net_utils import arguments


def main(argv=None):
    args = arguments("UDP-клиент приветствий", 9001).parse_args(argv)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(3)
        client.sendto(b"Hello, server", (args.host, args.port))
        data, _ = client.recvfrom(4096)
        print(data.decode("utf-8"))


if __name__ == "__main__":
    main()
