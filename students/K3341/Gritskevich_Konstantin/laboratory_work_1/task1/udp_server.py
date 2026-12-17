import socket
import sys

HOST = "127.0.0.1"
PORT = 9001
BUFFER_SIZE = 1024


def start_server(host: str = HOST, port: int = PORT):
    """
    Запуск UDP-сервера.
    Сервер ожидает датаграмму от клиента, выводит ее на экран,
    и отправляет ответное сообщение клиенту.
    """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server_socket.bind((host, port))
        print(f"[UDP Server] Сервер запущен на {host}:{port}")
        print("[UDP Server] Ожидание сообщений от клиентов (Ctrl+C для остановки)...")

        while True:
            data, client_address = server_socket.recvfrom(BUFFER_SIZE)
            message = data.decode("utf-8")
            print(f"[UDP Server] Получено сообщение от {client_address}: {message}")

            response = "Hello, client"
            server_socket.sendto(response.encode("utf-8"), client_address)
            print(f"[UDP Server] Отправлен ответ для {client_address}: {response}")
    except KeyboardInterrupt:
        print("\n[UDP Server] Сервер остановлен пользователем.")
    except Exception as e:
        print(f"[UDP Server] Ошибка: {e}", file=sys.stderr)
    finally:
        server_socket.close()
        print("[UDP Server] Сокет закрыт.")


if __name__ == "__main__":
    host_arg = sys.argv[1] if len(sys.argv) > 1 else HOST
    port_arg = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
    start_server(host_arg, port_arg)
