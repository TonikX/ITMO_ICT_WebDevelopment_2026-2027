from datetime import datetime, time

from django.db.models import Q
from django.utils import timezone

from .serializers import PeriodSerializer


def read_period(request, required=False):
    """Пара дат обязательна в отчёте и необязательна в списках."""
    params = request.query_params
    if not required and "date_from" not in params and "date_to" not in params:
        return None
    serializer = PeriodSerializer(data=params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def ascents_in_period(queryset, period):
    # Обе календарные даты включены. Учитываем и группы, ещё находящиеся в пути.
    start = timezone.make_aware(datetime.combine(period["date_from"], time.min))
    end = timezone.make_aware(datetime.combine(period["date_to"], time.max))
    return queryset.filter(actual_start_at__lte=end).filter(
        Q(actual_end_at__gte=start) | Q(actual_end_at__isnull=True)
    )
