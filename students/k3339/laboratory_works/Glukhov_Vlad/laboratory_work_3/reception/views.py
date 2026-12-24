from collections import Counter
from datetime import date, timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import filters, mixins, permissions, serializers, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from .models import CleaningShift, Employee, Floor, Guest, Room, Stay
from .serializers import (
    CheckoutSerializer, EmployeeSerializer, FloorSerializer, GuestSerializer, PeriodSerializer,
    RoomSerializer, ShiftSerializer, StaySerializer, FloorDetailSerializer, GuestDetailSerializer,
)


class StaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.method in permissions.SAFE_METHODS or request.user.is_staff)


class FloorViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    queryset = Floor.objects.all()

    def get_serializer_class(self):
        return FloorDetailSerializer if self.action == "retrieve" else FloorSerializer

    permission_classes = [StaffOrReadOnly]


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.select_related("floor")
    serializer_class = RoomSerializer
    permission_classes = [StaffOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ["number", "phone"]

    def destroy(self, request, *args, **kwargs):
        room = self.get_object()
        if room.stays.exists():
            raise serializers.ValidationError({"room": "У номера есть история проживания."})
        return super().destroy(request, *args, **kwargs)


class GuestViewSet(viewsets.ModelViewSet):
    queryset = Guest.objects.all()

    def get_serializer_class(self):
        return GuestDetailSerializer if self.action == "retrieve" else GuestSerializer

    permission_classes = [permissions.IsAdminUser]
    filter_backends = [filters.SearchFilter]
    search_fields = ["last_name", "first_name", "city", "passport_number"]

    def destroy(self, request, *args, **kwargs):
        guest = self.get_object()
        if guest.stays.exists():
            raise serializers.ValidationError({"guest": "У постояльца есть история проживания."})
        return super().destroy(request, *args, **kwargs)


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    permission_classes = [permissions.IsAdminUser]

    def destroy(self, request, *args, **kwargs):
        employee = self.get_object()
        employee.active = False
        employee.save(update_fields=["active"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class ShiftViewSet(viewsets.ModelViewSet):
    queryset = CleaningShift.objects.filter(employee__active=True).select_related("employee", "floor")
    serializer_class = ShiftSerializer
    permission_classes = [permissions.IsAdminUser]


class StayViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Stay.objects.select_related("guest", "room")
    serializer_class = StaySerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list" and self.request.query_params.get("active") == "1":
            queryset = queryset.filter(check_out__isnull=True)
        return queryset

    @transaction.atomic
    def perform_create(self, serializer):
        data = serializer.validated_data
        room = Room.objects.select_for_update().get(pk=data["room"].pk)
        guest = Guest.objects.select_for_update().get(pk=data["guest"].pk)
        overlapping = Stay.objects.filter(Q(check_out__isnull=True) | Q(check_out__gt=data["check_in"]))
        if overlapping.filter(room=room).exists():
            raise serializers.ValidationError({"room": "Номер занят или пересекается с существующей записью."})
        if overlapping.filter(guest=guest).exists():
            raise serializers.ValidationError({"guest": "У гостя уже есть проживание на этот период."})
        serializer.save(room=room, guest=guest, daily_rate=room.daily_rate)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def checkout(self, request, pk=None):
        stay = get_object_or_404(Stay.objects.select_for_update(), pk=pk)
        data = CheckoutSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        check_out = data.validated_data.get("check_out", timezone.localdate())
        if stay.check_out is not None or check_out <= stay.check_in:
            raise serializers.ValidationError({"check_out": "Проживание должно быть открытым, выезд позже даты заселения."})
        stay.check_out = check_out
        stay.save(update_fields=["check_out"])
        return Response(self.get_serializer(stay).data)


def visits_in_period(start, end):
    if start > timezone.localdate():
        return Stay.objects.none()
    return Stay.objects.filter(check_in__lt=end).filter(Q(check_out__isnull=True) | Q(check_out__gt=start))


def period(query):
    serializer = PeriodSerializer(data=query)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data["start"], serializer.validated_data["end"]


class LookupFields(serializers.Serializer):
    city = serializers.CharField(required=False, max_length=120)
    room = serializers.IntegerField(required=False, min_value=1)
    guest = serializers.IntegerField(required=False, min_value=1)
    weekday = serializers.ChoiceField(choices=CleaningShift.Day.choices, required=False)


@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def lookup(request, kind):
    query = LookupFields(data=request.query_params)
    query.is_valid(raise_exception=True)
    data = query.validated_data
    if kind == "city":
        city = data.get("city")
        if not city:
            raise serializers.ValidationError({"city": "Укажите город."})
        return Response({"city": city, "count": Guest.objects.filter(city__iexact=city, stays__isnull=False).distinct().count()})

    if kind == "room-visits":
        room = get_object_or_404(Room, pk=data.get("room"))
        start, end = period(request.query_params)
        visits = visits_in_period(start, end).filter(room=room).select_related("guest", "room")
        return Response(StaySerializer(visits, many=True).data)

    if kind == "cleaners":
        guest = get_object_or_404(Guest, pk=data.get("guest"))
        stay = guest.stays.filter(check_out__isnull=True).select_related("room").first()
        if stay is None:
            return Response([])
        if "weekday" not in data:
            raise serializers.ValidationError({"weekday": "Укажите день недели от 1 до 7."})
        shifts = CleaningShift.objects.filter(
            floor_id=stay.room.floor_id, weekday=data["weekday"], employee__active=True,
        ).select_related("employee", "floor")
        return Response(ShiftSerializer(shifts, many=True).data)

    if kind == "co-guests":
        guest = get_object_or_404(Guest, pk=data.get("guest"))
        start, end = period(request.query_params)
        result = Q(pk__in=[])
        for stay in visits_in_period(start, end).filter(guest=guest):
            shared = visits_in_period(max(start, stay.check_in), min(end, stay.check_out or end))
            result |= Q(stays__in=shared)
        matches = Guest.objects.filter(result).exclude(pk=guest.pk).distinct().values("id", "first_name", "last_name", "patronymic", "city")
        return Response(list(matches))

    return Response(status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
def availability(request):
    today = timezone.localdate()
    occupied = visits_in_period(today, today + timedelta(days=1)).values("room_id")
    free_rooms = Room.objects.select_related("floor").exclude(pk__in=occupied)
    return Response({"date": today, "count": free_rooms.count(), "rooms": RoomSerializer(free_rooms, many=True).data})


class QuarterSerializer(serializers.Serializer):
    quarter = serializers.IntegerField(min_value=1, max_value=4)


@api_view(["GET"])
@permission_classes([permissions.IsAdminUser])
def quarterly_report(request):
    query = QuarterSerializer(data=request.query_params)
    query.is_valid(raise_exception=True)
    quarter = query.validated_data["quarter"]
    today = timezone.localdate()
    start = date(today.year, (quarter - 1) * 3 + 1, 1)
    end = date(today.year + 1, 1, 1) if quarter == 4 else date(today.year, quarter * 3 + 1, 1)
    rooms = {
        room.id: {"number": room.number, "floor": room.floor.number, "guests": set(), "revenue": Decimal(0)}
        for room in Room.objects.select_related("floor")
    }
    for stay in visits_in_period(start, end):
        row = rooms[stay.room_id]
        row["guests"].add(stay.guest_id)
        nights = max(0, (min(stay.check_out or today, end) - max(stay.check_in, start)).days)
        row["revenue"] += nights * stay.daily_rate
    total = sum((row["revenue"] for row in rooms.values()), Decimal(0))
    floors = Counter({number: 0 for number in Floor.objects.values_list("number", flat=True)})
    floors.update(row["floor"] for row in rooms.values())
    for row in rooms.values():
        row["guest_count"] = len(row.pop("guests"))
        row["revenue"] = f"{row['revenue']:.2f}"
    return Response({"year": today.year, "quarter": quarter, "rooms": list(rooms.values()),
                     "rooms_per_floor": dict(floors), "total_revenue": f"{total:.2f}"})
