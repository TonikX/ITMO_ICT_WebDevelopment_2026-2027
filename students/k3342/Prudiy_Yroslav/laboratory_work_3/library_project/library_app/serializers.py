from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from . import services
from .models import (
    Author, Book, BookCopy, BookLoan, CopyPlacement, Reader, ReaderPlacement, ReadingHall,
)


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "full_name"]


class ReaderBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reader
        fields = ["id", "ticket_number", "last_name", "first_name", "middle_name"]


class HallSerializer(serializers.ModelSerializer):
    capacity = serializers.IntegerField(min_value=1, max_value=2147483647)

    class Meta:
        model = ReadingHall
        fields = ["id", "hall_number", "name", "capacity"]


class CurrentReaderSerializer(serializers.ModelSerializer):
    reader = ReaderBriefSerializer(read_only=True)

    class Meta:
        model = ReaderPlacement
        fields = ["reader", "started_at"]


class HallDetailSerializer(HallSerializer):
    readers = CurrentReaderSerializer(source="current_readers", many=True, read_only=True)

    class Meta(HallSerializer.Meta):
        fields = HallSerializer.Meta.fields + ["readers"]


class HallInput(serializers.Serializer):
    hall = serializers.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all())


class TicketInput(serializers.Serializer):
    ticket_number = serializers.CharField(max_length=30, required=False)


class WriteOffInput(serializers.Serializer):
    reason = serializers.CharField(max_length=120)


class MonthInput(serializers.Serializer):
    year = serializers.IntegerField(min_value=1, max_value=9998)
    month = serializers.IntegerField(min_value=1, max_value=12)


class WithHallSerializer(serializers.ModelSerializer):
    hall = serializers.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all(), write_only=True)

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            fields["hall"].required = False
        return fields

    def validate(self, attrs):
        if self.instance is not None and "hall" in attrs:
            raise serializers.ValidationError({"hall": "Используйте transfer."})
        return attrs

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if hasattr(instance, "current_placements"):
            periods = instance.current_placements
        else:
            periods = list(instance.placements.filter(ended_at=None))
        data["hall"] = periods[0].hall_id if periods else None
        return data


class ReaderSerializer(WithHallSerializer):
    class Meta:
        model = Reader
        fields = "__all__"
        read_only_fields = ["registered_at", "last_reregistered_at", "excluded_at"]

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Дата рождения в будущем.")
        return value

    def validate_academic_degree(self, value):
        return value or None

    def validate_ticket_number(self, value):
        if self.instance and value != self.instance.ticket_number:
            raise serializers.ValidationError("Меняйте билет через reregister.")
        return value

    def create(self, validated_data):
        return services.register_reader(**validated_data)


class CopySerializer(WithHallSerializer):
    class Meta:
        model = BookCopy
        fields = "__all__"
        read_only_fields = ["acquired_at", "written_off_at", "write_off_reason"]

    def create(self, validated_data):
        return services.acquire_copy(**validated_data)


class BookSerializer(serializers.ModelSerializer):
    authors = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(), many=True, allow_empty=False
    )
    publication_year = serializers.IntegerField(min_value=1, max_value=32767)

    class Meta:
        model = Book
        fields = "__all__"

    def validate_authors(self, authors):
        if len(set(authors)) != len(authors):
            raise serializers.ValidationError("Автор указан дважды.")
        return authors

    @transaction.atomic
    def create(self, validated_data):
        authors = validated_data.pop("authors")
        book = Book.objects.create(**validated_data)
        book.authors.set(authors)
        return book


class BookDetailSerializer(BookSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    copies = CopySerializer(many=True, read_only=True)
    stock_by_hall = serializers.SerializerMethodField()

    def get_stock_by_hall(self, book):
        return [{"hall": hall.pk, "copies": hall.stock} for hall in self.context["stock"]]

    class Meta(BookSerializer.Meta):
        fields = ["id", "title", "publisher", "publication_year", "section", "cipher",
                  "authors", "copies", "stock_by_hall"]


class LoanSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookLoan
        fields = "__all__"
        read_only_fields = ["issued_at", "returned_at", "closed_at", "close_reason"]

    def create(self, validated_data):
        return services.issue(**validated_data)


class LoanCopySerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only=True)

    class Meta:
        model = BookCopy
        fields = ["id", "inventory_number", "book"]


class LoanDetailSerializer(LoanSerializer):
    copy = LoanCopySerializer(read_only=True)
    reader = ReaderBriefSerializer(read_only=True)


class ReaderPlacementSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReaderPlacement
        fields = "__all__"


class CopyPlacementSerializer(serializers.ModelSerializer):
    class Meta:
        model = CopyPlacement
        fields = "__all__"
