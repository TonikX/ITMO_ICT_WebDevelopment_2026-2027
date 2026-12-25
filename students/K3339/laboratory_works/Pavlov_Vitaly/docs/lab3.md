# Лабораторная работа №3. REST API на Django REST Framework

**Студент:** Павлов Виталий, группа K3339

**Цель работы:** овладеть практическими навыками реализации REST API средствами Django REST Framework.

**Средства:** Python 3.11, Django 5.2, Django REST Framework, Djoser, PostgreSQL 17.

## Вариант 2. Библиотека

Система предназначена для сотрудников библиотеки. Нужно хранить сведения о залах, книгах, их
экземплярах и читателях и реализовать:

- запись читателя, переход в другой зал, перерегистрацию и исключение выбывших;
- приём книги в фонд и списание;
- выдачу книги и приём её обратно;
- пять запросов по читателям и книгам;
- отчёт о работе библиотеки за месяц;
- регистрацию, вход по токену и данные о текущем пользователе через Djoser.

## Модель данных

Схема базы данных согласована с преподавателем.

![Схема базы данных](img/lab3/er.png)

| Модель | Назначение | Поля |
|---|---|---|
| `Author` | автор | `full_name` |
| `Hall` | читальный зал | `number`, `name`, `capacity` |
| `Book` | книга | `title`, `authors`, `publisher`, `year`, `section`, `cipher` |
| `Copy` | экземпляр книги | `book`, `hall`, `inventory_number`, `acquired_date`, `written_off_date` |
| `Reader` | читатель | `last_name`, `first_name`, `patronymic`, `passport`, `birth_date`, `address`, `phone`, `education`, `has_degree` |
| `Registration` | запись читателя в зал | `reader`, `hall`, `card_number`, `date_start`, `date_end` |
| `Issue` | выдача книги | `reader`, `copy`, `issue_date`, `return_date` |

Книги и авторы связаны «многие ко многим». Читатели и экземпляры тоже связаны «многие ко многим»,
промежуточная таблица — `Issue`, в ней хранятся даты выдачи и возврата.

Пустая дата окончания означает, что запись действует: `date_end` — читатель сейчас записан,
`return_date` — книга на руках, `written_off_date` — экземпляр в фонде. Ограничения `UniqueConstraint`
с условием гарантируют на уровне базы, что у читателя одна действующая запись, а экземпляр выдан только
одному человеку. Внешние ключи заданы с `PROTECT`, поэтому удаление зала или читателя не стирает историю.

`library/models.py`

