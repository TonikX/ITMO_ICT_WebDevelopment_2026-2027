from datetime import date

from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .analytics import parse_date, parse_int
from .models import (CleaningSchedule, Client, Employee, Floor, Room,
                     RoomType, Stay)
from .serializers import (CleaningScheduleSerializer, ClientDetailSerializer,
                          ClientSerializer, EmployeeDetailSerializer,
                          EmployeeSerializer, FloorDetailSerializer,
                          FloorSerializer, RoomSerializer,
                          RoomTypeSerializer, RoomWithStaysSerializer,
                          StaySerializer)


class DetailSerializerMixin:
    """Для просмотра одного объекта (retrieve) используем вложенный сериализатор"""
    detail_serializer_class = None

    def get_serializer_class(self):
        if self.action == 'retrieve' and self.detail_serializer_class:
            return self.detail_serializer_class
        return super().get_serializer_class()


class RoomTypeViewSet(viewsets.ModelViewSet):
    queryset = RoomType.objects.all()
    serializer_class = RoomTypeSerializer


class FloorViewSet(DetailSerializerMixin, viewsets.ModelViewSet):
    queryset = Floor.objects.all()
    serializer_class = FloorSerializer
    detail_serializer_class = FloorDetailSerializer


class RoomViewSet(DetailSerializerMixin, viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer
    detail_serializer_class = RoomWithStaysSerializer


class ClientViewSet(DetailSerializerMixin, viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer
    detail_serializer_class = ClientDetailSerializer


class StayViewSet(viewsets.ModelViewSet):
    queryset = Stay.objects.all()
    serializer_class = StaySerializer

    # Заселение клиента: POST /api/stays/check-in/
    # тело: {"client": 5, "room": 4, "check_in": "2026-12-28"}  (check_in необязательно, по умолчанию сегодня)
    @action(detail=False, methods=['post'], url_path='check-in')
    def check_in(self, request):
        data = request.data.copy()
        data.setdefault('check_in', date.today().isoformat())
        data.pop('check_out', None)  # при заселении дата выселения неизвестна
        serializer = StaySerializer(data=data)
        serializer.is_valid(raise_exception=True)  # здесь работают все проверки
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # Выселение клиента: POST /api/stays/<id>/check-out/
    # тело: {"check_out": "2026-12-30"}  (необязательно, по умолчанию сегодня)
    @action(detail=True, methods=['post'], url_path='check-out')
    def check_out(self, request, pk=None):
        stay = self.get_object()
        if stay.check_out:
            raise ValidationError('Клиент уже выселен.')
        value = request.data.get('check_out')
        day = parse_date(value, 'check_out') if value else date.today()
        if day < stay.check_in:
            raise ValidationError(
                {'check_out': 'Дата выселения не может быть раньше даты заселения.'})
        stay.check_out = day
        stay.save()
        return Response(StaySerializer(stay).data)


class EmployeeViewSet(DetailSerializerMixin, viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    detail_serializer_class = EmployeeDetailSerializer

    # Приём на работу: POST /api/employees/hire/
    # тело: {"last_name": "...", "first_name": "...", "patronymic": "...", "hired_at": "2026-12-28"}
    @action(detail=False, methods=['post'])
    def hire(self, request):
        data = request.data.copy()
        data.setdefault('hired_at', date.today().isoformat())
        data.pop('fired_at', None)  # при приёме дата увольнения пустая
        serializer = EmployeeSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # Увольнение: POST /api/employees/<id>/fire/
    # тело: {"fired_at": "2026-12-30"}  (необязательно, по умолчанию сегодня)
    @action(detail=True, methods=['post'])
    def fire(self, request, pk=None):
        employee = self.get_object()
        if employee.fired_at:
            raise ValidationError('Сотрудник уже уволен.')
        value = request.data.get('fired_at')
        day = parse_date(value, 'fired_at') if value else date.today()
        if day < employee.hired_at:
            raise ValidationError(
                {'fired_at': 'Дата увольнения не может быть раньше даты приёма.'})
        employee.fired_at = day
        employee.save()
        employee.schedule.all().delete()  # уволенный больше не убирает этажи
        return Response(EmployeeSerializer(employee).data)

    # Изменение графика: POST /api/employees/<id>/set-schedule/
    # тело: {"weekday": 3, "floor": 2}  (0 = понедельник ... 6 = воскресенье)
    @action(detail=True, methods=['post'], url_path='set-schedule')
    def set_schedule(self, request, pk=None):
        employee = self.get_object()
        if employee.fired_at:
            raise ValidationError('Уволенному сотруднику нельзя назначить уборку.')
        weekday = parse_int(request.data.get('weekday'), 'weekday')
        if not 0 <= weekday <= 6:
            raise ValidationError({'weekday': 'День недели от 0 (пн) до 6 (вс).'})
        floor = get_object_or_404(
            Floor, pk=parse_int(request.data.get('floor'), 'floor'))

        # в разные дни сотрудник убирает разные этажи
        if employee.schedule.filter(floor=floor).exclude(weekday=weekday).exists():
            raise ValidationError(
                'Этот этаж уже закреплён за сотрудником в другой день недели.')

        # один день недели: одна запись (создаём или меняем этаж)
        item, created = CleaningSchedule.objects.update_or_create(
            employee=employee, weekday=weekday, defaults={'floor': floor})
        return Response(
            CleaningScheduleSerializer(item).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class CleaningScheduleViewSet(viewsets.ModelViewSet):
    queryset = CleaningSchedule.objects.all()
    serializer_class = CleaningScheduleSerializer