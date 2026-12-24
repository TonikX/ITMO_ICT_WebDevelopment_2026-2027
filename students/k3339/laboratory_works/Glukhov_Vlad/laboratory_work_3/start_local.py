"""Локальный запуск API в виртуальном окружении. Для Windows см. start.cmd."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def manage(*args):
    run(sys.executable, "manage.py", *args)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("database", choices=("postgres", "sqlite"))
    backend = parser.parse_args().database
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Запустите скрипт из виртуального окружения.")
    os.environ["LAB_SQLITE"] = "1" if backend == "sqlite" else "0"
    if backend == "postgres":
        # Используется только отдельный локальный контейнер из compose.yaml.
        os.environ.update(PGHOST="127.0.0.1", PGPORT="55432", PGUSER="coursework",
                          PGDATABASE="coursework", PGPASSWORD="coursework")
        run("docker", "compose", "-f", "compose.yaml", "up", "-d", "--wait")

    # Повторный запуск с теми же зависимостями работает без доступа к PyPI.
    marker = Path(sys.prefix) / ".hotel-requirements"
    requirements = (ROOT / "requirements.txt").read_bytes()
    if not marker.exists() or marker.read_bytes() != requirements:
        run(sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-r", "requirements.txt")
        marker.write_bytes(requirements)

    manage("migrate", "--noinput")
    manage("check")
    manage("demo_login")
    print(f"База данных: {backend}. API http://127.0.0.1:8001/api/", flush=True)
    print("Оставьте это окно открытым и запустите start.cmd в ЛР4.", flush=True)
    manage("runserver", "127.0.0.1:8001", "--noreload")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except FileNotFoundError as error:
        raise SystemExit(f"Не найден файл или команда {error.filename}. Для PostgreSQL запустите Docker Desktop.")
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode)
