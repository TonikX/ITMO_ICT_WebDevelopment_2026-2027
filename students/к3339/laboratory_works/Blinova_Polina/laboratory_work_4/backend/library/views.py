from calendar import monthrange
from collections import Counter
from datetime import date, datetime, time, timedelta
from django.db import IntegrityError, connection, transaction
from types import SimpleNamespace
from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from rest_framework import viewsets, mixins, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError, NotFound
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from .permissions import IsLibrarian
from .models import (
    ReadingHall,
    Reader,
    Book,
    BookCopy,
    BookLoan,
    BookCopyEvent,
    ReaderEvent,
)
from .serializers import (
    ReadingHallSerializer,
    ReaderSerializer,
    BookSerializer,
    BookCopySerializer,
    BookLoanSerializer,
    BookLoanCreateSerializer,
    RenumberCopySerializer,
    YoungReaderSerializer,
    YoungReadersResponseSerializer,
    ReaderNestedSerializer,
    BookDetailSerializer,
    BookLoanNestedSerializer,
    BookCopyEventSerializer,
    ReaderEventSerializer,
    TransferSerializer,
    WriteOffSerializer,
    ReregisterReaderSerializer,
    MonthlyReportSerializer,
    ReactivateReaderSerializer,
    CountResponseSerializer,
    EducationStatsResponseSerializer,
    MonthlyReportResponseSerializer,
)
from . import services


def execute_operation(operation, **kwargs):
    try:
        with transaction.atomic():
            return operation(**kwargs)
    except (
        BookCopy.DoesNotExist,
        Reader.DoesNotExist,
        BookLoan.DoesNotExist,
        ReadingHall.DoesNotExist,
        Book.DoesNotExist,
    ):
        raise NotFound('Объект не найден.')
    except ProtectedError:
        raise ValidationError(
            'Объект связан с другими записями.'
        )
    except IntegrityError:
        raise ValidationError(
            'Операция нарушает ограничения '
            'целостности базы данных.'
        )


class SafeWriteMixin:

    def perform_create(self, serializer):
        execute_operation(serializer.save)

    def perform_update(self, serializer):
        execute_operation(serializer.save)

    def perform_destroy(self, instance):
        execute_operation(instance.delete)


class ReadingHallViewSet(
    SafeWriteMixin,
    viewsets.ModelViewSet
):
    queryset = ReadingHall.objects.all().order_by('id')
    serializer_class = ReadingHallSerializer
    permission_classes = [IsLibrarian]
    http_method_names = [
    'get',
    'post',
    'put',
    'patch',
    'head',
    'options'
]

    @action(detail=True, methods=['get'])
    def readers(self, request, pk=None):
        hall = self.get_object()
        readers = hall.readers.filter(
            is_active=True
        )
        serializer = ReaderSerializer(
            readers,
            many=True
        )
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def books(self, request, pk=None):
        hall = self.get_object()
        copies = hall.copies.filter(
            written_off_at__isnull=True
        ).select_related('book', 'hall')
        serializer = BookCopySerializer(
            copies,
            many=True
        )
        return Response(serializer.data)


