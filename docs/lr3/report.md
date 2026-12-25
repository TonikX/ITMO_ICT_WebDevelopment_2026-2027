# Лабораторная работа 3

## Практическое задание 3.1

## Задача 2 

Для выполнения задания был создан файл `queries_task2.py`. Перед началом работы в файл `models.py` были добавлены параметры `related_name` для полей внешних ключей, чтобы упростить навигацию по связям (например, `related_name='ownerships'` для модели `Ownership`).

**1. Выведите все машины марки «Toyota»**

Использован метод `filter()` для выборки по точному совпадению поля `mark`.

```python
Car.objects.filter(mark='Toyota')
```

**2. Найдите всех водителей с именем «Олег»**

Использован метод `filter()` для поиска по имени.

```python
User.objects.filter(first_name='Олег')
```

**3. Получение экземпляра удостоверения по ID владельца**

Сначала был получен объект владельца (метод `first()`), затем по его `id` через метод `get()` найдено соответствующее удостоверение.

```python
owner = User.objects.filter(is_superuser=False).first()
license_obj = DriverLicense.objects.get(car_owner_id=owner.id)
```

**4. Выведите всех владельцев красных машин**

Использован «проброс» через связь `ownerships__car__color`. Метод `distinct()` применён для исключения дубликатов, так как у одного владельца может быть несколько красных машин.

```python
User.objects.filter(ownerships__car__color='красный').distinct()
```

**5. Найдите всех владельцев, чей год владения машиной начинается с 2015**

Использован lookup `__year` для фильтрации по году даты начала владения.

```python
User.objects.filter(ownerships__date_start__year=2015).distinct()
```

**Результат выполнения скрипта:**

![alt text](image.png)

## Задача 3

Для выполнения заданий по агрегации и аннотации был создан файл `queries_task3.py`. В начале файла импортированы необходимые функции из `django.db.models`: `Min`, `Max`, `Count`.

**1. Вывод даты выдачи самого старшего водительского удостоверения**
Использован метод `aggregate()` с функцией `Min()` для поиска самой ранней даты.
```python
from django.db.models import Min
DriverLicense.objects.aggregate(oldest_date=Min('date_release'))
```

**2. Укажите самую позднюю дату владения машиной**
Использован метод `aggregate()` с функцией `Max()` для поиска самой поздней даты в таблице `Ownership`.
```python
from django.db.models import Max
Ownership.objects.aggregate(latest_date=Max('date_end'))
```

**3. Выведите количество машин для каждого водителя**
Использован метод `annotate()` с функцией `Count()` для подсчёта связанных записей через `related_name='ownerships'`.
```python
from django.db.models import Count
User.objects.filter(is_superuser=False).annotate(car_count=Count('ownerships'))
```

**4. Подсчитайте количество машин каждой марки**
Использована группировка через метод `values('mark')` в связке с `annotate(Count('id'))`.
```python
Car.objects.values('mark').annotate(count=Count('id')).order_by('-count')
```

**5. Отсортируйте всех автовладельцев по дате выдачи удостоверения**
Выполнена сортировка через связь `licenses__date_release`. Метод `distinct()` применён для устранения дубликатов (на случай, если у одного владельца несколько удостоверений).
```python
User.objects.filter(is_superuser=False).order_by('licenses__date_release').distinct()
```

**Результат выполнения скрипта:**

![alt text](image-1.png)

## Вариант 5 — Типография

## Задание

**Предметная область:** Информационная система типографии. БД содержит данные о сотрудниках, книгах, авторах, контрактах, заказах и финансовом состоянии компании.

**Особенности:**
- каждая книга издаётся в рамках одного контракта (1-to-1);
- книга может иметь несколько авторов (M2M через `ContractAuthor` с доп. атрибутами: порядок на обложке, процент гонорара);
- у книги несколько редакторов, один из них — ответственный (M2M через `BookEditor`);
- заказ содержит несколько позиций книг (1-to-Many).

**Требуемые отчёты:**
1. Список книг заданного автора;
2. Ответственные редакторы для всех изданий;
3. Количество редакторов каждой книги;
4. Количество контрактов по месяцам за год;
5. Менеджеры с максимальным числом контрактов за период;
6. Отчёт по контрактам за квартал с детализацией.

---

### 1. Стек и настройка

