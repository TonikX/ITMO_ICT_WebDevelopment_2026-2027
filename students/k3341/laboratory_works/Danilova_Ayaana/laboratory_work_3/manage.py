from os import environ
from sys import argv

from django.core.management import execute_from_command_line


def main() -> None:
    """Запускает команду Django; Args: нет; Returns: None."""
    environ.setdefault("DJANGO_SETTINGS_MODULE", "print_shop.settings")
    execute_from_command_line(argv)


if __name__ == "__main__":
    main()