```python
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


def validate_not_future(value):
    if value > timezone.localdate():
        raise ValidationError("Дата не может быть в будущем.")


class Author(models.Model):
    full_name = models.CharField("ФИО", max_length=150)

    class Meta:
        verbose_name = "Автор"
        verbose_name_plural = "Авторы"
        ordering = ["full_name"]

    def __str__(self):
        return self.full_name


class Hall(models.Model):
    number = models.PositiveSmallIntegerField("Номер", unique=True)
    name = models.CharField("Название", max_length=100)
    capacity = models.PositiveSmallIntegerField("Вместимость")

    class Meta:
        verbose_name = "Читальный зал"
        verbose_name_plural = "Читальные залы"
        ordering = ["number"]

    def __str__(self):
        return f"{self.number}. {self.name}"


class Book(models.Model):
    title = models.CharField("Название", max_length=200)
    authors = models.ManyToManyField(Author, related_name="books", verbose_name="Авторы")
    publisher = models.CharField("Издательство", max_length=100)
    year = models.PositiveSmallIntegerField("Год издания")
    section = models.CharField("Раздел", max_length=100)
    cipher = models.CharField("Шифр", max_length=30, unique=True)

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ["title"]

    def __str__(self):
        return self.title


class Copy(models.Model):
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="copies", verbose_name="Книга")
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name="copies", verbose_name="Зал")
    inventory_number = models.CharField("Инвентарный номер", max_length=30, unique=True)
    acquired_date = models.DateField(
        "Дата поступления", default=timezone.localdate, validators=[validate_not_future]
    )
    written_off_date = models.DateField("Дата списания", null=True, blank=True)

    class Meta:
        verbose_name = "Экземпляр"
        verbose_name_plural = "Экземпляры"
        ordering = ["inventory_number"]

    def __str__(self):
        return f"{self.book} ({self.inventory_number})"


class Reader(models.Model):
    EDUCATION = [
        ("primary", "Начальное"),
        ("secondary", "Среднее"),
        ("higher", "Высшее"),
    ]

    last_name = models.CharField("Фамилия", max_length=50)
    first_name = models.CharField("Имя", max_length=50)
    patronymic = models.CharField("Отчество", max_length=50, blank=True)
    passport = models.CharField("Номер паспорта", max_length=20, unique=True)
    birth_date = models.DateField("Дата рождения", validators=[validate_not_future])
    address = models.CharField("Адрес", max_length=200)
    phone = models.CharField("Телефон", max_length=20)
    education = models.CharField("Образование", max_length=10, choices=EDUCATION)
    has_degree = models.BooleanField("Учёная степень", default=False)

    class Meta:
        verbose_name = "Читатель"
        verbose_name_plural = "Читатели"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name} {self.patronymic}".strip()

    def age(self):
        today = timezone.localdate()
        years = today.year - self.birth_date.year
        # день рождения в этом году ещё не наступил
        if (today.month, today.day) < (self.birth_date.month, self.birth_date.day):
            years -= 1
        return years


class Registration(models.Model):
    reader = models.ForeignKey(
        Reader, on_delete=models.PROTECT, related_name="registrations", verbose_name="Читатель"
    )
    hall = models.ForeignKey(Hall, on_delete=models.PROTECT, related_name="registrations", verbose_name="Зал")
    card_number = models.CharField("Номер читательского билета", max_length=20)
    date_start = models.DateField("Дата записи", default=timezone.localdate, validators=[validate_not_future])
    date_end = models.DateField("Дата выбытия", null=True, blank=True)

    class Meta:
        verbose_name = "Запись в зал"
        verbose_name_plural = "Записи в залы"
        ordering = ["date_start", "id"]
        # закрытых записей может быть сколько угодно, действующая только одна
        constraints = [
            models.UniqueConstraint(fields=["reader"], condition=Q(date_end=None), name="one_active_registration"),
            models.UniqueConstraint(fields=["card_number"], condition=Q(date_end=None), name="unique_active_card"),
        ]

    def __str__(self):
        return f"{self.reader}, билет {self.card_number}"


class Issue(models.Model):
    reader = models.ForeignKey(Reader, on_delete=models.PROTECT, related_name="issues", verbose_name="Читатель")
    copy = models.ForeignKey(Copy, on_delete=models.PROTECT, related_name="issues", verbose_name="Экземпляр")
    issue_date = models.DateField("Дата выдачи", default=timezone.localdate, validators=[validate_not_future])
    return_date = models.DateField("Дата возврата", null=True, blank=True)

    class Meta:
        verbose_name = "Выдача"
        verbose_name_plural = "Выдачи"
        ordering = ["-issue_date", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["copy"], condition=Q(return_date=None), name="one_active_issue"),
        ]

    def __str__(self):
        return f"{self.copy} — {self.reader}"
```

## Эндпоинты

Все адреса `/api/` требуют заголовок `Authorization: Token <токен>`, без него возвращается 401.

### Пользователи (Djoser)

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| POST | `/auth/users/` | `username`, `password`, `email` (необязательно) | 201, созданный пользователь |
| POST | `/auth/token/login/` | `username`, `password` | 200, `auth_token` |
| POST | `/auth/token/logout/` | — | 204, токен удалён |
| GET | `/auth/users/me/` | — | 200, текущий пользователь |

### CRUD

