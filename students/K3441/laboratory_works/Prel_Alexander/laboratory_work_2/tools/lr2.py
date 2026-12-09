"""Команды ЛР2; справка: python3 tools/lr2.py --help."""

from local_django import run_lab


if __name__ == "__main__":
    try:
        run_lab(2, seeds=["seed_demo", "seed_hotels"])
    except KeyboardInterrupt:
        print("\nСайт остановлен. Для остановки базы: python3 tools/lr2.py stop-db")
