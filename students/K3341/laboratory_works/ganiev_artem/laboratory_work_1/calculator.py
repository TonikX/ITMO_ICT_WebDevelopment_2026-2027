"""Task 2: the four numbered mathematical operations."""
import math

PARAMETERS = {
    1: ("leg a", "leg b"),
    2: ("a", "b", "c"),
    3: ("base a", "base b", "height"),
    4: ("base", "height"),
}


def calculate(variant, values):
    if len(values) != len(PARAMETERS[variant]):
        raise ValueError("wrong number of parameters")
    if not all(math.isfinite(value) and abs(value) <= 1e75 for value in values):
        raise ValueError("use finite numbers with absolute value up to 1e75")
    if variant == 2:
        a, b, c = values
        if abs(a) < 1e-75:
            raise ValueError("a must have absolute value at least 1e-75")
        if any(0 < abs(value) < 1e-75 for value in (b, c)):
            raise ValueError("use zero or a magnitude of at least 1e-75")
        discriminant = b * b - 4 * a * c
        if discriminant < 0:
            real = -b / (2 * a)
            imaginary = math.sqrt(-discriminant) / (2 * a)
            real = 0.0 if real == 0 else real
            roots = (complex(real, imaginary), complex(real, -imaginary))
        elif discriminant == 0:
            root = -b / (2 * a)
            return format(0.0 if root == 0 else root, ".12g")
        else:
            q = -0.5 * (b + math.copysign(math.sqrt(discriminant), b))
            roots = sorted((q / a, c / q))
        return ", ".join(format(0.0 if root == 0 else root, ".12g") for root in roots)
    if not all(value > 0 for value in values):
        raise ValueError("geometric dimensions must be positive")
    if variant == 1:
        result = math.hypot(*values)
    elif variant == 3:
        a, b, height = values
        result = (a + b) * height / 2
    else:
        base, height = values
        result = base * height
    return format(result, ".12g")
