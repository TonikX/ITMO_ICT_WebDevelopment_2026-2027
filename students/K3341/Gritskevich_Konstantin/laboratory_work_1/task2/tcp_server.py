import cmath
import json
import math
import socket
import sys

HOST = "127.0.0.1"
PORT = 9002
BUFFER_SIZE = 4096


def solve_pythagoras(params: dict) -> dict:
    """Вариант 1: Теорема Пифагора. Вычисление гипотенузы по двум катетам c = sqrt(a^2 + b^2)."""
    try:
        a = float(params.get("a", 0))
        b = float(params.get("b", 0))
    except (TypeError, ValueError):
        return {"status": "error", "error": "Параметры 'a' и 'b' должны быть числами."}

    if a <= 0 or b <= 0:
        return {"status": "error", "error": "Длины катетов должны быть строго положительными."}

    c = math.sqrt(a**2 + b**2)
    return {
        "status": "ok",
        "operation": "Теорема Пифагора",
        "formula": "c = sqrt(a^2 + b^2)",
        "inputs": {"a": a, "b": b},
        "result": round(c, 4),
        "details": f"c = sqrt({a}^2 + {b}^2) = sqrt({a**2 + b**2}) ≈ {c:.4f}",
    }


def solve_quadratic(params: dict) -> dict:
    """Вариант 2: Квадратное уравнение ax^2 + bx + c = 0."""
    try:
        a = float(params.get("a", 0))
        b = float(params.get("b", 0))
        c = float(params.get("c", 0))
    except (TypeError, ValueError):
        return {"status": "error", "error": "Параметры 'a', 'b', 'c' должны быть числами."}

    if a == 0:
        if b == 0:
            return {"status": "error", "error": "При a=0 и b=0 уравнение вырождается (нет корней или бесконечно много)."}
        x = -c / b
        return {
            "status": "ok",
            "operation": "Линейное уравнение (a = 0)",
            "formula": "bx + c = 0 => x = -c / b",
            "inputs": {"a": a, "b": b, "c": c},
            "result": round(x, 4),
            "details": f"x = -({c}) / {b} = {x:.4f}",
        }

    d = b**2 - 4 * a * c
    if d > 0:
        x1 = (-b + math.sqrt(d)) / (2 * a)
        x2 = (-b - math.sqrt(d)) / (2 * a)
        roots = [round(x1, 4), round(x2, 4)]
        details = f"D = {d:.4f} > 0; x1 = {x1:.4f}, x2 = {x2:.4f}"
    elif d == 0:
        x1 = -b / (2 * a)
        roots = [round(x1, 4)]
        details = f"D = 0; единственный корень x = {x1:.4f}"
    else:
        # Комплексные корни
        sqrt_d = cmath.sqrt(d)
        x1 = (-b + sqrt_d) / (2 * a)
        x2 = (-b - sqrt_d) / (2 * a)
        roots = [f"{x1.real:.4f} + {x1.imag:.4f}i", f"{x2.real:.4f} + {x2.imag:.4f}i"]
        details = f"D = {d:.4f} < 0; корни комплексные: x1 = {roots[0]}, x2 = {roots[1]}"

    return {
        "status": "ok",
        "operation": "Решение квадратного уравнения",
        "formula": "ax^2 + bx + c = 0, D = b^2 - 4ac",
        "inputs": {"a": a, "b": b, "c": c},
        "discriminant": round(d, 4),
        "result": roots,
        "details": details,
    }


def solve_trapezoid_area(params: dict) -> dict:
    """Вариант 3: Поиск площади трапеции S = ((a + b) / 2) * h."""
    try:
        a = float(params.get("a", 0))
        b = float(params.get("b", 0))
        h = float(params.get("h", 0))
    except (TypeError, ValueError):
        return {"status": "error", "error": "Параметры 'a', 'b' и 'h' должны быть числами."}

    if a <= 0 or b <= 0 or h <= 0:
        return {"status": "error", "error": "Основания (a, b) и высота (h) должны быть строго положительными числами."}

    area = ((a + b) / 2.0) * h
    return {
        "status": "ok",
        "operation": "Площадь трапеции",
        "formula": "S = ((a + b) / 2) * h",
        "inputs": {"a": a, "b": b, "h": h},
        "result": round(area, 4),
        "details": f"S = (({a} + {b}) / 2) * {h} = {area:.4f}",
    }


def solve_parallelogram_area(params: dict) -> dict:
    """Вариант 4: Поиск площади параллелограмма S = a * h."""
    try:
        a = float(params.get("a", 0))
        h = float(params.get("h", 0))
    except (TypeError, ValueError):
        return {"status": "error", "error": "Параметры 'a' и 'h' должны быть числами."}

    if a <= 0 or h <= 0:
        return {"status": "error", "error": "Основание (a) и высота (h) должны быть строго положительными числами."}

    area = a * h
    return {
        "status": "ok",
        "operation": "Площадь параллелограмма",
        "formula": "S = a * h",
        "inputs": {"a": a, "h": h},
        "result": round(area, 4),
        "details": f"S = {a} * {h} = {area:.4f}",
    }


DISPATCHER = {
    1: solve_pythagoras,
    2: solve_quadratic,
    3: solve_trapezoid_area,
    4: solve_parallelogram_area,
    "pythagoras": solve_pythagoras,
    "quadratic": solve_quadratic,
    "trapezoid": solve_trapezoid_area,
    "parallelogram": solve_parallelogram_area,
}


def process_request(raw_data: str) -> dict:
    """Парсинг JSON-запроса от клиента и вызов нужной математической операции."""
    try:
        req = json.loads(raw_data)
    except json.JSONDecodeError:
        return {"status": "error", "error": "Некорректный JSON в теле запроса."}

    variant = req.get("variant")
    params = req.get("params", {})

    handler = DISPATCHER.get(variant)
    if not handler:
        return {
            "status": "error",
            "error": f"Неизвестный вариант операции: {variant}. Доступны: 1 (Пифагор), 2 (Квадратное уравнение), 3 (Трапеция), 4 (Параллелограмм).",
        }

    return handler(params)


def start_server(host: str = HOST, port: int = PORT):
    """Запуск TCP-сервера для математических вычислений."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((host, port))
        server_socket.listen(5)
        print(f"[TCP Server] Сервер математических вычислений запущен на {host}:{port}")
        print("[TCP Server] Ожидание подключений клиентов...")

        while True:
            client_conn, client_addr = server_socket.accept()
            print(f"[TCP Server] Подключился клиент {client_addr}")
            try:
                data = client_conn.recv(BUFFER_SIZE)
                if not data:
                    continue

                raw_request = data.decode("utf-8")
                print(f"[TCP Server] Запрос от {client_addr}: {raw_request.strip()}")

                response_dict = process_request(raw_request)
                response_json = json.dumps(response_dict, ensure_ascii=False, indent=2)

                client_conn.sendall(response_json.encode("utf-8"))
                print(f"[TCP Server] Отправлен результат клиенту {client_addr}")
            except Exception as e:
                err_resp = json.dumps({"status": "error", "error": str(e)}, ensure_ascii=False)
                client_conn.sendall(err_resp.encode("utf-8"))
            finally:
                client_conn.close()
                print(f"[TCP Server] Соединение с {client_addr} закрыто.")
    except KeyboardInterrupt:
        print("\n[TCP Server] Сервер остановлен пользователем.")
    finally:
        server_socket.close()


if __name__ == "__main__":
    host_arg = sys.argv[1] if len(sys.argv) > 1 else HOST
    port_arg = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
    start_server(host_arg, port_arg)
