# Протокол проверки

Прель Александр · К3441.

Запуск: 2026-12-09 16:09 (Москва). Python 3.9.6.

Результаты ниже получены программой `python3 tools/verify.py` через реальные локальные соединения. Тестовые серверы работают на свободных портах и завершаются после проверки. Журнал демонстрации временный, пользовательские оценки не изменяются.

## Автоматические тесты

```text
test_calculator_large_finite_values (test_lab.LabTests) ... ok
test_calculator_real_keyboard_client (test_lab.LabTests) ... ok
test_calculator_rejects_invalid_input_and_keeps_running (test_lab.LabTests) ... ok
test_chat_abrupt_disconnect (test_lab.LabTests) ... ok
test_chat_duplicate_name_and_quit (test_lab.LabTests) ... ok
test_chat_fragmented_and_combined_frames (test_lab.LabTests) ... ok
test_chat_parallel_messages_are_not_mixed (test_lab.LabTests) ... ok
test_chat_real_client (test_lab.LabTests) ... ok
test_chat_three_clients_unicode_and_sender_identity (test_lab.LabTests) ... ok
test_grades_content_type_and_duplicate_fields (test_lab.LabTests) ... ok
test_grades_grouping_redirect_and_persistence (test_lab.LabTests) ... ok
test_grades_validation_and_html_escaping (test_lab.LabTests) ... ok
test_http_invalid_headers (test_lab.LabTests) ... ok
test_http_partial_body_rejected (test_lab.LabTests) ... ok
test_http_request_limits (test_lab.LabTests) ... ok
test_pythagoras_fragmented_tcp (test_lab.LabTests) ... ok
test_static_html_from_disk_and_byte_length (test_lab.LabTests) ... ok
test_static_unknown_path_and_method (test_lab.LabTests) ... ok
test_udp_real_client_and_server (test_lab.LabTests) ... ok
test_udp_server_survives_invalid_utf8 (test_lab.LabTests) ... ok

----------------------------------------------------------------------
Ran 20 tests in 0.945s

OK
```

## 1. UDP

Сервер:

```text
UDP-сервер 127.0.0.1:50245
('127.0.0.1', 57501): Hello, server
```

Клиент:

```text
Hello, client
```

## 2. Пифагор

Ввод: `3`, затем `4`.

```text
Катет a: Катет b: Гипотенуза c = 5
```

## 3. HTML

```text
HTTP status: 200
Content-Type: text/html; charset=utf-8
Content-Length: 1405
Получено байт: 1405
Прель Александр присутствует в HTML: True
```

## 4. Три клиента чата

```text
Борис получил: {"type": "message", "name": "Александр", "text": "Привет, участники!"}
Вера получила: {"type": "message", "name": "Александр", "text": "Привет, участники!"}
Вера вышла: {"type": "bye"}
Борис увидел выход: {"type": "leave", "name": "Вера"}
```

## 5. Журнал оценок

```text
Статусы двух POST: [303, 303]
GET после перезапуска: 200
Одна строка Математика с оценками 5, 4: True
```

Сохранённый файл:

```json
{
  "Математика": [
    5,
    4
  ]
}
```