| Метод | URL | Параметры | Ответ |
|---|---|---|---|
| GET, POST | `/api/authors/` | `full_name` | список авторов, 201 при создании |
| GET, PUT, PATCH, DELETE | `/api/authors/{id}/` | `full_name` | автор |
| GET, POST | `/api/halls/` | `number`, `name`, `capacity` | список залов, 201 при создании |
| GET, PUT, PATCH, DELETE | `/api/halls/{id}/` | те же | зал |
| GET, POST | `/api/books/` | `title`, `authors` (список id), `publisher`, `year`, `section`, `cipher` | список книг, 201 при создании |
| GET, PUT, PATCH, DELETE | `/api/books/{id}/` | те же | книга, в GET вложены авторы и экземпляры |
| GET, POST | `/api/copies/` | `book`, `hall`, `inventory_number`, `acquired_date` (по умолчанию сегодня) | список экземпляров, 201 при создании |
| GET, PUT, PATCH, DELETE | `/api/copies/{id}/` | те же | экземпляр, в GET вложены книга и зал |
| GET, POST | `/api/readers/` | `last_name`, `first_name`, `patronymic`, `passport`, `birth_date`, `address`, `phone`, `education`, `has_degree` | список читателей, 201 при создании |
| GET, PUT, PATCH, DELETE | `/api/readers/{id}/` | те же | читатель, в GET вложены записи в залы и выдачи |
| GET | `/api/registrations/`, `/api/registrations/{id}/` | — | история записей в залы |
| GET, POST | `/api/issues/` | `reader`, `copy`, `issue_date` (по умолчанию сегодня) | список выдач, 201 при выдаче книги |
| GET, DELETE | `/api/issues/{id}/` | — | выдача, в GET вложены читатель и экземпляр с книгой |

При неверных данных возвращается 400 с описанием ошибки, при удалении объекта, на который ссылаются
другие записи, — 409. Записи в залы меняются только операциями читателя, а выдачу нельзя переписать,
можно только вернуть книгу. Ошибочные записи исправляются через Django-admin.

### Операции библиотекаря

| Метод | URL | Параметры | Действие |
|---|---|---|---|
| POST | `/api/readers/{id}/register/` | `hall`, `card_number` | запись в зал, переход в другой зал или перерегистрация |
| POST | `/api/readers/{id}/leave/` | — | выбытие читателя, если все книги возвращены |
| POST | `/api/readers/exclude_expired/` | — | исключение тех, кто записан больше года назад и не прошёл перерегистрацию |
| POST | `/api/copies/{id}/write_off/` | — | списание экземпляра, если он не на руках |
| POST | `/api/issues/{id}/return_book/` | — | возврат книги |
| GET | `/api/books/{id}/halls/` | — | число экземпляров книги в каждом зале |

Новый читатель записывается в два шага: `POST /api/readers/` сохраняет его данные, `register`
закрепляет его за залом. Приём книги — это `POST /api/copies/`, а перевод экземпляра в другой зал
и смена шифра выполняются через `PATCH`.

### Запросы и отчёт

| Метод | URL | Ответ |
|---|---|---|
| GET | `/api/reports/reader-books/{id}/` | 1. Книги, закреплённые за читателем |
| GET | `/api/reports/long-issues/` | 2. Кто взял книгу более месяца (30 дней) назад и не вернул |
| GET | `/api/reports/rare-books/` | 3. За кем закреплены книги, у которых не больше двух экземпляров |
| GET | `/api/reports/young-readers/` | 4. Сколько читателей младше 20 лет |
| GET | `/api/reports/education/` | 5. Процент читателей по образованию и с учёной степенью |
| GET | `/api/reports/month/?year=2026&month=12` | Отчёт за месяц |

## Реализация

### Сериализаторы

У книги, экземпляра, читателя и выдачи по два сериализатора. Обычный принимает и отдаёт id связанных
объектов, вложенный (`Detail`) используется при просмотре одного объекта. Проверки при выдаче книги
находятся в методах `validate_copy` и `validate_reader`.

`library/serializers.py`

