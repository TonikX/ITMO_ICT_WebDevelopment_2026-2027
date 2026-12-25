from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator


class Employee(models.Model):
    """Сотрудник типографии"""
    ROLE_CHOICES = [
        ('MANAGER', 'Менеджер'),
        ('EDITOR', 'Редактор'),
        ('OTHER', 'Другое'),
    ]
    
    # Связь 1-к-1 со встроенной моделью User
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee_profile', verbose_name='Пользователь')
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, verbose_name='Должность')

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.get_role_display()})"


class Author(models.Model):
    """Автор книги"""
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    bio = models.TextField(blank=True, null=True, verbose_name='Биография')

    class Meta:
        verbose_name = 'Автор'
        verbose_name_plural = 'Авторы'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Genre(models.Model):
    """Жанр книги"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название')
    description = models.TextField(blank=True, null=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'

    def __str__(self):
        return self.name


class Contract(models.Model):
    """Контракт на издание"""
    manager = models.ForeignKey(
        Employee, 
        on_delete=models.PROTECT, 
        related_name='contracts', 
        verbose_name='Менеджер',
        limit_choices_to={'role': 'MANAGER'} # В админке покажет только менеджеров
    )
    sign_date = models.DateField(verbose_name='Дата подписания')
    
    # M2M связь с авторами через промежуточную таблицу ContractAuthor
    authors = models.ManyToManyField(
        Author, 
        through='ContractAuthor', 
        related_name='contracts', 
        verbose_name='Авторы'
    )

    class Meta:
        verbose_name = 'Контракт'
        verbose_name_plural = 'Контракты'

    def __str__(self):
        return f"Контракт #{self.id} от {self.sign_date}"


class Book(models.Model):
    """Книга"""
    title = models.CharField(max_length=255, verbose_name='Название')
    page_count = models.IntegerField(verbose_name='Количество страниц')
    has_illustrations = models.BooleanField(default=False, verbose_name='Есть иллюстрации')
    publication_date = models.DateField(verbose_name='Дата выпуска') # <-- ДОБАВЛЕНО ПО ТРЕБОВАНИЮ
    
    genre = models.ForeignKey(Genre, on_delete=models.PROTECT, related_name='books', verbose_name='Жанр')
    
    # Связь 1-к-1 с контрактом (так как книга издается строго в рамках одного контракта)
    contract = models.OneToOneField(
        Contract, 
        on_delete=models.CASCADE, 
        related_name='book', 
        verbose_name='Контракт'
    )
    
    # M2M связь с редакторами через промежуточную таблицу BookEditor
    editors = models.ManyToManyField(
        Employee, 
        through='BookEditor', 
        related_name='edited_books', 
        verbose_name='Редакторы'
    )

    class Meta:
        verbose_name = 'Книга'
        verbose_name_plural = 'Книги'

    def __str__(self):
        return self.title


class ContractAuthor(models.Model):
    """Промежуточная модель: Авторы контракта (с доп. атрибутами)"""
    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='contract_authors')
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='contract_authors')
    cover_order = models.IntegerField(verbose_name='Порядок на обложке')
    royalty_percent = models.DecimalField(max_digits=5, decimal_places=2, verbose_name='Процент гонорара')

    class Meta:
        verbose_name = 'Автор в контракте'
        verbose_name_plural = 'Авторы в контрактах'
        # Уникальность пары контракт-автор
        unique_together = ('contract', 'author') 

    def __str__(self):
        return f"{self.author} в Контракте #{self.contract.id}"


class BookEditor(models.Model):
    """Промежуточная модель: Редакторы книги"""
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='book_editors')
    editor = models.ForeignKey(
        Employee, 
        on_delete=models.PROTECT, 
        related_name='editor_assignments',
        limit_choices_to={'role': 'EDITOR'}
    )
    is_responsible = models.BooleanField(default=False, verbose_name='Ответственный редактор')

    class Meta:
        verbose_name = 'Редактор книги'
        verbose_name_plural = 'Редакторы книг'
        unique_together = ('book', 'editor')

    def __str__(self):
        return f"{self.editor} для книги '{self.book.title}'"


class Customer(models.Model):
    """Заказчик"""
    name = models.CharField(max_length=200, verbose_name='Имя / Название')
    email = models.EmailField(verbose_name='Email')
    phone = models.CharField(max_length=20, verbose_name='Телефон')

    class Meta:
        verbose_name = 'Заказчик'
        verbose_name_plural = 'Заказчики'

    def __str__(self):
        return self.name


class Order(models.Model):
    """Заказ на покупку"""
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name='orders', verbose_name='Заказчик')
    order_date = models.DateField(verbose_name='Дата заказа')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Общая сумма')

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'

    def __str__(self):
        return f"Заказ #{self.id}"


class OrderItem(models.Model):
    """Позиция заказа"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='Заказ')
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name='order_items', verbose_name='Книга')
    quantity = models.IntegerField(validators=[MinValueValidator(1)], verbose_name='Количество')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена за единицу')

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказов'

    def __str__(self):
        return f"{self.quantity} x {self.book.title}"


class Transaction(models.Model):
    """Финансовая транзакция"""
    TYPE_CHOICES = [
        ('INCOME', 'Доход'),
        ('EXPENSE', 'Расход'),
    ]
    
    # Связи могут быть пустыми (Null), поэтому null=True, blank=True
    contract = models.ForeignKey(
        Contract, 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name='transactions', 
        verbose_name='Контракт (для расхода)'
    )
    order = models.ForeignKey(
        Order, 
        on_delete=models.SET_NULL, 
        null=True, blank=True, 
        related_name='transactions', 
        verbose_name='Заказ (для дохода)'
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Сумма')
    date = models.DateField(verbose_name='Дата')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES, verbose_name='Тип')

    class Meta:
        verbose_name = 'Транзакция'
        verbose_name_plural = 'Транзакции'

    def __str__(self):
        return f"{self.get_type_display()}: {self.amount} ({self.date})"