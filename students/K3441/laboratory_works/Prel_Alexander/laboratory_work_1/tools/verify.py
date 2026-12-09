"""Тесты + настоящая сетевая демонстрация. Записывает docs/evidence.md."""

from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_lab import LiveServer, ChatPeer, http_exchange, post_form


def main():
    check = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    print(check.stdout + check.stderr)
    if check.returncode:
        raise SystemExit(check.returncode)
    samples = []
    with tempfile.TemporaryDirectory(prefix="lr1-demo-") as temporary, ExitStack() as stack:

        def server(command, *args):
            instance = LiveServer(command, temporary, *args)
            stack.callback(instance.close)
            return instance

        udp = server("udp-server")
        result = subprocess.run(
            [sys.executable, str(ROOT / "run.py"), "udp-client", "--port", str(udp.port)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        samples.append(
            "## 1. UDP\n\nСервер:\n\n```text\n{}\n```\n\nКлиент:\n\n```text\n{}\n```".format(
                udp.log.read_text().strip(), result.stdout.strip()
            )
        )
        calc = server("calc-server")
        result = subprocess.run(
            [sys.executable, str(ROOT / "run.py"), "calc-client", "--port", str(calc.port)],
            cwd=ROOT,
            input="3\n4\n",
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )
        samples.append(
            "## 2. Пифагор\n\nВвод: `3`, затем `4`.\n\n```text\n{}\n```".format(
                result.stdout.strip()
            )
        )
        html = server("html-server")
        status, headers, body = http_exchange(html, b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n")
        assert status == 200 and "Прель Александр" in body.decode()
        samples.append(
            "## 3. HTML\n\n```text\nHTTP status: {}\nContent-Type: {}\nContent-Length: {}\nПолучено байт: {}\nПрель Александр присутствует в HTML: True\n```".format(
                status, headers["Content-Type"], headers["Content-Length"], len(body)
            )
        )
        chat = server("chat-server")
        peers = [ChatPeer(chat, name) for name in ["Александр", "Борис", "Вера"]]
        for peer in peers:
            stack.callback(peer.close)
        peers[0].send({"type": "message", "text": "Привет, участники!"})
        events = [peers[1].until("message"), peers[2].until("message")]
        peers[2].send({"type": "quit"})
        bye = peers[2].until("bye")
        leave = peers[1].until("leave")
        samples.append(
            "## 4. Три клиента чата\n\n```text\nБорис получил: {}\nВера получила: {}\nВера вышла: {}\nБорис увидел выход: {}\n```".format(
                *(json.dumps(event, ensure_ascii=False) for event in events + [bye, leave])
            )
        )
        data = Path(temporary) / "grades.json"
        grades = server("grades-server", "--data", data)
        statuses = [post_form(grades, "Математика", grade)[0] for grade in (5, 4)]
        grades.close()
        restarted = server("grades-server", "--data", data)
        status, _, body = http_exchange(restarted, b"GET / HTTP/1.1\r\n\r\n")
        grouped = body.decode().count("<td>Математика</td>") == 1 and "5, 4" in body.decode()
        assert statuses == [303, 303] and grouped
        samples.append(
            "## 5. Журнал оценок\n\n```text\nСтатусы двух POST: {}\nGET после перезапуска: {}\nОдна строка Математика с оценками 5, 4: {}\n```\n\nСохранённый файл:\n\n```json\n{}\n```".format(
                statuses, status, grouped, data.read_text().strip()
            )
        )
    report = (
        "# Протокол проверки\n\nПрель Александр · К3441.\n\n"
        "Запуск: {} (Москва). Python {}.\n\n"
        "Результаты ниже получены программой `python3 tools/verify.py` через реальные локальные соединения. "
        "Тестовые серверы работают на свободных портах и завершаются после проверки. "
        "Журнал демонстрации временный, пользовательские оценки не изменяются.\n\n"
        "## Автоматические тесты\n\n```text\n{}\n```\n\n{}"
    ).format(
        datetime.now(ZoneInfo("Europe/Moscow")).strftime("%Y-%m-%d %H:%M"),
        sys.version.split()[0],
        (check.stdout + check.stderr).strip(),
        "\n\n".join(samples),
    )
    (ROOT / "docs/evidence.md").write_text(report + "\n", encoding="utf-8")
    print("Протокол сохранён: docs/evidence.md")


if __name__ == "__main__":
    main()
