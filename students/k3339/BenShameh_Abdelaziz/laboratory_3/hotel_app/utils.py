from datetime import date

from django.db.models import Q
from rest_framework.exceptions import ValidationError


def parse_date(value, name):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValidationError({name: "Ожидается дата в формате ГГГГ-ММ-ДД."})


def period_q(start, end, prefix=""):
    """Условие: проживание пересекается с периодом [start, end] (границы включены).
    Пустое check_out означает, что клиент проживает до сих пор.
    prefix нужен для запросов через связь, например 'stays__'."""
    q = Q()
    if end:
        q &= Q(**{f"{prefix}check_in__lte": end})
    if start:
        q &= Q(**{f"{prefix}check_out__isnull": True}) | Q(
            **{f"{prefix}check_out__gte": start}
        )
    return q
