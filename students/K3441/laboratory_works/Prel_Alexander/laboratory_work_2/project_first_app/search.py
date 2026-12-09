"""Поиск кириллицы независимо от системной локали PostgreSQL (требуется ICU)."""

from django.db.models import Q
from django.db.models.functions import Collate, Lower


def text_search(queryset, text, *fields, exact=False):
    if not text:
        return queryset
    aliases = {
        "search_{}".format(i): Lower(Collate(field, "und-x-icu")) for i, field in enumerate(fields)
    }
    condition = Q()
    for alias in aliases:
        condition |= Q(**{alias + ("__exact" if exact else "__contains"): text.lower()})
    return queryset.alias(**aliases).filter(condition)


class UnicodeSearchAdminMixin:
    def get_search_results(self, request, queryset, search_term):
        return text_search(queryset, search_term.strip(), *self.search_fields), False
