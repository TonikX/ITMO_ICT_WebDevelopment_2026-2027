"""Тесты GET/POST и HTML-файла сокетного HTTP-сервера."""

import socket
import unittest
from unittest.mock import Mock
from urllib.parse import urlencode

from socket_lab.http_server import (
    GradeBook,
    INDEX_PATH,
    MAX_REQUEST_BYTES,
    build_http_response,
    handle_http_request,
    receive_http_request,
)


def make_request(method: str, body: str = "", path: str = "/") -> bytes:
    """Сформировать HTTP-запрос для теста обработчика."""
    encoded_body = body.encode("utf-8")
    headers = (
        f"{method} {path} HTTP/1.1\r\n"
        "Host: localhost\r\n"
        f"Content-Length: {len(encoded_body)}\r\n"
        "Content-Type: application/x-www-form-urlencoded\r\n"
        "\r\n"
    )
    return headers.encode("ascii") + encoded_body


class HttpResponseTests(unittest.TestCase):
    """Проверки структуры ответа и обязательных HTTP-сценариев."""

    def test_response_has_valid_utf8_content_length(self):
        """Content-Length вычисляется по байтам, а не по символам."""
        response = build_http_response("Привет")
        headers, body = response.split(b"\r\n\r\n", 1)

        self.assertIn(b"HTTP/1.1 200 OK", headers)
        self.assertIn(b"Content-Length: 12", headers)
        self.assertEqual(body.decode("utf-8"), "Привет")

    def test_get_loads_index_html(self):
        """GET возвращает страницу, загруженную из отдельного index.html."""
        grade_book = GradeBook()
        response = handle_http_request(make_request("GET"), grade_book)
        _, body = response.split(b"\r\n\r\n", 1)

        self.assertTrue(INDEX_PATH.is_file())
        self.assertTrue(response.startswith(b"HTTP/1.1 200 OK\r\n"))
        self.assertIn("Оценки по дисциплинам", body.decode("utf-8"))
        self.assertNotIn("{{grades_rows}}", body.decode("utf-8"))

    def test_post_saves_grade_and_get_returns_it(self):
        """POST сохраняет данные, которые затем присутствуют в GET-ответе."""
        grade_book = GradeBook()
        form = urlencode({"subject": "Web-программирование", "grade": "5"})

        post_response = handle_http_request(
            make_request("POST", form),
            grade_book,
        )
        get_response = handle_http_request(make_request("GET"), grade_book)
        _, get_body = get_response.split(b"\r\n\r\n", 1)

        self.assertTrue(post_response.startswith(b"HTTP/1.1 200 OK\r\n"))
        self.assertEqual(grade_book.grades, {"Web-программирование": ["5"]})
        self.assertIn("Web-программирование", get_body.decode("utf-8"))
        self.assertIn("<td>5</td>", get_body.decode("utf-8"))

    def test_post_rejects_blank_fields(self):
        """POST с пустой дисциплиной получает ответ 400."""
        grade_book = GradeBook()
        form = urlencode({"subject": "", "grade": "5"})

        response = handle_http_request(make_request("POST", form), grade_book)

        self.assertTrue(response.startswith(b"HTTP/1.1 400 Bad Request\r\n"))
        self.assertEqual(grade_book.grades, {})

    def test_unsupported_method_returns_405(self):
        """Неподдерживаемый HTTP-метод получает статус 405."""
        response = handle_http_request(make_request("PUT"), GradeBook())

        self.assertTrue(response.startswith(b"HTTP/1.1 405 Method Not Allowed\r\n"))

    def test_request_reader_receives_complete_post_body(self):
        """Чтение сокета учитывает Content-Length тела POST-запроса."""
        sender, receiver = socket.socketpair()
        request = make_request("POST", "subject=Web&grade=5")

        with sender, receiver:
            sender.sendall(request)
            self.assertEqual(receive_http_request(receiver), request)

    def test_repeated_subject_has_one_row_with_all_grades(self):
        """Две оценки предмета хранятся и выводятся в одной записи."""
        grade_book = GradeBook()
        for grade in ("5", "4"):
            form = urlencode({"subject": " Математика ", "grade": grade})
            handle_http_request(make_request("POST", form), grade_book)
        response = handle_http_request(make_request("GET"), grade_book)
        page = response.split(b"\r\n\r\n", 1)[1].decode("utf-8")
        self.assertEqual(grade_book.grades, {"Математика": ["5", "4"]})
        self.assertEqual(page.count("<td>Математика</td>"), 1)
        self.assertIn("<td>5, 4</td>", page)

    def test_different_subjects_remain_separate(self):
        """Оценки разных дисциплин не смешиваются."""
        grade_book = GradeBook()
        grade_book.add("Web", "5")
        grade_book.add("Python", "4")
        self.assertEqual(grade_book.grades, {"Web": ["5"], "Python": ["4"]})

    def test_html_in_fields_is_escaped(self):
        """Пользовательские поля выводятся как текст, а не HTML."""
        grade_book = GradeBook()
        grade_book.add("<script>", "<b>5</b>")
        response = handle_http_request(make_request("GET"), grade_book)
        self.assertIn(b"&lt;script&gt;", response)
        self.assertIn(b"&lt;b&gt;5&lt;/b&gt;", response)

    def test_truncated_body_is_rejected(self):
        """Закрытие соединения до Content-Length не считается полным POST."""
        request = make_request("POST", "subject=Web&grade=5")
        connection = Mock()
        connection.recv.side_effect = [request[:-1], b""]
        with self.assertRaises(ValueError):
            receive_http_request(connection)

    def test_fragmented_headers_and_body_are_read_completely(self):
        """HTTP-запрос может прийти несколькими независимыми порциями."""
        request = make_request("POST", "subject=Web&grade=5")
        split_at = request.index(b"\r\n\r\n") + 2
        connection = Mock()
        connection.recv.side_effect = [
            request[:10],
            request[10:split_at],
            request[split_at:-3],
            request[-3:],
        ]
        self.assertEqual(receive_http_request(connection), request)

    def test_invalid_content_lengths_are_rejected(self):
        """Отрицательная, нечисловая и чрезмерная длина отклоняются сразу."""
        for length in ("-1", "invalid", str(MAX_REQUEST_BYTES)):
            with self.subTest(length=length):
                connection = Mock()
                connection.recv.return_value = (
                    f"POST / HTTP/1.1\r\nContent-Length: {length}\r\n\r\n"
                ).encode("ascii")
                with self.assertRaises(ValueError):
                    receive_http_request(connection)
                self.assertEqual(connection.recv.call_count, 1)

    def test_incomplete_headers_are_rejected(self):
        """Оборванные заголовки не передаются обработчику формы."""
        connection = Mock()
        connection.recv.side_effect = [b"POST / HTTP/1.1\r\n", b""]
        with self.assertRaises(ValueError):
            receive_http_request(connection)

    def test_unknown_path_returns_404(self):
        """Неизвестный путь не изменяет журнал."""
        grade_book = GradeBook()
        response = handle_http_request(make_request("GET", path="/missing"), grade_book)
        self.assertTrue(response.startswith(b"HTTP/1.1 404 Not Found"))
        self.assertEqual(grade_book.grades, {})


if __name__ == "__main__":
    unittest.main()
