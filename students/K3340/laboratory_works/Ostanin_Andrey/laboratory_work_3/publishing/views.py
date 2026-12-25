from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Sum, F, Q
from django.db.models.functions import TruncMonth, ExtractMonth, ExtractYear
from django.utils import timezone
from datetime import timedelta

from .models import (
    Employee, Author, Genre, Contract, Book,
    ContractAuthor, BookEditor, Customer, Order,
    OrderItem, Transaction
)
from .serializers import (
    EmployeeSerializer, AuthorSerializer, GenreSerializer,
    ContractSerializer, BookSerializer, ContractAuthorSerializer,
    BookEditorSerializer, CustomerSerializer, OrderSerializer,
    OrderItemSerializer, TransactionSerializer
)


# 1. Базовые CRUD ViewSet'ы

class AuthorViewSet(viewsets.ModelViewSet):
    """CRUD для авторов"""
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class GenreViewSet(viewsets.ModelViewSet):
    """CRUD для жанров"""
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class CustomerViewSet(viewsets.ModelViewSet):
    """CRUD для заказчиков"""
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]


class EmployeeViewSet(viewsets.ModelViewSet):
    """CRUD для сотрудников"""
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = [permissions.IsAuthenticated]


# 2. Промежуточные модели (M2M)

class ContractAuthorViewSet(viewsets.ModelViewSet):
    """CRUD для авторов контракта (промежуточная M2M)"""
    queryset = ContractAuthor.objects.all()
    serializer_class = ContractAuthorSerializer
    permission_classes = [permissions.IsAuthenticated]


class BookEditorViewSet(viewsets.ModelViewSet):
    """CRUD для редакторов книги (промежуточная M2M)"""
    queryset = BookEditor.objects.all()
    serializer_class = BookEditorSerializer
    permission_classes = [permissions.IsAuthenticated]


# 3. Сложные CRUD ViewSet'ы с вложенностью

class ContractViewSet(viewsets.ModelViewSet):
    """CRUD для контрактов (с вложенными авторами)"""
    queryset = Contract.objects.all()
    serializer_class = ContractSerializer
    permission_classes = [permissions.IsAuthenticated]


class BookViewSet(viewsets.ModelViewSet):
    """CRUD для книг (с вложенными редакторами)"""
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class OrderItemViewSet(viewsets.ModelViewSet):
    """CRUD для позиций заказа"""
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]


class OrderViewSet(viewsets.ModelViewSet):
    """CRUD для заказов (с вложенными позициями — требование 1-to-Many)"""
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]


class TransactionViewSet(viewsets.ModelViewSet):
    """CRUD для финансовых транзакций"""
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]


# 4. Аналитические ViewSet'Ы 

