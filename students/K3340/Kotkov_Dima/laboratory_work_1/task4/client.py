import socket
import sys
from threading import Thread
from tcp import HOST

PORT = 9104

def client():
    with socket.create_connection((HOST, PORT)) as conn:
        with conn.makefile("r", encoding="utf-8") as stream:
            conn.sendall((input("Имя: ") + "\n").encode())
            reply = stream.readline().strip()
            if reply != "OK":
                print(reply)
                return

            def receive():
                for line in stream:
                    print(line.rstrip(), flush=True)

            reader = Thread(target=receive, daemon=True)
            reader.start()
            print("Введите сообщение или /quit для выхода.")
            try:
                for line in sys.stdin:
                    conn.sendall((line.rstrip("\n") + "\n").encode())
                    if line.rstrip("\n") == "/quit":
                        break
            finally:
                conn.shutdown(socket.SHUT_WR)
                reader.join()

if __name__ == "__main__":
    client()
