"""Представления DRF (ViewSet и APIView): тонкий HTTP-слой поверх library.services."""
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .models import Book, BookCopy, BookLoan, ReaderCard, ReadingHall, StockMovement
from .permissions import IsLibrarian, IsLibrarianOrReadOnly
from .serializers import (
    BookCopySerializer,
    BookLoanSerializer,
    BookSerializer,
    BookWithHallsSerializer,
    IssueLoanSerializer,
    MarkLostSerializer,
    ReaderCardSerializer,
    ReaderEnrollSerializer,
    ReaderRenewSerializer,
    ReaderTransferHallSerializer,
    ReadingHallSerializer,
    ReadingHallWithReadersSerializer,
    ReceiveCopySerializer,
    StockMovementSerializer,
    TransferCopySerializer,
    WriteOffCopySerializer,
)

User = get_user_model()


def _error_response(exc):
    """Единообразно преобразует ValidationError и IntegrityError бизнес-слоя в ответ 400 Bad Request."""
    if isinstance(exc, DjangoValidationError):
        detail = exc.messages if hasattr(exc, "messages") else [str(exc)]
        return Response({"detail": detail[0] if len(detail) == 1 else detail}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)


class ReadingHallViewSet(viewsets.ModelViewSet):
    """CRUD для читальных залов + вложенный GET 1:N /api/halls/{id}/readers/."""

    queryset = ReadingHall.objects.all()
    serializer_class = ReadingHallSerializer
    permission_classes = [IsLibrarianOrReadOnly]
    search_fields = ["name"]
    ordering_fields = ["number", "capacity"]

    @action(detail=True, methods=["get"], url_path="readers")
    def readers(self, request, pk=None):
        """Вложенный GET (1:N): читальный зал с текущими закреплёнными читателями."""
        hall = self.get_object()
        serializer = ReadingHallWithReadersSerializer(hall, context={"request": request})
        return Response(serializer.data)


class BookViewSet(viewsets.ModelViewSet):
    """CRUD для изданий + вложенный GET M:N /api/books/{id}/halls/."""

    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsLibrarianOrReadOnly]
    filterset_fields = ["section", "year"]
    search_fields = ["title", "author", "cipher", "publisher"]
    ordering_fields = ["title", "year", "cipher"]

    @action(detail=True, methods=["get"], url_path="halls")
    def halls(self, request, pk=None):
        """Вложенный GET (M:N): книга с залами, где есть её экземпляры, и количеством по залам."""
        book = self.get_object()
        serializer = BookWithHallsSerializer(book, context={"request": request})
        return Response(serializer.data)


class BookCopyViewSet(viewsets.ModelViewSet):
    """Управление физическими экземплярами книг: приём, перевод между залами, списание."""

    queryset = BookCopy.objects.select_related("book").all()
    serializer_class = BookCopySerializer
    permission_classes = [IsLibrarianOrReadOnly]
    filterset_fields = ["book"]
    search_fields = ["inventory_number", "book__title", "book__cipher"]

    @action(detail=False, methods=["post"], permission_classes=[IsLibrarian], url_path="receive")
    def receive(self, request):
        """Принять новый экземпляр книги в фонд читального зала."""
        serializer = ReceiveCopySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            copy = services.receive_copy(**serializer.validated_data)
        except (DjangoValidationError, IntegrityError) as exc:
            return _error_response(exc)
        return Response(BookCopySerializer(copy).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[IsLibrarian], url_path="transfer")
    def transfer(self, request, pk=None):
        """Перевести экземпляр в другой читальный зал."""
        copy = self.get_object()
        serializer = TransferCopySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            movement = services.transfer_copy(copy=copy, **serializer.validated_data)
        except DjangoValidationError as exc:
            return _error_response(exc)
        return Response(StockMovementSerializer(movement).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], permission_classes=[IsLibrarian], url_path="write-off")
    def write_off(self, request, pk=None):
        """Списать экземпляр из фонда библиотеки."""
        copy = self.get_object()
        serializer = WriteOffCopySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            movement = services.write_off_copy(copy=copy, **serializer.validated_data)
        except DjangoValidationError as exc:
            return _error_response(exc)
        return Response(StockMovementSerializer(movement).data, status=status.HTTP_200_OK)


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    """Журнал движений фонда (только чтение; записи создаются операциями receive/transfer/write-off)."""

    queryset = StockMovement.objects.select_related("copy", "from_hall", "to_hall").all()
    serializer_class = StockMovementSerializer
    permission_classes = [IsLibrarian]
    filterset_fields = ["copy", "from_hall", "to_hall"]


