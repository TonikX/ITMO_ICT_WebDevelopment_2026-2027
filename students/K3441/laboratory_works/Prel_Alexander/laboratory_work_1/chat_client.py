"""Один клиент для любого пользователя. Запускается в нескольких терминалах."""

import json
import socket
import threading
from net_utils import arguments, read_line, send_line


def send_input(connection, stopped):
    while not stopped.is_set():
        try:
            text = input()
        except EOFError:
            text = "/quit"
        try:
            if text == "/quit":
                send_line(connection, json.dumps({"type": "quit"}))
                return
            if not text.strip():
                continue
            if len(text.encode("utf-8")) > 6000 or not all(c.isprintable() for c in text):
                print("Сообщение слишком длинное или содержит управляющие символы.", flush=True)
                continue
            send_line(connection, json.dumps({"type": "message", "text": text}, ensure_ascii=False))
        except (OSError, ValueError):
            return


def main(argv=None):
    parser = arguments("Клиент TCP-чата", 9004)
    parser.add_argument("--name", help="Имя пользователя; если не задано, запросим с клавиатуры")
    args = parser.parse_args(argv)
    try:
        name = args.name if args.name is not None else input("Имя: ")
    except EOFError:
        return
    stopped = threading.Event()
    with socket.create_connection((args.host, args.port), timeout=5) as client:
        try:
            send_line(client, json.dumps({"name": name}, ensure_ascii=False))
            with client.makefile("rb") as stream:
                line = read_line(stream)
                if line is None:
                    raise ValueError("Сервер не ответил")
                event = json.loads(line)
                if event["type"] == "error":
                    print("Ошибка: {}".format(event["text"]))
                    return
                print(
                    "Вы вошли как {}. Пишите сообщения; /quit — выход.".format(event["name"]),
                    flush=True,
                )
                client.settimeout(None)
                threading.Thread(target=send_input, args=(client, stopped), daemon=True).start()
                while True:
                    line = read_line(stream)
                    if line is None:
                        print("Соединение закрыто сервером.", flush=True)
                        break
                    event = json.loads(line)
                    kind = event["type"]
                    if kind == "message":
                        print("{}: {}".format(event["name"], event["text"]), flush=True)
                    elif kind in ("join", "leave"):
                        print(
                            "* {} {}".format(event["name"], "вошёл" if kind == "join" else "вышел"),
                            flush=True,
                        )
                    elif kind == "error":
                        print("Ошибка: {}".format(event["text"]), flush=True)
                    elif kind == "bye":
                        print("Вы вышли из чата.", flush=True)
                        break
        finally:
            stopped.set()
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


if __name__ == "__main__":
    main()
