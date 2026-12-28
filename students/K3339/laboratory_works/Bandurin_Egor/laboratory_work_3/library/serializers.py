from collections import Counter
from datetime import date

from django.db import transaction
from django.utils import timezone
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers as s

from . import services
from .models import Author, Book, BookCopy, CopyHallPeriod, Loan, Reader, ReaderHallPeriod, ReadingHall


class HallSerializer(s.ModelSerializer):
    capacity = s.IntegerField(min_value=1, max_value=2147483647)

    class Meta:
        model = ReadingHall
        fields = ("id", "number", "name", "capacity")


class HallInput(s.Serializer):
    hall = s.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all())


class AuthorSerializer(s.ModelSerializer):
    class Meta:
        model = Author
        fields = ("id", "full_name")


class BookSerializer(s.ModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    author_ids = s.PrimaryKeyRelatedField(
        source="authors", many=True, write_only=True, allow_empty=False,
        queryset=Author.objects.all(),
    )
    publication_year = s.IntegerField(min_value=1, max_value=32767)

    class Meta:
        model = Book
        fields = ("id", "title", "publisher", "publication_year", "section", "cipher",
                  "authors", "author_ids")

    def validate_author_ids(self, authors):
        if len(set(authors)) != len(authors):
            raise s.ValidationError("Автор указан несколько раз.")
        return authors

    @transaction.atomic
    def create(self, validated_data):
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        return super().update(instance, validated_data)


class PeriodOwnerSerializer(s.ModelSerializer):
    current_hall = s.SerializerMethodField()

    def get_current_hall(self, obj) -> int | None:
        return next((p.hall_id for p in obj.periods.all() if p.ended_at is None), None)


class CopySerializer(PeriodOwnerSerializer):
    hall = s.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all(), write_only=True)

    class Meta:
        model = BookCopy
        fields = ("id", "book", "inventory_number", "hall", "current_hall")

    def create(self, validated_data):
        return services.accept_copy(**validated_data)


class HallStock(s.Serializer):
    hall = s.IntegerField()
    count = s.IntegerField()


class BookDetailSerializer(BookSerializer):
    copies = CopySerializer(many=True, read_only=True)
    copies_by_hall = s.SerializerMethodField()

    class Meta(BookSerializer.Meta):
        fields = BookSerializer.Meta.fields + ("copies", "copies_by_hall")

    @extend_schema_field(HallStock(many=True))
    def get_copies_by_hall(self, book):
        stock = Counter(
            period.hall_id for copy in book.copies.all()
            for period in copy.periods.all() if period.ended_at is None
        )
        return [
            {"hall": pk, "count": stock[pk]}
            for pk in ReadingHall.objects.order_by("pk").values_list("pk", flat=True)
        ]


class ReaderSerializer(PeriodOwnerSerializer):
    class Meta:
        model = Reader
        fields = ("id", "ticket_number", "passport_number", "first_name", "last_name",
                  "middle_name", "birth_date", "address", "phone", "education_level",
                  "has_academic_degree", "last_renewed_at", "current_hall")
        read_only_fields = ("last_renewed_at", "ticket_number")

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise s.ValidationError("Дата рождения не может быть в будущем.")
        return value

    def validate(self, attrs):
        if self.instance and "hall" in self.initial_data:
            raise s.ValidationError({"hall": "Используйте перевод читателя."})
        if self.instance and "ticket_number" in self.initial_data and (
            self.initial_data["ticket_number"] != self.instance.ticket_number
        ):
            raise s.ValidationError({"ticket_number": "Используйте перерегистрацию."})
        return attrs


class RegistrationSerializer(ReaderSerializer):
    hall = s.PrimaryKeyRelatedField(queryset=ReadingHall.objects.all(), write_only=True)

    class Meta(ReaderSerializer.Meta):
        fields = ReaderSerializer.Meta.fields + ("hall",)
        read_only_fields = ("last_renewed_at",)

    def create(self, validated_data):
        return services.register_reader(**validated_data)


class RenewalInput(s.Serializer):
    ticket_number = s.CharField()


class WithdrawInput(s.Serializer):
    reason = s.ChoiceField(choices=[CopyHallPeriod.End.WORN, CopyHallPeriod.End.LOST])


class ReaderPeriodSerializer(s.ModelSerializer):
    class Meta:
        model = ReaderHallPeriod
        fields = ("id", "reader", "hall", "started_at", "ended_at", "entry_reason")


class CopyPeriodSerializer(s.ModelSerializer):
    class Meta:
        model = CopyHallPeriod
        fields = ("id", "copy", "hall", "started_at", "ended_at", "end_reason")


class LoanSerializer(s.ModelSerializer):
    title = s.CharField(source="copy.book.title", read_only=True)
    inventory_number = s.CharField(source="copy.inventory_number", read_only=True)
    ticket_number = s.CharField(source="reader.ticket_number", read_only=True)
    reader_name = s.CharField(source="reader", read_only=True)

    class Meta:
        model = Loan
        fields = ("id", "reader", "reader_name", "ticket_number", "copy",
                  "inventory_number", "title", "issued_at", "closed_at", "close_reason")
        read_only_fields = ("issued_at", "closed_at", "close_reason")

    def create(self, validated_data):
        return services.issue(**validated_data)


class MonthInput(s.Serializer):
    month = s.RegexField(r"^[0-9]{4}-(0[1-9]|1[0-2])$", help_text="Год и месяц в формате ГГГГ-ММ")

    def validate_month(self, value):
        try:
            first = date.fromisoformat(value + "-01")
        except ValueError:
            raise s.ValidationError("Укажите год и месяц в формате ГГГГ-ММ.")
        if first > timezone.localdate():
            raise s.ValidationError("Этот месяц ещё не начался.")
        return first


class StatisticsSerializer(s.Serializer):
    total = s.IntegerField()
    under_20 = s.IntegerField()
    education_percent = s.DictField(child=s.FloatField())
    degree_percent = s.FloatField()


class Counts(s.Serializer):
    copies = s.IntegerField()
    readers = s.IntegerField()


class HallCounts(Counts):
    hall = s.IntegerField()


class DailyReport(s.Serializer):
    date = s.DateField()
    halls = HallCounts(many=True)
    total = Counts()


class HallRegistrations(s.Serializer):
    id = s.IntegerField()
    number = s.CharField()
    name = s.CharField()
    registered = s.IntegerField()


class MonthReport(s.Serializer):
    month = s.CharField()
    halls = HallRegistrations(many=True)
    registered = s.IntegerField()
    days = DailyReport(many=True)


class ExclusionResult(s.Serializer):
    excluded = s.IntegerField()