class ReaderCardViewSet(viewsets.ModelViewSet):
    """Управление читательскими билетами: запись, перерегистрация, перевод в зал, исключение."""

    # Заранее подгружаем User и историю регистраций/залов, чтобы избежать N+1 при сериализации списка.
    queryset = ReaderCard.objects.select_related("user").prefetch_related("memberships__hall_assignments__hall").all()
    serializer_class = ReaderCardSerializer
    permission_classes = [IsLibrarian]
    filterset_fields = ["education", "has_academic_degree"]
    search_fields = ["ticket_number", "passport_number", "user__last_name", "user__first_name"]

    @action(detail=False, methods=["post"], url_path="enroll")
    def enroll(self, request):
        """Записать нового читателя: создать (или привязать) User, билет, регистрацию и зал."""
        serializer = ReaderEnrollSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            with transaction.atomic():
                user = data.get("user")
                if user is None:
                    user = User.objects.create_user(
                        username=data["username"],
                        password=data.get("password") or User.objects.make_random_password(),
                        first_name=data.get("first_name", ""),
                        last_name=data.get("last_name", ""),
                        middle_name=data.get("middle_name", ""),
                        phone=data["phone"],
                        role=User.Role.READER,
                    )
                reader = ReaderCard.objects.create(
                    user=user,
                    ticket_number=data["ticket_number"],
                    passport_number=data["passport_number"],
                    birth_date=data["birth_date"],
                    address=data["address"],
                    phone=data["phone"],
                    education=data["education"],
                    has_academic_degree=data["has_academic_degree"],
                )
                services.enroll_reader(reader=reader, hall=data["hall"])
        except (DjangoValidationError, IntegrityError) as exc:
            return _error_response(exc)
        return Response(ReaderCardSerializer(reader).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="renew")
    def renew(self, request, pk=None):
        """Перерегистрировать читателя (обновить дату и при необходимости номер билета)."""
        reader = self.get_object()
        serializer = ReaderRenewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.renew_reader(
                reader=reader,
                new_ticket_number=serializer.validated_data.get("new_ticket_number") or None,
            )
        except DjangoValidationError as exc:
            return _error_response(exc)
        reader.refresh_from_db()
        return Response(ReaderCardSerializer(reader).data)

    @action(detail=True, methods=["post"], url_path="transfer-hall")
    def transfer_hall(self, request, pk=None):
        """Перевести читателя в другой читальный зал."""
        reader = self.get_object()
        serializer = ReaderTransferHallSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            services.transfer_reader_hall(reader=reader, new_hall=serializer.validated_data["hall"])
        except DjangoValidationError as exc:
            return _error_response(exc)
        reader.refresh_from_db()
        return Response(ReaderCardSerializer(reader).data)

    @action(detail=True, methods=["post"], url_path="exclude")
    def exclude(self, request, pk=None):
        """Исключить читателя из библиотеки (история сохраняется)."""
        reader = self.get_object()
        try:
            services.exclude_reader(reader=reader)
        except DjangoValidationError as exc:
            return _error_response(exc)
        reader.refresh_from_db()
        return Response(ReaderCardSerializer(reader).data)

    @action(detail=False, methods=["post"], url_path="exclude-overdue")
    def exclude_overdue(self, request):
        """Исключить всех читателей, записанных более года назад без перерегистрации."""
        excluded = services.exclude_overdue_readers()
        return Response(
            {
                "excluded_count": len(excluded),
                "excluded_tickets": [r.ticket_number for r in excluded],
            }
        )


class BookLoanViewSet(viewsets.ReadOnlyModelViewSet):
    """Журнал выдач + операции issue (выдача), return (возврат), mark-lost (утрата)."""

    serializer_class = BookLoanSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["reader", "hall", "close_reason"]

    def get_queryset(self):
        # Библиотекарь видит все выдачи, обычный читатель — только выдачи по своему билету.
        qs = BookLoan.objects.select_related("copy", "copy__book", "reader", "reader__user", "hall")
        if self.request.user.is_librarian:
            return qs
        return qs.filter(reader__user=self.request.user)

    @action(detail=False, methods=["post"], permission_classes=[IsLibrarian], url_path="issue")
    def issue(self, request):
        """Оформить выдачу свободного экземпляра читателю."""
        serializer = IssueLoanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            loan = services.issue_loan(**serializer.validated_data)
        except DjangoValidationError as exc:
            return _error_response(exc)
        return Response(BookLoanSerializer(loan).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[IsLibrarian], url_path="return")
    def return_book(self, request, pk=None):
        """Оформить возврат книги (RETURNED)."""
        loan = self.get_object()
        try:
            loan = services.return_loan(loan=loan)
        except DjangoValidationError as exc:
            return _error_response(exc)
        return Response(BookLoanSerializer(loan).data)

    @action(detail=True, methods=["post"], permission_classes=[IsLibrarian], url_path="mark-lost")
    def mark_lost(self, request, pk=None):
        """Зафиксировать утрату (LOST) и списать экземпляр в одной транзакции."""
        loan = self.get_object()
        serializer = MarkLostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            loan = services.mark_loan_lost(loan=loan, note=serializer.validated_data.get("note", ""))
        except DjangoValidationError as exc:
            return _error_response(exc)
        return Response(BookLoanSerializer(loan).data)


