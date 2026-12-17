"""Тесты квадратного уравнения и TCP-операции варианта №2."""

import math
import socket
import threading
import unittest

from socket_lab.math_client import request_quadratic_roots
from socket_lab.math_server import handle_client, process_request, solve_quadratic


class QuadraticEquationTests(unittest.TestCase):
    """Проверки действительных корней, ошибок и сетевого обмена."""

    def test_two_real_roots(self):
        """Положительный дискриминант даёт два корня."""
        roots = solve_quadratic(1, -3, 2)
        self.assertEqual(len(roots), 2)
        self.assertAlmostEqual(roots[0], 1)
        self.assertAlmostEqual(roots[1], 2)

    def test_repeated_root(self):
        """Нулевой дискриминант даёт один корень."""
        for coefficients, expected in (((1, 2, 1), -1), ((1, -10, 25), 5)):
            with self.subTest(coefficients=coefficients):
                self.assertEqual(solve_quadratic(*coefficients), (expected,))

    def test_no_real_roots(self):
        """Отрицательный дискриминант не даёт действительных корней."""
        self.assertEqual(solve_quadratic(1, 0, 1), ())
        self.assertEqual(process_request("1 0 1"), "Действительных корней нет")

    def test_zero_constant_and_negative_leading_coefficient(self):
        """Допускаются нулевой свободный член и отрицательный коэффициент a."""
        self.assertEqual(solve_quadratic(-1, 2, 0), (0, 2))
        self.assertEqual(solve_quadratic(1, 0, 0), (0,))

    def test_small_root_keeps_precision(self):
        """Вычитание близких чисел не обнуляет малый корень."""
        roots = solve_quadratic(1, -100_000_000, 1)
        self.assertTrue(math.isclose(roots[0], 1e-8))
        self.assertTrue(math.isclose(roots[0] * roots[1], 1))

    def test_common_scale_does_not_change_roots(self):
        """Очень малые и большие общие множители не меняют решение."""
        for scale in (1e-200, 1e200):
            with self.subTest(scale=scale):
                roots = solve_quadratic(scale, -3 * scale, 2 * scale)
                self.assertAlmostEqual(roots[0], 1)
                self.assertAlmostEqual(roots[1], 2)

    def test_zero_leading_coefficient_is_rejected(self):
        """Линейное уравнение не принимается за квадратное."""
        with self.assertRaises(ValueError):
            solve_quadratic(0, 2, 1)

    def test_non_finite_coefficients_are_rejected(self):
        """NaN и бесконечности не используются в вычислениях."""
        for value in (math.nan, math.inf, -math.inf):
            for coefficients in ((value, 1, 1), (1, value, 1), (1, 1, value)):
                with (
                    self.subTest(coefficients=coefficients),
                    self.assertRaises(
                        ValueError,
                    ),
                ):
                    solve_quadratic(*coefficients)

    def test_overflow_is_reported_as_error(self):
        """Переполнение дискриминанта или корней не выдаётся как решение."""
        self.assertTrue(process_request("1e-320 1e308 1").startswith("ERROR:"))
        self.assertTrue(process_request("1e-320 1 1").startswith("ERROR:"))

    def test_invalid_requests_return_error(self):
        """Требуются ровно три числовых коэффициента."""
        for request in ("", "3 4", "1 2 3 4", "one 2 3", "0 2 1", "nan 2 1"):
            with self.subTest(request=request):
                self.assertTrue(process_request(request).startswith("ERROR:"))

    def test_repeated_root_response(self):
        """Ответ однозначно сообщает единственный действительный корень."""
        self.assertEqual(process_request("1 2 1"), "Корень: x = -1")

    def test_tcp_client_receives_roots_from_server(self):
        """Клиент передаёт три коэффициента и получает ответ по TCP."""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind(("127.0.0.1", 0))
            server.listen(1)
            server.settimeout(2)
            host, port = server.getsockname()[:2]

            def run_server() -> None:
                connection, _ = server.accept()
                with connection:
                    connection.settimeout(2)
                    handle_client(connection)

            server_thread = threading.Thread(target=run_server, daemon=True)
            server_thread.start()
            response = request_quadratic_roots(host, port, 1, -3, 2)
            server_thread.join(timeout=2)

        self.assertFalse(server_thread.is_alive())
        self.assertEqual(response, "Корни: x1 = 1; x2 = 2")


if __name__ == "__main__":
    unittest.main()
