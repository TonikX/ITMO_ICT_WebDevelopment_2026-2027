from decimal import Decimal
from typing import Any, Dict, List, Optional

from django.db import transaction
from rest_framework import serializers

from .models import (
    Author,
    Book,
    BookAuthor,
    BookEditor,
    Contract,
    ContractStatus,
    Customer,
    Employee,
    EmployeeRole,
    FinancialTransaction,
    Order,
    OrderItem,
)


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ("id", "first_name", "last_name", "email")


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ("id", "first_name", "last_name", "email", "role")

    @transaction.atomic
    def update(self: "EmployeeSerializer", instance: Employee, validated_data: Dict[str, Any]) -> Employee:
        """Обновляет сотрудника; Args: запись, поля; Returns: сотрудник."""
        employee = Employee.objects.select_for_update().get(pk=instance.pk)
        role = validated_data.get("role", employee.role)
        if role != employee.role and (employee.contracts.exists() or employee.book_editors.exists()):
            raise serializers.ValidationError(
                {"role": "Нельзя менять роль сотрудника, назначенного на книгу или контракт."},
            )
        return super().update(employee, validated_data)


class ContractSerializer(serializers.ModelSerializer):
    royalty = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0"))

    class Meta:
        model = Contract
        fields = ("id", "manager", "number", "signed_on", "royalty", "status")

    def _check_signatures(
        self: "ContractSerializer", data: Dict[str, Any], instance: Optional[Contract],
    ) -> None:
        manager = data.get("manager", instance.manager if instance else None)
        if manager is not None and not Employee.objects.select_for_update().filter(
            pk=manager.pk, role=EmployeeRole.MANAGER,
        ).exists():
            raise serializers.ValidationError({"manager": "Выберите сотрудника с ролью менеджера."})

        status = data.get("status", instance.status if instance else ContractStatus.DRAFT)
        if status != ContractStatus.SIGNED:
            return

        signed_on = data.get("signed_on", instance.signed_on if instance else None)
        if signed_on is None:
            raise serializers.ValidationError({"signed_on": "Укажите дату подписи менеджера."})

        authors = BookAuthor.objects.filter(book__contract=instance) if instance else BookAuthor.objects.none()
        if not authors.exists() or authors.filter(contract_signed=False).exists():
            raise serializers.ValidationError({"status": "Для подписания нужны книга и подписи всех её авторов."})

    @transaction.atomic
    def create(self: "ContractSerializer", validated_data: Dict[str, Any]) -> Contract:
        """Создаёт контракт; Args: поля; Returns: контракт."""
        self._check_signatures(validated_data, None)
        return super().create(validated_data)

    @transaction.atomic
    def update(self: "ContractSerializer", instance: Contract, validated_data: Dict[str, Any]) -> Contract:
        """Обновляет контракт; Args: запись, поля; Returns: контракт."""
        contract = Contract.objects.select_for_update().get(pk=instance.pk)
        self._check_signatures(validated_data, contract)
        return super().update(contract, validated_data)


class BookAuthorSerializer(serializers.ModelSerializer):
    position = serializers.IntegerField(min_value=1, max_value=2147483647)
    royalty_share = serializers.DecimalField(
        max_digits=5, decimal_places=2, min_value=Decimal("0.01"), max_value=Decimal("100"),
    )

    class Meta:
        model = BookAuthor
        fields = ("author", "position", "royalty_share", "contract_signed")


class BookEditorSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookEditor
        fields = ("editor", "is_responsible")


