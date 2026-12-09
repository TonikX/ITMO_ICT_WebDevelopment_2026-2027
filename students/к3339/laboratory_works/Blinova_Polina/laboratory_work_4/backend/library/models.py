from django.db import models
from django.utils import timezone


class ReadingHall(models.Model):
    hall_number = models.CharField(max_length=20, unique=True, verbose_name='Номер зала')
    name = models.CharField(max_length=120, verbose_name='Название')
    capacity = models.IntegerField(verbose_name='Вместимость')

    class Meta:
        verbose_name = 'Читальный зал'
        verbose_name_plural = 'Читальные залы'

    def __str__(self):
        return f'Зал {self.hall_number} ({self.name})'


class Reader(models.Model):
    EDUCATION_CHOICES = [
        ('primary', 'Начальное'),
        ('secondary', 'Среднее'),
        ('higher', 'Высшее'),
    ]

    hall = models.ForeignKey(
        ReadingHall, on_delete=models.PROTECT,
        related_name='readers', verbose_name='Зал'
    )
    ticket_number = models.CharField(max_length=30, unique=True, verbose_name='Номер билета')
    last_name = models.CharField(max_length=50, verbose_name='Фамилия')
    first_name = models.CharField(max_length=50, verbose_name='Имя')
    middle_name = models.CharField(max_length=50, blank=True, verbose_name='Отчество')
    passport = models.CharField(max_length=20, unique=True, verbose_name='Паспорт')
    birth_date = models.DateField(verbose_name='Дата рождения')
    address = models.CharField(max_length=300, verbose_name='Адрес')
    phone = models.CharField(max_length=30, verbose_name='Телефон')
    education = models.CharField(
        max_length=20, choices=EDUCATION_CHOICES, verbose_name='Образование'
    )
    academic_degree = models.CharField(max_length=100, blank=True, verbose_name='Учёная степень')
    registered_at = models.DateField(auto_now_add=True, verbose_name='Дата записи')
    re_registered_at = models.DateField(null=True, blank=True, verbose_name='Дата перерегистрации')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    deactivated_at = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата исключения из библиотеки'
    )

    class Meta:
        verbose_name = 'Читатель'
        verbose_name_plural = 'Читатели'
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    education__in=[
                        'primary',
                        'secondary',
                        'higher'
                    ]
                ),
                name='valid_reader_education'
            ),
        ]

    def __str__(self):
        return f'{self.last_name} {self.first_name} ({self.ticket_number})'


class Book(models.Model):
    title = models.CharField(max_length=300, verbose_name='Название')
    authors = models.CharField(max_length=300, verbose_name='Авторы')
    publisher = models.CharField(max_length=200, verbose_name='Издательство')
    year = models.IntegerField(verbose_name='Год издания')
    section = models.CharField(max_length=120, verbose_name='Раздел')
    cipher = models.CharField(max_length=50, unique=True, verbose_name='Шифр')

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'

    def __str__(self):
        return f'{self.title} — {self.authors}'


class BookCopy(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name='copies',
        verbose_name='Книга'
    )

    hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        related_name='copies',
        verbose_name='Зал'
    )

    inventory_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Инвентарный номер'
    )

    received_at = models.DateField(
    null=True,
    blank=True,
    verbose_name='Дата поступления'
    )

    written_off_at = models.DateField(
        null=True,
        blank=True,
        verbose_name='Дата списания'
    )

    write_off_reason = models.CharField(
        max_length=300,
        blank=True,
        verbose_name='Причина списания'
    )

    class Meta:
        verbose_name = 'Экземпляр книги'
        verbose_name_plural = 'Экземпляры книг'

    def __str__(self):
        return f'{self.book.title} — {self.inventory_number}'


class BookLoan(models.Model):
    CLOSE_REASON_CHOICES = [
        ('returned', 'Возвращён'),
        ('lost', 'Потерян'),
    ]

    book_copy = models.ForeignKey(
        BookCopy,
        on_delete=models.PROTECT,
        related_name='loans',
        verbose_name='Экземпляр книги'
    )

    reader = models.ForeignKey(
        Reader,
        on_delete=models.PROTECT,
        related_name='loans',
        verbose_name='Читатель'
    )

    hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        related_name='loans',
        verbose_name='Зал'
    )

    issued_at = models.DateTimeField(
        verbose_name='Дата выдачи'
    )

    returned_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата возврата'
    )

    closed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='Дата завершения выдачи'
    )

    close_reason = models.CharField(
        max_length=20,
        choices=CLOSE_REASON_CHOICES,
        blank=True,
        verbose_name='Причина завершения выдачи'
    )

    class Meta:
        verbose_name = 'Выдача экземпляра книги'
        verbose_name_plural = 'Выдачи экземпляров книг'

        constraints = [
            models.UniqueConstraint(
                fields=['book_copy'],
                condition=models.Q(
                    closed_at__isnull=True
                ),
                name='unique_active_loan_per_copy'
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(returned_at__isnull=True)
                    | models.Q(
                        returned_at__gte=models.F('issued_at')
                    )
                ),
                name='valid_loan_dates'
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(closed_at__isnull=True)
                    | models.Q(
                        closed_at__gte=models.F('issued_at')
                    )
                ),
                name='valid_loan_close_date'
            ),

            models.CheckConstraint(
                condition=(
                    models.Q(
                        closed_at__isnull=True,
                        returned_at__isnull=True,
                        close_reason=''
                    )
                    | models.Q(
                        closed_at__isnull=False,
                        returned_at__isnull=False,
                        returned_at=models.F('closed_at'),
                        close_reason='returned'
                    )
                    | models.Q(
                        closed_at__isnull=False,
                        returned_at__isnull=True,
                        close_reason='lost'
                    )
                ),
                name='valid_loan_close_state'
            )
        ]

    def __str__(self):
        return (
            f'{self.book_copy.book.title} '
            f'({self.book_copy.inventory_number}) '
            f'→ {self.reader}'
        )


