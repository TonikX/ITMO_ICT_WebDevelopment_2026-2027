import socket
import sys
import urllib.parse

HOST = "127.0.0.1"
PORT = 9005


def raw_http_request(method: str, path: str, body: str = "", content_type: str = "") -> tuple[int, dict, str]:
    """Выполнение сырого HTTP-запроса через TCP-сокет."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((HOST, PORT))
        headers = [
            f"{method} {path} HTTP/1.1",
            f"Host: {HOST}:{PORT}",
            "User-Agent: RawSocketTest/1.0",
            "Connection: close",
        ]
        body_bytes = body.encode("utf-8")
        if body_bytes:
            headers.append(f"Content-Length: {len(body_bytes)}")
            if content_type:
                headers.append(f"Content-Type: {content_type}")

        request_data = "\r\n".join(headers) + "\r\n\r\n"
        sock.sendall(request_data.encode("utf-8") + body_bytes)

        raw_resp = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            raw_resp += chunk

        resp_str = raw_resp.decode("utf-8", errors="replace")
        header_text, _, resp_body = resp_str.partition("\r\n\r\n")
        header_lines = header_text.split("\r\n")

        status_line = header_lines[0]
        status_code = int(status_line.split()[1])

        parsed_headers = {}
        for line in header_lines[1:]:
            if ":" in line:
                k, v = line.split(":", 1)
                parsed_headers[k.strip().lower()] = v.strip()

        return status_code, parsed_headers, resp_body
    finally:
        sock.close()


def main():
    print("--- 1. Тест GET / ---")
    status, headers, body = raw_http_request("GET", "/")
    print(f"Статус: {status}")
    print(f"Content-Type: {headers.get('content-type')}")
    assert status == 200
    assert "Учебный журнал оценок" in body
    print("GET / успешен!\n")

    print("--- 2. Тест POST новой дисциплины (Веб-программирование: 5) ---")
    post_body = urllib.parse.urlencode({"subject": "Веб-программирование", "grade": "5"})
    status, headers, _ = raw_http_request(
        "POST", "/grades", post_body, "application/x-www-form-urlencoded"
    )
    print(f"Статус: {status}")
    print(f"Location: {headers.get('location')}")
    assert status == 303
    print("POST первой оценки успешен!\n")

    print("--- 3. Тест POST второй оценки по той же дисциплине (Веб-программирование: 4) ---")
    post_body2 = urllib.parse.urlencode({"subject": "Веб-программирование", "grade": "4"})
    status, headers, _ = raw_http_request(
        "POST", "/grades", post_body2, "application/x-www-form-urlencoded"
    )
    assert status == 303
    print("POST второй оценки успешен (должно сгруппироваться в [5, 4])!\n")

    print("--- 4. Тест GET /api/grades (проверка группировки) ---")
    status, _, json_body = raw_http_request("GET", "/api/grades")
    print(f"Статус: {status}")
    print("JSON с сервера:\n", json_body)
    assert '"Веб-программирование": [\n    5,\n    4\n  ]' in json_body
    print("Группировка оценок по предмету работает корректно!\n")

    print("--- 5. Тест GET / (проверка отображения таблицы) ---")
    status, _, html_body = raw_http_request("GET", "/")
    assert "Веб-программирование" in html_body
    assert "5, 4" in html_body
    assert "4.50" in html_body  # средний балл (5 + 4) / 2 = 4.50
    print("HTML-страница корректно отображает средний балл и сгруппированные оценки!")
    print("\nВсе тесты для Задания 5 пройдены на 100%!")


if __name__ == "__main__":
    main()
