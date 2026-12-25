import csv

from django.db.models import Q
from django.db.models.functions import Collate, Lower
from django.http import HttpResponse
from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .analytics import quarterly_report, vacant_rooms
from .models import CleaningSchedule, Employee, Floor, Guest, Room, RoomType, Stay, StayGuest, overlaps
from .serializers import (
    CleaningScheduleSerializer,
    DateActionSerializer,
    EmployeeSerializer,
    FloorSerializer,
    GuestSerializer,
    ReplaceScheduleSerializer,
    RoomSerializer,
    RoomTypeSerializer,
    StayGuestSerializer,
    StaySerializer,
)
from .transactions import hotel_transaction


class HotelViewSet(viewsets.ModelViewSet):
    @hotel_transaction
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @hotel_transaction
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)

    @hotel_transaction
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class FloorViewSet(HotelViewSet):
    queryset = Floor.objects.all()
    serializer_class = FloorSerializer


class RoomTypeViewSet(HotelViewSet):
    queryset = RoomType.objects.all()
    serializer_class = RoomTypeSerializer


class RoomViewSet(HotelViewSet):
    queryset = Room.objects.select_related("floor", "room_type").prefetch_related("stays")
    serializer_class = RoomSerializer


class GuestViewSet(HotelViewSet):
    queryset = Guest.objects.all()
    serializer_class = GuestSerializer


class StayViewSet(HotelViewSet):
    queryset = Stay.objects.select_related("room__room_type").prefetch_related("guests", "memberships__guest")
    serializer_class = StaySerializer

    @action(detail=True, methods=["post"])
    @hotel_transaction
    def checkout(self, request, pk=None):
        stay = self.get_object()
        if stay.check_out:
            raise ValidationError("Клиенты уже выселены.")
        form = DateActionSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        stay.check_out = form.validated_data["date"]
        stay.save()
        return Response(self.get_serializer(stay).data)


class StayGuestViewSet(HotelViewSet):
    queryset = StayGuest.objects.select_related("guest", "stay__room__room_type")
    serializer_class = StayGuestSerializer

    def perform_update(self, serializer):
        if (
            "stay" in serializer.validated_data
            and serializer.validated_data["stay"].pk != serializer.instance.stay_id
        ):
            raise ValidationError(
                "Нельзя переносить гостя между заселениями. Измените состав через заселение."
            )
        serializer.save()

    def perform_destroy(self, instance):
        if instance.stay.memberships.count() <= 1:
            raise ValidationError("Нельзя удалить последнего гостя. Удалите ошибочное заселение целиком.")
        instance.delete()


