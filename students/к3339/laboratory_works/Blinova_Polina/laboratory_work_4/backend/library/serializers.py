from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field

from .models import (
    ReadingHall,
    Reader,
    Book,
    BookCopy,
    BookLoan,
    BookCopyEvent,
    ReaderEvent,
)

from . import services


class ReadingHallSerializer(serializers.ModelSerializer):

    total_copies = serializers.SerializerMethodField()
    active_readers = serializers.SerializerMethodField()

    class Meta:
        model = ReadingHall
        fields = '__all__'

    def get_total_copies(self, obj) -> int:
        return obj.copies.filter(
            written_off_at__isnull=True
        ).count()

    def get_active_readers(self, obj) -> int:
        return obj.readers.filter(
            is_active=True
        ).count()

    def validate_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                'Вместимость должна быть больше нуля.'
            )
        return value

class ReaderSerializer(serializers.ModelSerializer):

    hall_name = serializers.CharField(
        source='hall.name',
        read_only=True
    )

    class Meta:
        model = Reader
        fields = '__all__'

        read_only_fields = (
            'registered_at',
            're_registered_at',
            'deactivated_at',
            'is_active',
        )

    def validate_academic_degree(self, value):
        return value.strip()

    def validate_birth_date(self, value):
        from django.utils import timezone

        if value > timezone.localdate():
            raise serializers.ValidationError(
                'Дата рождения не может быть в будущем.'
            )

        return value

    def validate(self, attrs):

        if self.instance is not None:

            if (
                'hall' in attrs
                and attrs['hall'].pk != self.instance.hall_id
            ):
                raise serializers.ValidationError({
                    'hall': (
                        'Для изменения зала используйте '
                        'операцию перевода читателя.'
                    )
                })

            if (
                'ticket_number' in attrs
                and attrs['ticket_number']
                != self.instance.ticket_number
            ):
                raise serializers.ValidationError({
                    'ticket_number': (
                        'Для изменения номера билета '
                        'используйте перерегистрацию.'
                    )
                })

        return attrs

    def create(self, validated_data):
        return services.register_reader(
            **validated_data
        )

    def update(self, instance, validated_data):
        from django.db import transaction

        with transaction.atomic():

            reader = services.get_locked_reader(
                instance.pk
            )

            services.ensure_reader_active(reader)

            # Эти поля изменяются только через сервисы.
            validated_data.pop('hall', None)
            validated_data.pop('ticket_number', None)

            for field, value in validated_data.items():
                setattr(reader, field, value)

            if validated_data:
                reader.save(
                    update_fields=list(validated_data.keys())
                )

            return reader

class BookSerializer(serializers.ModelSerializer):

    total_copies = serializers.SerializerMethodField()
    available_copies = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = '__all__'

    def get_total_copies(self, obj) -> int:
        return obj.copies.filter(
            written_off_at__isnull=True
        ).count()

    def get_available_copies(self, obj) -> int:
        from django.db.models import Exists, OuterRef

        active_loans = BookLoan.objects.filter(
            book_copy_id=OuterRef('pk'),
            closed_at__isnull=True
        )

        return (
            obj.copies
            .filter(written_off_at__isnull=True)
            .annotate(has_active_loan=Exists(active_loans))
            .filter(has_active_loan=False)
            .count()
        )

class BookCopySerializer(serializers.ModelSerializer):

    book_title = serializers.CharField(
        source='book.title',
        read_only=True
    )

    hall_name = serializers.CharField(
        source='hall.name',
        read_only=True
    )

    is_available = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()

    class Meta:
        model = BookCopy
        fields = '__all__'

        read_only_fields = (
            'received_at',
            'written_off_at',
            'write_off_reason',
        )

    def get_is_available(self, obj) -> bool:

        if obj.written_off_at is not None:
            return False

        return not obj.loans.filter(
            closed_at__isnull=True
        ).exists()

    def get_status(self, obj) -> str:

        if obj.written_off_at is not None:
            return 'written_off'

        if obj.loans.filter(
            closed_at__isnull=True
        ).exists():
            return 'issued'

        return 'available'

    def validate(self, attrs):

        if self.instance is not None:
            raise serializers.ValidationError(
                'Для изменения экземпляра используйте '
                'специальные операции.'
            )

        return attrs

    def create(self, validated_data):
        return services.receive_book_copy(
            **validated_data
        )

    def update(self, instance, validated_data):
        raise serializers.ValidationError(
            'Прямое изменение экземпляра запрещено.'
        )