# ---------------------------------------------------------------------------
# Аналитические запросы (5 запросов варианта 2 + месячный отчёт)
# ---------------------------------------------------------------------------

class ReaderBooksReportView(APIView):
    """Запрос 1: Какие книги закреплены за заданным читателем?"""

    permission_classes = [IsAuthenticated]

    @extend_schema(
        parameters=[OpenApiParameter("reader_id", OpenApiTypes.INT, description="ID читательского билета")],
        responses={200: OpenApiTypes.OBJECT},
        tags=["reports"],
    )
    def get(self, request):
        reader_id = request.query_params.get("reader_id")
        if reader_id:
            if not request.user.is_librarian and getattr(request.user, "reader_card", None) != reader_id:
                reader = get_object_or_404(ReaderCard, pk=reader_id)
                if not request.user.is_librarian and reader.user_id != request.user.id:
                    return Response({"detail": "Недостаточно прав."}, status=status.HTTP_403_FORBIDDEN)
            else:
                reader = get_object_or_404(ReaderCard, pk=reader_id)
        else:
            reader = getattr(request.user, "reader_card", None)
            if reader is None:
                return Response(
                    {"detail": "Укажите параметр ?reader_id=<id>."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        loans = services.report_reader_books(reader)
        return Response(
            {
                "reader_id": reader.pk,
                "ticket_number": reader.ticket_number,
                "reader_name": reader.user.get_full_name(),
                "count": loans.count(),
                "loans": BookLoanSerializer(loans, many=True).data,
            }
        )


class OverdueReadersReportView(APIView):
    """Запрос 2: Кто из читателей взял книгу более месяца тому назад?"""

    permission_classes = [IsLibrarian]

    @extend_schema(responses={200: OpenApiTypes.OBJECT}, tags=["reports"])
    def get(self, request):
        loans = services.report_overdue_readers()
        return Response({"count": loans.count(), "loans": BookLoanSerializer(loans, many=True).data})


class RareBookHoldersReportView(APIView):
    """Запрос 3: За кем закреплены книги, число экземпляров которых в библиотеке ≤ 2?"""

    permission_classes = [IsLibrarian]

    @extend_schema(responses={200: OpenApiTypes.OBJECT}, tags=["reports"])
    def get(self, request):
        items = services.report_rare_book_holders(max_copies=2)
        return Response({"count": len(items), "items": items})


class ReadersUnder20ReportView(APIView):
    """Запрос 4: Сколько в библиотеке читателей младше 20 лет?"""

    permission_classes = [IsLibrarian]

    @extend_schema(responses={200: OpenApiTypes.OBJECT}, tags=["reports"])
    def get(self, request):
        return Response(services.report_readers_under_20())


class EducationStatsReportView(APIView):
    """Запрос 5: Процент читателей по образованию и отдельно доля с учёной степенью."""

    permission_classes = [IsLibrarian]

    @extend_schema(responses={200: OpenApiTypes.OBJECT}, tags=["reports"])
    def get(self, request):
        return Response(services.report_education_stats())


class MonthlyReportView(APIView):
    """Месячный отчёт о работе библиотеки (по дням и залам + новые записи)."""

    permission_classes = [IsLibrarian]

    @extend_schema(
        parameters=[
            OpenApiParameter("year", OpenApiTypes.INT, description="Год (например, 2026)"),
            OpenApiParameter("month", OpenApiTypes.INT, description="Месяц (1–12)"),
        ],
        responses={200: OpenApiTypes.OBJECT},
        tags=["reports"],
    )
    def get(self, request):
        today = timezone.localdate()
        try:
            year = int(request.query_params.get("year", today.year))
            month = int(request.query_params.get("month", today.month))
            if not (1 <= month <= 12 and 2000 <= year <= 2100):
                raise ValueError
        except ValueError:
            return Response(
                {"detail": "Укажите корректные параметры ?year=YYYY&month=1..12."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(services.report_monthly(year=year, month=month))