```python
from rest_framework import serializers

from .models import Author, Book, Copy, Hall, Issue, Reader, Registration


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "full_name"]


class HallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = ["id", "number", "name", "capacity"]


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "authors", "publisher", "year", "section", "cipher"]


# даты списания и возврата ставят только операции библиотекаря, поэтому они read_only
class CopySerializer(serializers.ModelSerializer):
    class Meta:
        model = Copy
        fields = ["id", "book", "hall", "inventory_number", "acquired_date", "written_off_date"]
        read_only_fields = ["written_off_date"]


class ReaderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reader
        fields = [
            "id", "last_name", "first_name", "patronymic", "passport", "birth_date",
            "address", "phone", "education", "has_degree",
        ]


class RegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Registration
        fields = ["id", "reader", "hall", "card_number", "date_start", "date_end"]


class IssueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Issue
        fields = ["id", "reader", "copy", "issue_date", "return_date"]
        read_only_fields = ["return_date"]

    def validate_copy(self, copy):
        if copy.written_off_date is not None:
            raise serializers.ValidationError("Экземпляр списан.")
        if copy.issues.filter(return_date=None).exists():
            raise serializers.ValidationError("Экземпляр уже на руках.")
        return copy

    def validate_reader(self, reader):
        if not reader.registrations.filter(date_end=None).exists():
            raise serializers.ValidationError("Читатель не записан в библиотеку.")
        return reader


# сериализаторы с вложенными объектами
class BookDetailSerializer(BookSerializer):
    authors = AuthorSerializer(many=True)
    copies = CopySerializer(many=True)

    class Meta(BookSerializer.Meta):
        fields = BookSerializer.Meta.fields + ["copies"]


class ReaderDetailSerializer(ReaderSerializer):
    registrations = RegistrationSerializer(many=True)
    issues = IssueSerializer(many=True)

    class Meta(ReaderSerializer.Meta):
        fields = ReaderSerializer.Meta.fields + ["registrations", "issues"]


class CopyDetailSerializer(CopySerializer):
    book = BookSerializer()
    hall = HallSerializer()


class IssueDetailSerializer(IssueSerializer):
    reader = ReaderSerializer()
    copy = CopyDetailSerializer()


# входные данные операций и отчётов
class RegisterSerializer(serializers.Serializer):
    hall = serializers.PrimaryKeyRelatedField(queryset=Hall.objects.all())
    card_number = serializers.CharField(max_length=20)


class MonthSerializer(serializers.Serializer):
    year = serializers.IntegerField(min_value=1900, max_value=2100)
    month = serializers.IntegerField(min_value=1, max_value=12)
```

### Представления

CRUD построен на `ModelViewSet`. Общий класс `LibraryViewSet` выбирает вложенный сериализатор и
обрабатывает запрет удаления. Операции добавлены методами с декоратором `@action`.

`library/views.py`

