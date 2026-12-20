"""Task 2: read the selected variant's parameters from the keyboard."""
import socket

from calculator import PARAMETERS
from socket_tools import HOST, TIMEOUT, port_argument, receive_line, send_line


def main():
    parser = port_argument("TCP calculator client", 9012)
    parser.add_argument("variant", type=int, choices=PARAMETERS)
    args = parser.parse_args()
    values = []
    for label in PARAMETERS[args.variant]:
        try:
            values.append(str(float(input(f"{label}: "))))
        except (EOFError, ValueError):
            parser.exit(2, "Enter one real number per line. Use a decimal point.\n")
    with socket.create_connection((HOST, args.port), TIMEOUT) as client:
        send_line(client, " ".join([str(args.variant), *values]))
        with client.makefile("rb") as stream:
            response = receive_line(stream)
    status, _, result = response.partition(" ")
    print(f"Result: {result}" if status == "OK" else response)
    return 0 if status == "OK" else 1


if __name__ == "__main__":
    raise SystemExit(main())
