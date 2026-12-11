"""Вычисления для всех четырех вариантов задания 2."""
import cmath
import math


def calculate(variant, parameters):
    if not isinstance(parameters, dict):
        raise ValueError('Параметры должны быть объектом')

    def number(name):
        try:
            value = float(parameters[name])
        except (KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f'Введите корректное число: {name}') from exc
        if not math.isfinite(value):
            raise ValueError(f'Число {name} должно быть конечным')
        return value

    if variant == 1:
        a, b = number('a'), number('b')
        if a <= 0 or b <= 0:
            raise ValueError('Катеты должны быть больше нуля')
        return f'Гипотенуза: {math.hypot(a, b):.6g}'

    if variant == 2:
        a, b, c = number('a'), number('b'), number('c')
        if a == 0:
            raise ValueError('Коэффициент a не может быть равен нулю')
        discriminant = b * b - 4 * a * c
        if not math.isfinite(discriminant):
            raise ValueError('Слишком большие коэффициенты')
        if discriminant >= 0:
            root = math.sqrt(discriminant)
            x1 = (-b + root) / (2 * a)
            x2 = (-b - root) / (2 * a)
            return f'D = {discriminant:.6g}; x1 = {x1:.6g}; x2 = {x2:.6g}'
        root = cmath.sqrt(discriminant)
        x1 = (-b + root) / (2 * a)
        x2 = (-b - root) / (2 * a)
        return f'D = {discriminant:.6g}; x1 = {x1:.6g}; x2 = {x2:.6g}'

    if variant == 3:
        a, b, h = number('a'), number('b'), number('h')
        if min(a, b, h) <= 0:
            raise ValueError('Основания и высота должны быть больше нуля')
        return f'Площадь трапеции: {((a + b) * h / 2):.6g}'

    if variant == 4:
        a, h = number('a'), number('h')
        if min(a, h) <= 0:
            raise ValueError('Основание и высота должны быть больше нуля')
        return f'Площадь параллелограмма: {(a * h):.6g}'

    raise ValueError('Номер варианта должен быть от 1 до 4')
