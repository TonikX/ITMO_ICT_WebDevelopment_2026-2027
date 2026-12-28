from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import APIException
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from . import reports, serializers as s, services
from .models import Author, Book, BookCopy, Loan, Reader, ReadingHall


class Conflict(APIException):
    status_code = 409
    default_detail = "Операция нарушает уникальность данных или связь между записями."


class LibraryViewSet(viewsets.GenericViewSet):
    def handle_exception(self, exc):
        if isinstance(exc, ProtectedError):
            exc = Conflict("Запись используется. Удаление невозможно.")
        elif isinstance(exc, IntegrityError):
            exc = Conflict()
        return super().handle_exception(exc)

    def inputs(self, serializer_class):
        serializer = serializer_class(data=self.request.data)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data


class CatalogViewSet(LibraryViewSet, viewsets.ModelViewSet):
    filter_backends = [SearchFilter]


class AuthorViewSet(CatalogViewSet):
    queryset = Author.objects.order_by("pk")
    serializer_class = s.AuthorSerializer
    search_fields = ["full_name"]


class HallViewSet(CatalogViewSet):
    queryset = ReadingHall.objects.order_by("pk")
    serializer_class = s.HallSerializer
    search_fields = ["number", "name"]


class BookViewSet(CatalogViewSet):
    queryset = Book.objects.prefetch_related("authors").order_by("pk")
    serializer_class = s.BookSerializer
    search_fields = ["title", "cipher", "authors__full_name"]

    def get_queryset(self):
        if self.action == "retrieve":
            return self.queryset.prefetch_related("copies__periods")
        return super().get_queryset()

    def get_serializer_class(self):
        return s.BookDetailSerializer if self.action == "retrieve" else s.BookSerializer


class RegisterViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                      mixins.RetrieveModelMixin, LibraryViewSet):
    """Карточки с историей. Операции меняют состояние и сохраняют прошлые периоды."""


class CopyViewSet(RegisterViewSet):
    queryset = BookCopy.objects.prefetch_related("periods").order_by("pk")
    serializer_class = s.CopySerializer

    @extend_schema(responses=s.CopyPeriodSerializer(many=True))
    @action(detail=True)
    def history(self, request, pk=None):
        periods = self.get_object().periods.order_by("started_at")
        return Response(s.CopyPeriodSerializer(periods, many=True).data)

    @extend_schema(request=s.HallInput, responses=s.CopyPeriodSerializer)
    @action(detail=True, methods=["post"])
    def transfer(self, request, pk=None):
        period = services.move_copy(self.get_object(), **self.inputs(s.HallInput))
        return Response(s.CopyPeriodSerializer(period).data)

    @extend_schema(request=s.WithdrawInput, responses=s.CopyPeriodSerializer)
    @action(detail=True, methods=["post"])
    def withdraw(self, request, pk=None):
        period = services.withdraw(self.get_object(), **self.inputs(s.WithdrawInput))
        return Response(s.CopyPeriodSerializer(period).data)


class ReaderViewSet(mixins.UpdateModelMixin, RegisterViewSet):
    queryset = Reader.objects.prefetch_related("periods").order_by("pk")
    serializer_class = s.ReaderSerializer

    def get_serializer_class(self):
        return s.RegistrationSerializer if self.action == "create" else s.ReaderSerializer

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self.queryset = self.queryset.select_for_update()
        return super().update(request, *args, **kwargs)

    @extend_schema(responses=s.ReaderPeriodSerializer(many=True))
    @action(detail=True)
    def history(self, request, pk=None):
        periods = self.get_object().periods.order_by("started_at")
        return Response(s.ReaderPeriodSerializer(periods, many=True).data)

    @extend_schema(responses=s.LoanSerializer(many=True))
    @action(detail=True)
    def loans(self, request, pk=None):
        queryset = reports.open_loans().filter(reader=self.get_object())
        return Response(s.LoanSerializer(queryset, many=True).data)

    @extend_schema(request=s.HallInput, responses=s.ReaderPeriodSerializer)
    @action(detail=True, methods=["post"])
    def transfer(self, request, pk=None):
        period = services.move_reader(self.get_object(), **self.inputs(s.HallInput))
        return Response(s.ReaderPeriodSerializer(period).data)

    @extend_schema(request=s.HallInput, responses=s.ReaderPeriodSerializer)
    @action(detail=True, methods=["post"])
    def rejoin(self, request, pk=None):
        period = services.move_reader(self.get_object(), registration=True, **self.inputs(s.HallInput))
        return Response(s.ReaderPeriodSerializer(period).data)

    @extend_schema(request=None, responses=s.ReaderPeriodSerializer)
    @action(detail=True, methods=["post"])
    def leave(self, request, pk=None):
        period = services.deregister(self.get_object())
        return Response(s.ReaderPeriodSerializer(period).data)

    @extend_schema(request=s.RenewalInput, responses=s.ReaderSerializer)
    @action(detail=True, methods=["post"])
    def renew(self, request, pk=None):
        reader = services.renew(self.get_object(), **self.inputs(s.RenewalInput))
        return Response(s.ReaderSerializer(reader).data)

    @extend_schema(responses=s.ReaderSerializer(many=True))
    @action(detail=False)
    def expired(self, request):
        readers = reports.expired_readers().prefetch_related("periods").order_by("pk")
        return Response(s.ReaderSerializer(readers, many=True).data)

    @extend_schema(request=None, responses=s.ExclusionResult)
    @action(detail=False, methods=["post"], url_path="exclude-expired")
    def exclude_expired(self, request):
        return Response({"excluded": reports.exclude_expired()})

    @extend_schema(responses=s.StatisticsSerializer)
    @action(detail=False)
    def statistics(self, request):
        return Response(reports.reader_statistics())


class LoanViewSet(RegisterViewSet):
    serializer_class = s.LoanSerializer
    queryset = Loan.objects.select_related("reader", "copy__book").order_by("-issued_at", "-pk")

    @extend_schema(request=None, responses=s.LoanSerializer)
    @action(detail=True, methods=["post"], url_path="return")
    def return_copy(self, request, pk=None):
        loan = services.return_copy(self.get_object())
        return Response(s.LoanSerializer(loan).data)

    @extend_schema(responses=s.LoanSerializer(many=True))
    @action(detail=False)
    def overdue(self, request):
        return Response(s.LoanSerializer(reports.overdue_loans(), many=True).data)

    @extend_schema(responses=s.LoanSerializer(many=True))
    @action(detail=False)
    def rare(self, request):
        return Response(s.LoanSerializer(reports.rare_loans(), many=True).data)


class ReportViewSet(LibraryViewSet):
    @extend_schema(parameters=[s.MonthInput], responses=s.MonthReport)
    @action(detail=False)
    def monthly(self, request):
        query = s.MonthInput(data=request.query_params)
        query.is_valid(raise_exception=True)
        return Response(reports.monthly_report(query.validated_data["month"]))