class EmployeeViewSet(HotelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    @action(detail=True, methods=["post"])
    @hotel_transaction
    def dismiss(self, request, pk=None):
        form = DateActionSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        employee = services.dismiss(self.get_object(), form.validated_data["date"])
        return Response(self.get_serializer(employee).data)

    @action(detail=True, methods=["post"], url_path="schedule")
    @hotel_transaction
    def schedule(self, request, pk=None):
        form = ReplaceScheduleSerializer(data=request.data)
        form.is_valid(raise_exception=True)
        result = services.replace_schedule(self.get_object(), **form.validated_data)
        return Response(CleaningScheduleSerializer(result, many=True).data)


class CleaningScheduleViewSet(HotelViewSet):
    queryset = CleaningSchedule.objects.select_related("employee", "floor")
    serializer_class = CleaningScheduleSerializer


class PeriodParams(serializers.Serializer):
    start = serializers.DateField()
    end = serializers.DateField()
    room_id = serializers.PrimaryKeyRelatedField(queryset=Room.objects.all(), required=False)
    guest_id = serializers.PrimaryKeyRelatedField(queryset=Guest.objects.all(), required=False)

    def validate(self, attrs):
        if attrs["end"] <= attrs["start"]:
            raise ValidationError("end должен быть позже start; конец периода не включается.")
        return attrs


def period(request, required):
    form = PeriodParams(data=request.query_params)
    form.is_valid(raise_exception=True)
    if required not in form.validated_data:
        raise ValidationError({required: "Обязательный параметр."})
    return form.validated_data


class RoomHistoryView(APIView):
    def get(self, request):
        params = period(request, "room_id")
        stays = overlaps(StayViewSet.queryset.filter(room=params["room_id"]), params["start"], params["end"])
        return Response(StaySerializer(stays, many=True).data)


class CityGuestsView(APIView):
    def get(self, request):
        city = request.query_params.get("city", "").strip()
        if not city:
            raise ValidationError({"city": "Укажите город."})
        guests = (
            Guest.objects.annotate(city_key=Lower(Collate("memberships__origin_city", "und-x-icu")))
            .filter(city_key=city.lower())
            .distinct()
        )
        return Response(
            {"city": city, "client_count": guests.count(), "guests": GuestSerializer(guests, many=True).data}
        )


class CleanerParams(serializers.Serializer):
    guest_id = serializers.PrimaryKeyRelatedField(queryset=Guest.objects.all())
    date = serializers.DateField()
    weekday = serializers.IntegerField(min_value=1, max_value=7, required=False)

    def validate(self, attrs):
        if "weekday" in attrs and attrs["weekday"] != attrs["date"].isoweekday():
            raise ValidationError("День недели не совпадает с указанной датой.")
        return attrs


class CleanersView(APIView):
    def get(self, request):
        form = CleanerParams(data=request.query_params)
        form.is_valid(raise_exception=True)
        params = form.validated_data
        day = params["date"]
        stays = Stay.objects.filter(guests=params["guest_id"], check_in__lte=day).filter(
            Q(check_out__isnull=True) | Q(check_out__gt=day)
        )
        schedules = (
            CleaningSchedule.objects.filter(
                floor_id__in=stays.values("room__floor_id"), weekday=day.isoweekday(), valid_from__lte=day
            )
            .filter(Q(valid_to__isnull=True) | Q(valid_to__gt=day))
            .select_related("employee")
        )
        return Response(
            {
                "date": day,
                "weekday": day.isoweekday(),
                "assignments": CleaningScheduleSerializer(schedules, many=True).data,
            }
        )


class VacanciesView(APIView):
    def get(self, request):
        form = DateActionSerializer(data={"date": request.query_params.get("date", timezone.localdate())})
        form.is_valid(raise_exception=True)
        rooms = vacant_rooms(form.validated_data["date"])
        return Response(
            {
                "date": form.validated_data["date"],
                "free_rooms": rooms.count(),
                "rooms": RoomSerializer(rooms, many=True).data,
            }
        )


class ConcurrentGuestsView(APIView):
    def get(self, request):
        params = period(request, "guest_id")
        target = params["guest_id"]
        target_stays = overlaps(Stay.objects.filter(guests=target), params["start"], params["end"])
        condition = Q(pk__in=[])
        for stay in target_stays:
            left, right = (
                max(stay.check_in, params["start"]),
                min(stay.check_out or params["end"], params["end"]),
            )
            condition |= Q(stay__check_in__lt=right) & (
                Q(stay__check_out__isnull=True) | Q(stay__check_out__gt=left)
            )
        members = StayGuest.objects.filter(condition).exclude(guest=target).select_related("guest")
        rows = []
        seen = set()
        for member in members:
            key = (member.guest_id, member.origin_city)
            if key not in seen:
                rows.append({"guest": GuestSerializer(member.guest).data, "origin_city": member.origin_city})
                seen.add(key)
        return Response({"client_count": len({m["guest"]["id"] for m in rows}), "clients": rows})


class QuarterParams(serializers.Serializer):
    quarter = serializers.IntegerField(min_value=1, max_value=4)
    as_of = serializers.DateField(required=False)


class QuarterlyReportView(APIView):
    def get(self, request):
        form = QuarterParams(data=request.query_params)
        form.is_valid(raise_exception=True)
        try:
            report = quarterly_report(**form.validated_data)
        except ValueError as exc:
            raise ValidationError(str(exc)) from exc
        if request.query_params.get("export") == "csv":
            response = HttpResponse(content_type="text/csv; charset=utf-8")
            response["Content-Disposition"] = f'attachment; filename="hotel-quarter-{report["quarter"]}.csv"'
            response.write("\ufeff")
            writer = csv.writer(response)
            writer.writerow(["Год", report["year"], "Квартал", report["quarter"]])
            writer.writerow(["Номер", "Этаж", "Клиентов", "Доход, руб."])
            for row in report["rooms"]:
                writer.writerow([row["room_number"], row["floor"], row["client_count"], row["revenue"]])
            writer.writerow(["Итого", "", "", report["total_revenue"]])
            writer.writerow([])
            writer.writerow(["Этаж", "Количество номеров"])
            for floor in report["floors"]:
                writer.writerow([floor["number"], floor["room_count"]])
            return response
        return Response(report)