Используются: **Django 3 + DRF + Djoser + PostgreSQL**. Авторизация — по токенам.

```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

DJOSER = {
    'USER_ID_FIELD': 'username',
    'LOGIN_FIELD': 'username',
    'SEND_ACTIVATION_EMAIL': False,
}
```

Модель данных из 11 сущностей согласована с преподавателем (см. файл `Пояснение.md`).

---

### 2. Сериализаторы с вложенностью (ключевая часть)

Для выполнения требования о вложенных объектах реализована схема: при GET отдаются вложенные JSON-объекты, при POST/PUT — только ID.

**Вложенность 1-to-Many** (`Order → items`):

```python
class OrderSerializer(serializers.ModelSerializer):
    customer = CustomerSerializer(read_only=True)
    customer_id = serializers.PrimaryKeyRelatedField(
        queryset=Customer.objects.all(),
        source='customer',
        write_only=True
    )
    items = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'customer', 'customer_id', 'order_date', 'total_amount', 'items']

    def get_items(self, obj):
        return OrderItemSerializer(obj.items.all(), many=True).data
```

**Вложенность M2M через промежуточную таблицу** (`Book → editors`, `Contract → authors`):

```python
class BookSerializer(serializers.ModelSerializer):
    genre = GenreSerializer(read_only=True)
    genre_id = serializers.PrimaryKeyRelatedField(
        queryset=Genre.objects.all(),
        source='genre',
        write_only=True
    )
    contract = ContractSerializer(read_only=True)
    contract_id = serializers.PrimaryKeyRelatedField(
        queryset=Contract.objects.all(),
        source='contract',
        write_only=True
    )
    book_editors = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'page_count', 'has_illustrations',
            'publication_date', 'genre', 'genre_id',
            'contract', 'contract_id', 'book_editors'
        ]

    def get_book_editors(self, obj):
        return BookEditorSerializer(obj.book_editors.all(), many=True).data
```

---

### 3. Аналитические endpoints

Все 6 отчётов реализованы через `@action` во `AnalyticsViewSet`. Используются `select_related`, `prefetch_related`, `annotate` и функции `ExtractMonth`/`ExtractYear`.

```python
class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'], 
            url_path='books-by-author/(?P<author_id>[0-9]+)')
    def books_by_author(self, request, author_id=None):
        """1. Список книг заданного автора."""
        books = Book.objects.filter(contract__contract_authors__author_id=author_id).distinct()
        return Response({'books': BookSerializer(books, many=True).data})

    @action(detail=False, methods=['get'], url_path='responsible-editors')
    def responsible_editors(self, request):
        """2. Ответственные редакторы для всех изданий."""
        qs = BookEditor.objects.filter(is_responsible=True).select_related('editor', 'book')
        data = [{'book': be.book.title, 
                 'editor': f"{be.editor.first_name} {be.editor.last_name}"} for be in qs]
        return Response({'results': data})

    @action(detail=False, methods=['get'], url_path='editors-count-per-book')
    def editors_count_per_book(self, request):
        """3. Количество редакторов каждой книги."""
        qs = Book.objects.annotate(editors_count=Count('book_editors')) \
                         .values('id', 'title', 'editors_count')
        return Response({'results': list(qs)})

    @action(detail=False, methods=['get'], url_path='contracts-per-month')
    def contracts_per_month(self, request):
        """4. Контракты по месяцам за истекший год."""
        last_year = timezone.now().date() - timedelta(days=365)
        qs = Contract.objects.filter(sign_date__gte=last_year) \
            .annotate(month=ExtractMonth('sign_date'), year=ExtractYear('sign_date')) \
            .values('year', 'month').annotate(count=Count('id')).order_by('year', 'month')
        return Response({'results': list(qs)})

    @action(detail=False, methods=['get'], url_path='top-managers')
    def top_managers(self, request):
        """5. Менеджеры с макс. числом контрактов за период."""
        start = request.query_params.get('start')
        end = request.query_params.get('end')
        stats = Employee.objects.filter(
            role='MANAGER', contracts__sign_date__range=[start, end]
        ).annotate(contracts_count=Count('contracts')).order_by('-contracts_count')
        max_count = stats.first().contracts_count if stats else 0
        top = [{'name': f"{m.first_name} {m.last_name}", 
                'count': m.contracts_count} for m in stats if m.contracts_count == max_count]
        return Response({'max_contracts': max_count, 'top_managers': top})

    @action(detail=False, methods=['get'], url_path='quarterly-report')
    def quarterly_report(self, request):
        """6. Отчёт по контрактам за истекший квартал."""
        today = timezone.now().date()
        q_month = ((today.month - 1) // 3) * 3 + 1
        q_start = today.replace(month=q_month, day=1)
        prev_q_start = q_start.replace(year=today.year - 1, month=10) if q_month == 1 \
                       else q_start.replace(month=q_month - 3)

        contracts = Contract.objects.filter(
            sign_date__gte=prev_q_start, sign_date__lt=q_start
        ).select_related('book', 'manager').prefetch_related(
            'contract_authors', 'book__book_editors'
        )

        monthly, data = {}, []
        for c in contracts:
            m = c.sign_date.strftime('%Y-%m')
            monthly[m] = monthly.get(m, 0) + 1
            data.append({
                'contract_id': c.id, 'sign_date': c.sign_date, 'month': m,
                'manager': f"{c.manager.first_name} {c.manager.last_name}",
                'book_title': c.book.title,
                'page_count': c.book.page_count,
                'has_illustrations': c.book.has_illustrations,
                'authors_count': c.contract_authors.count(),
                'editors_count': c.book.book_editors.count(),
            })
        return Response({
            'quarter': f"{prev_q_start} — {q_start}",
            'monthly_counts': monthly,
            'total_contracts': sum(monthly.values()),
            'contracts': data
        })
```

