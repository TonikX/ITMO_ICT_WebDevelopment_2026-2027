from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from api_common.permissions import StaffOnly
from .models import (
    Floor,
    RoomType,
    Room,
    Client,
    Stay,
    Employee,
    CleaningSchedule,
    hotel_transaction,
)
from . import serializers as s


class HotelViewSet(viewsets.ModelViewSet):
    permission_classes = [StaffOnly]

    # Блокировка до чтения экземпляра предохраняет PATCH от потери параллельной правки.
    def update(self, request, *args, **kwargs):
        with hotel_transaction():
            return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        with hotel_transaction():
            return super().destroy(request, *args, **kwargs)


class FloorViewSet(HotelViewSet):
    queryset = Floor.objects.prefetch_related("rooms__room_type", "rooms__floor")
    serializer_class = s.FloorSerializer
    ordering_fields = ["number", "id"]


class RoomTypeViewSet(HotelViewSet):
    queryset = RoomType.objects.all()
    serializer_class = s.RoomTypeSerializer
    ordering_fields = ["capacity", "daily_rate", "id"]


class RoomViewSet(HotelViewSet):
    queryset = Room.objects.select_related("floor", "room_type")
    serializer_class = s.RoomSerializer
    search_fields = ["number", "phone"]
    ordering_fields = ["number", "id"]


class ClientViewSet(HotelViewSet):
    queryset = Client.objects.prefetch_related("stays__room", "stays__client")
    serializer_class = s.ClientSerializer
    search_fields = ["last_name", "first_name", "city"]
    ordering_fields = ["last_name", "first_name", "id"]


class StayViewSet(HotelViewSet):
    queryset = Stay.objects.select_related("client", "room")
    serializer_class = s.StaySerializer
    ordering_fields = ["check_in", "check_out", "id"]

    @action(detail=True, methods=["post"])
    def checkout(self, request, pk=None):
        data = s.validated(s.CheckoutInput, request.data)
        with hotel_transaction():
            stay = self.get_object()
            if stay.check_out:
                raise ValidationError("Клиент уже выселен.")
            stay.check_out = data.get("check_out", timezone.now())
            stay.save()
        return Response(self.get_serializer(stay).data)


class EmployeeViewSet(HotelViewSet):
    queryset = Employee.objects.prefetch_related("schedules__floor", "schedules__employee")
    serializer_class = s.EmployeeSerializer
    search_fields = ["last_name", "first_name"]
    ordering_fields = ["last_name", "hired_on", "id"]

    @action(detail=True, methods=["post"])
    def dismiss(self, request, pk=None):
        day = s.validated(s.DismissInput, request.data)["dismissed_on"]
        with hotel_transaction():
            employee = self.get_object()
            if employee.dismissed_on:
                raise ValidationError("Сотрудник уже уволен.")
            if day <= employee.hired_on or day > timezone.localdate():
                raise ValidationError(
                    "Дата увольнения должна быть после приёма и не позднее сегодня."
                )
            schedules = employee.schedules.filter(
                Q(effective_to__isnull=True) | Q(effective_to__gt=day)
            )
            # Будущие назначения не действовали; старые завершаем, сохраняя историю.
            schedules.filter(effective_from__gte=day).delete()
            for schedule in schedules.filter(effective_from__lt=day):
                schedule.effective_to = day
                schedule.save()
            employee.dismissed_on = day
            employee.save()
        employee = self.get_queryset().get(pk=employee.pk)  # обновить prefetch после изменений
        return Response(self.get_serializer(employee).data)


class ScheduleViewSet(HotelViewSet):
    queryset = CleaningSchedule.objects.select_related("employee", "floor")
    serializer_class = s.ScheduleSerializer
    ordering_fields = ["weekday", "effective_from", "id"]

    def perform_update(self, serializer):
        with hotel_transaction():
            if serializer.instance.effective_from <= timezone.localdate():
                raise ValidationError(
                    "Действовавшее расписание меняется через reschedule с сохранением истории."
                )
            serializer.save()

    def perform_destroy(self, instance):
        with hotel_transaction():
            if instance.effective_from <= timezone.localdate():
                raise ValidationError(
                    "Историческое расписание удалять нельзя; завершите его через reschedule или dismiss."
                )
            instance.delete()

    @action(detail=True, methods=["post"])
    def reschedule(self, request, pk=None):
        data = s.validated(s.RescheduleInput, request.data)
        day = data["effective_from"]
        with hotel_transaction():
            previous = self.get_object()
            if (
                day < timezone.localdate()
                or day <= previous.effective_from
                or (previous.effective_to and day >= previous.effective_to)
            ):
                raise ValidationError(
                    "Новая версия начинается не раньше сегодня и строго внутри старого периода."
                )
            end = previous.effective_to
            previous.effective_to = day
            previous.save()
            new = CleaningSchedule.objects.create(
                employee=previous.employee,
                floor=data["floor"],
                weekday=data.get("weekday", previous.weekday),
                effective_from=day,
                effective_to=end,
            )
        return Response(self.get_serializer(new).data, status=status.HTTP_201_CREATED)
