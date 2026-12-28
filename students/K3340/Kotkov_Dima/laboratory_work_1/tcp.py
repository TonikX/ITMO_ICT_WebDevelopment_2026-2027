import socket
from threading import Thread

HOST = "127.0.0.1"


def serve(port, handler, threaded=False):
    def handle(conn):
        with conn:
            try:
                handler(conn)
            except (ConnectionError, TimeoutError):
                pass

    with socket.create_server((HOST, port)) as listener:
        print(f"Сервер слушает {HOST}:{port}", flush=True)
        while True:
            conn, _ = listener.accept()
            if threaded:
                Thread(target=handle, args=(conn,), daemon=True).start()
            else:
                handle(conn)
