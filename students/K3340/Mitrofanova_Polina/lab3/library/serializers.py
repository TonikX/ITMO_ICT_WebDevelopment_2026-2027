from rest_framework import serializers
from .models import ReadingRoom, Book, BookHallAllocation, Reader, BookLoan


class ReadingRoomSerializer(serializers.ModelSerializer):
    current_readers_count = serializers.SerializerMethodField()

    class Meta:
        model = ReadingRoom
        fields = ['id', 'number', 'name', 'capacity', 'current_readers_count']

    def get_current_readers_count(self, obj) -> int:
        return obj.readers.filter(expulsion_date__isnull=True).count()


class BookHallAllocationSerializer(serializers.ModelSerializer):
    reading_room_name = serializers.CharField(source='reading_room.name', read_only=True)

    class Meta:
        model = BookHallAllocation
        fields = ['id', 'reading_room', 'reading_room_name', 'copies_count']


class BookSerializer(serializers.ModelSerializer):
    allocations = BookHallAllocationSerializer(many=True, read_only=True)
    total_copies = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id', 'cipher', 'title', 'authors', 'publisher',
            'publication_year', 'section', 'arrival_date',
            'write_off_date', 'total_copies', 'allocations'
        ]

    def get_total_copies(self, obj) -> int:
        return sum(a.copies_count for a in obj.allocations.all())


class ReaderSerializer(serializers.ModelSerializer):
    reading_room_name = serializers.CharField(source='reading_room.name', read_only=True)

    class Meta:
        model = Reader
        fields = [
            'id', 'ticket_number', 'full_name', 'passport_number',
            'birth_date', 'address', 'phone', 'education',
            'has_academic_degree', 'reading_room', 'reading_room_name',
            'registration_date', 'reregistration_date', 'expulsion_date'
        ]


class BookLoanSerializer(serializers.ModelSerializer):
    # На входе принимаем ID связанных записей, а в ответ добавляем названия и имя читателя.
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_cipher = serializers.CharField(source='book.cipher', read_only=True)
    reader_name = serializers.CharField(source='reader.full_name', read_only=True)

    class Meta:
        model = BookLoan
        fields = [
            'id', 'book', 'book_title', 'book_cipher',
            'reader', 'reader_name', 'reading_room',
            'issue_date', 'return_date'
        ]
