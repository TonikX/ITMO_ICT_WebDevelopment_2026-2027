from datetime import date
from typing import Dict, Optional
from uuid import UUID

from django.db import IntegrityError, transaction
from django.db.models import Count, Model, Q, QuerySet, Sum
from django.db.models.functions import ExtractMonth
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import APIException
from rest_framework.request import Request
from rest_framework.response import Response

from .models import (
    Author,
    Book,
    Contract,
    ContractStatus,
    Customer,
    Employee,
    FinancialTransaction,
    Order,
)
from .serializers import (
    AuthorSerializer,
    BookSerializer,
    ContractSerializer,
    CustomerSerializer,
    EmployeeSerializer,
    FinancialTransactionSerializer,
    OrderSerializer,
)

class DataConflict(APIException):
    status_code = 409
    default_detail = "Операция конфликтует с существующими записями."
    default_code = "data_conflict"


class ShopViewSet(viewsets.ModelViewSet):
    lookup_value_regex = "[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"

    def perform_create(self: "ShopViewSet", serializer: serializers.BaseSerializer) -> None:
        """Сохраняет новую запись; Args: сериализатор; Returns: None."""
        try:
            serializer.save()
        except IntegrityError as error:
            raise DataConflict() from error

    def perform_update(self: "ShopViewSet", serializer: serializers.BaseSerializer) -> None:
        """Сохраняет изменения; Args: сериализатор; Returns: None."""
        try:
            serializer.save()
        except IntegrityError as error:
            raise DataConflict() from error

    def perform_destroy(self: "ShopViewSet", instance: Model) -> None:
        """Удаляет запись; Args: запись; Returns: None."""
        try:
            instance.delete()
        except IntegrityError as error:
            raise DataConflict() from error


class AuthorViewSet(ShopViewSet):
    queryset: QuerySet[Author] = Author.objects.order_by("last_name", "first_name", "id")
    serializer_class = AuthorSerializer
    filterset_fields = {"last_name": ["exact", "icontains"], "email": ["exact"]}


class EmployeeViewSet(ShopViewSet):
    queryset: QuerySet[Employee] = Employee.objects.order_by("last_name", "first_name", "id")
    serializer_class = EmployeeSerializer
    filterset_fields = {"role": ["exact"], "email": ["exact"]}


class ContractViewSet(ShopViewSet):
    queryset: QuerySet[Contract] = Contract.objects.order_by("number")
    serializer_class = ContractSerializer
    filterset_fields = {"manager": ["exact"], "status": ["exact"], "signed_on": ["gte", "lte"]}


class BookViewSet(ShopViewSet):
    queryset: QuerySet[Book] = Book.objects.prefetch_related("book_authors", "book_editors").order_by("title", "id")
    serializer_class = BookSerializer
    filterset_fields = {"isbn": ["exact"], "title": ["icontains"], "illustrated": ["exact"], "contract": ["exact"]}

    @transaction.atomic
    def perform_destroy(self: "BookViewSet", instance: Book) -> None:
        """Удаляет книгу без подписанного контракта; Args: книга; Returns: None."""
        book = Book.objects.select_for_update().get(pk=instance.pk)
        contract = Contract.objects.select_for_update().get(pk=book.contract_id)
        if contract.status == ContractStatus.SIGNED:
            raise DataConflict("Нельзя удалять книгу с подписанным контрактом.")
        super().perform_destroy(book)


class CustomerViewSet(ShopViewSet):
    queryset: QuerySet[Customer] = Customer.objects.order_by("name", "id")
    serializer_class = CustomerSerializer
    filterset_fields = {"name": ["icontains"], "email": ["exact"]}


class OrderViewSet(ShopViewSet):
    queryset: QuerySet[Order] = Order.objects.prefetch_related("items").order_by("-ordered_on", "number")
    serializer_class = OrderSerializer
    filterset_fields = {"customer": ["exact"], "status": ["exact"], "ordered_on": ["gte", "lte"]}


class FinancialTransactionViewSet(ShopViewSet):
    queryset: QuerySet[FinancialTransaction] = FinancialTransaction.objects.order_by("-transacted_on", "id")
    serializer_class = FinancialTransactionSerializer
    filterset_fields = {"type": ["exact"], "contract": ["exact"], "order": ["exact"], "transacted_on": ["gte", "lte"]}


class YearParameters(serializers.Serializer):
    year = serializers.IntegerField(min_value=1, max_value=9999)


class QuarterParameters(YearParameters):
    quarter = serializers.IntegerField(min_value=1, max_value=4)


