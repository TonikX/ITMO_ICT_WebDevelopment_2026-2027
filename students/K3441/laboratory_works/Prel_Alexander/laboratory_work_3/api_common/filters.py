from rest_framework.filters import SearchFilter
from project_first_app.search import text_search


class UnicodeSearchFilter(SearchFilter):
    def filter_queryset(self, request, queryset, view):
        fields = self.get_search_fields(view, request)
        if not fields:
            return queryset
        for term in self.get_search_terms(request):
            queryset = text_search(queryset, term, *fields)
        return queryset
