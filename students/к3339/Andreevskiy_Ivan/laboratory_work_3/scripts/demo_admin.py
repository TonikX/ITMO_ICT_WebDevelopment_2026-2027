"""Создание локального администратора без пароля в исходниках и выводе консоли."""

import os
import secrets
import sys
from pathlib import Path

import django


def main():
    root = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(root))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    from django.contrib.auth import get_user_model

    path = root / ".local" / "access.txt"
    user_model = get_user_model()
    username = "hotel_admin"
    if user_model.objects.filter(username=username).exists():
        print("Пользователь hotel_admin уже существует. Пароль не изменён.")
        print("Данные первого создания:", path)
        return
    password = secrets.token_urlsafe(16)
    user_model.objects.create_superuser(username=username, password=password)
    path.parent.mkdir(exist_ok=True)
    path.touch(mode=0o600)
    path.write_text(
        f"Только для локальной разработки\nПользователь: {username}\n"
        f"Пароль: {password}\nАдмин-панель: http://127.0.0.1:8003/admin/\n"
    )
    path.chmod(0o600)
    print("Создан локальный администратор. Данные входа сохранены в", path)


if __name__ == "__main__":
    main()
