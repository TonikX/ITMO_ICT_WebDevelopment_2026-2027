"""Задание 2, вариант 1. Гипотенуза по двум катетам, TCP + JSON Lines."""

import json
import math
from net_utils import arguments, listener, read_line, send_line


def calculate(request):
    if not isinstance(request, dict) or set(request) != {"a", "b"}:
        raise ValueError("Нужен объект JSON с двумя катетами: a и b")
    values = [request["a"], request["b"]]
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Катеты должны быть числами")
        try:
            valid = math.isfinite(value) and value > 0
        except OverflowError:
            valid = False
        if not valid:
            raise ValueError("Катеты должны быть конечными положительными числами")
    result = math.hypot(*values)
    if not math.isfinite(result):
        raise ValueError("Результат слишком велик")
    return result


def handle(connection):
    connection.settimeout(5)
    with connection.makefile("rb") as stream:
        try:
            line = read_line(stream)
            if line is None:
                return
            result = calculate(json.loads(line))
            response = {"ok": True, "c": result}
        except (ValueError, OSError) as error:
            response = {"ok": False, "error": str(error)}
        send_line(connection, json.dumps(response, ensure_ascii=False, allow_nan=False))
        print("Ответ: {}".format(response), flush=True)


def main(argv=None):
    args = arguments("TCP-сервер: теорема Пифагора", 9002).parse_args(argv)
    with listener(args.host, args.port) as server:
        print("TCP-калькулятор {}:{}".format(args.host, args.port), flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                try:
                    handle(connection)
                except OSError as error:
                    print("Клиент отключился: {}".format(error), flush=True)


if __name__ == "__main__":
    main()
