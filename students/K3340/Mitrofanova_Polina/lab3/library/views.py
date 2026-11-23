import calendar
from datetime import date, timedelta
from django.db.models import Sum, Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ReadingRoom, Book, BookHallAllocation, Reader, BookLoan
from .serializers import (
    ReadingRoomSerializer, BookSerializer, ReaderSerializer, BookLoanSerializer
)


class ReadingRoomViewSet(viewsets.ModelViewSet):
    queryset = ReadingRoom.objects.all()
    serializer_class = ReadingRoomSerializer


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    # Операция: Принять книгу в фонд библиотеки с распределением по залам
    @action(detail=False, methods=['post'], url_path='accept')
    def accept_book(self, request):
        """
        Принимает книгу в фонд и добавляет экземпляры в указанный зал.
        Body: {cipher, title, authors, publisher, publication_year, section, reading_room_id, copies_count}
        """
        data = request.data
        book, created = Book.objects.get_or_create(
            cipher=data['cipher'],
            defaults={
                'title': data['title'],
                'authors': data['authors'],
                'publisher': data['publisher'],
                'publication_year': data['publication_year'],
                'section': data['section'],
                'arrival_date': timezone.now().date(),
            }
        )
        if not created and book.write_off_date:
            book.write_off_date = None
            book.save()

        room = ReadingRoom.objects.get(pk=data['reading_room_id'])
        allocation, _ = BookHallAllocation.objects.get_or_create(
            book=book, reading_room=room, defaults={'copies_count': 0}
        )
        allocation.copies_count += int(data.get('copies_count', 1))
        allocation.save()

        return Response(BookSerializer(book).data, status=status.HTTP_201_CREATED)

    # Операция: Списать старую или потерянную книгу
    @action(detail=True, methods=['post'], url_path='write-off')
    def write_off(self, request, pk=None):
        book = self.get_object()
        room_id = request.data.get('reading_room_id')
        count = int(request.data.get('copies_count', 1))

        if room_id:
            allocation = BookHallAllocation.objects.filter(book=book, reading_room_id=room_id).first()
            if not allocation or allocation.copies_count < count:
                return Response({'error': 'Недостаточно экземпляров в зале'}, status=status.HTTP_400_BAD_REQUEST)
            allocation.copies_count -= count
            allocation.save()

        # Если экземпляров нигде не осталось — помечаем книгу списанной целиком
        total_left = sum(a.copies_count for a in book.allocations.all())
        if total_left == 0:
            book.write_off_date = timezone.now().date()
            book.save()

        return Response({'status': 'Списание выполнено', 'remaining_copies': total_left})

    # Операция: Переклассификация (изменение шифра книги)
    @action(detail=True, methods=['patch'], url_path='reclassify')
    def reclassify(self, request, pk=None):
        book = self.get_object()
        new_cipher = request.data.get('cipher')
        if not new_cipher:
            return Response({'error': 'Укажите новый шифр (cipher)'}, status=status.HTTP_400_BAD_REQUEST)
        book.cipher = new_cipher
        if 'section' in request.data:
            book.section = request.data['section']
        book.save()
        return Response(BookSerializer(book).data)

    # Операция: Перерегистрация экземпляров книги в другой зал
    @action(detail=True, methods=['post'], url_path='transfer-hall')
    def transfer_hall(self, request, pk=None):
        book = self.get_object()
        from_room_id = request.data.get('from_reading_room_id')
        to_room_id = request.data.get('to_reading_room_id')
        count = int(request.data.get('copies_count', 1))

        src = BookHallAllocation.objects.filter(book=book, reading_room_id=from_room_id).first()
        if not src or src.copies_count < count:
            return Response({'error': 'Недостаточно экземпляров в исходном зале'}, status=status.HTTP_400_BAD_REQUEST)

        dst_room = ReadingRoom.objects.get(pk=to_room_id)
        dst, _ = BookHallAllocation.objects.get_or_create(
            book=book, reading_room=dst_room, defaults={'copies_count': 0}
        )

        src.copies_count -= count
        dst.copies_count += count
        src.save()
        dst.save()
        return Response(BookSerializer(book).data)


