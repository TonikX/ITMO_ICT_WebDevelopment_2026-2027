import json
import math
import socket

HOST = "0.0.0.0"
PORT = 5002

def calculate(request):
    operation = request.get("operation")
    values = request.get("values", [])
    try:
        nums = [float(value) for value in values]
        if operation == "pythagoras":
            if len(nums) != 2 or min(nums) < 0:
                raise ValueError("Введите два неотрицательных катета.")
            result = math.hypot(*nums)
            description = "Гипотенуза"
        elif operation == "quadratic":
            if len(nums) != 3:
                raise ValueError("Нужны коэффициенты a, b, c.")
            a, b, c = nums
            if a == 0:
                raise ValueError("Коэффициент a не должен быть равен нулю.")
            d = b * b - 4 * a * c
            if d < 0:
                result = "Действительных корней нет"
            elif d == 0:
                result = [-b / (2 * a)]
            else:
                result = [(-b - math.sqrt(d)) / (2 * a),
                          (-b + math.sqrt(d)) / (2 * a)]
            description = "Корни уравнения"
        elif operation == "trapezoid":
            if len(nums) != 3:
                raise ValueError("Нужны основания a, b и высота h.")
            a, b, h = nums
            if min(nums) < 0:
                raise ValueError("Размеры не могут быть отрицательными.")
            result = (a + b) * h / 2
            description = "Площадь трапеции"
        elif operation == "parallelogram":
            if len(nums) != 2:
                raise ValueError("Нужны основание a и высота h.")
            a, h = nums
            if min(nums) < 0:
                raise ValueError("Размеры не могут быть отрицательными.")
            result = a * h
            description = "Площадь параллелограмма"
        else:
            raise ValueError("Неизвестная операция.")
        return {"ok": True, "description": description, "result": result}
    except (ValueError, TypeError) as error:
        return {"ok": False, "error": str(error)}

def receive_json(conn):
                                                                             
    chunks = []
    while True:
        chunk = conn.recv(4096)
        if not chunk:
            break
        chunks.append(chunk)
        if b"\n" in chunk:
            break
    return b"".join(chunks).split(b"\n", 1)[0]

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen()
        print(f"TCP-сервер запущен на {HOST}:{PORT}")
        while True:
            conn, address = server.accept()
            with conn:
                try:
                    raw = receive_json(conn)
                    request = json.loads(raw.decode("utf-8"))
                    response = calculate(request)
                except (json.JSONDecodeError, UnicodeDecodeError) as error:
                    response = {"ok": False, "error": f"Некорректный запрос: {error}"}
                conn.sendall((json.dumps(response, ensure_ascii=False) + "\n").encode("utf-8"))

if __name__ == "__main__":
    main()
