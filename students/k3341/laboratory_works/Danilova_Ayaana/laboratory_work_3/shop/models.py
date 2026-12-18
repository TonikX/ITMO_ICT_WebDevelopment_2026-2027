from uuid import uuid4

from django.db import models
from django.contrib.auth.models import AbstractUser


class EmployeeRole(models.TextChoices):
    MANAGER = "manager", "Менеджер"
    EDITOR = "editor", "Редактор"


class ContractStatus(models.TextChoices):
    DRAFT = "draft", "Черновик"
    SIGNED = "signed", "Подписан"
    CANCELLED = "cancelled", "Отменён"


class OrderStatus(models.TextChoices):
    NEW = "new", "Новый"
    PAID = "paid", "Оплачен"
    COMPLETED = "completed", "Выполнен"
    CANCELLED = "cancelled", "Отменён"


class TransactionType(models.TextChoices):
    INCOME = "income", "Приход"
    EXPENSE = "expense", "Расход"


class User(AbstractUser):
    pass


class Author(models.Model):
    id = models.UUIDField("ID", primary_key=True, default=uuid4, editable=False)
    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    email = models.EmailField("Email", unique=True)

    class Meta:
        db_table = "authors"
        verbose_name = "автор"
        verbose_name_plural = "авторы"

    def __str__(self: "Author") -> str:
        return f"{self.first_name} {self.last_name}"


class Employee(models.Model):
    id = models.UUIDField("ID", primary_key=True, default=uuid4, editable=False)
    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    email = models.EmailField("Email", unique=True)
    role = models.CharField("Роль", max_length=10, choices=EmployeeRole.choices)

    class Meta:
        db_table = "employees"
        verbose_name = "сотрудник"
        verbose_name_plural = "сотрудники"

    def __str__(self: "Employee") -> str:
        return f"{self.first_name} {self.last_name}"


class Contract(models.Model):
    id = models.UUIDField("ID", primary_key=True, default=uuid4, editable=False)
    manager = models.ForeignKey(
        Employee, models.PROTECT, verbose_name="Менеджер", related_name="contracts",
        limit_choices_to={"role": EmployeeRole.MANAGER},
    )
    number = models.CharField("Номер", max_length=50, unique=True)
    signed_on = models.DateField("Дата подписания", null=True, blank=True)
    royalty = models.DecimalField("Сумма гонорара", max_digits=14, decimal_places=2)
    status = models.CharField("Статус", max_length=10, choices=ContractStatus.choices, default=ContractStatus.DRAFT)

    class Meta:
        db_table = "contracts"
        verbose_name = "контракт"
        verbose_name_plural = "контракты"
        constraints = [
            models.CheckConstraint(condition=models.Q(royalty__gte=0), name="contract_royalty_nonnegative"),
            models.CheckConstraint(
                condition=~models.Q(status=ContractStatus.SIGNED) | models.Q(signed_on__isnull=False),
                name="signed_contract_has_date",
            ),
        ]

    def __str__(self: "Contract") -> str:
        return self.number


class Book(models.Model):
    id = models.UUIDField("ID", primary_key=True, default=uuid4, editable=False)
    contract = models.OneToOneField(
        Contract, models.PROTECT, unique=True, verbose_name="Контракт", related_name="book",
    )
    isbn = models.CharField("ISBN", max_length=17, unique=True)
    title = models.CharField("Название", max_length=255)
    pages = models.PositiveIntegerField("Страницы")
    illustrated = models.BooleanField("Иллюстрации", default=False)
    price = models.DecimalField("Цена", max_digits=14, decimal_places=2)
    published_on = models.DateField("Дата публикации", null=True, blank=True)

    class Meta:
        db_table = "books"
        verbose_name = "книга"
        verbose_name_plural = "книги"
        constraints = [
            models.CheckConstraint(condition=models.Q(pages__gt=0), name="book_pages_positive"),
            models.CheckConstraint(condition=models.Q(price__gte=0), name="book_price_nonnegative"),
        ]

    def __str__(self: "Book") -> str:
        return self.title


class BookAuthor(models.Model):
    pk = models.CompositePrimaryKey("book_id", "author_id")
    book = models.ForeignKey(Book, models.CASCADE, verbose_name="Книга", related_name="book_authors")
    author = models.ForeignKey(Author, models.PROTECT, verbose_name="Автор", related_name="book_authors")
    position = models.PositiveIntegerField("Порядок")
    royalty_share = models.DecimalField("Доля гонорара (%)", max_digits=5, decimal_places=2)
    contract_signed = models.BooleanField("Контракт подписан", default=False)

    class Meta:
        db_table = "book_authors"
        verbose_name = "автор книги"
        verbose_name_plural = "авторы книг"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["book", "position"], name="book_author_position_unique"),
            models.CheckConstraint(condition=models.Q(position__gt=0), name="book_author_position_positive"),
            models.CheckConstraint(
                condition=models.Q(royalty_share__gt=0, royalty_share__lte=100),
                name="book_author_share_range",
            ),
        ]

    def __str__(self: "BookAuthor") -> str:
        return f"{self.book} — {self.author}"


