from django.contrib import admin

from .models import (
    ReadingHall,
    Reader,
    Book,
    BookCopy,
    BookLoan,
    BookCopyEvent,
    ReaderEvent,
)


class NoDeleteAdmin(admin.ModelAdmin):

    def has_delete_permission(self, request, obj=None):
        return False


class ReadOnlyAdmin(NoDeleteAdmin):

    actions = None

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

@admin.register(ReadingHall)
class ReadingHallAdmin(NoDeleteAdmin):

    list_display = (
        'id',
        'hall_number',
        'name',
        'capacity',
        'total_copies',
        'active_readers',
    )

    search_fields = (
        'hall_number',
        'name',
    )

    ordering = ('hall_number',)

    @admin.display(description='Экземпляров в фонде')
    def total_copies(self, obj):

        return obj.copies.filter(
            written_off_at__isnull=True
        ).count()

    @admin.display(description='Активных читателей')
    def active_readers(self, obj):

        return obj.readers.filter(
            is_active=True
        ).count()


@admin.register(Reader)
class ReaderAdmin(ReadOnlyAdmin):

    list_display = (
        'id',
        'ticket_number',
        'last_name',
        'first_name',
        'hall',
        'education',
        'registered_at',
        're_registered_at',
        'is_active',
    )

    list_filter = (
        'hall',
        'education',
        'is_active',
        'registered_at',
    )

    search_fields = (
        'ticket_number',
        'last_name',
        'first_name',
        'middle_name',
    )

    list_select_related = ('hall',)

    ordering = (
        'last_name',
        'first_name',
    )


@admin.register(Book)
class BookAdmin(NoDeleteAdmin):

    list_display = (
        'id',
        'title',
        'authors',
        'publisher',
        'year',
        'section',
        'cipher',
        'total_copies',
    )

    list_filter = (
        'section',
        'year',
    )

    search_fields = (
        'title',
        'authors',
        'cipher',
        'publisher',
    )

    ordering = ('title',)

    @admin.display(description='Экземпляров в фонде')
    def total_copies(self, obj):

        return obj.copies.filter(
            written_off_at__isnull=True
        ).count()


@admin.register(BookCopy)
class BookCopyAdmin(ReadOnlyAdmin):

    list_display = (
        'id',
        'inventory_number',
        'book',
        'hall',
        'received_at',
        'written_off_at',
        'copy_status',
    )

    list_filter = (
        'hall',
        'received_at',
        'written_off_at',
    )

    search_fields = (
        'inventory_number',
        'book__title',
        'book__authors',
    )

    list_select_related = (
        'book',
        'hall',
    )

    ordering = ('inventory_number',)

    @admin.display(description='Статус')
    def copy_status(self, obj):

        if obj.written_off_at is not None:
            return 'Списан'

        if obj.loans.filter(
            closed_at__isnull=True
        ).exists():
            return 'Выдан'

        return 'Доступен'

@admin.register(BookLoan)
class BookLoanAdmin(ReadOnlyAdmin):

    list_display = (
        'id',
        'book_copy',
        'reader',
        'hall',
        'issued_at',
        'returned_at',
        'closed_at',
        'loan_status',
    )

    list_filter = (
        'hall',
        'issued_at',
        'close_reason',
    )

    search_fields = (
        'book_copy__inventory_number',
        'book_copy__book__title',
        'reader__last_name',
        'reader__ticket_number',
    )

    list_select_related = (
        'book_copy__book',
        'reader',
        'hall',
    )

    ordering = ('-issued_at',)

    @admin.display(description='Статус')
    def loan_status(self, obj):

        if obj.closed_at is None:
            return 'Активная выдача'

        if obj.close_reason == 'returned':
            return 'Возвращён'

        if obj.close_reason == 'lost':
            return 'Утрачен'

        return 'Завершена'

@admin.register(BookCopyEvent)
class BookCopyEventAdmin(ReadOnlyAdmin):

    list_display = (
        'id',
        'book_copy',
        'event_type',
        'from_hall',
        'to_hall',
        'event_date',
    )

    list_filter = (
        'event_type',
        'event_date',
        'from_hall',
        'to_hall',
    )

    search_fields = (
        'book_copy__inventory_number',
        'book_copy__book__title',
    )

    list_select_related = (
        'book_copy__book',
        'from_hall',
        'to_hall',
    )

    ordering = ('-event_date', '-id')


@admin.register(ReaderEvent)
class ReaderEventAdmin(ReadOnlyAdmin):

    list_display = (
        'id',
        'reader',
        'event_type',
        'from_hall',
        'to_hall',
        'event_date',
    )

    list_filter = (
        'event_type',
        'event_date',
        'from_hall',
        'to_hall',
    )

    search_fields = (
        'reader__ticket_number',
        'reader__last_name',
        'reader__first_name',
    )

    list_select_related = (
        'reader',
        'from_hall',
        'to_hall',
    )

    ordering = ('-event_date', '-id')

admin.site.site_header = 'ИС «Библиотека»'
admin.site.site_title = 'Библиотека'
admin.site.index_title = 'Управление библиотекой'
