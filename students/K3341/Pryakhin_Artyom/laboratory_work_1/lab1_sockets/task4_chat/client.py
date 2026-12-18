import socket
import threading

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 5004

def receive_messages(sock):
    file = sock.makefile("r", encoding="utf-8", newline="\n")
    try:
        for line in file:
            print(line.rstrip())
    except (ConnectionError, OSError):
        pass
    finally:
        print("\nСоединение с сервером закрыто.")

def main():
    username = input("Ваше имя: ").strip()
    if not username:
        print("Имя не должно быть пустым.")
        return

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((SERVER_HOST, SERVER_PORT))
                                                          
        prompt = client.recv(1024)
        print(prompt.decode("utf-8"), end="")
        client.sendall((username + "\n").encode("utf-8"))

        threading.Thread(target=receive_messages, args=(client,), daemon=True).start()
        print("Пишите сообщения. Для выхода введите /quit.")
        try:
            while True:
                message = input()
                client.sendall((message + "\n").encode("utf-8"))
                if message == "/quit":
                    break
        except (KeyboardInterrupt, BrokenPipeError, OSError):
            pass

if __name__ == "__main__":
    main()