class BookEditor(models.Model):
    pk = models.CompositePrimaryKey("book_id", "editor_id")
    book = models.ForeignKey(Book, models.CASCADE, verbose_name="Книга", related_name="book_editors")
    editor = models.ForeignKey(
        Employee, models.PROTECT, verbose_name="Редактор", related_name="book_editors",
        limit_choices_to={"role": EmployeeRole.EDITOR},
    )
    is_responsible = models.BooleanField("Ответственный", default=False)

    class Meta:
        db_table = "book_editors"
        verbose_name = "редактор книги"
        verbose_name_plural = "редакторы книг"
        constraints = [
            models.UniqueConstraint(
                fields=["book"], condition=models.Q(is_responsible=True), name="book_one_responsible_editor",
            ),
        ]

    def __str__(self: "BookEditor") -> str:
        return f"{self.book} — {self.editor}"


class Customer(models.Model):
    id = models.UUIDField("ID", primary_key=True, default=uuid4, editable=False)
    name = models.CharField("Наименование", max_length=255)
    email = models.EmailField("Email", unique=True)
    phone = models.CharField("Телефон", max_length=32)

    class Meta:
        db_table = "customers"
        verbose_name = "заказчик"
        verbose_name_plural = "заказчики"

    def __str__(self: "Customer") -> str:
        return self.name


class Order(models.Model):
    id = models.UUIDField("ID", primary_key=True, default=uuid4, editable=False)
    customer = models.ForeignKey(Customer, models.PROTECT, verbose_name="Заказчик", related_name="orders")
    number = models.CharField("Номер", max_length=50, unique=True)
    ordered_on = models.DateField("Дата заказа")
    status = models.CharField("Статус", max_length=10, choices=OrderStatus.choices, default=OrderStatus.NEW)

    class Meta:
        db_table = "orders"
        verbose_name = "заказ"
        verbose_name_plural = "заказы"

    def __str__(self: "Order") -> str:
        return self.number


class OrderItem(models.Model):
    pk = models.CompositePrimaryKey("book_id", "order_id")
    book = models.ForeignKey(Book, models.PROTECT, verbose_name="Книга", related_name="order_items")
    order = models.ForeignKey(Order, models.CASCADE, verbose_name="Заказ", related_name="items")
    quantity = models.PositiveIntegerField("Количество")
    purchase_price = models.DecimalField("Цена покупки", max_digits=14, decimal_places=2)

    class Meta:
        db_table = "order_items"
        verbose_name = "позиция заказа"
        verbose_name_plural = "позиции заказов"
        constraints = [
            models.CheckConstraint(condition=models.Q(quantity__gt=0), name="order_item_quantity_positive"),
            models.CheckConstraint(condition=models.Q(purchase_price__gte=0), name="order_item_price_nonnegative"),
        ]

    def __str__(self: "OrderItem") -> str:
        return f"{self.order} — {self.book}"


class FinancialTransaction(models.Model):
    id = models.UUIDField("ID", primary_key=True, default=uuid4, editable=False)
    contract = models.ForeignKey(
        Contract, models.PROTECT, null=True, blank=True, verbose_name="Контракт", related_name="transactions",
    )
    order = models.ForeignKey(
        Order, models.PROTECT, null=True, blank=True, verbose_name="Заказ", related_name="transactions",
    )
    transacted_on = models.DateField("Дата транзакции")
    type = models.CharField("Тип", max_length=10, choices=TransactionType.choices)
    amount = models.DecimalField("Сумма", max_digits=14, decimal_places=2)
    description = models.TextField("Описание", blank=True)

    class Meta:
        db_table = "financial_transactions"
        verbose_name = "финансовая транзакция"
        verbose_name_plural = "финансовые транзакции"
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(contract__isnull=False, order__isnull=True)
                    | models.Q(contract__isnull=True, order__isnull=False)
                ),
                name="transaction_exactly_one_parent",
            ),
            models.CheckConstraint(condition=models.Q(amount__gt=0), name="transaction_amount_positive"),
        ]

    def __str__(self: "FinancialTransaction") -> str:
        return f"{self.get_type_display()}: {self.amount}"
