"""Ввод катетов с клавиатуры; вычисления выполняет сервер."""

import json
import math
import socket
from net_utils import arguments, read_line, send_line


def enter_leg(label):
    while True:
        try:
            value = float(input(label).strip().replace(",", "."))
            if not math.isfinite(value) or value <= 0:
                raise ValueError
            return value
        except ValueError:
            print("Введите конечное положительное число.")


def main(argv=None):
    args = arguments("TCP-клиент: теорема Пифагора", 9002).parse_args(argv)
    try:
        request = {"a": enter_leg("Катет a: "), "b": enter_leg("Катет b: ")}
    except EOFError:
        print("Ввод завершён.")
        return
    with socket.create_connection((args.host, args.port), timeout=5) as client:
        send_line(client, json.dumps(request, allow_nan=False))
        with client.makefile("rb") as stream:
            line = read_line(stream)
        if line is None:
            raise ValueError("Сервер закрыл соединение без ответа")
        response = json.loads(line)
        if response["ok"]:
            print("Гипотенуза c = {:g}".format(response["c"]))
        else:
            print("Ошибка сервера: {}".format(response["error"]))


if __name__ == "__main__":
    main()
