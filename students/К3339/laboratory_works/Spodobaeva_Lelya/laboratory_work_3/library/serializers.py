from collections import Counter
from functools import cached_property

from rest_framework import serializers

from . import services
from .models import Author, Book, BookCopy, Loan, Reader, ReadingRoom


def current_room(obj):
    periods = getattr(obj, "current_periods", None)
    if periods is None:
        periods = list(obj.room_periods.filter(ended_at__isnull=True).select_related("room"))
    return periods[0].room if periods else None


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "full_name"]


class RoomSummary(serializers.ModelSerializer):
    class Meta:
        model = ReadingRoom
        fields = ["id", "room_number", "name"]


class ReaderSummary(serializers.ModelSerializer):
    class Meta:
        model = Reader
        fields = ["id", "card_number", "full_name"]


class BookSummary(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "book_code"]


class CopySummary(serializers.ModelSerializer):
    current_room = serializers.SerializerMethodField()

    class Meta:
        model = BookCopy
        fields = ["id", "inventory_number", "received_at", "written_off_at",
                  "write_off_reason", "current_room"]
        read_only_fields = fields

    def get_current_room(self, copy):
        room = current_room(copy)
        return RoomSummary(room).data if room else None


class BookSerializer(serializers.ModelSerializer):
    authors = AuthorSerializer(many=True, read_only=True)
    author_ids = serializers.PrimaryKeyRelatedField(
        source="authors", many=True, queryset=Author.objects.all(), write_only=True, allow_empty=False,
    )
    copies = CopySummary(many=True, read_only=True)
    copies_by_room = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = ["id", "title", "publisher", "publication_year", "section", "book_code",
                  "authors", "author_ids", "copies", "copies_by_room"]

    def validate_author_ids(self, authors):
        if len({author.pk for author in authors}) != len(authors):
            raise serializers.ValidationError("Список авторов содержит повторы.")
        return authors

    @cached_property
    def rooms(self):
        return RoomSummary(ReadingRoom.objects.all(), many=True).data

    def get_copies_by_room(self, book):
        counts = Counter()
        for copy in book.copies.all():
            room = current_room(copy)
            if room and copy.written_off_at is None:
                counts[room.pk] += 1
        return [{"room": room, "count": counts[room["id"]]} for room in self.rooms]


class CopySerializer(CopySummary):
    room = serializers.PrimaryKeyRelatedField(queryset=ReadingRoom.objects.all(), write_only=True)

    class Meta(CopySummary.Meta):
        fields = [*CopySummary.Meta.fields, "book", "room"]
        read_only_fields = ["id", "received_at", "written_off_at", "write_off_reason"]

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            fields["room"].required = False
            fields["book"].required = False
        return fields

    def update(self, instance, validated_data):
        if "room" in validated_data or validated_data.get("book", instance.book) != instance.book:
            raise serializers.ValidationError("Книга экземпляра постоянна. Для смены зала используйте move.")
        instance.inventory_number = validated_data.get("inventory_number", instance.inventory_number)
        instance.save(update_fields=["inventory_number"])
        return instance

    def create(self, validated_data):
        return services.receive_copy(**validated_data)


class LoanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Loan
        fields = ["id", "reader", "copy", "issued_at", "closed_at", "close_reason"]
        read_only_fields = ["id", "issued_at", "closed_at", "close_reason"]

    def create(self, validated_data):
        return services.issue_loan(**validated_data)


class LoanDetailSerializer(LoanSerializer):
    book = BookSummary(source="copy.book", read_only=True)
    inventory_number = serializers.CharField(source="copy.inventory_number", read_only=True)

    class Meta(LoanSerializer.Meta):
        fields = [*LoanSerializer.Meta.fields, "book", "inventory_number"]


class ReaderSerializer(serializers.ModelSerializer):
    room = serializers.PrimaryKeyRelatedField(queryset=ReadingRoom.objects.all(), write_only=True)
    current_room = serializers.SerializerMethodField()
    is_registered = serializers.SerializerMethodField()
    active_loans = serializers.SerializerMethodField()

    class Meta:
        model = Reader
        fields = ["id", "card_number", "full_name", "passport_number", "birth_date", "address",
                  "phone", "education", "has_degree", "last_reregistered_at", "room",
                  "current_room", "is_registered", "active_loans"]
        read_only_fields = ["last_reregistered_at"]

    def get_current_room(self, reader):
        room = current_room(reader)
        return RoomSummary(room).data if room else None

    def get_is_registered(self, reader):
        return current_room(reader) is not None

    def get_active_loans(self, reader):
        active = getattr(reader, "open_loans", None)
        if active is None:
            active = reader.loans.filter(closed_at__isnull=True).select_related("copy__book")
        return LoanDetailSerializer(active, many=True).data

    def get_fields(self):
        fields = super().get_fields()
        if self.instance is not None:
            fields["room"].required = False
        return fields

    def create(self, validated_data):
        return services.register_reader(**validated_data)

    def update(self, instance, validated_data):
        if "room" in validated_data:
            raise serializers.ValidationError({"room": "Для смены зала используйте transfer."})
        if validated_data.get("card_number", instance.card_number) != instance.card_number:
            raise serializers.ValidationError({"card_number": "Для замены билета используйте reregister."})
        return super().update(instance, validated_data)


class ReadingRoomSerializer(serializers.ModelSerializer):
    readers = serializers.SerializerMethodField()

    class Meta:
        model = ReadingRoom
        fields = ["id", "room_number", "name", "capacity", "readers"]

    def get_readers(self, room):
        periods = getattr(room, "current_readers", None)
        if periods is None:
            periods = room.reader_periods.filter(ended_at__isnull=True).select_related("reader")
        return ReaderSummary([period.reader for period in periods], many=True).data


class RoomInput(serializers.Serializer):
    room = serializers.PrimaryKeyRelatedField(queryset=ReadingRoom.objects.all())


class CardInput(serializers.Serializer):
    card_number = serializers.CharField(max_length=50)


class WriteOffInput(serializers.Serializer):
    reason = serializers.CharField(max_length=255)
    lost = serializers.BooleanField(default=False)


class MonthInput(serializers.Serializer):
    year = serializers.IntegerField(min_value=1, max_value=9998)
    month = serializers.IntegerField(min_value=1, max_value=12)


class EmptyInput(serializers.Serializer):
    pass
