"""Task 2: calculate one response per TCP connection."""
import time

from calculator import PARAMETERS, calculate
from socket_tools import FrameReader, TIMEOUT, listen, port_argument, send_line


def handle(connection):
    connection.settimeout(TIMEOUT)
    parts = FrameReader(connection).read(deadline=time.monotonic() + TIMEOUT).split()
    try:
        if not parts or not parts[0].isascii() or not parts[0].isdigit():
            raise ValueError("expected variant followed by numbers")
        variant = int(parts[0])
        if variant not in PARAMETERS:
            raise ValueError("variant must be 1, 2, 3 or 4")
        if len(parts) != len(PARAMETERS[variant]) + 1:
            raise ValueError("wrong number of parameters")
        result = calculate(variant, [float(value) for value in parts[1:]])
    except ValueError as error:
        message = str(error)
        if message.startswith("could not convert string to float:"):
            message = "invalid number"
        send_line(connection, f"ERROR {message}")
    else:
        send_line(connection, f"OK {result}")


def main():
    args = port_argument("TCP calculator server", 9012).parse_args()
    with listen(args.port) as server:
        print(f"READY {server.getsockname()[1]}", flush=True)
        while True:
            connection, _ = server.accept()
            with connection:
                try:
                    handle(connection)
                except (EOFError, OSError, ValueError):
                    continue


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