class ManagerParameters(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()
    limit = serializers.IntegerField(min_value=1, max_value=100, default=10)


class ReportViewSet(viewsets.ViewSet):
    @action(detail=False, url_path=r"books-by-author/(?P<author_id>[^/.]+)")
    def books_by_author(self: "ReportViewSet", request: Request, author_id: str) -> Response:
        """Возвращает книги автора; Args: запрос, ID автора; Returns: книги."""
        author_pk: UUID = serializers.UUIDField().run_validation(author_id)
        books = BookViewSet.queryset.filter(book_authors__author_id=author_pk)
        return Response(BookSerializer(books, many=True).data)

    @action(detail=False, url_path="responsible-editors")
    def responsible_editors(self: "ReportViewSet", request: Request) -> Response:
        """Возвращает ответственных редакторов; Args: запрос; Returns: назначения."""
        assignments = Book.objects.filter(book_editors__is_responsible=True).values(
            "id", "title", "book_editors__editor_id", "book_editors__editor__first_name",
            "book_editors__editor__last_name",
        ).order_by("title", "id")
        return Response(list(assignments))

    @action(detail=False, url_path="editor-counts")
    def editor_counts(self: "ReportViewSet", request: Request) -> Response:
        """Считает редакторов каждой книги; Args: запрос; Returns: количества."""
        books = (
            Book.objects.values("id", "title").annotate(editor_count=Count("book_editors__editor_id"))
            .order_by("title", "id")
        )
        return Response(list(books))

    @action(detail=False, url_path="contracts-by-month")
    def contracts_by_month(self: "ReportViewSet", request: Request) -> Response:
        """Считает контракты по месяцам; Args: запрос с годом; Returns: 12 строк."""
        params = YearParameters(data=request.query_params)
        params.is_valid(raise_exception=True)
        contracts = Contract.objects.filter(status=ContractStatus.SIGNED, signed_on__year=params.validated_data["year"])
        monthly = contracts.annotate(month=ExtractMonth("signed_on")).values("month").annotate(count=Count("pk"))
        counts: Dict[int, int] = {row["month"]: row["count"] for row in monthly}
        return Response([{"month": month, "count": counts.get(month, 0)} for month in range(1, 13)])

    @action(detail=False, url_path="top-managers")
    def top_managers(self: "ReportViewSet", request: Request) -> Response:
        """Ранжирует менеджеров; Args: запрос с датами; Returns: рейтинг."""
        params = ManagerParameters(data=request.query_params)
        params.is_valid(raise_exception=True)
        start: date = params.validated_data["start"]
        end: date = params.validated_data["end"]
        if start > end:
            raise serializers.ValidationError({"end": "Дата окончания должна быть не раньше даты начала."})
        managers = (
            Contract.objects.filter(status=ContractStatus.SIGNED, signed_on__range=(start, end))
            .values("manager_id", "manager__first_name", "manager__last_name")
            .annotate(contract_count=Count("pk"))
            .order_by("-contract_count", "manager_id")
        )
        return Response(list(managers[:params.validated_data["limit"]]))

    @action(detail=False, url_path="quarterly-contracts")
    def quarterly_contracts(self: "ReportViewSet", request: Request) -> Response:
        """Собирает квартальный отчёт; Args: запрос с годом и кварталом; Returns: детали и итоги."""
        params = QuarterParameters(data=request.query_params)
        params.is_valid(raise_exception=True)
        year = params.validated_data["year"]
        quarter = params.validated_data["quarter"]
        months = range((quarter - 1) * 3 + 1, quarter * 3 + 1)
        contracts = Contract.objects.filter(
            status=ContractStatus.SIGNED, signed_on__year=year, signed_on__month__in=list(months),
        )
        monthly = contracts.annotate(month=ExtractMonth("signed_on")).values("month").annotate(
            contract_count=Count("pk"),
            total_royalty=Sum("royalty"),
            total_pages=Sum("book__pages", default=0),
            illustrated_books=Count("book", filter=Q(book__illustrated=True)),
        )
        totals = {row["month"]: row for row in monthly}
        summary = [
            {
                "month": month,
                "contract_count": totals.get(month, {}).get("contract_count", 0),
                "total_royalty": str(totals.get(month, {}).get("total_royalty", "0.00")),
                "total_pages": totals.get(month, {}).get("total_pages", 0),
                "illustrated_books": totals.get(month, {}).get("illustrated_books", 0),
            }
            for month in months
        ]
        details = contracts.select_related("book").prefetch_related(
            "book__book_authors__author", "book__book_editors__editor",
        ).order_by("signed_on", "number")
        rows = []
        for contract in details:
            book: Optional[Book] = getattr(contract, "book", None)
            book_data = None
            if book is not None:
                book_data = BookSerializer(book).data
                for author_data, link in zip(book_data["authors"], book.book_authors.all(), strict=True):
                    author_data["name"] = str(link.author)
                for editor_data, link in zip(book_data["editors"], book.book_editors.all(), strict=True):
                    editor_data["name"] = str(link.editor)
            rows.append({"contract": ContractSerializer(contract).data, "book": book_data})
        return Response({"year": year, "quarter": quarter, "contracts": rows, "monthly_totals": summary})
