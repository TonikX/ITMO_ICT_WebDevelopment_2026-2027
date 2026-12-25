"""Сериализаторы DRF и Djoser: модели библиотеки, вложенные представления и входные DTO операций."""
from django.contrib.auth import get_user_model
from djoser.serializers import UserCreateSerializer as BaseUserCreateSerializer
from djoser.serializers import UserSerializer as BaseUserSerializer
from rest_framework import serializers

from . import services
from .models import (
    Book,
    BookCopy,
    BookLoan,
    HallAssignment,
    LibraryMembership,
    ReaderCard,
    ReadingHall,
    StockMovement,
)

User = get_user_model()


# ---------------------------------------------------------------------------
# Djoser / Пользователи
# ---------------------------------------------------------------------------

class UserRegistrationSerializer(BaseUserCreateSerializer):
    """Регистрация нового пользователя через Djoser (роль всегда задаётся по умолчанию — reader)."""

    class Meta(BaseUserCreateSerializer.Meta):
        model = User
        fields = ("id", "username", "password", "email", "first_name", "last_name", "middle_name", "phone")


class ReaderCardBriefSerializer(serializers.ModelSerializer):
    current_hall = serializers.SerializerMethodField()
    is_active = serializers.SerializerMethodField()

    class Meta:
        model = ReaderCard
        fields = ("id", "ticket_number", "education", "has_academic_degree", "is_active", "current_hall")

    def get_current_hall(self, obj):
        assignment = services.get_active_hall_assignment(obj)
        if not assignment:
            return None
        return {"id": assignment.hall_id, "number": assignment.hall.number, "name": assignment.hall.name}

    def get_is_active(self, obj) -> bool:
        return services.get_active_membership(obj) is not None


class UserProfileSerializer(BaseUserSerializer):
    """Профиль пользователя (/auth/users/me/): включает краткие сведения о билете; role только для чтения."""

    reader_card = ReaderCardBriefSerializer(read_only=True)
    is_librarian = serializers.BooleanField(read_only=True)

    class Meta(BaseUserSerializer.Meta):
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "middle_name",
            "phone",
            "role",
            "is_librarian",
            "reader_card",
        )
        read_only_fields = ("role", "is_librarian")


# ---------------------------------------------------------------------------
# Читальные залы и книги
# ---------------------------------------------------------------------------

class ReadingHallSerializer(serializers.ModelSerializer):
    current_readers_count = serializers.SerializerMethodField()
    current_copies_count = serializers.SerializerMethodField()

    class Meta:
        model = ReadingHall
        fields = ("id", "number", "name", "capacity", "current_readers_count", "current_copies_count")

    def get_current_readers_count(self, obj) -> int:
        return services.get_hall_current_readers(obj).count()

    def get_current_copies_count(self, obj) -> int:
        return services.active_copies_with_hall().filter(current_hall_id=obj.pk).count()


class BookSerializer(serializers.ModelSerializer):
    total_active_copies = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = ("id", "title", "author", "publisher", "year", "section", "cipher", "total_active_copies")

    def get_total_active_copies(self, obj) -> int:
        return services.active_copies_with_hall().filter(book=obj).count()


class BookHallDistributionItemSerializer(serializers.Serializer):
    hall_id = serializers.IntegerField()
    hall_number = serializers.IntegerField()
    hall_name = serializers.CharField()
    copies_count = serializers.IntegerField()
    available_count = serializers.IntegerField()


class BookWithHallsSerializer(BookSerializer):
    """Вложенный GET M:N: книга + залы, в которых находятся её экземпляры."""

    halls = serializers.SerializerMethodField()

    class Meta(BookSerializer.Meta):
        fields = BookSerializer.Meta.fields + ("halls",)

    def get_halls(self, obj):
        return services.get_book_halls_distribution(obj)


# ---------------------------------------------------------------------------
# Экземпляры книг и движения фонда
# ---------------------------------------------------------------------------

class StockMovementSerializer(serializers.ModelSerializer):
    movement_type = serializers.CharField(read_only=True)
    from_hall_number = serializers.IntegerField(source="from_hall.number", read_only=True, default=None)
    to_hall_number = serializers.IntegerField(source="to_hall.number", read_only=True, default=None)

    class Meta:
        model = StockMovement
        fields = (
            "id",
            "copy",
            "from_hall",
            "from_hall_number",
            "to_hall",
            "to_hall_number",
            "movement_type",
            "moved_at",
            "note",
        )


class BookCopySerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(source="book.title", read_only=True)
    book_cipher = serializers.CharField(source="book.cipher", read_only=True)
    current_hall = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

    class Meta:
        model = BookCopy
        fields = (
            "id",
            "book",
            "book_title",
            "book_cipher",
            "inventory_number",
            "current_hall",
            "status",
            "created_at",
        )

    def get_current_hall(self, obj):
        hall = services.get_copy_current_hall(obj)
        if not hall:
            return None
        return {"id": hall.pk, "number": hall.number, "name": hall.name}

    def get_status(self, obj) -> str:
        return services.get_copy_status(obj)


class ReceiveCopySerializer(serializers.Serializer):
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())
    inventory_number = serializers.CharField(max_length=64)
    hall = serializers.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all())
    note = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class TransferCopySerializer(serializers.Serializer):
    to_hall = serializers.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all())
    note = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


