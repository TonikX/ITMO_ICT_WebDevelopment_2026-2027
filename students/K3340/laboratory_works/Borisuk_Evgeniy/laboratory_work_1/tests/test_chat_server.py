"""Интеграционные тесты многопользовательского TCP-чата."""

import io
import os
import socket
import sys
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from socket_lab.chat_client import main, run_client
from socket_lab.chat_server import ChatServer
from socket_lab.protocol import MAX_MESSAGE_BYTES, receive_line, send_line


class ChatServerTests(unittest.TestCase):
    """Проверки регистрации клиентов и доставки сообщений."""

    def setUp(self):
        """Запустить сервер на свободном локальном порту."""
        self.server = ChatServer(port=0)
        self.server.start()
        self.server_thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True,
        )
        self.server_thread.start()

    def tearDown(self):
        """Закрыть сокеты и дождаться завершения серверного потока."""
        self.server.stop()
        self.server_thread.join(timeout=1)

    def connect_client(self, name: str) -> socket.socket:
        """Подключить клиента и завершить обмен приветствиями."""
        client = socket.create_connection(self.server.address, timeout=1)
        self.assertEqual(receive_line(client), "Введите имя:")
        send_line(client, name)
        self.assertEqual(
            receive_line(client),
            "Подключение установлено. /quit — выйти.",
        )
        return client

    def create_input_pipe(self) -> tuple[io.TextIOWrapper, int]:
        """Создать поток ввода, управляемый тестом через файловый дескриптор."""
        read_descriptor, write_descriptor = os.pipe()
        input_stream = os.fdopen(read_descriptor, "r", encoding="utf-8")
        return input_stream, write_descriptor

    def test_message_is_sent_to_another_client(self):
        """Сообщение одного участника получает другой участник."""
        first = self.connect_client("Аня")
        second = self.connect_client("Борис")

        with first, second:
            self.assertIn("Борис присоединился", receive_line(first))
            send_line(first, "Проверка")
            self.assertEqual(receive_line(second), "Аня: Проверка")

    def test_duplicate_name_is_rejected(self):
        """Сервер не регистрирует двух клиентов с одинаковым именем."""
        first = self.connect_client("Аня")
        second = socket.create_connection(self.server.address, timeout=1)

        with first, second:
            self.assertEqual(receive_line(second), "Введите имя:")
            send_line(second, "Аня")
            self.assertEqual(receive_line(second), "Это имя уже занято.")

    def test_blank_name_is_rejected(self):
        """Пустое имя не добавляется в список участников."""
        client = socket.create_connection(self.server.address, timeout=1)

        with client:
            self.assertEqual(receive_line(client), "Введите имя:")
            send_line(client, "   ")
            self.assertEqual(receive_line(client), "Некорректное имя.")

    def test_console_client_stops_after_rejected_name(self):
        """Клиент завершает работу, даже если следующий ввод заблокирован."""
        input_stream, write_descriptor = self.create_input_pipe()
        os.write(write_descriptor, b"   \n")
        client_thread = threading.Thread(
            target=run_client,
            args=self.server.address,
            kwargs={"input_stream": input_stream},
        )
        with redirect_stdout(io.StringIO()):
            client_thread.start()
            try:
                client_thread.join(timeout=1)
                self.assertFalse(client_thread.is_alive())
            finally:
                os.close(write_descriptor)
                input_stream.close()
                client_thread.join(timeout=1)

    def test_console_client_stops_after_server_disconnect(self):
        """Клиент завершает работу после отключения сервера без ввода."""
        temporary_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        temporary_server.bind(("127.0.0.1", 0))
        temporary_server.listen()
        input_stream, write_descriptor = self.create_input_pipe()

        def close_connection() -> None:
            connection, _ = temporary_server.accept()
            with connection:
                send_line(connection, "Введите имя:")

        server_thread = threading.Thread(target=close_connection, daemon=True)
        server_thread.start()
        client_thread = threading.Thread(
            target=run_client,
            args=temporary_server.getsockname()[:2],
            kwargs={"input_stream": input_stream},
        )
        with redirect_stdout(io.StringIO()):
            client_thread.start()
            try:
                client_thread.join(timeout=1)
                self.assertFalse(client_thread.is_alive())
            finally:
                os.close(write_descriptor)
                input_stream.close()
                client_thread.join(timeout=1)
                temporary_server.close()
                server_thread.join(timeout=1)

    def test_console_client_reports_overlong_input_and_quits(self):
        """Слишком длинная строка не завершает клиент до команды выхода."""
        input_stream, write_descriptor = self.create_input_pipe()
        output = io.StringIO()
        client_thread = threading.Thread(
            target=run_client,
            args=self.server.address,
            kwargs={"input_stream": input_stream},
        )

        with redirect_stdout(output):
            client_thread.start()
            try:
                os.write(
                    write_descriptor,
                    b"\xd0\x90\xd0\xbd\xd1\x8f\n"
                    + b"x" * (MAX_MESSAGE_BYTES + 1)
                    + b"\n/quit\n",
                )
                client_thread.join(timeout=1)
                self.assertFalse(client_thread.is_alive())
            finally:
                os.close(write_descriptor)
                input_stream.close()
                client_thread.join(timeout=1)

        self.assertIn(str(MAX_MESSAGE_BYTES), output.getvalue())

    def test_console_client_handles_keyboard_interrupt(self):
        """Ctrl+C завершает основной поток без вывода трассировки."""
        error_output = io.StringIO()
        with (
            patch.object(sys, "argv", ["chat_client"]),
            patch(
                "socket_lab.chat_client.run_client",
                side_effect=KeyboardInterrupt,
            ),
            redirect_stderr(error_output),
            self.assertRaises(SystemExit) as context,
        ):
            main()

        self.assertEqual(context.exception.code, 130)
        self.assertEqual(error_output.getvalue(), "Клиент остановлен.\n")

    def test_maximum_text_with_unicode_name_is_delivered(self):
        """Имя отправителя не сокращает допустимый размер текста."""
        first = self.connect_client("Я" * 40)
        second = self.connect_client("Борис")
        with first, second:
            receive_line(first)
            text = "я" * 2048
            send_line(first, text)
            self.assertEqual(receive_line(second), f"{'Я' * 40}: {text}")
            send_line(first, "Продолжение")
            self.assertEqual(receive_line(second), f"{'Я' * 40}: Продолжение")

    def test_oversized_text_does_not_disconnect_client(self):
        """Превышение лимита текста сообщает ошибку и сохраняет сессию."""
        first = self.connect_client("Аня")
        second = self.connect_client("Борис")
        with first, second:
            receive_line(first)
            send_line(first, "x" * 4097)
            self.assertIn("4096", receive_line(first))
            send_line(first, "Снова")
            self.assertEqual(receive_line(second), "Аня: Снова")

    def test_three_clients_receive_broadcast_and_quit_notification(self):
        """Рассылка достигает двух адресатов, а выход удаляет участника."""
        first = self.connect_client("Аня")
        second = self.connect_client("Борис")
        third = self.connect_client("Вера")
        with first, second, third:
            receive_line(first)
            receive_line(first)
            receive_line(second)
            send_line(first, "Всем привет")
            self.assertEqual(receive_line(second), "Аня: Всем привет")
            self.assertEqual(receive_line(third), "Аня: Всем привет")
            send_line(third, "/quit")
            self.assertIn("Вера покинул", receive_line(first))
            self.assertIn("Вера покинул", receive_line(second))
            self.assertNotIn("Вера", self.server._clients.values())


if __name__ == "__main__":
    unittest.main()
