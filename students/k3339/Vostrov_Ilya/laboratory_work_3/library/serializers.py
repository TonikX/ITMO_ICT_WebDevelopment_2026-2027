from drf_spectacular.utils import extend_schema_field
from djoser.serializers import UserSerializer
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from .models import Hall, Author, Book, BookAuthor, Reader, ReaderHallPeriod, StockMovement, Loan
from .services import stock, available, change_registration, move_stock, issue


class HallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hall
        fields = '__all__'


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = '__all__'


class BookAuthorSerializer(serializers.ModelSerializer):
    author_info = AuthorSerializer(source='author', read_only=True)

    class Meta:
        model = BookAuthor
        fields = '__all__'


class BookSerializer(serializers.ModelSerializer):
    authors = serializers.SerializerMethodField()
    total_copies = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = '__all__'

    @extend_schema_field(BookAuthorSerializer(many=True))
    def get_authors(self, obj):
        return BookAuthorSerializer(obj.book_authors.all(), many=True).data

    def get_total_copies(self, obj) -> int:
        return stock(book=obj)


class PeriodSerializer(serializers.ModelSerializer):
    hall_info = HallSerializer(source='hall', read_only=True)

    class Meta:
        model = ReaderHallPeriod
        fields = '__all__'


class ReaderSerializer(serializers.ModelSerializer):
    hall_id = serializers.PrimaryKeyRelatedField(queryset=Hall.objects.all(), write_only=True, required=False)
    periods = PeriodSerializer(many=True, read_only=True)
    is_registered = serializers.SerializerMethodField()

    def get_is_registered(self, obj) -> bool:
        return any(period.end_at is None for period in obj.periods.all())

    class Meta:
        model = Reader
        fields = '__all__'
        read_only_fields = ['last_confirmed_at', 'user']

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError('Дата рождения не может быть в будущем.')
        return value

    def validate(self, data):
        if self.instance is None and 'hall_id' not in data:
            raise serializers.ValidationError({'hall_id': 'Укажите зал при записи.'})
        if self.instance is not None and data.get('card_number', self.instance.card_number) != self.instance.card_number:
            raise serializers.ValidationError({'card_number': 'Используйте операцию confirm.'})
        if self.instance is not None and 'hall_id' in data:
            raise serializers.ValidationError({'hall_id': 'Используйте операцию transfer.'})
        return data

    @transaction.atomic
    def create(self, validated_data):
        hall = validated_data.pop('hall_id')
        reader = Reader.objects.create(**validated_data)
        return change_registration(reader, hall, 'register')


class MovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = '__all__'
        read_only_fields = ['event_at']

    def create(self, validated_data):
        return move_stock(**validated_data)


class LoanSerializer(serializers.ModelSerializer):
    book_info = BookSerializer(source='book', read_only=True)
    reader_name = serializers.CharField(source='reader.full_name', read_only=True)

    class Meta:
        model = Loan
        fields = '__all__'
        read_only_fields = ['issued_at', 'closed_at', 'close_reason']

    def create(self, validated_data):
        return issue(**validated_data)


class HallInput(serializers.Serializer):
    hall_id = serializers.PrimaryKeyRelatedField(queryset=Hall.objects.all())


class ConfirmInput(serializers.Serializer):
    card_number = serializers.CharField(max_length=50, required=False)


class CloseInput(serializers.Serializer):
    reason = serializers.ChoiceField(choices=['returned', 'lost'])


class ReportInput(serializers.Serializer):
    year = serializers.IntegerField(min_value=1900, max_value=9998)
    month = serializers.IntegerField(min_value=1, max_value=12)




class AccountSerializer(UserSerializer):
    is_employee = serializers.SerializerMethodField()

    def get_is_employee(self, user) -> bool:
        return user.is_staff or user.is_superuser

    class Meta(UserSerializer.Meta):
        fields = (*UserSerializer.Meta.fields, 'is_employee')