class WriteOffCopySerializer(serializers.Serializer):
    note = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")


# ---------------------------------------------------------------------------
# Читательские билеты, регистрации, закрепления за залами
# ---------------------------------------------------------------------------

class HallAssignmentSerializer(serializers.ModelSerializer):
    hall_number = serializers.IntegerField(source="hall.number", read_only=True)
    hall_name = serializers.CharField(source="hall.name", read_only=True)

    class Meta:
        model = HallAssignment
        fields = ("id", "hall", "hall_number", "hall_name", "started_at", "ended_at")


class LibraryMembershipSerializer(serializers.ModelSerializer):
    is_active = serializers.BooleanField(read_only=True)
    hall_assignments = HallAssignmentSerializer(many=True, read_only=True)

    class Meta:
        model = LibraryMembership
        fields = ("id", "opened_at", "last_renewed_at", "closed_at", "is_active", "hall_assignments")


class ReaderCardSerializer(serializers.ModelSerializer):
    user_full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    is_active = serializers.SerializerMethodField()
    current_hall = serializers.SerializerMethodField()
    memberships = LibraryMembershipSerializer(many=True, read_only=True)

    class Meta:
        model = ReaderCard
        fields = (
            "id",
            "user",
            "username",
            "user_full_name",
            "ticket_number",
            "passport_number",
            "birth_date",
            "address",
            "phone",
            "education",
            "has_academic_degree",
            "is_active",
            "current_hall",
            "memberships",
        )

    def get_is_active(self, obj) -> bool:
        return services.get_active_membership(obj) is not None

    def get_current_hall(self, obj):
        assignment = services.get_active_hall_assignment(obj)
        if not assignment:
            return None
        return {"id": assignment.hall_id, "number": assignment.hall.number, "name": assignment.hall.name}


class ReadingHallWithReadersSerializer(ReadingHallSerializer):
    """Вложенный GET 1:N: читальный зал + список текущих закреплённых читателей."""

    readers = serializers.SerializerMethodField()

    class Meta(ReadingHallSerializer.Meta):
        fields = ReadingHallSerializer.Meta.fields + ("readers",)

    def get_readers(self, obj):
        readers = services.get_hall_current_readers(obj)
        return [
            {
                "id": r.pk,
                "ticket_number": r.ticket_number,
                "full_name": r.user.get_full_name(),
                "education": r.education,
                "has_academic_degree": r.has_academic_degree,
                "birth_date": r.birth_date.isoformat(),
            }
            for r in readers
        ]


class ReaderEnrollSerializer(serializers.Serializer):
    """Входные данные записи читателя: принимает либо существующий user, либо поля для создания нового."""

    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False)
    username = serializers.CharField(max_length=150, required=False)
    password = serializers.CharField(write_only=True, required=False)
    first_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    last_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    middle_name = serializers.CharField(max_length=150, required=False, allow_blank=True, default="")
    ticket_number = serializers.CharField(max_length=50)
    passport_number = serializers.CharField(max_length=50)
    birth_date = serializers.DateField()
    address = serializers.CharField(max_length=300)
    phone = serializers.CharField(max_length=30)
    education = serializers.ChoiceField(choices=ReaderCard.Education.choices)
    has_academic_degree = serializers.BooleanField(default=False)
    hall = serializers.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all())

    def validate(self, attrs):
        if not attrs.get("user") and not attrs.get("username"):
            raise serializers.ValidationError("Укажите существующего user или username для создания нового пользователя.")
        return attrs


class ReaderRenewSerializer(serializers.Serializer):
    new_ticket_number = serializers.CharField(max_length=50, required=False, allow_blank=True, allow_null=True)


class ReaderTransferHallSerializer(serializers.Serializer):
    hall = serializers.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all())


# ---------------------------------------------------------------------------
# Выдачи книг
# ---------------------------------------------------------------------------

class BookLoanSerializer(serializers.ModelSerializer):
    """Сериализатор выдачи с денормализованными полями книги, экземпляра, читателя и зала."""

    book_id = serializers.IntegerField(source="copy.book_id", read_only=True)
    book_title = serializers.CharField(source="copy.book.title", read_only=True)
    book_cipher = serializers.CharField(source="copy.book.cipher", read_only=True)
    inventory_number = serializers.CharField(source="copy.inventory_number", read_only=True)
    ticket_number = serializers.CharField(source="reader.ticket_number", read_only=True)
    reader_name = serializers.CharField(source="reader.user.get_full_name", read_only=True)
    hall_number = serializers.IntegerField(source="hall.number", read_only=True)
    is_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = BookLoan
        fields = (
            "id",
            "copy",
            "inventory_number",
            "book_id",
            "book_title",
            "book_cipher",
            "reader",
            "ticket_number",
            "reader_name",
            "hall",
            "hall_number",
            "issued_at",
            "closed_at",
            "close_reason",
            "is_open",
        )


class IssueLoanSerializer(serializers.Serializer):
    copy = serializers.PrimaryKeyRelatedField(queryset=BookCopy.objects.all())
    reader = serializers.PrimaryKeyRelatedField(queryset=ReaderCard.objects.all())


class MarkLostSerializer(serializers.Serializer):
    note = serializers.CharField(max_length=255, required=False, allow_blank=True, default="")