class BookLoanSerializer(serializers.ModelSerializer):

    book_title = serializers.CharField(
        source='book_copy.book.title',
        read_only=True
    )

    inventory_number = serializers.CharField(
        source='book_copy.inventory_number',
        read_only=True
    )

    reader_name = serializers.CharField(
        source='reader.__str__',
        read_only=True
    )

    hall_name = serializers.CharField(
        source='hall.name',
        read_only=True
    )

    status = serializers.SerializerMethodField()

    class Meta:
        model = BookLoan
        fields = '__all__'

        read_only_fields = (
            'hall',
            'issued_at',
            'returned_at',
            'closed_at',
            'close_reason',
        )

        # Проверки активной выдачи выполняются
        # в сервисе под блокировкой экземпляра.
        validators = []

    def get_status(self, obj) -> str:

        if obj.closed_at is None:
            return 'active'

        return obj.close_reason

    def validate(self, attrs):

        if self.instance is not None:
            raise serializers.ValidationError(
                'Для завершения выдачи используйте '
                'операцию возврата или оформления потери.'
            )

        return attrs

    def create(self, validated_data):

        return services.issue_book_copy(
            copy_id=validated_data['book_copy'].pk,
            reader_id=validated_data['reader'].pk
        )

    def update(self, instance, validated_data):
        raise serializers.ValidationError(
            'Прямое изменение выдачи запрещено.'
        )


class BookLoanCreateSerializer(BookLoanSerializer):
    issue_time = serializers.DateTimeField(required=False, write_only=True)

    def create(self, validated_data):
        return services.issue_book_copy(
            copy_id=validated_data['book_copy'].pk,
            reader_id=validated_data['reader'].pk,
            issue_time=validated_data.get('issue_time'),
        )


class RenumberCopySerializer(serializers.Serializer):
    inventory_number = serializers.CharField(max_length=50)


class YoungReaderSerializer(serializers.ModelSerializer):
    hall_name = serializers.CharField(source='hall.name', read_only=True)

    class Meta:
        model = Reader
        fields = ['id', 'ticket_number', 'first_name', 'last_name', 'middle_name', 'birth_date', 'hall_name']


class YoungReadersResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField(min_value=0)
    readers = YoungReaderSerializer(many=True)


class BookCopyNestedSerializer(BookCopySerializer):

    class Meta(BookCopySerializer.Meta):

        fields = (
            'id',
            'hall',
            'hall_name',
            'inventory_number',
            'received_at',
            'written_off_at',
            'is_available',
            'status',
        )

class BookLoanNestedSerializer(BookLoanSerializer):

    book = serializers.IntegerField(
        source='book_copy.book_id',
        read_only=True
    )

    class Meta(BookLoanSerializer.Meta):

        fields = (
            'id',
            'book',
            'book_copy',
            'book_title',
            'inventory_number',
            'reader',
            'reader_name',
            'issued_at',
            'returned_at',
            'closed_at',
            'close_reason',
            'status',
        )

class ReaderNestedSerializer(ReaderSerializer):

    loans = BookLoanNestedSerializer(
        many=True,
        read_only=True
    )

    active_loans_count = serializers.SerializerMethodField()

    class Meta(ReaderSerializer.Meta):
        fields = '__all__'

    def get_active_loans_count(self, obj) -> int:
        return obj.loans.filter(
            closed_at__isnull=True
        ).count()


class BookDetailSerializer(BookSerializer):

    copies = BookCopyNestedSerializer(
        many=True,
        read_only=True
    )

    loans = serializers.SerializerMethodField()

    class Meta(BookSerializer.Meta):
        fields = '__all__'

    @extend_schema_field(BookLoanNestedSerializer(many=True))
    def get_loans(self, obj):

        loans = (
            BookLoan.objects
            .filter(book_copy__book=obj)
            .select_related(
                'book_copy__book',
                'reader',
                'hall'
            )
            .order_by('-issued_at')
        )

        return BookLoanNestedSerializer(
            loans,
            many=True
        ).data


