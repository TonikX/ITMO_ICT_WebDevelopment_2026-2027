import json
import socket

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5002

OPERATIONS = {
    "1": ("pythagoras", "Теорема Пифагора", ["Первый катет: ", "Второй катет: "]),
    "2": ("quadratic", "Квадратное уравнение", ["a: ", "b: ", "c: "]),
    "3": ("trapezoid", "Площадь трапеции", ["Основание a: ", "Основание b: ", "Высота h: "]),
    "4": ("parallelogram", "Площадь параллелограмма", ["Основание a: ", "Высота h: "]),
}

def main():
    print("Выберите операцию:")
    for key, (_, title, _) in OPERATIONS.items():
        print(f"{key}. {title}")
    choice = input("Ваш выбор: ").strip()
    if choice not in OPERATIONS:
        print("Нет такого варианта.")
        return

    operation, title, prompts = OPERATIONS[choice]
    try:
        values = [float(input(prompt)) for prompt in prompts]
    except ValueError:
        print("Нужно вводить числа.")
        return

    request = {"operation": operation, "values": values}
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((SERVER_HOST, SERVER_PORT))
        client.sendall((json.dumps(request) + "\n").encode("utf-8"))
        chunks = []
        while True:
            data = client.recv(4096)
            if not data:
                break
            chunks.append(data)
            if b"\n" in data:
                break

    response = json.loads(b"".join(chunks).decode("utf-8").split("\n", 1)[0])
    if response["ok"]:
        print(f"{response['description']}: {response['result']}")
    else:
        print(f"Ошибка сервера: {response['error']}")

if __name__ == "__main__":
    main()
