import os
import secrets
import subprocess
from contextlib import contextmanager
from importlib.util import find_spec
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / '.local'
PG = DATA / 'postgres'
BIN = Path(find_spec('pgserver').origin).parent / 'pginstall' / 'bin'

def pg(name, *args, **kwargs):
    exe = name + ('.exe' if os.name == 'nt' else '')
    return subprocess.run([BIN / exe, '-D', PG, *args], **kwargs)

@contextmanager
def local_database():
    DATA.mkdir(exist_ok=True)
    key = DATA / 'db.key'
    if not (PG / 'PG_VERSION').exists():
        key.write_text(secrets.token_hex(24), encoding='ascii')
        pg('initdb', '-U', 'lr4', '--encoding=UTF8', '--locale=C', '-A', 'scram-sha-256', '--pwfile=' + str(key), check=True)
    started = pg('pg_ctl', 'status', stdout=subprocess.DEVNULL).returncode != 0
    if started:
        pg('pg_ctl', '-l', DATA / 'postgres.log', '-o', '-h 127.0.0.1 -p 55434 -c unix_socket_directories=', '-w', 'start', check=True)
    try:
        yield
    finally:
        if started:
            pg('pg_ctl', '-m', 'fast', '-w', 'stop')
