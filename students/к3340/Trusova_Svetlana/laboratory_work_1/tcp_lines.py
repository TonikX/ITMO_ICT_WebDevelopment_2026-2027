MAX_LINE_BYTES = 4096


def send_line(connection, message):
    connection.sendall((message + "\n").encode("utf-8"))


def read_line(stream):
    line = stream.readline(MAX_LINE_BYTES + 1)
    if not line:
        return None
    if len(line) > MAX_LINE_BYTES or not line.endswith(b"\n"):
        raise ValueError("Ожидалась строка до 4096 байт с завершающим переводом строки.")
    return line.decode("utf-8").rstrip("\r\n")
