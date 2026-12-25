"""Изолированный PostgreSQL для разработки. Существующие кластеры не меняются."""

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
LOCAL = ROOT / ".local"
DATA = LOCAL / "postgres"


def binary(name):
    custom = os.getenv("POSTGRES_BIN")
    if custom:
        return str(Path(custom) / name)
    found = shutil.which(name)
    if found:
        return found
    mac = Path("/Applications/Postgres.app/Contents/Versions/latest/bin") / name
    if mac.exists():
        return str(mac)
    raise SystemExit("Установите PostgreSQL или укажите POSTGRES_BIN.")


def run(name, *args, check=True):
    return subprocess.run([binary(name), *map(str, args)], check=check)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["start", "stop", "status"])
    action = parser.parse_args().action
    LOCAL.mkdir(exist_ok=True)
    if action != "start":
        run("pg_ctl", "-D", DATA, action, check=False)
        return
    if not (DATA / "PG_VERSION").exists():
        with tempfile.NamedTemporaryFile(mode="w") as f:
            f.write(os.environ["DB_PASSWORD"] + "\n")
            f.flush()
            run(
                "initdb",
                "-D",
                DATA,
                "-U",
                os.environ["DB_USER"],
                "--auth-local=trust",
                "--auth-host=scram-sha-256",
                "--encoding=UTF8",
                "--locale=C",
                "--pwfile=" + f.name,
            )
    state = subprocess.run([binary("pg_ctl"), "-D", str(DATA), "status"], capture_output=True)
    if state.returncode:
        options = f"-h 127.0.0.1 -p {int(os.environ['DB_PORT'])} -k {LOCAL}"
        run("pg_ctl", "-D", DATA, "-l", LOCAL / "postgres.log", "-o", options, "-w", "start")
    import psycopg
    from psycopg import sql

    with psycopg.connect(
        dbname="postgres",
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        autocommit=True,
    ) as conn:
        name = os.environ["DB_NAME"]
        if not conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,)).fetchone():
            conn.execute(sql.SQL("CREATE DATABASE {} ENCODING 'UTF8'").format(sql.Identifier(name)))
    print("PostgreSQL готов, порт " + os.environ["DB_PORT"])


if __name__ == "__main__":
    main()