---

### 4. Маршрутизация и авторизация

```python
# publishing/urls.py
router = DefaultRouter()
router.register(r'authors', views.AuthorViewSet)
router.register(r'genres', views.GenreViewSet)
router.register(r'customers', views.CustomerViewSet)
router.register(r'employees', views.EmployeeViewSet)
router.register(r'contracts', views.ContractViewSet)
router.register(r'books', views.BookViewSet)
router.register(r'orders', views.OrderViewSet)
router.register(r'order-items', views.OrderItemViewSet)
router.register(r'contract-authors', views.ContractAuthorViewSet)
router.register(r'book-editors', views.BookEditorViewSet)
router.register(r'transactions', views.TransactionViewSet)
router.register(r'analytics', views.AnalyticsViewSet, basename='analytics')
```

**Djoser endpoints:**
- `POST /auth/users/` — регистрация
- `POST /auth/token/login/` — получение токена
- `GET /auth/users/me/` — текущий пользователь (с токеном)

---

### 5. Примеры работы API

**GET книги с вложенными редакторами (M2M):**
```
GET /api/books/1/
```
```json
{
    "id": 1,
    "title": "Война и мир",
    "page_count": 1225,
    "has_illustrations": true,
    "publication_date": "2026-05-15",
    "genre": {"id": 1, "name": "Классика"},
    "contract": {"id": 1, "sign_date": "2026-01-10", "contract_authors": [...]},
    "book_editors": [
        {"editor": {"id": 2, "first_name": "Мария"}, "is_responsible": true}
    ]
}
```

**GET квартального отчёта:**
```
GET /api/analytics/quarterly-report/
```
```json
{
    "quarter": "2026-07-01 — 2026-10-01",
    "monthly_counts": {"2026-07": 2, "2026-08": 3, "2026-09": 1},
    "total_contracts": 6,
    "contracts": [
        {"contract_id": 1, "book_title": "...", "page_count": 1225,
         "has_illustrations": true, "authors_count": 1, "editors_count": 2}
    ]
}
```

---

### 6. Выводы

В ходе работы реализован REST API для ИС типографии. Ключевые результаты:

1. **Модель данных** из 11 сущностей с корректными связями (1-to-1, 1-to-Many, M2M через промежуточные таблицы `ContractAuthor`, `BookEditor`);
2. **CRUD** для всех сущностей через `ModelViewSet`;
3. **Вложенные сериализаторы** для связей 1-to-Many и M2M — обязательное требование ТЗ;
4. **6 аналитических endpoints** согласно варианту (список книг автора, ответственные редакторы, контракты по месяцам, топ-менеджеры, квартальный отчёт);
5. **Авторизация по токенам** через Djoser;
6. **Ограничения целостности** (`PROTECT`, `unique_together`, `MinValueValidator`).

Все endpoints протестированы в Postman, документация подготовлена в MkDocs.