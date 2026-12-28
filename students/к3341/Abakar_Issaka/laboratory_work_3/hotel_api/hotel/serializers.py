from django.db.models import Q
from rest_framework import serializers

from .models import (CleaningSchedule, Client, Employee, Floor, Room,
                     RoomType, Stay)


# ---------- Простые сериализаторы (для CRUD) ----------

class RoomTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomType
        fields = '__all__'


class FloorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Floor
        fields = '__all__'


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = '__all__'


class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = '__all__'


class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'


class CleaningScheduleSerializer(serializers.ModelSerializer):
    class Meta:
        model = CleaningSchedule
        fields = '__all__'


class StaySerializer(serializers.ModelSerializer):
    """Проживание с проверками (валидацией) бизнес-правил"""

    class Meta:
        model = Stay
        fields = '__all__'

    def validate(self, attrs):
        # при частичном обновлении (PATCH) недостающие значения берём из объекта
        inst = self.instance
        client = attrs.get('client', getattr(inst, 'client', None))
        room = attrs.get('room', getattr(inst, 'room', None))
        check_in = attrs.get('check_in', getattr(inst, 'check_in', None))
        check_out = attrs.get('check_out', getattr(inst, 'check_out', None))

        # 1. выселение не раньше заселения
        if check_out and check_out < check_in:
            raise serializers.ValidationError(
                {'check_out': 'Дата выселения не может быть раньше даты заселения.'})

        # 2. находим проживания, пересекающиеся по датам с этим
        overlapping = Stay.objects.filter(
            Q(check_out__isnull=True) | Q(check_out__gte=check_in))
        if check_out:
            overlapping = overlapping.filter(check_in__lte=check_out)
        if inst:
            overlapping = overlapping.exclude(pk=inst.pk)

        # 3. клиент не может жить в двух номерах одновременно
        if overlapping.filter(client=client).exists():
            raise serializers.ValidationError(
                'Клиент уже проживает в гостинице в этот период.')

        # 4. в номере не больше мест, чем у его типа
        if overlapping.filter(room=room).count() >= room.room_type.places:
            raise serializers.ValidationError(
                'В этом номере нет свободных мест в указанный период.')

        return attrs


# ---------- Вложенные сериализаторы (для GET с вложенными объектами) ----------

class RoomDetailSerializer(serializers.ModelSerializer):
    """Номер с вложенными этажом и типом"""
    floor = FloorSerializer(read_only=True)
    room_type = RoomTypeSerializer(read_only=True)

    class Meta:
        model = Room
        fields = '__all__'


class FloorDetailSerializer(serializers.ModelSerializer):
    """Один-ко-многим: этаж и все его номера"""
    rooms = RoomSerializer(many=True, read_only=True)

    class Meta:
        model = Floor
        fields = '__all__'


class StayWithRoomSerializer(serializers.ModelSerializer):
    room = RoomDetailSerializer(read_only=True)

    class Meta:
        model = Stay
        fields = ['id', 'room', 'check_in', 'check_out']


class ClientDetailSerializer(serializers.ModelSerializer):
    """Многие-ко-многим (клиенты и номера через проживания): клиент и его номера"""
    stays = StayWithRoomSerializer(many=True, read_only=True)

    class Meta:
        model = Client
        fields = '__all__'


class StayWithClientSerializer(serializers.ModelSerializer):
    client = ClientSerializer(read_only=True)

    class Meta:
        model = Stay
        fields = ['id', 'client', 'check_in', 'check_out']


class RoomWithStaysSerializer(RoomDetailSerializer):
    """Многие-ко-многим с другой стороны: номер и все его клиенты"""
    stays = StayWithClientSerializer(many=True, read_only=True)


class ScheduleNestedSerializer(serializers.ModelSerializer):
    floor = FloorSerializer(read_only=True)
    weekday_name = serializers.CharField(source='get_weekday_display', read_only=True)

    class Meta:
        model = CleaningSchedule
        fields = ['id', 'weekday', 'weekday_name', 'floor']


class EmployeeDetailSerializer(serializers.ModelSerializer):
    """Один-ко-многим: сотрудник и его график уборки"""
    schedule = ScheduleNestedSerializer(many=True, read_only=True)

    class Meta:
        model = Employee
        fields = '__all__'