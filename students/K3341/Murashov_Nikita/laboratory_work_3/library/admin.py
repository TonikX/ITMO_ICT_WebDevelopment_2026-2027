from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    Book,
    BookCopy,
    BookLoan,
    HallAssignment,
    LibraryMembership,
    ReaderCard,
    ReadingHall,
    StockMovement,
    User,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Библиотека", {"fields": ("middle_name", "phone", "role")}),)
    list_display = ("username", "last_name", "first_name", "role", "is_staff")
    list_filter = ("role", "is_staff")


@admin.register(ReadingHall)
class ReadingHallAdmin(admin.ModelAdmin):
    list_display = ("number", "name", "capacity")


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "year", "section", "cipher")
    search_fields = ("title", "author", "cipher")
    list_filter = ("section", "year")


@admin.register(ReaderCard)
class ReaderCardAdmin(admin.ModelAdmin):
    list_display = ("ticket_number", "user", "education", "has_academic_degree", "birth_date")
    search_fields = ("ticket_number", "passport_number", "user__last_name")
    list_filter = ("education", "has_academic_degree")


@admin.register(LibraryMembership)
class LibraryMembershipAdmin(admin.ModelAdmin):
    list_display = ("reader", "opened_at", "last_renewed_at", "closed_at")


@admin.register(HallAssignment)
class HallAssignmentAdmin(admin.ModelAdmin):
    list_display = ("membership", "hall", "started_at", "ended_at")
    list_filter = ("hall",)


@admin.register(BookCopy)
class BookCopyAdmin(admin.ModelAdmin):
    list_display = ("inventory_number", "book", "created_at")
    search_fields = ("inventory_number", "book__title")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("copy", "from_hall", "to_hall", "moved_at", "note")
    list_filter = ("from_hall", "to_hall")


@admin.register(BookLoan)
class BookLoanAdmin(admin.ModelAdmin):
    list_display = ("copy", "reader", "hall", "issued_at", "closed_at", "close_reason")
    list_filter = ("close_reason", "hall")