class ReaderViewSet(
    SafeWriteMixin,
    viewsets.ModelViewSet
):
    queryset = Reader.objects.select_related(
        'hall'
    ).order_by('id')
    serializer_class = ReaderSerializer
    permission_classes = [IsLibrarian]
    http_method_names = [
        'get', 'post', 'put',
        'patch', 'head', 'options'
    ]

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return ReaderNestedSerializer
        if self.action == 'transfer':
            return TransferSerializer
        if self.action == 'reregister':
            return ReregisterReaderSerializer
        if self.action == 'reactivate':
            return ReactivateReaderSerializer
        return ReaderSerializer

    @action(detail=True, methods=['get'])
    def books(self, request, pk=None):
        reader = self.get_object()
        loans = reader.loans.filter(
            closed_at__isnull=True
        ).select_related(
            'book_copy__book',
            'reader'
        )
        return Response(
            BookLoanNestedSerializer(
                loans,
                many=True
            ).data
        )

    @action(detail=True, methods=['post'])
    def transfer(self, request, pk=None):
        reader = self.get_object()
        serializer = TransferSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)
        reader = execute_operation(
            services.transfer_reader,
            reader_id=reader.pk,
            new_hall=serializer.validated_data['hall']
        )
        return Response(
            ReaderSerializer(reader).data
        )

    @action(detail=True, methods=['post'])
    def reregister(self, request, pk=None):
        reader = self.get_object()
        serializer = ReregisterReaderSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)
        reader = execute_operation(
            services.reregister_reader,
            reader_id=reader.pk,
            new_ticket_number=(
                serializer.validated_data.get(
                    'ticket_number'
                )
            )
        )
        return Response(
            ReaderSerializer(reader).data
        )

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        reader = self.get_object()
        reader = execute_operation(
            services.deactivate_reader,
            reader_id=reader.pk
        )
        return Response(
            ReaderSerializer(reader).data
        )

    @action(detail=True, methods=['post'])
    def reactivate(self, request, pk=None):
        reader = self.get_object()
        serializer = ReactivateReaderSerializer(
            data=request.data
        )
        serializer.is_valid(
            raise_exception=True
        )
        reader = execute_operation(
            services.reactivate_reader,
            reader_id=reader.pk,
            new_hall=serializer.validated_data.get(
                'hall'
            ),
            new_ticket_number=serializer.validated_data.get(
                'ticket_number'
            )
        )
        return Response(
            ReaderSerializer(reader).data
        )

    @action(detail=False, methods=['post'])
    def deactivate_old(self, request):
        count = execute_operation(
            services.deactivate_old_readers
        )
        return Response({
            'deactivated_count': count
        })

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        reader = self.get_object()
        events = reader.events.select_related(
            'reader',
            'from_hall',
            'to_hall'
        )
        return Response(
            ReaderEventSerializer(
                events,
                many=True
            ).data
        )


class BookViewSet(
    SafeWriteMixin,
    viewsets.ModelViewSet
):
    queryset = Book.objects.all().order_by('id')
    serializer_class = BookSerializer
    permission_classes = [IsLibrarian]
    http_method_names = [
    'get',
    'post',
    'put',
    'patch',
    'head',
    'options'
]

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return BookDetailSerializer
        return BookSerializer


class BookCopyViewSet(
    SafeWriteMixin,
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    queryset = BookCopy.objects.select_related(
        'book',
        'hall'
    ).order_by('id')
    serializer_class = BookCopySerializer
    permission_classes = [IsLibrarian]

    def get_serializer_class(self):
        if self.action == 'transfer':
            return TransferSerializer
        if self.action == 'write_off':
            return WriteOffSerializer
        if self.action == 'renumber':
            return RenumberCopySerializer
        return BookCopySerializer

    @extend_schema(request=RenumberCopySerializer, responses={200: BookCopySerializer})
    @action(detail=True, methods=['post'])
    def renumber(self, request, pk=None):
        copy = self.get_object()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        copy = execute_operation(
            services.renumber_book_copy,
            copy_id=copy.pk,
            inventory_number=serializer.validated_data['inventory_number'],
        )
        return Response(BookCopySerializer(copy).data)

    @action(detail=True, methods=['post'])
    def transfer(self, request, pk=None):
        copy = self.get_object()
        serializer = TransferSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)
        copy = execute_operation(
            services.transfer_book_copy,
            copy_id=copy.pk,
            new_hall=serializer.validated_data['hall']
        )
        return Response(
            BookCopySerializer(copy).data
        )

    @action(detail=True, methods=['post'])
    def write_off(self, request, pk=None):
        copy = self.get_object()
        serializer = WriteOffSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)
        copy = execute_operation(
            services.write_off_book_copy,
            copy_id=copy.pk,
            reason=serializer.validated_data['reason']
        )
        return Response(
            BookCopySerializer(copy).data
        )

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        copy = self.get_object()
        events = copy.events.select_related(
            'book_copy',
            'from_hall',
            'to_hall'
        )
        return Response(
            BookCopyEventSerializer(
                events,
                many=True
            ).data
        )


