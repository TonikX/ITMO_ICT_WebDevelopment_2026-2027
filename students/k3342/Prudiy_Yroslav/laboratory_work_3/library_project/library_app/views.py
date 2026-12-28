from django.db import IntegrityError, transaction
from django.db.models import Count, Prefetch, Q
from django.db.models.deletion import ProtectedError
from rest_framework import mixins, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from . import reports, serializers as s, services
from .models import (
    Author, Book, BookCopy, BookLoan, CopyPlacement, Reader, ReaderPlacement, ReadingHall,
)


def inputs(serializer_class, data):
    serializer = serializer_class(data=data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


class LibraryViewSet(viewsets.GenericViewSet):
    def handle_exception(self, exc):
        if isinstance(exc, ProtectedError):
            exc = ValidationError("Удаление невозможно: запись используется в библиотеке.")
        elif isinstance(exc, IntegrityError):
            exc = ValidationError("Нарушена уникальность или ограничение данных.")
        return super().handle_exception(exc)

    def get_queryset(self):
        queryset = super().get_queryset()
        return queryset.order_by("pk")

    def get_serializer_class(self):
        return getattr(self, "action_serializers", {}).get(self.action, self.serializer_class)


class CatalogViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                     mixins.CreateModelMixin, mixins.UpdateModelMixin,
                     mixins.DestroyModelMixin, LibraryViewSet):
    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action in ("update", "partial_update", "destroy"):
            return qs.select_for_update()
        return qs


class AuthorViewSet(CatalogViewSet):
    queryset = Author.objects.all()
    serializer_class = s.AuthorSerializer


class BookViewSet(CatalogViewSet):
    queryset = Book.objects.prefetch_related("authors")
    serializer_class = s.BookSerializer

    def retrieve(self, request, *args, **kwargs):
        book = self.get_object()
        stock = ReadingHall.objects.annotate(stock=Count(
            "copy_placements", filter=Q(copy_placements__copy__book=book,
                                        copy_placements__ended_at=None)
        )).order_by("pk")
        return Response(s.BookDetailSerializer(book, context={"stock": stock}).data)

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == "retrieve":
            qs = qs.prefetch_related(Prefetch("copies", queryset=CopyViewSet.queryset.order_by("id")))
        return qs

    def perform_destroy(self, instance):
        instance.authors.clear()
        instance.delete()


class HallViewSet(CatalogViewSet):
    queryset = ReadingHall.objects.all()
    serializer_class = s.HallSerializer
    action_serializers = {"retrieve": s.HallDetailSerializer}

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == "retrieve":
            current = ReaderPlacement.objects.filter(ended_at=None).select_related("reader")
            qs = qs.prefetch_related(Prefetch("reader_placements", queryset=current,
                                             to_attr="current_readers"))
        return qs


class RecordViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                    mixins.CreateModelMixin, LibraryViewSet):
    """Исторические записи закрываются через действия и остаются в БД."""


class PlacedViewSet(RecordViewSet):
    @action(detail=True, methods=["post"])
    def transfer(self, request, pk=None):
        obj = services.transfer(self.get_object(), **inputs(s.HallInput, request.data))
        return Response(self.serializer_class(obj).data)

    @action(detail=True)
    def placements(self, request, pk=None):
        periods = self.get_object().placements.order_by("started_at")
        return Response(self.placement_serializer(periods, many=True).data)


class CopyViewSet(PlacedViewSet):
    queryset = BookCopy.objects.prefetch_related(Prefetch(
        "placements", queryset=CopyPlacement.objects.filter(ended_at=None),
        to_attr="current_placements"))
    serializer_class = s.CopySerializer
    placement_serializer = s.CopyPlacementSerializer
    action_serializers = {"transfer": s.HallInput, "write_off": s.WriteOffInput}

    @action(detail=True, methods=["post"], url_path="write-off")
    def write_off(self, request, pk=None):
        copy = services.write_off(self.get_object().pk, **inputs(s.WriteOffInput, request.data))
        return Response(s.CopySerializer(copy).data)


class ReaderViewSet(mixins.UpdateModelMixin, PlacedViewSet):
    queryset = Reader.objects.prefetch_related(Prefetch(
        "placements", queryset=ReaderPlacement.objects.filter(ended_at=None),
        to_attr="current_placements"))
    serializer_class = s.ReaderSerializer
    placement_serializer = s.ReaderPlacementSerializer
    action_serializers = {"transfer": s.HallInput, "reregister": s.TicketInput}

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        services.active_reader(self.get_object().pk)
        return super().update(request, *args, **kwargs)

    @action(detail=True, methods=["post"])
    def reregister(self, request, pk=None):
        reader = services.reregister(self.get_object().pk, **inputs(s.TicketInput, request.data))
        return Response(s.ReaderSerializer(reader).data)

    @action(detail=True, methods=["post"])
    def exclude(self, request, pk=None):
        return Response(s.ReaderSerializer(services.exclude(self.get_object().pk)).data)

    @action(detail=False)
    def expired(self, request):
        from django.utils import timezone
        return Response(s.ReaderBriefSerializer(services.expired_readers(timezone.now()), many=True).data)

    @action(detail=False, methods=["post"], url_path="exclude-expired")
    def exclude_expired(self, request):
        ids = services.exclude_expired()
        return Response({"count": len(ids), "excluded_ids": ids})

    @action(detail=True)
    def loans(self, request, pk=None):
        loans = self.get_object().loans.select_related("reader", "copy__book").prefetch_related(
            "copy__book__authors").order_by("-issued_at")
        if request.query_params.get("history") != "1":
            loans = loans.filter(closed_at=None)
        return Response(s.LoanDetailSerializer(loans, many=True).data)


class LoanViewSet(RecordViewSet):
    queryset = BookLoan.objects.all()
    serializer_class = s.LoanSerializer

    @action(detail=True, methods=["post"], url_path="return")
    def return_copy(self, request, pk=None):
        return Response(s.LoanSerializer(services.finish_loan(self.get_object())).data)

    @action(detail=True, methods=["post"])
    def lost(self, request, pk=None):
        return Response(s.LoanSerializer(services.finish_loan(self.get_object(), lost=True)).data)


@api_view(["GET"])
def overdue(request):
    return Response(s.ReaderBriefSerializer(reports.overdue_readers(), many=True).data)


@api_view(["GET"])
def rare_books(request):
    loans = reports.rare_loans().prefetch_related("copy__book__authors")
    return Response(s.LoanDetailSerializer(loans, many=True).data)


@api_view(["GET"])
def under_twenty(request):
    return Response({"count": reports.under_twenty()})


@api_view(["GET"])
def education(request):
    return Response(reports.education())


@api_view(["GET"])
def monthly(request):
    return Response(reports.monthly(**inputs(s.MonthInput, request.query_params)))
