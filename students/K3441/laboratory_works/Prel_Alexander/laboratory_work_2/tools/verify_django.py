"""Записать результат проверки Django и PostgreSQL в отчёт лабораторной."""

from datetime import datetime
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def verify(number, description, more):
    commands = [
        ("manage", "check"),
        ("manage", "makemigrations", "--check", "--dry-run"),
        ("test",),
    ]
    timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    pieces = [
        f"# Протокол проверки ЛР{number}\n\nПрель Александр · К3441\n\n",
        f"Выполнено {timestamp}.\n\n",
        f"Тесты используют отдельную базу `test_prel_lr{number}`. {description}\n\n",
    ]
    failed = False
    for args in commands:
        command = [sys.executable, f"tools/lr{number}.py", *args]
        result = subprocess.run(
            command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        print(result.stdout)
        pieces.append(
            "## `{}`\n\nКод завершения: **{}**\n\n```text\n{}\n```\n\n".format(
                " ".join(command[1:]), result.returncode, result.stdout.rstrip()
            )
        )
        failed |= result.returncode != 0
    pieces.append(more + "\n")
    (ROOT / "docs/evidence.md").write_text("".join(pieces), encoding="utf-8")
    return int(failed)
