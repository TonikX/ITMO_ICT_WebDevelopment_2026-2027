from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError
from rest_framework.filters import BaseFilterBackend
 
 
class QueryParamsFilter(BaseFilterBackend):
    """Фильтрует по параметрам адреса, перечисленным в filter_params представления."""
 
    def filter_queryset(self, request, queryset, view):
        for param, lookup in getattr(view, "filter_params", {}).items():
            value = request.query_params.get(param)
            if value:
                try:
                    queryset = queryset.filter(**{lookup: value})
                except (ValueError, DjangoValidationError):
                    raise ValidationError({param: "Некорректное значение."})
        return queryset
 