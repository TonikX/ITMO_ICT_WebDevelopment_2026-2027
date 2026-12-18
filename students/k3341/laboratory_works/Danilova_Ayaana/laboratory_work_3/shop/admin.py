from typing import Optional

from django.contrib import admin
from django.db.models import Model
from django.http import HttpRequest

from .models import Author, Book, Contract, Customer, Employee, FinancialTransaction, Order


class ShopAdmin(admin.ModelAdmin):
    def has_add_permission(self: "ShopAdmin", request: HttpRequest) -> bool:
        """Отключает создание вне API; Args: запрос; Returns: False."""
        return False

    def has_change_permission(self: "ShopAdmin", request: HttpRequest, obj: Optional[Model] = None) -> bool:
        """Отключает изменения вне API; Args: запрос, запись; Returns: False."""
        return False

    def has_delete_permission(self: "ShopAdmin", request: HttpRequest, obj: Optional[Model] = None) -> bool:
        """Отключает удаление вне API; Args: запрос, запись; Returns: False."""
        return False


@admin.register(Author)
class AuthorAdmin(ShopAdmin):
    list_display = ("first_name", "last_name", "email")


@admin.register(Employee)
class EmployeeAdmin(ShopAdmin):
    list_display = ("first_name", "last_name", "email", "role")


@admin.register(Contract)
class ContractAdmin(ShopAdmin):
    list_display = ("number", "manager", "signed_on", "royalty", "status")


@admin.register(Book)
class BookAdmin(ShopAdmin):
    list_display = ("title", "isbn", "contract", "pages", "illustrated", "price", "published_on")


@admin.register(Customer)
class CustomerAdmin(ShopAdmin):
    list_display = ("name", "email", "phone")


@admin.register(Order)
class OrderAdmin(ShopAdmin):
    list_display = ("number", "customer", "ordered_on", "status")


@admin.register(FinancialTransaction)
class FinancialTransactionAdmin(ShopAdmin):
    list_display = ("transacted_on", "type", "amount", "contract", "order")
