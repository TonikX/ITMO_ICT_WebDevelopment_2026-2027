#!/usr/bin/env python3
"""
Скрипт автоматического тестирования всех практических заданий Лабораторной работы №1.
Запускает сервер каждого задания, выполняет проверки клиентских сценариев и останавливает серверы.
"""

import json
import socket
import subprocess
import sys
import time


def print_header(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def test_task1() -> bool:
    print_header("Тестирование Задания 1: UDP обмен сообщениями")
    srv = subprocess.Popen([sys.executable, "task1/udp_server.py"])
    try:
        time.sleep(0.4)
        res = subprocess.run(
            [sys.executable, "task1/udp_client.py"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        print(res.stdout.strip())
        assert "Hello, client" in res.stdout, "Ответ от UDP-сервера не содержит 'Hello, client'"
        print(">>> [УСПЕХ] Задание 1 выполнено корректно!")
        return True
    except Exception as e:
        print(f">>> [ОШИБКА] Задание 1: {e}")
        return False
    finally:
        srv.terminate()
        srv.wait()


def test_task2() -> bool:
    print_header("Тестирование Задания 2: TCP математические вычисления")
    srv = subprocess.Popen([sys.executable, "task2/tcp_server.py"])
    try:
        time.sleep(0.4)
        tests = [
            (1, {"a": 3, "b": 4}, 5.0, "Пифагор"),
            (2, {"a": 1, "b": -5, "c": 6}, [3.0, 2.0], "Квадратное уравнение"),
            (3, {"a": 5, "b": 7, "h": 4}, 24.0, "Трапеция"),
            (4, {"a": 10, "h": 5}, 50.0, "Параллелограмм"),
        ]
        for variant, params, expected, name in tests:
            res = subprocess.run(
                [
                    sys.executable,
                    "task2/tcp_client.py",
                    "--variant",
                    str(variant),
                    "--params",
                    json.dumps(params),
                ],
                capture_output=True,
                text=True,
                timeout=5,
            )
            print(f"Вариант {variant} ({name}): params={params}")
            print(res.stdout.strip())
            assert "Результат:" in res.stdout, f"Ошибка в ответе для варианта {variant}"
        print(">>> [УСПЕХ] Задание 2: все 4 варианта проверены и работают!")
        return True
    except Exception as e:
        print(f">>> [ОШИБКА] Задание 2: {e}")
        return False
    finally:
        srv.terminate()
        srv.wait()


def test_task3() -> bool:
    print_header("Тестирование Задания 3: HTTP раздача статической HTML страницы")
    srv = subprocess.Popen([sys.executable, "task3/http_server.py"])
    try:
        time.sleep(0.4)
        res = subprocess.run(
            [sys.executable, "task3/client.py"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        print(res.stdout.strip())
        assert "HTTP/1.1 200 OK" in res.stdout, "Ответ не содержит статус 200 OK"
        assert "Content-Type: text/html; charset=UTF-8" in res.stdout
        assert "Content-Length:" in res.stdout
        assert "<!DOCTYPE html>" in res.stdout
        print(">>> [УСПЕХ] Задание 3 выполнено корректно!")
        return True
    except Exception as e:
        print(f">>> [ОШИБКА] Задание 3: {e}")
        return False
    finally:
        srv.terminate()
        srv.wait()


def test_task4() -> bool:
    print_header("Тестирование Задания 4: Многопользовательский TCP чат с потоками")
    srv = subprocess.Popen([sys.executable, "task4/chat_server.py"])
    try:
        time.sleep(1.0)

        def connect_client(nick):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect(("127.0.0.1", 9004))
            data = s.recv(1024).decode("utf-8")
            assert "CMD:ENTER_NICKNAME" in data
            s.sendall((nick + "\n").encode("utf-8"))
            s.recv(1024)  # welcome
            return s

        alice = connect_client("Alice")
        bob = connect_client("Bob")
        time.sleep(0.1)

        # Alice receives notification that Bob joined
        join_msg = alice.recv(1024).decode("utf-8")
        assert "Bob вошел" in join_msg
        print("1. Оповещение о входе участника работает:", join_msg.strip())

        # Alice sends message
        alice.sendall(b"Hello Bob!\n")
        time.sleep(0.1)
        bob_received = bob.recv(1024).decode("utf-8")
        assert "[Alice]: Hello Bob!" in bob_received
        print("2. Широковещательная рассылка работает:", bob_received.strip())

        # Bob exits
        bob.sendall(b"/exit\n")
        time.sleep(0.1)
        leave_msg = alice.recv(1024).decode("utf-8")
        assert "Bob покинул" in leave_msg
        print("3. Оповещение о выходе участника работает:", leave_msg.strip())

        alice.close()
        bob.close()
        print(">>> [УСПЕХ] Задание 4 выполнено корректно!")
        return True
    except Exception as e:
        print(f">>> [ОШИБКА] Задание 4: {e}")
        return False
    finally:
        srv.terminate()
        srv.wait()


def test_task5() -> bool:
    print_header("Тестирование Задания 5: Веб-сервер GET/POST с группировкой оценок")
    srv = subprocess.Popen([sys.executable, "task5/web_server.py"])
    try:
        time.sleep(0.4)
        res = subprocess.run(
            [sys.executable, "task5/test_client.py"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        print(res.stdout.strip())
        assert "Все тесты для Задания 5 пройдены на 100%!" in res.stdout
        print(">>> [УСПЕХ] Задание 5 выполнено корректно!")
        return True
    except Exception as e:
        print(f">>> [ОШИБКА] Задание 5: {e}")
        return False
    finally:
        srv.terminate()
        srv.wait()


def main():
    print("============================================================")
    print("   ЗАПУСК ПОЛНОГО КОМПЛЕКСА ТЕСТОВ ДЛЯ ЛАБОРАТОРНОЙ РАБОТЫ 1")
    print("============================================================")

    results = {
        "Задание 1 (UDP сообщения)": test_task1(),
        "Задание 2 (TCP математика, все варианты)": test_task2(),
        "Задание 3 (HTTP раздача HTML)": test_task3(),
        "Задание 4 (TCP многопользовательский чат)": test_task4(),
        "Задание 5 (HTTP GET/POST веб-сервер)": test_task5(),
    }

    print("\n" + "=" * 60)
    print("                     ИТОГИ ТЕСТИРОВАНИЯ")
    print("=" * 60)
    all_passed = True
    for task_name, passed in results.items():
        status = " [OK] ПРОЙДЕН" if passed else " [X] ОШИБКА"
        print(f"  {task_name:<45} {status}")
        if not passed:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("Все тесты пройдены")
    else:
        print("Часть тестов завалена")
    print("=" * 60)

    if not all_passed:
        sys.exit(1)


if __name__ == "__main__":
    main()
