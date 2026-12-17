import argparse
import json
import socket
import sys

HOST = "127.0.0.1"
PORT = 9002
BUFFER_SIZE = 4096


def prompt_float(prompt_text: str) -> float:
    """Безопасный ввод вещественного числа с клавиатуры."""
    while True:
        try:
            val = input(prompt_text).strip()
            return float(val)
        except ValueError:
            print("Ошибка: введите корректное число (например, 5 или 3.14).")


def interactive_menu() -> tuple[int, dict]:
    """Интерактивное меню выбора варианта математической операции и ввод параметров."""
    print("\n" + "=" * 55)
    print("Выберите математическую операцию (по варианту в журнале):")
    print("1. Теорема Пифагора (гипотенуза по катетам a и b)")
    print("2. Решение квадратного уравнения (ax^2 + bx + c = 0)")
    print("3. Поиск площади трапеции (основания a, b и высота h)")
    print("4. Поиск площади параллелограмма (основание a и высота h)")
    print("=" * 55)

    while True:
        choice_str = input("Введите номер операции (1-4) или 'q' для выхода: ").strip()
        if choice_str.lower() in ("q", "quit", "exit"):
            sys.exit(0)
        if choice_str in ("1", "2", "3", "4"):
            variant = int(choice_str)
            break
        print("Неверный выбор. Введите число от 1 до 4.")

    params = {}
    if variant == 1:
        print("\n--- Вариант 1: Теорема Пифагора ---")
        params["a"] = prompt_float("Введите длину первого катета (a): ")
        params["b"] = prompt_float("Введите длину второго катета (b): ")
    elif variant == 2:
        print("\n--- Вариант 2: Квадратное уравнение ax^2 + bx + c = 0 ---")
        params["a"] = prompt_float("Введите коэффициент a: ")
        params["b"] = prompt_float("Введите коэффициент b: ")
        params["c"] = prompt_float("Введите коэффициент c: ")
    elif variant == 3:
        print("\n--- Вариант 3: Площадь трапеции ---")
        params["a"] = prompt_float("Введите верхнее основание (a): ")
        params["b"] = prompt_float("Введите нижнее основание (b): ")
        params["h"] = prompt_float("Введите высоту трапеции (h): ")
    elif variant == 4:
        print("\n--- Вариант 4: Площадь параллелограмма ---")
        params["a"] = prompt_float("Введите длину основания (a): ")
        params["h"] = prompt_float("Введите высоту параллелограмма (h): ")

    return variant, params


def execute_request(variant: int, params: dict, host: str = HOST, port: int = PORT) -> dict:
    """Отправка TCP-запроса на сервер и получение результата."""
    payload = json.dumps({"variant": variant, "params": params}, ensure_ascii=False)

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((host, port))
        client_socket.sendall(payload.encode("utf-8"))

        data = b""
        while True:
            chunk = client_socket.recv(BUFFER_SIZE)
            if not chunk:
                break
            data += chunk

        result = json.loads(data.decode("utf-8"))
        return result
    finally:
        client_socket.close()


def print_response(resp: dict):
    """Красивый вывод ответа от сервера."""
    print("\n--- [Ответ сервера] ---")
    if resp.get("status") == "ok":
        print(f"Операция: {resp.get('operation')}")
        print(f"Формула:  {resp.get('formula')}")
        print(f"Детали:   {resp.get('details')}")
        print(f"Результат: {resp.get('result')}")
    else:
        print(f"Ошибка вычисления: {resp.get('error')}")
    print("-----------------------\n")


def main():
    parser = argparse.ArgumentParser(description="TCP Client для математических вычислений")
    parser.add_argument("--host", default=HOST, help="Хост сервера")
    parser.add_argument("--port", type=int, default=PORT, help="Порт сервера")
    parser.add_argument("--variant", type=int, choices=[1, 2, 3, 4], help="Номер варианта (1-4)")
    parser.add_argument("--params", type=str, help="Параметры в формате JSON, например '{\"a\": 3, \"b\": 4}'")

    args = parser.parse_args()

    if args.variant is not None and args.params is not None:
        params = json.loads(args.params)
        resp = execute_request(args.variant, params, args.host, args.port)
        print_response(resp)
    else:
        try:
            while True:
                variant, params = interactive_menu()
                resp = execute_request(variant, params, args.host, args.port)
                print_response(resp)
                cont = input("Выполнить еще одно вычисление? (y/n): ").strip().lower()
                if cont not in ("y", "yes", "д", "да"):
                    break
        except KeyboardInterrupt:
            print("\nРабота завершена.")


if __name__ == "__main__":
    main()
