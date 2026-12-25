from drf_spectacular.utils import extend_schema, extend_schema_view
from . import schema
from django.db import transaction
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from rest_framework import viewsets, mixins
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from .permissions import CatalogAccess, EmployeeOnly
from .models import Hall, Author, Book, BookAuthor, Reader, ReaderHallPeriod, StockMovement, Loan
from .serializers import (HallSerializer, AuthorSerializer, BookSerializer, BookAuthorSerializer,
    ReaderSerializer, PeriodSerializer, MovementSerializer, LoanSerializer, HallInput,
    ConfirmInput, CloseInput, ReportInput)
from .services import (stock, available, active_readers, months_ago, change_registration,
                       close_loan, monthly_report)


class CRUDViewSet(viewsets.ModelViewSet):
    permission_classes = [CatalogAccess]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError('Запись используется в истории; удалять её нельзя.')


@extend_schema_view(
    list=extend_schema(summary='Залы'),
    retrieve=extend_schema(summary='Показать зал'),
    create=extend_schema(summary='Добавить зал'),
    update=extend_schema(summary='Заменить данные'),
    partial_update=extend_schema(summary='Изменить отдельные поля'),
    destroy=extend_schema(summary='Удалить зал'),
)
class HallViewSet(CRUDViewSet):
    queryset = Hall.objects.order_by('pk')
    serializer_class = HallSerializer

    @extend_schema(summary='Читатели выбранного зала', responses=ReaderSerializer(many=True))
    @action(detail=True, methods=['get'], permission_classes=[EmployeeOnly])
    def readers(self, request, pk=None):
        hall = self.get_object()
        readers = Reader.objects.filter(periods__hall=hall, periods__end_at__isnull=True).distinct()
        return Response(ReaderSerializer(readers, many=True).data)


@extend_schema_view(
    list=extend_schema(summary='Авторы'),
    retrieve=extend_schema(summary='Показать автора'),
    create=extend_schema(summary='Добавить автора'),
    update=extend_schema(summary='Заменить данные'),
    partial_update=extend_schema(summary='Изменить отдельные поля'),
    destroy=extend_schema(summary='Удалить автора'),
)
class AuthorViewSet(CRUDViewSet):
    queryset = Author.objects.order_by('pk')
    serializer_class = AuthorSerializer


@extend_schema_view(
    list=extend_schema(summary='Книги'),
    retrieve=extend_schema(summary='Показать книгу'),
    create=extend_schema(summary='Добавить книгу'),
    update=extend_schema(summary='Заменить данные'),
    partial_update=extend_schema(summary='Изменить отдельные поля'),
    destroy=extend_schema(summary='Удалить книгу'),
)
class BookViewSet(CRUDViewSet):
    queryset = Book.objects.prefetch_related('book_authors__author').order_by('pk')
    serializer_class = BookSerializer

    @extend_schema(summary='Остатки и свободные экземпляры по залам', responses=schema.StockRow(many=True))
    @action(detail=True, methods=['get'])
    def stock(self, request, pk=None):
        book = self.get_object()
        return Response([{'hall_id': h.pk, 'hall_name': h.hall_name, 'copies': stock(book, h),
                          'available': available(book, h)} for h in Hall.objects.order_by('hall_number')])


@extend_schema_view(
    list=extend_schema(summary='Авторы книг'),
    retrieve=extend_schema(summary='Показать связь книги с автором'),
    create=extend_schema(summary='Добавить связь книги с автором'),
    update=extend_schema(summary='Заменить данные'),
    partial_update=extend_schema(summary='Изменить отдельные поля'),
    destroy=extend_schema(summary='Удалить связь книги с автором'),
)
class BookAuthorViewSet(CRUDViewSet):
    queryset = BookAuthor.objects.all()
    serializer_class = BookAuthorSerializer


