"""Task 1: send the greeting and print the server response."""
import socket

from socket_tools import HOST, TIMEOUT, port_argument


def main():
    args = port_argument("UDP greeting client", 9011).parse_args()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(TIMEOUT)
        client.connect((HOST, args.port))
        client.send(b"Hello, server")
        print(client.recv(64).decode("ascii"))


if __name__ == "__main__":
    main()