@extend_schema_view(create=extend_schema(request=BookLoanCreateSerializer, responses={201: BookLoanSerializer}))
class BookLoanViewSet(
    SafeWriteMixin,
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):
    queryset = BookLoan.objects.select_related(
        'book_copy__book',
        'reader',
        'hall'
    ).order_by('-issued_at')
    serializer_class = BookLoanSerializer
    permission_classes = [IsLibrarian]

    def get_serializer_class(self):
        if self.action == 'create':
            return BookLoanCreateSerializer
        return BookLoanSerializer

    @action(
        detail=True,
        methods=['post'],
        url_path='return'
    )
    def return_loan(self, request, pk=None):
        loan = self.get_object()
        loan = execute_operation(
            services.return_book_copy,
            loan_id=loan.pk
        )
        return Response(
            BookLoanSerializer(loan).data
        )

    @action(detail=True, methods=['post'])
    def lost(self, request, pk=None):
        loan = self.get_object()
        loan = execute_operation(
            services.mark_book_copy_lost,
            loan_id=loan.pk
        )
        return Response(
            BookLoanSerializer(loan).data
        )

    @action(detail=False, methods=['get'])
    def active(self, request):
        loans = self.get_queryset().filter(
            closed_at__isnull=True
        )
        return Response(
            BookLoanSerializer(
                loans,
                many=True
            ).data
        )


def read_monthly_report_snapshot(end_boundary):
    from django.db.migrations.recorder import MigrationRecorder

    quote = connection.ops.quote_name
    hall_table = quote(ReadingHall._meta.db_table)
    copy_table = quote(BookCopyEvent._meta.db_table)
    reader_table = quote(ReaderEvent._meta.db_table)
    migration_table = quote(MigrationRecorder.Migration._meta.db_table)

    sql = f"""
        SELECT 'hall' AS kind, id AS row_id, id AS object_id,
               NULL AS hall_id, NULL AS event_type, NULL AS event_date,
               hall_number, name AS hall_name
        FROM {hall_table}
        UNION ALL
        SELECT 'copy', id, book_copy_id, to_hall_id, event_type,
               event_date, NULL, NULL
        FROM {copy_table}
        WHERE event_date < %s OR event_type = 'initial'
        UNION ALL
        SELECT 'reader', id, reader_id, to_hall_id, event_type,
               event_date, NULL, NULL
        FROM {reader_table}
        WHERE event_date < %s OR event_type = 'initial'
        UNION ALL
        SELECT 'migration', id, NULL, NULL, NULL, applied, NULL, NULL
        FROM {migration_table}
        WHERE app = %s AND name = %s
    """
    with connection.cursor() as cursor:
        cursor.execute(sql, [end_boundary, end_boundary, 'library',
                             '0006_initialize_library_events'])
        rows = cursor.fetchall()

    halls, copy_events, reader_events, initial_dates = [], [], [], []
    migration_date = None
    for kind, row_id, object_id, hall_id, event_type, event_date, number, name in rows:
        if kind == 'hall':
            halls.append(SimpleNamespace(pk=object_id, hall_number=number, name=name))
        elif kind == 'migration':
            migration_date = event_date
        else:
            if event_type == 'initial':
                initial_dates.append(event_date)
            if event_date >= end_boundary:
                continue
            event = {
                'id': row_id,
                'event_type': event_type,
                'event_date': event_date,
                'to_hall_id': hall_id,
            }
            if kind == 'copy':
                event['book_copy_id'] = object_id
                copy_events.append(event)
            else:
                event['reader_id'] = object_id
                reader_events.append(event)

    halls.sort(key=lambda hall: hall.pk)
    for events in (copy_events, reader_events):
        events.sort(key=lambda event: (event['event_date'], event['id']))
    history_start = min(initial_dates) if initial_dates else migration_date
    return history_start, halls, copy_events, reader_events


