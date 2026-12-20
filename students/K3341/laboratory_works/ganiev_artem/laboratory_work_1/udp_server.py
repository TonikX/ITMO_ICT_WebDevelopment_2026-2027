"""Task 1: exchange two fixed UDP greetings."""
import socket

from socket_tools import HOST, port_argument


def main():
    args = port_argument("UDP greeting server", 9011).parse_args()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind((HOST, args.port))
        print(f"READY {server.getsockname()[1]}", flush=True)
        while True:
            message, sender = server.recvfrom(65535)
            if message == b"Hello, server":
                print(message.decode("ascii"), flush=True)
                server.sendto(b"Hello, client", sender)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
