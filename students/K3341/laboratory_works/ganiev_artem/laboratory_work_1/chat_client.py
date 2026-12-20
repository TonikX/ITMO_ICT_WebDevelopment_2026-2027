"""Task 4: run the same interactive client for each participant."""
import socket
import threading

from socket_tools import HOST, TIMEOUT, port_argument, receive_line, send_line


def print_messages(stream):
    try:
        while True:
            print(receive_line(stream), flush=True)
    except (EOFError, OSError, ValueError):
        pass


def main():
    parser = port_argument("Multiplayer TCP chat client", 9014)
    parser.add_argument("name")
    args = parser.parse_args()
    if "\r" in args.name or "\n" in args.name:
        parser.error("nickname must occupy one line")
    with socket.create_connection((HOST, args.port), TIMEOUT) as client:
        send_line(client, args.name)
        with client.makefile("rb") as stream:
            welcome = receive_line(stream)
            print(welcome, flush=True)
            if not welcome.startswith("OK "):
                return 1
            client.settimeout(None)
            receiver = threading.Thread(target=print_messages, args=(stream,), daemon=True)
            receiver.start()
            try:
                while receiver.is_alive():
                    try:
                        message = input()
                    except (EOFError, KeyboardInterrupt):
                        message = "/quit"
                    if len(message.encode("utf-8")) > 1000:
                        print("Enter at most 1000 UTF-8 bytes.")
                        continue
                    send_line(client, message)
                    if message.strip() == "/quit":
                        receiver.join(TIMEOUT)
                        break
            except OSError:
                pass
            finally:
                try:
                    client.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                receiver.join(TIMEOUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
