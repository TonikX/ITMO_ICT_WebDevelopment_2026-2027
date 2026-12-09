"""Запуск учебного Django с отдельным локальным кластером для каждой лабораторной."""

import argparse
import json
import os
from pathlib import Path
import secrets
import shlex
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def pg_binary(name):
    path = Path("/opt/homebrew/opt/postgresql@16/bin") / name
    if path.is_file():
        return str(path)
    executable = shutil.which(name)
    if executable:
        return executable
    raise SystemExit(f"Добавьте PostgreSQL 16 в PATH: не найден {name}")


class LocalLab:
    def __init__(self, number):
        self.number = number
        self.local = ROOT / f".local/lr{number}"
        self.data = self.local / "postgres"
        self.db_name = f"prel_lr{number}"
        self.db_user = f"lr{number}_admin"
        self.db_port = os.environ.get("PGPORT", str(55430 + number))
        self.lab = ROOT
        self.python = ROOT / f".venv-lr{number}/bin/python"

    def running(self):
        return (
            self.data.is_dir()
            and subprocess.run(
                [pg_binary("pg_ctl"), "-D", self.data, "status"], capture_output=True
            ).returncode
            == 0
        )

    def start_db(self):
        self.local.mkdir(mode=0o700, parents=True, exist_ok=True)
        config_file = self.local / "config.json"
        if not config_file.exists():
            if (self.data / "PG_VERSION").exists():
                raise SystemExit(f"Восстановите {config_file} для существующего кластера.")
            config = {
                "secret_key": secrets.token_urlsafe(50),
                "db_password": secrets.token_urlsafe(24),
            }
            with os.fdopen(
                os.open(config_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w"
            ) as target:
                json.dump(config, target)
        config = json.loads(config_file.read_text())
        if not (self.data / "PG_VERSION").exists():
            with tempfile.NamedTemporaryFile(mode="w", dir=self.local) as password:
                password.write(config["db_password"] + "\n")
                password.flush()
                subprocess.run(
                    [
                        pg_binary("initdb"),
                        "-D",
                        self.data,
                        "-U",
                        self.db_user,
                        "--encoding=UTF8",
                        "--locale=C",
                        "--auth-host=scram-sha-256",
                        "--auth-local=scram-sha-256",
                        "--pwfile=" + password.name,
                    ],
                    check=True,
                )
        if not self.running():
            options = shlex.join(["-h", "127.0.0.1", "-p", self.db_port, "-c", "unix_socket_directories="])
            subprocess.run(
                [
                    pg_binary("pg_ctl"),
                    "-D",
                    self.data,
                    "-l",
                    self.local / "postgres.log",
                    "-o",
                    options,
                    "-w",
                    "start",
                ],
                check=True,
            )
        env = dict(os.environ, PGPASSWORD=config["db_password"])
        args = ["-h", "127.0.0.1", "-p", self.db_port, "-U", self.db_user]
        query = f"SELECT 1 FROM pg_database WHERE datname='{self.db_name}'"
        result = subprocess.run(
            [pg_binary("psql"), *args, "-d", "postgres", "-tAc", query],
            capture_output=True,
            text=True,
            env=env,
            check=True,
        )
        if result.stdout.strip() != "1":
            subprocess.run([pg_binary("createdb"), *args, self.db_name], env=env, check=True)

    def manage(self, *args):
        subprocess.run([self.python, self.lab / "manage.py", *args], cwd=self.lab, check=True)


def run_lab(number, *, seeds, test_apps=(), practice=None):
    lab = LocalLab(number)
    parser = argparse.ArgumentParser(description=f"ЛР{number} · локальный Django + PostgreSQL")
    commands = ["setup", "start", "test", "manage", "stop-db"]
    if practice:
        commands.append("practice")
    parser.add_argument("command", choices=commands)
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if args.command == "stop-db":
        if lab.running():
            subprocess.run(
                [pg_binary("pg_ctl"), "-D", lab.data, "-m", "fast", "-w", "stop"], check=True
            )
        return
    if not lab.python.exists():
        raise SystemExit(f"Создайте .venv-lr{number} и установите зависимости ЛР{number}.")
    lab.start_db()
    if args.command == "setup":
        lab.manage("migrate", "--noinput")
        for seed in seeds:
            lab.manage(seed)
        lab.manage("check")
    elif args.command == "start":
        lab.manage("runserver", f"127.0.0.1:{9000 + 10 * number}", "--noreload")
    elif args.command == "test":
        lab.manage("test", *test_apps, "--noinput", "--verbosity=2", *args.args)
    elif args.command == "practice":
        lab.manage(practice, *args.args)
    else:
        lab.manage(*args.args)
