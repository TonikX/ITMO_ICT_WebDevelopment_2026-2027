from datetime import timedelta

from django import forms
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_safe


RESOURCE_OPERATIONS = [
    ("author-detail", "Карточка автора"),
    ("book-detail", "Карточка книги"),
    ("bookcopy-detail", "Карточка экземпляра"),
    ("bookcopy-move", "Переместить экземпляр (POST)"),
    ("bookcopy-write-off", "Списать экземпляр (POST)"),
    ("reader-detail", "Карточка читателя и его выдачи"),
    ("reader-transfer", "Перевести читателя в другой зал (POST)"),
    ("reader-register", "Повторно записать читателя (POST)"),
    ("reader-reregister", "Перерегистрировать читателя (POST)"),
    ("readingroom-detail", "Карточка читального зала"),
    ("loan-detail", "Карточка выдачи"),
    ("loan-check-in", "Вернуть экземпляр (POST)"),
]
MONTHS = list(enumerate(
    ("Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
     "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"), 1
))
MAX_ID = 2**63 - 1


class ResourceLinkForm(forms.Form):
    resource = forms.ChoiceField(label="Карточка или операция", choices=RESOURCE_OPERATIONS)
    object_id = forms.IntegerField(label="ID записи", min_value=1, max_value=MAX_ID)


class ReaderBooksForm(forms.Form):
    reader_id = forms.IntegerField(label="ID читателя", min_value=1, max_value=MAX_ID)


@require_safe
def demo_home(request):
    resources = ResourceLinkForm(request.GET if "resource" in request.GET else None)
    reader_books = ReaderBooksForm(request.GET if "reader_id" in request.GET else None)
    if resources.is_valid():
        return redirect(resources.cleaned_data["resource"], pk=resources.cleaned_data["object_id"])
    if reader_books.is_valid():
        return redirect("reader-books", reader_id=reader_books.cleaned_data["reader_id"])

    last_month = timezone.localdate().replace(day=1) - timedelta(days=1)
    return render(request, "library/home.html", {
        "resources": resources,
        "reader_books": reader_books,
        "months": MONTHS,
        "report_month": last_month.month,
        "report_year": last_month.year,
    })