class ReaderViewSet(viewsets.ModelViewSet):
    queryset = Reader.objects.all()
    serializer_class = ReaderSerializer

    # Операция: Перепись читателя в другой зал
    @action(detail=True, methods=['patch'], url_path='change-hall')
    def change_hall(self, request, pk=None):
        reader = self.get_object()
        new_room_id = request.data.get('reading_room_id')
        room = ReadingRoom.objects.get(pk=new_room_id)

        active_count = room.readers.filter(expulsion_date__isnull=True).count()
        if active_count >= room.capacity:
            return Response({'error': 'В целевом зале нет свободных мест'}, status=status.HTTP_400_BAD_REQUEST)

        reader.reading_room = room
        reader.save()
        return Response(ReaderSerializer(reader).data)

    # Операция: Перерегистрация читателя (смена номера билета и обновление даты)
    @action(detail=True, methods=['post'], url_path='reregister')
    def reregister(self, request, pk=None):
        reader = self.get_object()
        new_ticket = request.data.get('ticket_number')
        if new_ticket:
            reader.ticket_number = new_ticket
        reader.reregistration_date = timezone.now().date()
        reader.expulsion_date = None
        reader.save()
        return Response(ReaderSerializer(reader).data)

    # Операция: Выписать читателя вручную
    @action(detail=True, methods=['post'], url_path='unsubscribe')
    def unsubscribe(self, request, pk=None):
        reader = self.get_object()
        reader.expulsion_date = timezone.now().date()
        reader.save()
        return Response({'status': f'Читатель {reader.full_name} выписан'})

    # Операция: Исключить читателей, записавшихся > 1 года назад и не прошедших перерегистрацию
    @action(detail=False, methods=['post'], url_path='expel-overdue')
    def expel_overdue(self, request):
        one_year_ago = timezone.now().date() - timedelta(days=365)
        overdue_readers = Reader.objects.filter(
            expulsion_date__isnull=True,
            reregistration_date__lt=one_year_ago
        )
        count = overdue_readers.count()
        overdue_readers.update(expulsion_date=timezone.now().date())
        return Response({'expelled_count': count})

    # Запрос 1: Какие книги закреплены за заданным читателем?
    @action(detail=True, methods=['get'], url_path='assigned-books')
    def assigned_books(self, request, pk=None):
        reader = self.get_object()
        active_loans = BookLoan.objects.filter(reader=reader, return_date__isnull=True)
        return Response(BookLoanSerializer(active_loans, many=True).data)


class BookLoanViewSet(viewsets.ModelViewSet):
    queryset = BookLoan.objects.all()
    serializer_class = BookLoanSerializer

    @action(detail=True, methods=['post'], url_path='return-book')
    def return_book(self, request, pk=None):
        loan = self.get_object()
        loan.return_date = timezone.now().date()
        loan.save()
        return Response(BookLoanSerializer(loan).data)


