from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Employee, Author, Genre, Contract, Book,
    ContractAuthor, BookEditor, Customer, Order,
    OrderItem, Transaction
)


# 1. Базовые сериализаторы

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']


class EmployeeSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='user',
        write_only=True
    )

    class Meta:
        model = Employee
        fields = ['id', 'user', 'user_id', 'first_name', 'last_name', 'role']


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ['id', 'first_name', 'last_name', 'bio']


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name', 'description']


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = ['id', 'name', 'email', 'phone']


# 2. Сложные сериализаторы (Contract, Book, Order)

class ContractSerializer(serializers.ModelSerializer):
    manager = EmployeeSerializer(read_only=True)
    manager_id = serializers.PrimaryKeyRelatedField(
        queryset=Employee.objects.all(),
        source='manager',
        write_only=True
    )
    contract_authors = serializers.SerializerMethodField()

    class Meta:
        model = Contract
        fields = ['id', 'manager', 'manager_id', 'sign_date', 'contract_authors']

    def get_contract_authors(self, obj):
        return ContractAuthorSerializer(obj.contract_authors.all(), many=True).data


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


# 3. Промежуточные сериализаторы (M2M через through)

class ContractAuthorSerializer(serializers.ModelSerializer):
    """Промежуточная модель: Автор в контракте"""
    contract_id = serializers.PrimaryKeyRelatedField(
        queryset=Contract.objects.all(),
        source='contract',
        write_only=True
    )
    author = AuthorSerializer(read_only=True)
    author_id = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(),
        source='author',
        write_only=True
    )

    class Meta:
        model = ContractAuthor
        fields = [
            'id', 'contract_id',
            'author', 'author_id',
            'cover_order', 'royalty_percent'
        ]


class BookEditorSerializer(serializers.ModelSerializer):
    """Промежуточная модель: Редактор книги"""
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(),
        source='book',
        write_only=True
    )
    editor = EmployeeSerializer(read_only=True)
    editor_id = serializers.PrimaryKeyRelatedField(
        queryset=Employee.objects.all(),
        source='editor',
        write_only=True
    )

    class Meta:
        model = BookEditor
        fields = [
            'id', 'book_id',
            'editor', 'editor_id',
            'is_responsible'
        ]


class OrderItemSerializer(serializers.ModelSerializer):
    """Позиция заказа с вложенной книгой"""
    order_id = serializers.PrimaryKeyRelatedField(
        queryset=Order.objects.all(),
        source='order',
        write_only=True
    )
    book = BookSerializer(read_only=True)
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(),
        source='book',
        write_only=True
    )

    class Meta:
        model = OrderItem
        fields = ['id', 'order_id', 'book', 'book_id', 'quantity', 'price']


# 4. Транзакции

class TransactionSerializer(serializers.ModelSerializer):
    contract = ContractSerializer(read_only=True)
    contract_id = serializers.PrimaryKeyRelatedField(
        queryset=Contract.objects.all(),
        source='contract',
        write_only=True,
        required=False,
        allow_null=True
    )
    order = OrderSerializer(read_only=True)
    order_id = serializers.PrimaryKeyRelatedField(
        queryset=Order.objects.all(),
        source='order',
        write_only=True,
        required=False,
        allow_null=True
    )

    class Meta:
        model = Transaction
        fields = [
            'id', 'contract', 'contract_id', 'order', 'order_id',
            'amount', 'date', 'type'
        ]