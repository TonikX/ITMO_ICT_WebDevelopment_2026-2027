from decimal import Decimal, InvalidOperation, localcontext

from tcp import HOST, serve

PORT = 9102

def solve(line):
    parts = line.split()
    if len(parts) != 3:
        raise ValueError
    with localcontext() as ctx:
        ctx.prec = 64
        a, b, c = map(Decimal, parts)
        if any(not x.is_finite() or abs(x.adjusted()) > 1000 or
               len(x.as_tuple().digits) > 24 for x in (a, b, c)):
            raise ValueError
        if not a:
            if b:
                return f"x = {-c / b:g}"
            return "Бесконечно много решений" if not c else "Нет решений"
        d = b*b - 4*a*c
        if d < 0:
            real = -b / (2*a)
            imag = (-d).sqrt() / abs(2*a)
            return f"x = {real:g} ± {imag:g}i"
        if not d:
            return f"x = {-b / (2*a):g} (двукратный корень)"
        root = d.sqrt()
        q = -(b + (root if b >= 0 else -root)) / 2
        return f"x1 = {q/a:g}, x2 = {c/q:g}"


def handle(conn):
    conn.settimeout(10)
    with conn.makefile("rb") as stream:
        line = stream.readline(2049)
    try:
        if not line.endswith(b"\n") or len(line) > 2048:
            raise ValueError
        result = solve(line.decode("ascii"))
    except (ValueError, InvalidOperation):
        result = "Ошибка: нужны три конечных числа (до 24 значащих цифр, порядок ±1000)"
    conn.sendall((result + "\n").encode())

if __name__ == "__main__":
    serve(PORT, handle)