class BookCopyEventSerializer(serializers.ModelSerializer):

    inventory_number = serializers.CharField(
        source='book_copy.inventory_number',
        read_only=True
    )

    from_hall_name = serializers.CharField(
        source='from_hall.name',
        read_only=True,
        allow_null=True
    )

    to_hall_name = serializers.CharField(
        source='to_hall.name',
        read_only=True,
        allow_null=True
    )

    event_type_display = serializers.CharField(
        source='get_event_type_display',
        read_only=True
    )

    class Meta:
        model = BookCopyEvent
        fields = '__all__'

        read_only_fields = (
            'id',
            'book_copy',
            'from_hall',
            'to_hall',
            'event_type',
            'event_date',
        )

class ReaderEventSerializer(serializers.ModelSerializer):

    reader_name = serializers.CharField(
        source='reader.__str__',
        read_only=True
    )

    from_hall_name = serializers.CharField(
        source='from_hall.name',
        read_only=True,
        allow_null=True
    )

    to_hall_name = serializers.CharField(
        source='to_hall.name',
        read_only=True,
        allow_null=True
    )

    event_type_display = serializers.CharField(
        source='get_event_type_display',
        read_only=True
    )

    class Meta:
        model = ReaderEvent
        fields = '__all__'

        read_only_fields = (
            'id',
            'reader',
            'from_hall',
            'to_hall',
            'event_type',
            'event_date',
        )


class TransferSerializer(serializers.Serializer):

    hall = serializers.PrimaryKeyRelatedField(
        queryset=ReadingHall.objects.all()
    )


class WriteOffSerializer(serializers.Serializer):

    reason = serializers.CharField(
        max_length=300,
        allow_blank=False,
        trim_whitespace=True
    )

class ReregisterReaderSerializer(serializers.Serializer):

    ticket_number = serializers.CharField(
        max_length=30,
        required=False,
        allow_blank=False,
        trim_whitespace=True
    )

class MonthlyReportSerializer(serializers.Serializer):

    year = serializers.IntegerField(
        min_value=1900,
        max_value=9998
    )

    month = serializers.IntegerField(
        min_value=1,
        max_value=12
    )

class ReactivateReaderSerializer(serializers.Serializer):

    hall = serializers.PrimaryKeyRelatedField(
        queryset=ReadingHall.objects.all(),
        required=False
    )

    ticket_number = serializers.CharField(
        max_length=30,
        required=False,
        allow_blank=False,
        trim_whitespace=True
    )


# Response schemas for analytics (documentation only).
class CountResponseSerializer(serializers.Serializer):
    count = serializers.IntegerField(min_value=0)


class PercentageResponseSerializer(CountResponseSerializer):
    percentage = serializers.FloatField()


class EducationRowSerializer(PercentageResponseSerializer):
    education = serializers.ChoiceField(choices=Reader.EDUCATION_CHOICES)
    label = serializers.CharField()


class EducationStatsResponseSerializer(serializers.Serializer):
    total_readers = serializers.IntegerField(min_value=0)
    education = EducationRowSerializer(many=True)
    academic_degree = PercentageResponseSerializer()


class ReportTotalsSerializer(serializers.Serializer):
    books_count = serializers.IntegerField(min_value=0)
    readers_count = serializers.IntegerField(min_value=0)


class ReportHallSerializer(ReportTotalsSerializer):
    hall_id = serializers.IntegerField()
    hall_number = serializers.CharField()
    hall_name = serializers.CharField()


class ReportDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    data_available = serializers.BooleanField()
    is_partial_day = serializers.BooleanField(required=False)
    halls = ReportHallSerializer(many=True, allow_null=True)
    total = ReportTotalsSerializer(allow_null=True)


class RegistrationHallSerializer(serializers.Serializer):
    hall_id = serializers.IntegerField()
    hall_number = serializers.CharField()
    hall_name = serializers.CharField()
    registered_count = serializers.IntegerField(min_value=0)


class RegistrationsResponseSerializer(serializers.Serializer):
    history_complete = serializers.BooleanField()
    halls = RegistrationHallSerializer(many=True)
    total = serializers.IntegerField(min_value=0)


class MonthlyReportResponseSerializer(serializers.Serializer):
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    history_available_from = serializers.DateTimeField()
    report_from = serializers.DateField()
    report_to = serializers.DateField()
    history_complete = serializers.BooleanField()
    month_finished = serializers.BooleanField()
    daily_statistics = ReportDaySerializer(many=True)
    new_readers = RegistrationsResponseSerializer()
