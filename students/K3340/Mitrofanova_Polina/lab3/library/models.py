from django.db import models
from django.utils import timezone


class ReadingRoom(models.Model):
    """Читальный зал"""
    number = models.PositiveIntegerField(unique=True, verbose_name="Номер зала")
    name = models.CharField(max_length=150, verbose_name="Название зала")
    capacity = models.PositiveIntegerField(verbose_name="Вместимость (чел.)")

    def __str__(self):
        return f"Зал №{self.number} — {self.name}"

    class Meta:
        verbose_name = "Читальный зал"
        verbose_name_plural = "Читальные залы"


class Book(models.Model):
    """Книга (библиографическая запись)"""
    cipher = models.CharField(max_length=50, unique=True, verbose_name="Шифр книги")
    title = models.CharField(max_length=255, verbose_name="Название книги")
    authors = models.CharField(max_length=255, verbose_name="Автор(ы)")
    publisher = models.CharField(max_length=150, verbose_name="Издательство")
    publication_year = models.PositiveIntegerField(verbose_name="Год издания")
    section = models.CharField(max_length=100, verbose_name="Раздел")
    arrival_date = models.DateField(default=timezone.localdate, verbose_name="Дата поступления в фонд")
    write_off_date = models.DateField(null=True, blank=True, verbose_name="Дата списания")

    def __str__(self):
        return f"[{self.cipher}] {self.title} ({self.authors})"

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"


class BookHallAllocation(models.Model):
    """Распределение экземпляров книги по читальным залам"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="allocations", verbose_name="Книга")
    reading_room = models.ForeignKey(ReadingRoom, on_delete=models.CASCADE, related_name="book_allocations", verbose_name="Читальный зал")
    copies_count = models.PositiveIntegerField(default=0, verbose_name="Число экземпляров в зале")

    class Meta:
        unique_together = ('book', 'reading_room')
        verbose_name = "Экземпляры в зале"
        verbose_name_plural = "Экземпляры по залам"


class Reader(models.Model):
    """Читатель библиотеки"""
    EDUCATION_CHOICES = [
        ('primary', 'Начальное'),
        ('secondary', 'Среднее'),
        ('higher', 'Высшее'),
    ]

    ticket_number = models.CharField(max_length=50, unique=True, verbose_name="Номер читательского билета")
    full_name = models.CharField(max_length=255, verbose_name="ФИО читателя")
    passport_number = models.CharField(max_length=30, unique=True, verbose_name="Номер паспорта")
    birth_date = models.DateField(verbose_name="Дата рождения")
    address = models.TextField(verbose_name="Адрес")
    phone = models.CharField(max_length=25, verbose_name="Номер телефона")
    education = models.CharField(max_length=20, choices=EDUCATION_CHOICES, verbose_name="Образование")
    has_academic_degree = models.BooleanField(default=False, verbose_name="Наличие ученой степени")

    reading_room = models.ForeignKey(
        ReadingRoom, on_delete=models.SET_NULL, null=True, related_name="readers", verbose_name="Закрепленный зал"
    )
    registration_date = models.DateField(default=timezone.localdate, verbose_name="Дата записи в библиотеку")
    reregistration_date = models.DateField(default=timezone.localdate, verbose_name="Дата последней перерегистрации")
    expulsion_date = models.DateField(null=True, blank=True, verbose_name="Дата выписки/исключения")

    def __str__(self):
        return f"{self.ticket_number} — {self.full_name}"

    class Meta:
        verbose_name = "Читатель"
        verbose_name_plural = "Читатели"


class BookLoan(models.Model):
    """Закрепление (выдача) книги за читателем"""
    # Одна выдача связывает книгу, читателя и зал, в котором её оформили.
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="loans", verbose_name="Книга")
    reader = models.ForeignKey(Reader, on_delete=models.CASCADE, related_name="loans", verbose_name="Читатель")
    reading_room = models.ForeignKey(ReadingRoom, on_delete=models.CASCADE, verbose_name="Зал выдачи")
    issue_date = models.DateField(default=timezone.localdate, verbose_name="Дата закрепления за читателем")
    return_date = models.DateField(null=True, blank=True, verbose_name="Дата возврата")

    def __str__(self):
        return f"{self.book.title} -> {self.reader.full_name} ({self.issue_date})"

    class Meta:
        verbose_name = "Выдача книги"
        verbose_name_plural = "Выдачи книг"


class DailyLibrarySnapshot(models.Model):
    """Журнал состояния залов для точного ежемесячного отчета по дням"""
    date = models.DateField(verbose_name="Дата")
    reading_room = models.ForeignKey(ReadingRoom, on_delete=models.CASCADE, verbose_name="Зал")
    books_count = models.PositiveIntegerField(verbose_name="Количество книг в зале")
    readers_count = models.PositiveIntegerField(verbose_name="Количество читателей в зале")

    class Meta:
        unique_together = ('date', 'reading_room')
        verbose_name = "Ежедневный срез по залу"
        verbose_name_plural = "Ежедневные срезы по залам"
