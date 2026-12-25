"""Create a local development environment file without exposing secrets."""

import os
import secrets
from pathlib import Path


def main() -> None:
    """Generate secrets once and preserve an existing environment file."""
    root = Path(__file__).resolve().parents[1]
    content = (root / ".env.example").read_text(encoding="utf-8")
    content = content.replace("replace-with-a-generated-secret", secrets.token_urlsafe(48))
    content = content.replace("replace-with-a-local-password", secrets.token_urlsafe(24))
    try:
        descriptor = os.open(root / ".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        print("Файл .env уже существует и сохранён без изменений.")
        return
    with os.fdopen(descriptor, "w", encoding="utf-8") as environment:
        environment.write(content)
    print("Создан локальный .env. Значения секретов не выводятся.")


if __name__ == "__main__":
    main()
