from pathlib import Path

from http_utils import send_response, serve

PORT = 9103
HTML_FILE = Path(__file__).with_name("index.html")


def handle_request(connection, request):
    if request.path not in {"/", "/index.html"}:
        send_response(connection, 404, b"Not found")
        return
    if request.method != "GET":
        send_response(connection, 405, b"Method not allowed", Allow="GET")
        return
    try:
        page = HTML_FILE.read_bytes()
    except OSError as error:
        print(f"Не удалось прочитать index.html: {error}")
        send_response(connection, 500, b"Unable to read index.html")
        return
    send_response(connection, 200, page, "text/html; charset=utf-8")


if __name__ == "__main__":
    try:
        serve(PORT, handle_request)
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
