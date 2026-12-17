import json
import socket


ADDRESS = ("127.0.0.1", 50008)


def main():
    request = {
        "a": input("Первое основание: ").strip().replace(",", "."),
        "b": input("Второе основание: ").strip().replace(",", "."),
        "height": input("Высота: ").strip().replace(",", "."),
    }
    try:
        with socket.create_connection(ADDRESS, timeout=5) as connection:
            connection.sendall((json.dumps(request) + "\n").encode("utf-8"))
            with connection.makefile("rb") as stream:
                response = json.loads(stream.readline())
    except (OSError, ValueError) as error:
        raise SystemExit(f"Не удалось получить ответ сервера: {error}")

    if "error" in response:
        raise SystemExit(response["error"])
    print(f"Площадь трапеции: {response['area']:.12g}")


if __name__ == "__main__":
    main()
