"""Локальная демонстрация API. Запускайте только на своей учебной базе."""
import json
import os
import secrets
from pathlib import Path
from urllib.request import Request, urlopen

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth.models import User
from django.core.management import call_command

BASE = "http://127.0.0.1:8000"
headers = {"Content-Type": "application/json"}


def request(path, data=None, binary=False):
    payload = json.dumps(data).encode() if data is not None else None
    with urlopen(Request(BASE + path, data=payload, headers=headers), timeout=12) as result:
        if binary:
            return result.read()
        return json.loads(result.read() or b"null")


def main():
    name = "demo_" + secrets.token_hex(8)
    credentials = {"username": name, "password": secrets.token_urlsafe(24)}
    account = request("/auth/users/", credentials)
    local = User.objects.get(username=name, pk=account["id"])
    try:
        call_command("set_role", name, "dean")
        token = request("/auth/token/login/", credentials)["auth_token"]
        headers["Authorization"] = "Token " + token
        print("Профиль:", request("/auth/users/me/"))
        lesson = request("/api/lessons/")[0]
        group = lesson["group"]
        term = lesson["semester"]
        day = f"group={group}&semester={term}&weekday={lesson['weekday']}"
        for query in [
            f"slot/?{day}&lesson_no={lesson['lesson_no']}",
            f"teachers/?group={group}&semester={term}",
            f"groups/?teacher={lesson['teacher']}&subject={lesson['subject']}&semester={term}",
            f"day/?{day}", "counts/", f"statement/?semester={term}",
        ]:
            print(query, json.dumps(request("/api/queries/" + query), ensure_ascii=False, indent=2))
        path = Path(f"semester-{name}.xlsx")
        path.write_bytes(request(f"/api/queries/xlsx/?semester={term}", binary=True))
        print("Ведомость:", path.resolve())
        request("/auth/token/logout/", {})
    finally:
        local.delete()


if __name__ == "__main__":
    main()