class AnalyticsViewSet(viewsets.ViewSet):
    """
    Набор аналитических endpoints согласно ТЗ варианта 5.
    Не имеет своей модели — только методы-отчёты.
    """
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'], url_path='books-by-author/(?P<author_id>[0-9]+)')
    def books_by_author(self, request, author_id=None):
        """
        1. Список всех изданных книг заданного автора.
        """
        author = Author.objects.filter(id=author_id).first()
        if not author:
            return Response({'detail': 'Автор не найден'}, status=status.HTTP_404_NOT_FOUND)

        books = Book.objects.filter(
            contract__contract_authors__author=author
        ).distinct()

        serializer = BookSerializer(books, many=True)
        return Response({
            'author': f"{author.first_name} {author.last_name}",
            'books_count': books.count(),
            'books': serializer.data
        })

    @action(detail=False, methods=['get'], url_path='responsible-editors')
    def responsible_editors(self, request):
        """
        2. Список ответственных редакторов для всех изданий.
        """
        responsible = BookEditor.objects.filter(is_responsible=True).select_related(
            'editor', 'book'
        ).order_by('book__title')

        data = [{
            'book_id': be.book.id,
            'book_title': be.book.title,
            'editor_id': be.editor.id,
            'editor_name': f"{be.editor.first_name} {be.editor.last_name}"
        } for be in responsible]

        return Response({'count': len(data), 'results': data})

    @action(detail=False, methods=['get'], url_path='editors-count-per-book')
    def editors_count_per_book(self, request):
        """
        3. Количество редакторов каждой книги.
        """
        books = Book.objects.annotate(
            editors_count=Count('book_editors')
        ).values('id', 'title', 'editors_count').order_by('-editors_count')

        return Response({'results': list(books)})

    @action(detail=False, methods=['get'], url_path='contracts-per-month')
    def contracts_per_month(self, request):
        """
        4. Количество контрактов за каждый месяц за истекший год.
        """
        last_year = timezone.now().date() - timedelta(days=365)
        contracts = Contract.objects.filter(
            sign_date__gte=last_year
        ).annotate(
            month=ExtractMonth('sign_date'),
            year=ExtractYear('sign_date')
        ).values('year', 'month').annotate(
            count=Count('id')
        ).order_by('year', 'month')

        return Response({'results': list(contracts)})

    @action(detail=False, methods=['get'], url_path='top-managers')
    def top_managers(self, request):
        """
        5. Список всех менеджеров, которые имеют максимальное количество контрактов
           за определённый период (параметры: ?start=YYYY-MM-DD&end=YYYY-MM-DD).
        """
        start_date = request.query_params.get('start')
        end_date = request.query_params.get('end')

        if not start_date or not end_date:
            return Response(
                {'detail': 'Укажите параметры start и end (YYYY-MM-DD)'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Считаем контракты по менеджерам за период
        managers_stats = Employee.objects.filter(
            role='MANAGER',
            contracts__sign_date__range=[start_date, end_date]
        ).annotate(
            contracts_count=Count('contracts')
        ).order_by('-contracts_count')

        if not managers_stats:
            return Response({'results': []})

        # Находим максимум
        max_count = managers_stats.first().contracts_count

        # Фильтруем только тех, у кого максимум
        top = [m for m in managers_stats if m.contracts_count == max_count]

        data = [{
            'id': m.id,
            'name': f"{m.first_name} {m.last_name}",
            'contracts_count': m.contracts_count
        } for m in top]

        return Response({
            'period': {'start': start_date, 'end': end_date},
            'max_contracts': max_count,
            'top_managers': data
        })

    @action(detail=False, methods=['get'], url_path='quarterly-report')
    def quarterly_report(self, request):
        """
        6. Отчёт о всех контрактах за каждый месяц истекшего квартала.
           Для каждого контракта: наименование книги, количество авторов и редакторов,
           количество страниц, наличие иллюстраций.
           В отчёте: количество изданий за каждый месяц и общее за квартал.
        """
        today = timezone.now().date()
        # Определяем начало текущего квартала
        current_quarter_month = ((today.month - 1) // 3) * 3 + 1
        quarter_start = today.replace(month=current_quarter_month, day=1)
        # "Истекший квартал" - предыдущий
        if quarter_start.month == 1:
            prev_quarter_start = quarter_start.replace(year=today.year - 1, month=10)
        else:
            prev_quarter_start = quarter_start.replace(month=quarter_start.month - 3)

        contracts = Contract.objects.filter(
            sign_date__gte=prev_quarter_start,
            sign_date__lt=quarter_start
        ).select_related('book', 'manager').prefetch_related(
            'contract_authors', 'book__book_editors'
        ).order_by('sign_date')

        monthly_stats = {}
        contracts_data = []

        for c in contracts:
            month_key = c.sign_date.strftime('%Y-%m')
            monthly_stats[month_key] = monthly_stats.get(month_key, 0) + 1

            contracts_data.append({
                'contract_id': c.id,
                'sign_date': c.sign_date,
                'month': month_key,
                'manager': f"{c.manager.first_name} {c.manager.last_name}",
                'book': {
                    'title': c.book.title if c.book else None,
                    'page_count': c.book.page_count if c.book else None,
                    'has_illustrations': c.book.has_illustrations if c.book else None,
                },
                'authors_count': c.contract_authors.count(),
                'editors_count': c.book.book_editors.count() if c.book else 0,
            })

        return Response({
            'quarter': f"{prev_quarter_start} — {quarter_start}",
            'monthly_counts': monthly_stats,
            'total_contracts': sum(monthly_stats.values()),
            'contracts': contracts_data
        })