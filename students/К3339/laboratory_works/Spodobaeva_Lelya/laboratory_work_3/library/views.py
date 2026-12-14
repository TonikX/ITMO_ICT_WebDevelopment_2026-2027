from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from djoser.views import UserViewSet as DjoserUserViewSet
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.views import exception_handler

from . import reports, services
from .models import Author, Book, BookCopy, CopyRoomHistory, Loan, Reader, ReaderRoomHistory, ReadingRoom
from .serializers import (
    AuthorSerializer, BookSerializer, CardInput, CopySerializer, EmptyInput, LoanDetailSerializer, LoanSerializer,
    MonthInput, ReaderSerializer, ReadingRoomSerializer, RoomInput, WriteOffInput,
)


def library_exception_handler(exc, context):
    if isinstance(exc, IntegrityError):
        return Response({"detail": "Операция конфликтует с существующими данными."},
                        status=status.HTTP_409_CONFLICT)
    return exception_handler(exc, context)


def current_copy_rooms(path="room_periods"):
    return Prefetch(path, queryset=CopyRoomHistory.objects.filter(
        ended_at__isnull=True,
    ).select_related("room"), to_attr="current_periods")


class UserViewSet(DjoserUserViewSet):
    def options(self, request, *args, **kwargs):
        if self.action_map.get("get") == "me":
            self.action = "me"
            self.get_object = self.get_instance
        return super().options(request, *args, **kwargs)

class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    http_method_names = ["get", "post", "put", "patch", "delete", "head", "options"]

    def get_queryset(self):
        if self.action in {"update", "partial_update"}:
            return self.queryset.select_for_update()
        return self.queryset.prefetch_related("authors", "copies", current_copy_rooms("copies__room_periods"))

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response({"detail": "Книга связана с экземплярами. Удаление недоступно."},
                            status=status.HTTP_409_CONFLICT)


class ReadingRoomViewSet(viewsets.ModelViewSet):
    queryset = ReadingRoom.objects.all()
    serializer_class = ReadingRoomSerializer
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_queryset(self):
        return self.queryset.prefetch_related(Prefetch(
            "reader_periods", queryset=ReaderRoomHistory.objects.filter(
                ended_at__isnull=True,
            ).select_related("reader"), to_attr="current_readers",
        ))


class ReaderViewSet(viewsets.ModelViewSet):
    queryset = Reader.objects.all()
    serializer_class = ReaderSerializer

    def get_queryset(self):
        if self.action in {"update", "partial_update"}:
            return self.queryset.select_for_update()
        return self.queryset.prefetch_related(
            Prefetch("room_periods", queryset=ReaderRoomHistory.objects.filter(
                ended_at__isnull=True,
            ).select_related("room"), to_attr="current_periods"),
            Prefetch("loans", queryset=Loan.objects.filter(
                closed_at__isnull=True,
            ).select_related("copy__book"), to_attr="open_loans"),
        )

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    def perform_destroy(self, instance):
        services.exclude_reader(instance.pk)

    @action(detail=True, methods=["post"], serializer_class=RoomInput)
    def transfer(self, request, pk=None):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        reader = services.change_reader_room(pk, **data.validated_data)
        return Response(ReaderSerializer(reader).data)

    @action(detail=True, methods=["post"], serializer_class=RoomInput)
    def register(self, request, pk=None):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        reader = services.change_reader_room(pk, register=True, **data.validated_data)
        return Response(ReaderSerializer(reader).data)

    @action(detail=True, methods=["post"], serializer_class=CardInput)
    def reregister(self, request, pk=None):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        return Response(ReaderSerializer(services.reregister_reader(pk, **data.validated_data)).data)

    @action(detail=False, methods=["post"], url_path="exclude-expired", serializer_class=EmptyInput)
    def exclude_expired(self, request):
        ids = services.exclude_expired_readers()
        return Response({"count": len(ids), "reader_ids": ids})


class CopyViewSet(viewsets.ModelViewSet):
    queryset = BookCopy.objects.all()
    serializer_class = CopySerializer
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_queryset(self):
        return self.queryset.select_related("book").prefetch_related(current_copy_rooms())

    @action(detail=True, methods=["post"], url_path="move", serializer_class=RoomInput)
    def move(self, request, pk=None):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        return Response(CopySerializer(services.move_copy(pk, **data.validated_data)).data)

    @action(detail=True, methods=["post"], url_path="write-off", serializer_class=WriteOffInput)
    def write_off(self, request, pk=None):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        return Response(CopySerializer(services.write_off_copy(pk, **data.validated_data)).data)


class LoanViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
                  viewsets.GenericViewSet):
    queryset = Loan.objects.select_related("copy__book")
    serializer_class = LoanDetailSerializer

    def get_serializer_class(self):
        return LoanSerializer if self.action == "create" else self.serializer_class

    @action(detail=True, methods=["post"], url_path="return", serializer_class=EmptyInput)
    def check_in(self, request, pk=None):
        return Response(LoanDetailSerializer(services.return_loan(pk)).data)


@api_view(["GET"])
def reader_books(request, reader_id):
    reader = get_object_or_404(Reader, pk=reader_id)
    loans = reader.loans.filter(closed_at__isnull=True).select_related("copy__book")
    return Response(LoanDetailSerializer(loans, many=True).data)


@api_view(["GET"])
def overdue(request):
    loans = reports.overdue_loans().select_related("copy__book", "reader")
    return Response(loan_readers(loans))


@api_view(["GET"])
def rare_books(request):
    loans = reports.rare_book_loans().select_related("copy__book", "reader")
    return Response(loan_readers(loans))


def loan_readers(loans):
    rows = {}
    for loan in loans:
        reader = rows.setdefault(loan.reader_id, {
            "id": loan.reader_id, "full_name": loan.reader.full_name,
            "card_number": loan.reader.card_number, "loans": [],
        })
        reader["loans"].append(LoanDetailSerializer(loan).data)
    return list(rows.values())


@api_view(["GET"])
def young_readers(request):
    return Response({"count": reports.under_twenty()})


@api_view(["GET"])
def education(request):
    return Response(reports.education_statistics())


@api_view(["GET"])
def monthly(request):
    data = MonthInput(data=request.query_params)
    data.is_valid(raise_exception=True)
    return Response(reports.monthly_report(**data.validated_data))
