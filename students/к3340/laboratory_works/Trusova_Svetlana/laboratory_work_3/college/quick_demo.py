from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from wsgiref.simple_server import make_server
import os

os.environ["USE_SQLITE"] = "1"
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings"

from config import settings
from django.core.wsgi import get_wsgi_application
from django.core.management import call_command
from django.db import connections


def run():
    with TemporaryDirectory() as folder:
        settings.DATABASES["default"]["NAME"] = Path(folder) / "demo.sqlite3"
        app = get_wsgi_application()
        call_command("migrate", verbosity=0)
        call_command("demo")
        import demo_api
        with make_server("127.0.0.1", 0, app) as server:
            demo_api.BASE = f"http://127.0.0.1:{server.server_port}"
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                demo_api.main()
            finally:
                server.shutdown()
                worker.join()
                connections.close_all()


if __name__ == "__main__":
    run()
