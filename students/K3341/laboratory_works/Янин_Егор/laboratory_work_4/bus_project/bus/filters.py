from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Q
from rest_framework.exceptions import ValidationError
from rest_framework.filters import BaseFilterBackend


class QueryParamsFilterBackend(BaseFilterBackend):
    def filter_queryset(self, request, queryset, view):
        for parameter, (lookup, field) in getattr(
            view, 'query_filter_fields', {}
        ).items():
            raw_value = request.query_params.get(parameter)
            if raw_value is None:
                continue

            try:
                value = field.clean(raw_value)
            except DjangoValidationError as error:
                raise ValidationError({parameter: error.messages}) from error

            queryset = queryset.filter(**{lookup: value})

        search = request.query_params.get('search')
        search_fields = getattr(view, 'search_fields', ())
        if search and search_fields:
            try:
                search = view.search_field.clean(search)
            except DjangoValidationError as error:
                raise ValidationError({'search': error.messages}) from error

            search_query = Q()
            for field in search_fields:
                search_query |= Q(**{f'{field}__icontains': search})
            queryset = queryset.filter(search_query)

        if getattr(view, 'filter_results_distinct', False):
            queryset = queryset.distinct()

        return queryset
