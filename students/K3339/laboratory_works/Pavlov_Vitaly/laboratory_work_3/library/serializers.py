from rest_framework import serializers

from .models import Author, Book, Copy, Hall, Issue, Reader, Registration


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["id", "full_name"]


class HallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = ["id", "number", "name", "capacity"]


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ["id", "title", "authors", "publisher", "year", "section", "cipher"]


# даты списания и возврата ставят только операции библиотекаря, поэтому они read_only
class CopySerializer(serializers.ModelSerializer):
    class Meta:
        model = Copy
        fields = ["id", "book", "hall", "inventory_number", "acquired_date", "written_off_date"]
        read_only_fields = ["written_off_date"]


class ReaderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reader
        fields = [
            "id", "last_name", "first_name", "patronymic", "passport", "birth_date",
            "address", "phone", "education", "has_degree",
        ]


class RegistrationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Registration
        fields = ["id", "reader", "hall", "card_number", "date_start", "date_end"]


class IssueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Issue
        fields = ["id", "reader", "copy", "issue_date", "return_date"]
        read_only_fields = ["return_date"]

    def validate_copy(self, copy):
        if copy.written_off_date is not None:
            raise serializers.ValidationError("Экземпляр списан.")
        if copy.issues.filter(return_date=None).exists():
            raise serializers.ValidationError("Экземпляр уже на руках.")
        return copy

    def validate_reader(self, reader):
        if not reader.registrations.filter(date_end=None).exists():
            raise serializers.ValidationError("Читатель не записан в библиотеку.")
        return reader


# сериализаторы с вложенными объектами
class BookDetailSerializer(BookSerializer):
    authors = AuthorSerializer(many=True)
    copies = CopySerializer(many=True)

    class Meta(BookSerializer.Meta):
        fields = BookSerializer.Meta.fields + ["copies"]


class ReaderDetailSerializer(ReaderSerializer):
    registrations = RegistrationSerializer(many=True)
    issues = IssueSerializer(many=True)

    class Meta(ReaderSerializer.Meta):
        fields = ReaderSerializer.Meta.fields + ["registrations", "issues"]


class CopyDetailSerializer(CopySerializer):
    book = BookSerializer()
    hall = HallSerializer()


class IssueDetailSerializer(IssueSerializer):
    reader = ReaderSerializer()
    copy = CopyDetailSerializer()


# входные данные операций и отчётов
class RegisterSerializer(serializers.Serializer):
    hall = serializers.PrimaryKeyRelatedField(queryset=Hall.objects.all())
    card_number = serializers.CharField(max_length=20)


class MonthSerializer(serializers.Serializer):
    year = serializers.IntegerField(min_value=1900, max_value=2100)
    month = serializers.IntegerField(min_value=1, max_value=12)