def day_start(value):
    return timezone.make_aware(
        datetime.combine(value, time.min),
        timezone.get_current_timezone()
    )


def apply_event(state, object_id, event):
    if event['event_type'] in (
        'written_off',
        'deactivated'
    ):
        state.pop(object_id, None)
    elif event['to_hall_id'] is not None:
        state[object_id] = event['to_hall_id']


def build_monthly_report(year, month):
    now = timezone.now()
    today = timezone.localdate(now)
    first_day = date(year, month, 1)
    last_day = date(
        year,
        month,
        monthrange(year, month)[1]
    )
    if first_day > today:
        raise ValidationError(
            'Нельзя сформировать отчёт '
            'за будущий месяц.'
        )
    report_end = min(last_day, today)
    end_boundary = min(
        day_start(report_end + timedelta(days=1)), now
    )
    history_start, halls, copy_events, reader_events = (
        read_monthly_report_snapshot(end_boundary)
    )
    if history_start is None:
        raise ValidationError(
            'Начало исторического учёта не определено.'
        )
    history_start_day = timezone.localdate(history_start)
    copy_state = {}
    reader_state = {}
    copy_index = 0
    reader_index = 0
    daily_statistics = []
    current_day = first_day
    while current_day <= report_end:
        boundary = min(
            day_start(
                current_day + timedelta(days=1)
            ),
            now
        )
        if current_day < history_start_day:
            daily_statistics.append({
                'date': current_day.isoformat(),
                'data_available': False,
                'halls': None,
                'total': None
            })
            current_day += timedelta(days=1)
            continue
        while (
            copy_index < len(copy_events)
            and copy_events[copy_index]['event_date']
            < boundary
        ):
            event = copy_events[copy_index]
            apply_event(
                copy_state,
                event['book_copy_id'],
                event
            )
            copy_index += 1
        while (
            reader_index < len(reader_events)
            and reader_events[reader_index]['event_date']
            < boundary
        ):
            event = reader_events[reader_index]
            apply_event(
                reader_state,
                event['reader_id'],
                event
            )
            reader_index += 1
        copy_counts = Counter(
            copy_state.values()
        )
        reader_counts = Counter(
            reader_state.values()
        )
        daily_statistics.append({
            'date': current_day.isoformat(),
            'data_available': True,
            'is_partial_day': current_day == today,
            'halls': [
                {
                    'hall_id': hall.pk,
                    'hall_number': hall.hall_number,
                    'hall_name': hall.name,
                    'books_count': copy_counts[hall.pk],
                    'readers_count': reader_counts[hall.pk]
                }
                for hall in halls
            ],
            'total': {
                'books_count': len(copy_state),
                'readers_count': len(reader_state)
            }
        })
        current_day += timedelta(days=1)

    registration_start = day_start(first_day)
    registration_counts = Counter(
        event['to_hall_id']
        for event in reader_events
        if event['event_type'] == 'registered'
        and registration_start <= event['event_date'] < end_boundary
    )
    complete_history = (
        day_start(first_day) >= history_start
    )
    return {
        'year': year,
        'month': month,
        'history_available_from': (
            history_start.isoformat()
        ),
        'report_from': first_day.isoformat(),
        'report_to': report_end.isoformat(),
        'history_complete': complete_history,
        'month_finished': last_day < today,
        'daily_statistics': daily_statistics,
        'new_readers': {
            'history_complete': complete_history,
            'halls': [
                {
                    'hall_id': hall.pk,
                    'hall_number': hall.hall_number,
                    'hall_name': hall.name,
                    'registered_count': (
                        registration_counts.get(
                            hall.pk, 0
                        )
                    )
                }
                for hall in halls
            ],
            'total': sum(
                registration_counts.values()
            )
        }
    }


