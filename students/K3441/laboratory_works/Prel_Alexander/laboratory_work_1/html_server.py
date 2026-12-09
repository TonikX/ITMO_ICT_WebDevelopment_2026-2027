"""Задание 3. Загрузка HTML из файла и ручное формирование HTTP-ответа."""

from pathlib import Path
from http_utils import HTTPError, respond, serve
from net_utils import arguments

PAGE = Path(__file__).resolve().parent / "index.html"


def handle(connection, request):
    if request.method != "GET":
        respond(connection, 405, "Метод не поддерживается", {"Allow": "GET"})
        return
    if request.target.partition("?")[0] not in ("/", "/index.html"):
        raise HTTPError(404, "Страница не найдена")
    try:
        page = PAGE.read_bytes()
    except OSError:
        raise HTTPError(500, "Не удалось прочитать index.html")
    respond(connection, 200, page)


def main(argv=None):
    args = arguments("HTTP-сервер статической страницы", 9003).parse_args(argv)
    serve(args.host, args.port, handle)


if __name__ == "__main__":
    main()
