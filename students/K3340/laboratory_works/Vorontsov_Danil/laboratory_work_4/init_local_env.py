from pathlib import Path
from secrets import token_urlsafe


env_file = Path(__file__).resolve().parent / ".env"

if __name__ == "__main__":
    try:
        with env_file.open("x", encoding="utf-8") as file:
            file.write(f"DJANGO_SECRET_KEY={token_urlsafe(48)}\n")
            file.write(f"POSTGRES_PASSWORD={token_urlsafe(32)}\n")
    except FileExistsError:
        print("Файл .env уже существует.")
    else:
        print("Локальный файл .env создан.")
