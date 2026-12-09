"""Задание 1. UDP: одна датаграмма запроса — одна датаграмма ответа."""

import socket
from net_utils import arguments


def main(argv=None):
    args = arguments("UDP-сервер приветствий", 9001).parse_args(argv)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((args.host, args.port))
        print("UDP-сервер {}:{}".format(args.host, args.port), flush=True)
        while True:
            data, address = server.recvfrom(4096)
            try:
                message = data.decode("utf-8")
            except UnicodeDecodeError:
                server.sendto(b"Invalid UTF-8", address)
                continue
            print("{}: {}".format(address, message), flush=True)
            server.sendto(b"Hello, client", address)


if __name__ == "__main__":
    main()
