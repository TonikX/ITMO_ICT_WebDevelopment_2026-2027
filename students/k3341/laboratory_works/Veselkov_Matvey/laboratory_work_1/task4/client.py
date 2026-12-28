import socket
import threading


def receive(stream):
    try:
        for line in stream:
            print(line.decode().rstrip(), flush=True)
    except OSError:
        pass


name = input("Имя: ").strip()
with socket.create_connection(("127.0.0.1", 9004)) as client:
    with client.makefile("rb") as stream:
        client.sendall((name + "\n").encode())
        answer = stream.readline().decode().strip()
        if answer != "OK":
            raise SystemExit(answer or "Нет ответа")
        print("Вы в чате. Для выхода введите /exit")
        reader = threading.Thread(target=receive, args=(stream,))
        reader.start()
        try:
            while reader.is_alive():
                text = input().strip()
                client.sendall((text + "\n").encode())
                if text == "/exit":
                    break
        except (EOFError, KeyboardInterrupt, OSError):
            pass
        finally:
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            reader.join()
