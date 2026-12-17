import socket
import sys

HOST = "127.0.0.1"
PORT = 9001
BUFFER_SIZE = 1024


def send_message(
    host: str = HOST,
    port: int = PORT,
    message: str = "Hello, server",
    timeout: float = 5.0,
):
    """
    Отправка UDP-сообщения серверу и ожидание ответа.
    """
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_socket.settimeout(timeout)

    try:
        print(f"[UDP Client] Отправка сообщения '{message}' на {host}:{port}...")
        client_socket.sendto(message.encode("utf-8"), (host, port))

        data, server_address = client_socket.recvfrom(BUFFER_SIZE)
        response = data.decode("utf-8")
        print(f"[UDP Client] Получен ответ от сервера {server_address}: {response}")
        return response
    except socket.timeout:
        print(f"[UDP Client] Таймаут ожидания ответа ({timeout} с). Сервер не отвечает.", file=sys.stderr)
        return None
    except Exception as e:
        print(f"[UDP Client] Ошибка: {e}", file=sys.stderr)
        return None
    finally:
        client_socket.close()
        print("[UDP Client] Сокет закрыт.")


if __name__ == "__main__":
    host_arg = sys.argv[1] if len(sys.argv) > 1 else HOST
    port_arg = int(sys.argv[2]) if len(sys.argv) > 2 else PORT
    msg_arg = sys.argv[3] if len(sys.argv) > 3 else "Hello, server"
    send_message(host_arg, port_arg, msg_arg)
