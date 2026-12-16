from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Quarter


def parse_query(serializer_class, request):
    serializer = serializer_class(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


def resolve_quarter(params):
    if "quarter" in params:
        return params["quarter"]
    today = timezone.localdate()
    quarter = Quarter.objects.filter(starts_on__lte=today, ends_on__gte=today).first()
    if quarter is None:
        raise ValidationError({"quarter": "На текущую дату четверть не найдена. Выберите четверть вручную."})
    return quarter


def validate_class_quarter(school_class, quarter):
    if school_class.academic_year != quarter.academic_year:
        raise ValidationError({"quarter": "Учебные годы класса и четверти должны совпадать."})