class LibraryAnalyticsView(APIView):
    """Аналитические запросы библиотекаря (Запросы 2, 3, 4, 5)"""

    def get(self, request):
        today = timezone.now().date()
        month_ago = today - timedelta(days=30)
        twenty_years_ago = date(today.year - 20, today.month, today.day)

        # Запрос 2: Кто из читателей взял книгу более месяца тому назад?
        overdue_loans = BookLoan.objects.filter(return_date__isnull=True, issue_date__lt=month_ago)
        readers_over_month = Reader.objects.filter(loans__in=overdue_loans).distinct()

        # Запрос 3: За кем закреплены книги, количество экземпляров которых в библиотеке <= 2?
        rare_books = Book.objects.annotate(
            total_copies=Sum('allocations__copies_count')
        ).filter(total_copies__lte=2)
        rare_book_loans = BookLoan.objects.filter(return_date__isnull=True, book__in=rare_books)
        readers_with_rare_books = Reader.objects.filter(loans__in=rare_book_loans).distinct()

        # Запрос 4: Сколько в библиотеке читателей младше 20 лет?
        active_readers = Reader.objects.filter(expulsion_date__isnull=True)
        under_20_count = active_readers.filter(birth_date__gt=twenty_years_ago).count()

        # Запрос 5: Процентное соотношение читателей по образованию и ученой степени
        total_active = active_readers.count()
        if total_active > 0:
            primary_pct = round(active_readers.filter(education='primary').count() / total_active * 100, 2)
            secondary_pct = round(active_readers.filter(education='secondary').count() / total_active * 100, 2)
            higher_pct = round(active_readers.filter(education='higher').count() / total_active * 100, 2)
            degree_pct = round(active_readers.filter(has_academic_degree=True).count() / total_active * 100, 2)
        else:
            primary_pct = secondary_pct = higher_pct = degree_pct = 0.0

        return Response({
            'readers_holding_book_over_month': ReaderSerializer(readers_over_month, many=True).data,
            'readers_holding_rare_books_lte_2': ReaderSerializer(readers_with_rare_books, many=True).data,
            'readers_under_20_count': under_20_count,
            'education_and_degree_percentages': {
                'primary_education_percent': primary_pct,
                'secondary_education_percent': secondary_pct,
                'higher_education_percent': higher_pct,
                'academic_degree_percent': degree_pct,
            }
        })


class MonthlyReportView(APIView):
    """Ежемесячный отчет о работе библиотеки (?year=2026&month=11)"""

    def get(self, request):
        today = timezone.now().date()
        year = int(request.query_params.get('year', today.year))
        month = int(request.query_params.get('month', today.month))

        _, num_days = calendar.monthrange(year, month)
        month_start = date(year, month, 1)
        month_end = date(year, month, num_days)

        rooms = ReadingRoom.objects.all()
        daily_stats = []

        for day in range(1, num_days + 1):
            current_day = date(year, month, day)
            rooms_data = []
            total_books_day = 0
            total_readers_day = 0

            for room in rooms:
                # Читатели, числившиеся в зале на дату current_day
                r_count = Reader.objects.filter(
                    reading_room=room,
                    registration_date__lte=current_day
                ).filter(
                    Q(expulsion_date__isnull=True) | Q(expulsion_date__gt=current_day)
                ).count()

                # Книги, числившиеся в зале на дату current_day
                b_count = BookHallAllocation.objects.filter(
                    reading_room=room,
                    book__arrival_date__lte=current_day
                ).filter(
                    Q(book__write_off_date__isnull=True) | Q(book__write_off_date__gt=current_day)
                ).aggregate(total=Sum('copies_count'))['total'] or 0

                rooms_data.append({
                    'room_number': room.number,
                    'room_name': room.name,
                    'books_count': b_count,
                    'readers_count': r_count,
                })
                total_books_day += b_count
                total_readers_day += r_count

            daily_stats.append({
                'date': str(current_day),
                'total_books': total_books_day,
                'total_readers': total_readers_day,
                'by_rooms': rooms_data,
            })

        # Количество читателей, записавшихся в библиотеку за отчетный месяц
        new_readers_by_room = []
        for room in rooms:
            enrolled = Reader.objects.filter(
                reading_room=room,
                registration_date__range=(month_start, month_end)
            ).count()
            new_readers_by_room.append({
                'room_number': room.number,
                'room_name': room.name,
                'new_readers_count': enrolled,
            })

        total_new_readers = Reader.objects.filter(
            registration_date__range=(month_start, month_end)
        ).count()

        return Response({
            'report_period': f"{year}-{month:02d}",
            'new_readers_summary': {
                'total_library': total_new_readers,
                'by_rooms': new_readers_by_room,
            },
            'daily_breakdown': daily_stats,
        })