```python
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, ProtectedError
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from .models import Author, Book, Copy, Hall, Issue, Reader, Registration
from .serializers import (
    AuthorSerializer, BookDetailSerializer, BookSerializer, CopyDetailSerializer, CopySerializer,
    HallSerializer, IssueDetailSerializer, IssueSerializer, ReaderDetailSerializer, ReaderSerializer,
    RegisterSerializer, RegistrationSerializer,
)


# общий CRUD: вложенный сериализатор для просмотра одного объекта и понятная ошибка при удалении
class LibraryViewSet(ModelViewSet):
    detail_serializer_class = None

    def get_serializer_class(self):
        if self.action == "retrieve" and self.detail_serializer_class is not None:
            return self.detail_serializer_class
        return self.serializer_class

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Нельзя удалить: на объект ссылаются другие записи."},
                status=status.HTTP_409_CONFLICT,
            )


class AuthorViewSet(LibraryViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer


class HallViewSet(LibraryViewSet):
    queryset = Hall.objects.all()
    serializer_class = HallSerializer


class BookViewSet(LibraryViewSet):
    queryset = Book.objects.prefetch_related("authors")
    serializer_class = BookSerializer
    detail_serializer_class = BookDetailSerializer

    # сколько экземпляров книги есть в каждом зале
    @action(detail=True)
    def halls(self, request, pk=None):
        book = self.get_object()
        halls = (
            Hall.objects
            .filter(copies__book=book, copies__written_off_date=None)
            .annotate(copies_count=Count("copies"))
        )

        result = []
        for hall in halls:
            result.append({"hall": hall.name, "copies": hall.copies_count})
        return Response(result)


class CopyViewSet(LibraryViewSet):
    queryset = Copy.objects.all()
    serializer_class = CopySerializer
    detail_serializer_class = CopyDetailSerializer

    @action(detail=True, methods=["post"])
    def write_off(self, request, pk=None):
        copy = self.get_object()
        if copy.written_off_date is not None:
            raise ValidationError({"detail": "Экземпляр уже списан."})
        if copy.issues.filter(return_date=None).exists():
            raise ValidationError({"detail": "Экземпляр на руках, сначала закройте выдачу."})

        copy.written_off_date = timezone.localdate()
        copy.save()
        return Response(CopySerializer(copy).data)


class ReaderViewSet(LibraryViewSet):
    queryset = Reader.objects.all()
    serializer_class = ReaderSerializer
    detail_serializer_class = ReaderDetailSerializer

    # запись в зал, переход в другой зал и перерегистрация: старая запись закрывается, создаётся новая
    @action(detail=True, methods=["post"], serializer_class=RegisterSerializer)
    def register(self, request, pk=None):
        reader = self.get_object()
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        hall = serializer.validated_data["hall"]
        card_number = serializer.validated_data["card_number"]

        same_card = Registration.objects.filter(card_number=card_number, date_end=None)
        if same_card.exclude(reader=reader).exists():
            raise ValidationError({"card_number": ["Билет с таким номером уже выдан другому читателю."]})

        with transaction.atomic():
            reader.registrations.filter(date_end=None).update(date_end=timezone.localdate())
            registration = Registration.objects.create(reader=reader, hall=hall, card_number=card_number)

        return Response(RegistrationSerializer(registration).data, status=status.HTTP_201_CREATED)

    # читатель выбывает из библиотеки
    @action(detail=True, methods=["post"])
    def leave(self, request, pk=None):
        reader = self.get_object()
        registration = reader.registrations.filter(date_end=None).first()
        if registration is None:
            raise ValidationError({"detail": "Читатель не записан в библиотеку."})
        if reader.issues.filter(return_date=None).exists():
            raise ValidationError({"detail": "Читатель не вернул книги."})

        registration.date_end = timezone.localdate()
        registration.save()
        return Response(RegistrationSerializer(registration).data)

    # исключить всех, кто записался больше года назад и не прошёл перерегистрацию
    @action(detail=False, methods=["post"])
    def exclude_expired(self, request):
        today = timezone.localdate()
        year_ago = today - timedelta(days=365)
        count = Registration.objects.filter(date_end=None, date_start__lt=year_ago).update(date_end=today)
        return Response({"excluded": count})


# история записей только для чтения, меняется через операции читателя
class RegistrationViewSet(ReadOnlyModelViewSet):
    queryset = Registration.objects.all()
    serializer_class = RegistrationSerializer


class IssueViewSet(LibraryViewSet):
    queryset = Issue.objects.all()
    serializer_class = IssueSerializer
    detail_serializer_class = IssueDetailSerializer
    # выдачу нельзя переписать, можно только вернуть книгу
    http_method_names = ["get", "post", "delete", "head", "options"]

    @action(detail=True, methods=["post"])
    def return_book(self, request, pk=None):
        issue = self.get_object()
        if issue.return_date is not None:
            raise ValidationError({"detail": "Книга уже возвращена."})

        issue.return_date = timezone.localdate()
        issue.save()
        return Response(IssueSerializer(issue).data)
```

### Запросы и отчёт за месяц

В запросах 4 и 5 учитываются только читатели с действующей записью. В отчёте книги считаются
экземплярами, день выбытия или списания уже не учитывается, а текущий месяц выводится по сегодняшний
день. Переход в другой зал считается новой записью в зал, но не в библиотеку, перерегистрация в том же
зале не считается.

Схема хранит только текущий зал экземпляра, поэтому после перевода книги отчёт за прошлые дни
показывает её в новом зале.

`library/reports.py`