@extend_schema_view(
    list=extend_schema(summary='Читатели'),
    retrieve=extend_schema(summary='Показать читателя'),
    create=extend_schema(summary='Добавить читателя'),
    update=extend_schema(summary='Заменить данные'),
    partial_update=extend_schema(summary='Изменить отдельные поля'),
    destroy=extend_schema(summary='Выписать читателя'),
)
class ReaderViewSet(CRUDViewSet):
    permission_classes = [EmployeeOnly]
    queryset = Reader.objects.prefetch_related('periods__hall').order_by('pk')
    serializer_class = ReaderSerializer

    def perform_destroy(self, instance):
        # Вместо физического удаления — выписка, иначе потеряется история отчётов.
        change_registration(instance, reason='withdraw')

    @extend_schema(summary='Повторно записать читателя', request=HallInput, responses={200: ReaderSerializer})
    @action(detail=True, methods=['post'])
    def register(self, request, pk=None):
        data = HallInput(data=request.data); data.is_valid(raise_exception=True)
        reader = change_registration(self.get_object(), data.validated_data['hall_id'], 'register')
        return Response(self.get_serializer(reader).data)

    @extend_schema(summary='Перевести читателя в другой зал', request=HallInput, responses={200: ReaderSerializer})
    @action(detail=True, methods=['post'])
    def transfer(self, request, pk=None):
        data = HallInput(data=request.data); data.is_valid(raise_exception=True)
        reader = change_registration(self.get_object(), data.validated_data['hall_id'], 'transfer')
        return Response(self.get_serializer(reader).data)

    @extend_schema(summary='Подтвердить регистрацию или сменить билет', request=ConfirmInput, responses={200: ReaderSerializer})
    @action(detail=True, methods=['post'])
    @transaction.atomic
    def confirm(self, request, pk=None):
        reader = Reader.objects.select_for_update().get(pk=self.get_object().pk)
        if not reader.periods.filter(end_at__isnull=True).exists():
            raise ValidationError('Читатель не зарегистрирован.')
        data = ConfirmInput(data=request.data); data.is_valid(raise_exception=True)
        number = data.validated_data.get('card_number', reader.card_number)
        if Reader.objects.exclude(pk=reader.pk).filter(card_number=number).exists():
            raise ValidationError('Номер билета уже занят.')
        reader.card_number, reader.last_confirmed_at = number, timezone.now()
        reader.save(update_fields=['card_number', 'last_confirmed_at'])
        return Response(self.get_serializer(reader).data)

    @extend_schema(summary='Книги на руках у читателя', responses=LoanSerializer(many=True))
    @action(detail=True, methods=['get'])
    def books(self, request, pk=None):
        return Response(LoanSerializer(self.get_object().loans.filter(closed_at__isnull=True), many=True).data)

    @extend_schema(summary='Действующие читатели', responses=ReaderSerializer(many=True))
    @action(detail=False, methods=['get'], pagination_class=None)
    def active(self, request):
        return Response(self.get_serializer(active_readers(), many=True).data)

    @extend_schema(summary='Исключить читателей без перерегистрации больше года', request=None, responses={200: schema.ExcludedReaders})
    @action(detail=False, methods=['post'], url_path='exclude-expired')
    @transaction.atomic
    def exclude_expired(self, request):
        cutoff = months_ago(timezone.localdate(), 12)
        candidates = active_readers().filter(last_confirmed_at__date__lt=cutoff)
        ids = []
        for reader in candidates:
            locked = Reader.objects.select_for_update().get(pk=reader.pk)
            if timezone.localtime(locked.last_confirmed_at).date() >= cutoff:
                continue
            if not locked.periods.filter(end_at__isnull=True).exists():
                continue
            change_registration(locked, reason='exclude')
            ids.append(locked.pk)
        return Response({'excluded': ids})


class JournalViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    pass


@extend_schema_view(
    list=extend_schema(summary='История регистраций'),
    retrieve=extend_schema(summary='Показать период'),
)
class PeriodViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ReaderHallPeriod.objects.order_by('pk')
    serializer_class = PeriodSerializer


@extend_schema_view(
    list=extend_schema(summary='Движение фонда'),
    retrieve=extend_schema(summary='Показать движение'),
    create=extend_schema(summary='Принять, перевести или списать экземпляры'),
)
class MovementViewSet(JournalViewSet):
    queryset = StockMovement.objects.order_by('pk')
    serializer_class = MovementSerializer


@extend_schema_view(
    list=extend_schema(summary='Выдачи'),
    retrieve=extend_schema(summary='Показать выдачу'),
    create=extend_schema(summary='Выдать книгу'),
)
class LoanViewSet(JournalViewSet):
    queryset = Loan.objects.select_related('reader', 'book').prefetch_related('book__book_authors__author').order_by('pk')
    serializer_class = LoanSerializer

    @extend_schema(summary='Оформить возврат или потерю', request=CloseInput, responses={200: LoanSerializer})
    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        data = CloseInput(data=request.data); data.is_valid(raise_exception=True)
        return Response(self.get_serializer(close_loan(self.get_object(), data.validated_data['reason'])).data)


@extend_schema(summary='Выдачи старше месяца', responses=LoanSerializer(many=True))
@api_view(['GET'])
def overdue(request):
    cutoff = months_ago(timezone.localdate(), 1)
    loans = Loan.objects.filter(closed_at__isnull=True, issued_at__date__lt=cutoff)
    return Response(LoanSerializer(loans, many=True).data)


@extend_schema(summary='Книги с фондом до двух экземпляров на руках', responses=LoanSerializer(many=True))
@api_view(['GET'])
def rare_books(request):
    loans = Loan.objects.filter(closed_at__isnull=True).select_related('book', 'reader')
    return Response(LoanSerializer([loan for loan in loans if stock(loan.book) <= 2], many=True).data)


@extend_schema(summary='Число читателей младше 20 лет', responses=schema.ReaderCount)
@api_view(['GET'])
def under_20(request):
    count = active_readers().filter(birth_date__gt=months_ago(timezone.localdate(), 240)).count()
    return Response({'count': count})


@extend_schema(summary='Образование читателей и учёные степени', responses=schema.EducationStats)
@api_view(['GET'])
def education(request):
    readers = active_readers()
    total = readers.count()
    counts = dict(readers.values('education').annotate(n=Count('pk', distinct=True)).values_list('education', 'n'))
    counts['degree'] = readers.filter(has_degree=True).count()
    return Response({'total': total, 'percentages': {key: round(counts.get(key, 0)*100/total, 2) if total else 0
                    for key in ['primary', 'secondary', 'higher', 'degree']}})


@extend_schema(summary='Отчёт по залам за месяц', responses=schema.MonthlyReport, parameters=[ReportInput])
@api_view(['GET'])
def report(request):
    data = ReportInput(data=request.query_params); data.is_valid(raise_exception=True)
    return Response(monthly_report(**data.validated_data))
