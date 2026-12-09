"""Единая точка запуска ЛР1: python3 run.py <команда> [параметры]."""

import argparse
import importlib
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
COMMANDS = {
    "udp-server": "udp_server",
    "udp-client": "udp_client",
    "calc-server": "calc_server",
    "calc-client": "calc_client",
    "html-server": "html_server",
    "chat-server": "chat_server",
    "chat-client": "chat_client",
    "grades-server": "grades_server",
}


def main():
    parser = argparse.ArgumentParser(description="ЛР1 — Прель Александр, К3441")
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    sys.path.insert(0, str(LAB))
    importlib.import_module(COMMANDS[args.command]).main(args.args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nРабота завершена.")
    except (OSError, ValueError) as error:
        print("Ошибка: {}".format(error), file=sys.stderr)
        sys.exit(1)