```python
import calendar
from datetime import date, timedelta

from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Book, Hall, Issue, Reader, Registration
from .serializers import IssueDetailSerializer, MonthSerializer


# книги, которые сейчас на руках, вместе с читателем и экземпляром
def active_issues():
    return Issue.objects.filter(return_date=None).select_related("reader", "copy__book", "copy__hall")


# 1. Какие книги закреплены за заданным читателем?
class ReaderBooksView(APIView):
    def get(self, request, reader_id):
        reader = get_object_or_404(Reader, pk=reader_id)

        books = []
        for issue in active_issues().filter(reader=reader):
            books.append({
                "title": issue.copy.book.title,
                "cipher": issue.copy.book.cipher,
                "inventory_number": issue.copy.inventory_number,
                "issue_date": issue.issue_date,
            })
        return Response({"reader": str(reader), "books": books})


# 2. Кто из читателей взял книгу более месяца назад?
class LongIssuesView(APIView):
    def get(self, request):
        month_ago = timezone.localdate() - timedelta(days=30)
        issues = active_issues().filter(issue_date__lt=month_ago)
        return Response(IssueDetailSerializer(issues, many=True).data)


# 3. За кем закреплены книги, количество экземпляров которых не превышает двух?
class RareBooksView(APIView):
    def get(self, request):
        copies_count = Count("copies", filter=Q(copies__written_off_date=None))
        rare_books = Book.objects.annotate(copies_count=copies_count).filter(copies_count__lte=2)

        result = []
        for book in rare_books:
            for issue in active_issues().filter(copy__book=book):
                result.append({
                    "book": book.title,
                    "copies_count": book.copies_count,
                    "reader": str(issue.reader),
                    "issue_date": issue.issue_date,
                })
        return Response(result)


# 4. Сколько в библиотеке читателей младше 20 лет?
class YoungReadersView(APIView):
    def get(self, request):
        count = 0
        for registration in Registration.objects.filter(date_end=None).select_related("reader"):
            if registration.reader.age() < 20:
                count += 1
        return Response({"count": count})


# 5. Какой процент читателей имеет начальное, среднее, высшее образование и учёную степень?
class EducationView(APIView):
    def get(self, request):
        registrations = Registration.objects.filter(date_end=None)
        counts = registrations.aggregate(
            total=Count("id"),
            primary=Count("id", filter=Q(reader__education="primary")),
            secondary=Count("id", filter=Q(reader__education="secondary")),
            higher=Count("id", filter=Q(reader__education="higher")),
            degree=Count("id", filter=Q(reader__has_degree=True)),
        )

        result = {"total": counts["total"]}
        for name in ["primary", "secondary", "higher", "degree"]:
            percent = 0
            if counts["total"] > 0:
                percent = round(counts[name] * 100 / counts["total"], 1)
            result[name] = percent
        return Response(result)


# сколько периодов (начало, конец) захватывают этот день; день окончания уже не считается
def count_on_day(periods, day):
    count = 0
    for start, end in periods:
        if start <= day and (end is None or end > day):
            count += 1
    return count


# книги и читатели на каждый день месяца по залам и в целом
def daily_statistics(halls, year, month):
    copies = {}
    readers = {}
    for hall in halls:
        copies[hall.id] = list(hall.copies.values_list("acquired_date", "written_off_date"))
        readers[hall.id] = list(hall.registrations.values_list("date_start", "date_end"))

    days = []
    last_day = calendar.monthrange(year, month)[1]
    for number in range(1, last_day + 1):
        day = date(year, month, number)
        if day > timezone.localdate():
            break

        rows = []
        total_books = 0
        total_readers = 0
        for hall in halls:
            books_count = count_on_day(copies[hall.id], day)
            readers_count = count_on_day(readers[hall.id], day)
            total_books += books_count
            total_readers += readers_count
            rows.append({"hall": hall.name, "books": books_count, "readers": readers_count})

        days.append({"date": day, "halls": rows, "total": {"books": total_books, "readers": total_readers}})
    return days


# сколько читателей записалось за месяц в каждый зал и в библиотеку
def new_readers(halls, year, month):
    hall_counts = {}
    for hall in halls:
        hall_counts[hall.id] = 0
    total = 0

    for registration in Registration.objects.filter(date_start__year=year, date_start__month=month):
        # запись, которая закрылась в тот же день: значит, это переход или перерегистрация
        previous = Registration.objects.filter(
            reader=registration.reader, date_end=registration.date_start, id__lt=registration.id
        ).last()

        if previous is None:
            total += 1
        if previous is None or previous.hall_id != registration.hall_id:
            hall_counts[registration.hall_id] += 1

    rows = []
    for hall in halls:
        rows.append({"hall": hall.name, "count": hall_counts[hall.id]})
    return {"halls": rows, "total": total}


class MonthReportView(APIView):
    def get(self, request):
        serializer = MonthSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        year = serializer.validated_data["year"]
        month = serializer.validated_data["month"]

        halls = Hall.objects.all()
        return Response({
            "year": year,
            "month": month,
            "days": daily_statistics(halls, year, month),
            "new_readers": new_readers(halls, year, month),
        })
```