def readers_younger_than_twenty():
    today = timezone.localdate()
    return Reader.objects.filter(
        birth_date__gt=services.subtract_months(today, 240),
        birth_date__lte=today,
        is_active=True,
    )


class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [IsLibrarian]

    @extend_schema(responses={200: BookLoanNestedSerializer(many=True)})
    @action(detail=False, methods=['get'])
    def overdue_loans(self, request):
        now = timezone.localtime()
        threshold = services.subtract_months(
            now, 1
        )
        loans = BookLoan.objects.filter(
            closed_at__isnull=True,
            issued_at__lt=threshold
        ).select_related(
            'reader',
            'book_copy__book',
            'hall'
        ).order_by('issued_at')
        return Response(
            BookLoanNestedSerializer(
                loans,
                many=True
            ).data
        )

    @extend_schema(responses={200: BookLoanNestedSerializer(many=True)})
    @action(detail=False, methods=['get'])
    def rare_books_readers(self, request):
        rare_books = (
            BookCopy.objects
            .filter(written_off_at__isnull=True)
            .values('book_id')
            .annotate(total=Count('id'))
            .filter(total__lte=2)
            .values_list('book_id', flat=True)
        )
        loans = BookLoan.objects.filter(
            book_copy__book_id__in=rare_books,
            closed_at__isnull=True
        ).select_related(
            'reader',
            'book_copy__book',
            'hall'
        )
        return Response(
            BookLoanNestedSerializer(
                loans,
                many=True
            ).data
        )

    @extend_schema(responses={200: CountResponseSerializer})
    @action(detail=False, methods=['get'])
    def readers_under_20(self, request):
        return Response({'count': readers_younger_than_twenty().count()})

    @extend_schema(responses={200: YoungReadersResponseSerializer})
    @action(detail=False, methods=['get'])
    def young_readers(self, request):
        readers = readers_younger_than_twenty().select_related('hall').order_by('last_name', 'id')
        data = YoungReaderSerializer(readers, many=True).data
        return Response({'count': len(data), 'readers': data})

    @extend_schema(responses={200: EducationStatsResponseSerializer})
    @action(detail=False, methods=['get'])
    def education_stats(self, request):
        readers = Reader.objects.filter(
            is_active=True
        )
        total = readers.count()
        def percentage(count):
            if total == 0:
                return 0.0
            return round(
                count / total * 100,
                2
            )
        result = []
        for code, label in Reader.EDUCATION_CHOICES:
            count = readers.filter(
                education=code
            ).count()
            result.append({
                'education': code,
                'label': label,
                'count': count,
                'percentage': percentage(count)
            })
        degree_count = readers.exclude(
            academic_degree=''
        ).count()
        return Response({
            'total_readers': total,
            'education': result,
            'academic_degree': {
                'count': degree_count,
                'percentage': percentage(degree_count)
            }
        })

    @extend_schema(parameters=[OpenApiParameter('year', int, required=False, description='Год (1900–9998); по умолчанию текущий'), OpenApiParameter('month', int, required=False, description='Месяц (1–12); по умолчанию текущий')], responses={200: MonthlyReportResponseSerializer})
    @action(detail=False, methods=['get'])
    def monthly_report(self, request):
        today = timezone.localdate()
        serializer = MonthlyReportSerializer(
            data={
                'year': request.query_params.get(
                    'year', today.year
                ),
                'month': request.query_params.get(
                    'month', today.month
                )
            }
        )
        serializer.is_valid(
            raise_exception=True
        )
        report = build_monthly_report(
            year=serializer.validated_data['year'],
            month=serializer.validated_data['month']
        )
        return Response(report)
