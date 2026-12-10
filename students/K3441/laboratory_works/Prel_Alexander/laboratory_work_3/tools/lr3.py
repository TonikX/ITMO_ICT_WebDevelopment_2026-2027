"""Команды ЛР3; справка: python3 tools/lr3.py --help."""

from local_django import run_lab


if __name__ == "__main__":
    try:
        run_lab(
            3,
            seeds=["seed_lr3"],

            practice="practice_queries",
        )
    except KeyboardInterrupt:
        print("\nСайт остановлен. Для остановки базы: python3 tools/lr3.py stop-db")