### Маршруты и настройки

`library/urls.py`

```python
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import reports, views

router = DefaultRouter()
router.register("authors", views.AuthorViewSet)
router.register("halls", views.HallViewSet)
router.register("books", views.BookViewSet)
router.register("copies", views.CopyViewSet)
router.register("readers", views.ReaderViewSet)
router.register("registrations", views.RegistrationViewSet)
router.register("issues", views.IssueViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("reports/reader-books/<int:reader_id>/", reports.ReaderBooksView.as_view()),
    path("reports/long-issues/", reports.LongIssuesView.as_view()),
    path("reports/rare-books/", reports.RareBooksView.as_view()),
    path("reports/young-readers/", reports.YoungReadersView.as_view()),
    path("reports/education/", reports.EducationView.as_view()),
    path("reports/month/", reports.MonthReportView.as_view()),
]
```

`library_project/urls.py`

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("library.urls")),
    path("auth/", include("djoser.urls")),
    path("auth/", include("djoser.urls.authtoken")),
    path("api-auth/", include("rest_framework.urls")),
]
```

`library_project/settings.py`

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}
```

Токен нужен клиентам API, сессия — для просмотра API в браузере.

## Примеры запросов

Получение токена:

```text
POST /auth/token/login/
{"username": "librarian", "password": "library12345"}

200 OK
{"auth_token": "<токен>"}
```

Запись читателя в зал:

```text
POST /api/readers/6/register/
{"hall": 2, "card_number": "Б-006"}

201 Created
{"id": 9, "reader": 6, "hall": 2, "card_number": "Б-006", "date_start": "2026-12-25", "date_end": null}
```

Выдача экземпляра, который уже на руках:

```text
POST /api/issues/
{"reader": 6, "copy": 8}

400 Bad Request
{"copy": ["Экземпляр уже на руках."]}
```

Книги с небольшим числом экземпляров:

```text
GET /api/reports/rare-books/

200 OK
[
  {"book": "Механика", "copies_count": 1, "reader": "Соколова Мария Игоревна", "issue_date": "2026-11-05"},
  {"book": "Пикник на обочине", "copies_count": 2, "reader": "Иванов Пётр Сергеевич", "issue_date": "2026-10-12"}
]
```

Образование читателей:

```text
GET /api/reports/education/

200 OK
{"total": 5, "primary": 20.0, "secondary": 40.0, "higher": 40.0, "degree": 20.0}
```

Книга с вложенными авторами (многие ко многим) и экземплярами (один ко многим):

![Книга](img/lab3/book.png)

Выдача с вложенными читателем, экземпляром и книгой:

![Выдача](img/lab3/issue.png)

Отчёт за месяц:

![Отчёт за месяц](img/lab3/month.png)

## Тесты

В `library/tests.py` проверяются доступ по токену, CRUD, операции библиотекаря, все запросы и отчёт
за месяц.

```text
python manage.py test
```

## Запуск

```text
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
createdb -U postgres library
python manage.py migrate
python manage.py loaddata demo
python manage.py runserver
```

Параметры подключения к базе указаны в `settings.py`. Фикстура `demo` добавляет пользователя
`librarian` / `library12345`, залы, книги, читателей и выдачи.

## Вывод

В ходе работы реализован REST API библиотеки на Django REST Framework с базой PostgreSQL: модель данных
с историей записей и выдач, CRUD, операции библиотекаря, вложенные сериализаторы, аналитические запросы
и отчёт за месяц. Регистрация и авторизация по токенам подключены через Djoser.
