from django.contrib import admin
from .models import (
    Employee, Author, Genre, Contract, Book,
    ContractAuthor, BookEditor, Customer, Order,
    OrderItem, Transaction
)


class ContractAuthorInline(admin.TabularInline):
    """Авторы контракта — редактируются прямо на странице контракта"""
    model = ContractAuthor
    extra = 1  # Количество пустых строк для добавления
    autocomplete_fields = ['author']


class BookEditorInline(admin.TabularInline):
    """Редакторы книги — редактируются прямо на странице книги"""
    model = BookEditor
    extra = 1
    autocomplete_fields = ['editor']


class OrderItemInline(admin.TabularInline):
    """Позиции заказа — редактируются прямо на странице заказа"""
    model = OrderItem
    extra = 1
    autocomplete_fields = ['book']
    

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['id', 'first_name', 'last_name', 'role', 'user']
    list_filter = ['role']
    search_fields = ['first_name', 'last_name', 'user__username']
    autocomplete_fields = ['user']


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['id', 'first_name', 'last_name', 'bio']
    search_fields = ['first_name', 'last_name']


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'description']
    search_fields = ['name']


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ['id', 'manager', 'sign_date', 'authors_count']
    list_filter = ['sign_date', 'manager']
    search_fields = ['manager__first_name', 'manager__last_name']
    autocomplete_fields = ['manager']
    inlines = [ContractAuthorInline]  # Вложенное редактирование авторов
    
    def authors_count(self, obj):
        """Количество авторов в контракте"""
        return obj.contract_authors.count()
    authors_count.short_description = 'Кол-во авторов'


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'genre', 'page_count', 'has_illustrations', 
                    'publication_date', 'editors_count']
    list_filter = ['genre', 'has_illustrations', 'publication_date']
    search_fields = ['title']
    autocomplete_fields = ['genre', 'contract']
    inlines = [BookEditorInline]  # Вложенное редактирование редакторов
    
    def editors_count(self, obj):
        """Количество редакторов книги"""
        return obj.book_editors.count()
    editors_count.short_description = 'Кол-во редакторов'


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'email', 'phone']
    search_fields = ['name', 'email']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'order_date', 'total_amount', 'items_count']
    list_filter = ['order_date', 'customer']
    search_fields = ['customer__name']
    autocomplete_fields = ['customer']
    inlines = [OrderItemInline]  # Вложенное редактирование позиций
    
    def items_count(self, obj):
        """Количество позиций в заказе"""
        return obj.items.count()
    items_count.short_description = 'Кол-во позиций'


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'book', 'quantity', 'price']
    list_filter = ['order']
    autocomplete_fields = ['order', 'book']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'type', 'amount', 'date', 'contract', 'order']
    list_filter = ['type', 'date']
    search_fields = ['contract__id', 'order__id']
    autocomplete_fields = ['contract', 'order']


# Промежуточные модели регистрируем отдельно
@admin.register(ContractAuthor)
class ContractAuthorAdmin(admin.ModelAdmin):
    list_display = ['id', 'contract', 'author', 'cover_order', 'royalty_percent']
    list_filter = ['contract']
    autocomplete_fields = ['contract', 'author']


@admin.register(BookEditor)
class BookEditorAdmin(admin.ModelAdmin):
    list_display = ['id', 'book', 'editor', 'is_responsible']
    list_filter = ['is_responsible', 'book']
    autocomplete_fields = ['book', 'editor']