class BookCopyEvent(models.Model):

    EVENT_TYPES = [
        ('initial', 'Начальное состояние'),
        ('received', 'Поступление'),
        ('transferred', 'Перемещение'),
        ('written_off', 'Списание'),
    ]

    book_copy = models.ForeignKey(
        BookCopy,
        on_delete=models.PROTECT,
        related_name='events',
        verbose_name='Экземпляр книги'
    )

    from_hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='outgoing_copy_events',
        verbose_name='Исходный зал'
    )

    to_hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='incoming_copy_events',
        verbose_name='Новый зал'
    )

    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPES,
        verbose_name='Тип события'
    )

    event_date = models.DateTimeField(
        default=timezone.now,
        verbose_name='Дата и время события'
    )

    class Meta:
        verbose_name = 'Событие экземпляра'
        verbose_name_plural = 'События экземпляров'

        ordering = ['event_date', 'id']

        indexes = [
            models.Index(
                fields=['event_date', 'event_type'],
                name='copy_event_date_type_idx'
            )
        ]

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(
                        event_type__in=['initial', 'received'],
                        from_hall__isnull=True,
                        to_hall__isnull=False
                    )
                    | (
                        models.Q(
                            event_type='transferred',
                            from_hall__isnull=False,
                            to_hall__isnull=False
                        )
                        & ~models.Q(
                            from_hall=models.F('to_hall')
                        )
                    )
                    | models.Q(
                        event_type='written_off',
                        from_hall__isnull=False,
                        to_hall__isnull=True
                    )
                ),
                name='valid_copy_event_halls'
            )
        ]

    def __str__(self):
        return (
            f'{self.book_copy.inventory_number}: '
            f'{self.get_event_type_display()}'
        )


class ReaderEvent(models.Model):

    EVENT_TYPES = [
        ('initial', 'Начальное состояние'),
        ('registered', 'Регистрация'),
        ('transferred', 'Перевод в другой зал'),
        ('reregistered', 'Перерегистрация'),
        ('deactivated', 'Исключение из библиотеки'),
    ]

    reader = models.ForeignKey(
        Reader,
        on_delete=models.PROTECT,
        related_name='events',
        verbose_name='Читатель'
    )

    from_hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='outgoing_reader_events',
        verbose_name='Исходный зал'
    )

    to_hall = models.ForeignKey(
        ReadingHall,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='incoming_reader_events',
        verbose_name='Новый зал'
    )

    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPES,
        verbose_name='Тип события'
    )

    event_date = models.DateTimeField(
        default=timezone.now,
        verbose_name='Дата и время события'
    )

    class Meta:
        verbose_name = 'Событие читателя'
        verbose_name_plural = 'События читателей'

        ordering = ['event_date', 'id']

        indexes = [
            models.Index(
                fields=['event_date', 'event_type'],
                name='reader_event_date_type_idx'
            )
        ]

        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(
                        event_type__in=['initial', 'registered'],
                        from_hall__isnull=True,
                        to_hall__isnull=False
                    )
                    | (
                        models.Q(
                            event_type='transferred',
                            from_hall__isnull=False,
                            to_hall__isnull=False
                        )
                        & ~models.Q(
                            from_hall=models.F('to_hall')
                        )
                    )
                    | models.Q(
                        event_type='reregistered',
                        from_hall__isnull=False,
                        to_hall__isnull=False,
                        from_hall=models.F('to_hall')
                    )
                    | models.Q(
                        event_type='deactivated',
                        from_hall__isnull=False,
                        to_hall__isnull=True
                    )
                ),
                name='valid_reader_event_halls'
            )
        ]

    def __str__(self):
        return (
            f'{self.reader.ticket_number}: '
            f'{self.get_event_type_display()}'
        )