class BookSerializer(serializers.ModelSerializer):
    authors = BookAuthorSerializer(source="book_authors", many=True, allow_empty=False)
    editors = BookEditorSerializer(source="book_editors", many=True, allow_empty=False)
    pages = serializers.IntegerField(min_value=1, max_value=2147483647)
    price = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0"))

    class Meta:
        model = Book
        fields = (
            "id", "contract", "isbn", "title", "pages", "illustrated", "price", "published_on", "authors", "editors",
        )

    def validate_authors(self: "BookSerializer", authors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Проверяет доли и порядок; Args: авторы; Returns: отсортированный список."""
        if any(not {"author", "position", "royalty_share"}.issubset(author) for author in authors):
            raise serializers.ValidationError("Для каждого автора укажите author, position и royalty_share.")

        ordered = sorted(authors, key=lambda author: author["position"])
        if len({author["author"].pk for author in ordered}) != len(ordered):
            raise serializers.ValidationError("Авторы не должны повторяться.")
        if [author["position"] for author in ordered] != list(range(1, len(ordered) + 1)):
            raise serializers.ValidationError("Порядок должен начинаться с 1 и не иметь пропусков.")
        shares = [author["royalty_share"] for author in ordered]
        if sum(shares) != Decimal("100") or shares != sorted(shares, reverse=True):
            raise serializers.ValidationError("Доли должны в сумме давать 100% и не возрастать по порядку на обложке.")
        return ordered

    def validate_editors(self: "BookSerializer", editors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Проверяет состав редакторов; Args: редакторы; Returns: список."""
        if any("editor" not in editor for editor in editors):
            raise serializers.ValidationError("Для каждого редактора укажите editor.")
        if len({editor["editor"].pk for editor in editors}) != len(editors):
            raise serializers.ValidationError("Редакторы не должны повторяться.")
        if sum(editor.get("is_responsible", False) for editor in editors) != 1:
            raise serializers.ValidationError("Назначьте ровно одного ответственного редактора.")
        return editors

    def _replace_editors(self: "BookSerializer", book: Book, editors: List[Dict[str, Any]]) -> None:
        editor_ids = [entry["editor"].pk for entry in editors]
        employees = list(Employee.objects.select_for_update().filter(pk__in=editor_ids).order_by("pk"))
        if len(employees) != len(editors) or any(employee.role != EmployeeRole.EDITOR for employee in employees):
            raise serializers.ValidationError({"editors": "Выберите сотрудников с ролью редактора."})
        book.book_editors.all().delete()
        BookEditor.objects.bulk_create([BookEditor(book=book, **entry) for entry in editors])

    @transaction.atomic
    def create(self: "BookSerializer", validated_data: Dict[str, Any]) -> Book:
        """Создаёт книгу и её связи; Args: поля; Returns: книга."""
        authors = validated_data.pop("book_authors")
        editors = validated_data.pop("book_editors")
        Contract.objects.select_for_update().get(pk=validated_data["contract"].pk)
        book = super().create(validated_data)
        BookAuthor.objects.bulk_create([BookAuthor(book=book, **entry) for entry in authors])
        self._replace_editors(book, editors)
        return book

    @transaction.atomic
    def update(self: "BookSerializer", instance: Book, validated_data: Dict[str, Any]) -> Book:
        """Обновляет книгу и переданные списки; Args: запись, поля; Returns: книга."""
        book = Book.objects.select_for_update().get(pk=instance.pk)
        contract = Contract.objects.select_for_update().get(pk=book.contract_id)
        authors = validated_data.pop("book_authors", None)
        editors = validated_data.pop("book_editors", None)
        if validated_data.get("contract", contract).pk != contract.pk:
            raise serializers.ValidationError({"contract": "Контракт существующей книги нельзя заменить."})
        if authors is not None:
            if contract.status == ContractStatus.SIGNED:
                current = list(
                    book.book_authors.values_list("author_id", "position", "royalty_share", "contract_signed"),
                )
                proposed = [
                    (entry["author"].pk, entry["position"], entry["royalty_share"], entry.get("contract_signed", False))
                    for entry in authors
                ]
                if current != proposed:
                    raise serializers.ValidationError({"authors": "Нельзя менять авторов подписанного контракта."})
            else:
                book.book_authors.all().delete()
                BookAuthor.objects.bulk_create([BookAuthor(book=book, **entry) for entry in authors])
        if editors is not None:
            self._replace_editors(book, editors)
        return super().update(book, validated_data)


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ("id", "name", "email", "phone")


class OrderItemSerializer(serializers.ModelSerializer):
    quantity = serializers.IntegerField(min_value=1, max_value=2147483647)
    purchase_price = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0"))

    class Meta:
        model = OrderItem
        fields = ("book", "quantity", "purchase_price")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, allow_empty=False)

    class Meta:
        model = Order
        fields = ("id", "customer", "number", "ordered_on", "status", "items")

    def validate_items(self: "OrderSerializer", items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Проверяет позиции заказа; Args: позиции; Returns: список."""
        if any(not {"book", "quantity", "purchase_price"}.issubset(item) for item in items):
            raise serializers.ValidationError("Для каждой позиции укажите book, quantity и purchase_price.")
        if len({item["book"].pk for item in items}) != len(items):
            raise serializers.ValidationError("Книги в заказе не должны повторяться.")
        return items

    @transaction.atomic
    def create(self: "OrderSerializer", validated_data: Dict[str, Any]) -> Order:
        """Создаёт заказ с позициями; Args: поля; Returns: заказ."""
        items = validated_data.pop("items")
        order = super().create(validated_data)
        OrderItem.objects.bulk_create([OrderItem(order=order, **item) for item in items])
        return order

    @transaction.atomic
    def update(self: "OrderSerializer", instance: Order, validated_data: Dict[str, Any]) -> Order:
        """Обновляет заказ и переданные позиции; Args: запись, поля; Returns: заказ."""
        order = Order.objects.select_for_update().get(pk=instance.pk)
        items = validated_data.pop("items", None)
        if items is not None:
            order.items.all().delete()
            OrderItem.objects.bulk_create([OrderItem(order=order, **item) for item in items])
        return super().update(order, validated_data)


class FinancialTransactionSerializer(serializers.ModelSerializer):
    amount = serializers.DecimalField(max_digits=14, decimal_places=2, min_value=Decimal("0.01"))

    class Meta:
        model = FinancialTransaction
        fields = ("id", "contract", "order", "transacted_on", "type", "amount", "description")

    def validate(self: "FinancialTransactionSerializer", attrs: Dict[str, Any]) -> Dict[str, Any]:
        """Проверяет назначение платежа; Args: поля; Returns: поля."""
        instance = self.instance
        contract = attrs.get("contract", instance.contract_id if instance else None)
        order = attrs.get("order", instance.order_id if instance else None)
        if (contract is None) == (order is None):
            raise serializers.ValidationError("Укажите либо контракт, либо заказ.")
        return attrs
