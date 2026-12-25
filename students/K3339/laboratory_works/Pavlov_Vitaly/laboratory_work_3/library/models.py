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
