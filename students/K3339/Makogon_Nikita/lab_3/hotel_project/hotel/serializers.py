from datetime import date
from django.db.models import Q
from rest_framework import serializers
from .models import RoomType, Floor, Room, Client, Stay, Staff, CleaningSchedule


class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = ["id", "name", "capacity", "price_per_day"]


class FloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Floor
        fields = ["id", "number"]


class RoomSerializer(serializers.ModelSerializer):
    floor_number = serializers.IntegerField(source="floor.number", read_only=True)
    room_type_name = serializers.CharField(source="room_type.name", read_only=True)
    price_per_day = serializers.DecimalField(
        source="room_type.price_per_day",
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = Room
        fields = [
            "id",
            "room_number",
            "phone",
            "floor",
            "floor_number",
            "room_type",
            "room_type_name",
            "price_per_day",
        ]


# Вложенный сериализатор 1:N (этаж -> список его номеров)
class FloorWithRoomsSerializer(serializers.ModelSerializer):
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta:
        model = Floor
        fields = ["id", "number", "rooms"]


# Вложенный сериализатор 1:N (тип номера -> список номеров этого типа)
class RoomTypeWithRoomsSerializer(serializers.ModelSerializer):
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta:
        model = RoomType
        fields = ["id", "name", "capacity", "price_per_day", "rooms"]


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ["id", "passport_number", "last_name", "first_name", "patronymic", "residence"]


class StayNestedSerializer(serializers.ModelSerializer):
    room = RoomSerializer(read_only=True)

    class Meta:
        model = Stay
        fields = ["id", "room", "check_in_date", "check_out_date", "price_per_day", "arrival_city"]


# Вложенный сериализатор M2M (клиент -> история проживаний и номера)
class ClientWithStaysSerializer(serializers.ModelSerializer):
    stays = StayNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Client
        fields = [
            "id",
            "passport_number",
            "last_name",
            "first_name",
            "patronymic",
            "residence",
            "stays",
        ]


class StaySerializer(serializers.ModelSerializer):
    price_per_day = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        required=False,
    )
    client_name = serializers.CharField(source="client.__str__", read_only=True)
    room_number = serializers.CharField(source="room.room_number", read_only=True)

    class Meta:
        model = Stay
        fields = [
            "id",
            "client",
            "client_name",
            "room",
            "room_number",
            "check_in_date",
            "check_out_date",
            "price_per_day",
            "arrival_city",
        ]

    def validate(self, attrs):
        instance = self.instance
        client = attrs.get("client", getattr(instance, "client", None))
        room = attrs.get("room", getattr(instance, "room", None))
        check_in = attrs.get("check_in_date", getattr(instance, "check_in_date", None))
        check_out = attrs.get("check_out_date", getattr(instance, "check_out_date", None))

        if check_out is not None and check_out < check_in:
            raise serializers.ValidationError(
                {"check_out_date": "Дата выселения не может быть раньше даты поселения."}
            )

        # Проверка пересечения дат проживания для одного клиента
        client_stays = Stay.objects.filter(client=client)
        if instance:
            client_stays = client_stays.exclude(pk=instance.pk)

        if check_out is None:
            overlap_q = Q(check_out_date__isnull=True) | Q(check_out_date__gt=check_in)
        else:
            overlap_q = Q(check_in_date__lt=check_out) & (
                Q(check_out_date__isnull=True) | Q(check_out_date__gt=check_in)
            )
            if check_in == check_out:
                overlap_q = Q(check_in_date=check_in) | (
                    Q(check_in_date__lte=check_in)
                    & (Q(check_out_date__isnull=True) | Q(check_out_date__gte=check_in))
                )

        if client_stays.filter(overlap_q).exists():
            raise serializers.ValidationError(
                {"client": "У клиента уже есть пересекающееся проживание в указанные даты."}
            )

        # Проверка вместимости номера при активном заселении
        if check_out is None:
            active_in_room = Stay.objects.filter(room=room, check_out_date__isnull=True)
            if instance:
                active_in_room = active_in_room.exclude(pk=instance.pk)
            if active_in_room.count() >= room.room_type.capacity:
                raise serializers.ValidationError(
                    {"room": f"В номере {room.room_number} нет свободных мест (вместимость: {room.room_type.capacity})."}
                )

        return attrs

    def create(self, validated_data):
        if "price_per_day" not in validated_data:
            validated_data["price_per_day"] = validated_data["room"].room_type.price_per_day
        return super().create(validated_data)


class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        fields = [
            "id",
            "last_name",
            "first_name",
            "patronymic",
            "hire_date",
            "dismissal_date",
            "is_active",
        ]

    def validate(self, attrs):
        instance = self.instance
        hire_date = attrs.get("hire_date", getattr(instance, "hire_date", None))
        dismissal_date = attrs.get("dismissal_date", getattr(instance, "dismissal_date", None))

        if dismissal_date is not None and dismissal_date < hire_date:
            raise serializers.ValidationError(
                {"dismissal_date": "Дата увольнения не может быть раньше даты приёма."}
            )
        return attrs


class CleaningScheduleSerializer(serializers.ModelSerializer):
    day_of_week_display = serializers.CharField(source="get_day_of_week_display", read_only=True)
    staff_name = serializers.CharField(source="staff.__str__", read_only=True)
    floor_number = serializers.IntegerField(source="floor.number", read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = [
            "id",
            "staff",
            "staff_name",
            "floor",
            "floor_number",
            "day_of_week",
            "day_of_week_display",
        ]

    def validate(self, attrs):
        instance = self.instance
        staff = attrs.get("staff", getattr(instance, "staff", None))
        floor = attrs.get("floor", getattr(instance, "floor", None))
        day_of_week = attrs.get("day_of_week", getattr(instance, "day_of_week", None))

        if not staff.is_active:
            raise serializers.ValidationError(
                {"staff": "Нельзя назначить уволенного служащего в расписание уборки."}
            )

        qs = CleaningSchedule.objects.all()
        if instance:
            qs = qs.exclude(pk=instance.pk)

        if qs.filter(staff=staff, day_of_week=day_of_week).exists():
            raise serializers.ValidationError(
                {"day_of_week": "Этот служащий уже назначен на уборку этажа в указанный день недели."}
            )
        if qs.filter(floor=floor, day_of_week=day_of_week).exists():
            raise serializers.ValidationError(
                {"floor": "За этим этажом уже закреплён другой служащий в указанный день недели."}
            )
        return attrs


class CleaningScheduleNestedSerializer(serializers.ModelSerializer):
    floor = FloorSerializer(read_only=True)
    day_of_week_display = serializers.CharField(source="get_day_of_week_display", read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = ["id", "day_of_week", "day_of_week_display", "floor"]


# Вложенный сериализатор M2M (служащий -> график уборки и этажи)
class StaffWithScheduleSerializer(serializers.ModelSerializer):
    cleaning_schedules = CleaningScheduleNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Staff
        fields = [
            "id",
            "last_name",
            "first_name",
            "patronymic",
            "hire_date",
            "dismissal_date",
            "is_active",
            "cleaning_schedules",
        ]


class DismissStaffSerializer(serializers.Serializer):
    dismissal_date = serializers.DateField(required=False, default=date.today)


class CheckOutSerializer(serializers.Serializer):
    check_out_date = serializers.DateField(required=False, default=date.today)



    # аналитческий запрос разбор на видео 