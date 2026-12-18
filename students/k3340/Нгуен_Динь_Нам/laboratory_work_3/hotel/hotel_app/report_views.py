from datetime import date, timedelta
from decimal import Decimal
from collections import defaultdict
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from .models import (
    Floor,
    Room,
    Client,
    Stay,
    CleaningSchedule
)

from .serializers import (
    ClientSerializer,
    RoomSerializer,
    EmployeeSerializer
)

class RoomClientsParamsSerializer(serializers.Serializer):
    room = serializers.CharField(max_length=10)
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_from"] > attrs["date_to"]:
            raise serializers.ValidationError(
                "Дата начала не может быть позже даты окончания."
            )

        return attrs

class RoomClientsReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        params = RoomClientsParamsSerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)

        data = params.validated_data

        room = get_object_or_404(
            Room,
            number=data["room"]
        )

        clients = Client.objects.filter(
            Q(stays__check_out__isnull=True)
            | Q(stays__check_out__gt=data["date_from"]),
            stays__room=room,
            stays__check_in__lte=data["date_to"]
        ).distinct().order_by("id")

        return Response({
            "room": room.number,
            "date_from": data["date_from"],
            "date_to": data["date_to"],
            "count": clients.count(),
            "clients": ClientSerializer(
                clients,
                many=True
            ).data
        })

class CityClientsParamsSerializer(serializers.Serializer):
    city = serializers.CharField(max_length=100)

class CityClientsReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        params = CityClientsParamsSerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)

        city = params.validated_data["city"]

        clients = Client.objects.filter(
            city__iexact=city,
            stays__isnull=False
        ).distinct().order_by("id")

        return Response({
            "city": city,
            "count": clients.count(),
            "clients": ClientSerializer(
                clients,
                many=True
            ).data
        })

class ClientPeriodParamsSerializer(serializers.Serializer):
    client_id = serializers.IntegerField(min_value=1)
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    def validate(self, attrs):
        if attrs["date_from"] > attrs["date_to"]:
            raise serializers.ValidationError(
                "Дата начала не может быть позже даты окончания."
            )

        return attrs

class CleanersParamsSerializer(ClientPeriodParamsSerializer):
    weekday = serializers.IntegerField(
        min_value=1,
        max_value=7
    )

class CleanersReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        params = CleanersParamsSerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)

        data = params.validated_data

        client = get_object_or_404(
            Client,
            pk=data["client_id"]
        )

        date_from = data["date_from"]
        date_to = data["date_to"]
        weekday = data["weekday"]

        stays = Stay.objects.filter(
            Q(check_out__isnull=True)
            | Q(check_out__gt=date_from),
            client=client,
            check_in__lte=date_to
        ).select_related("room__floor")

        employees = {}
        assignments = []

        for stay in stays:
            start = max(stay.check_in, date_from)
            end = date_to

            if stay.check_out is not None:
                end = min(
                    end,
                    stay.check_out - timedelta(days=1)
                )

            schedules = CleaningSchedule.objects.filter(
                Q(valid_to__isnull=True)
                | Q(valid_to__gte=start),
                floor=stay.room.floor,
                weekday=weekday,
                valid_from__lte=end
            ).select_related("employee").order_by("id")

            for schedule in schedules:
                employee = schedule.employee

                valid_start = max(
                    start,
                    schedule.valid_from,
                    employee.hire_date
                )

                valid_end = end

                if schedule.valid_to is not None:
                    valid_end = min(
                        valid_end,
                        schedule.valid_to
                    )

                if employee.dismissal_date is not None:
                    valid_end = min(
                        valid_end,
                        employee.dismissal_date
                    )

                if valid_start > valid_end:
                    continue

                days_until_weekday = (
                    weekday - valid_start.isoweekday()
                ) % 7

                cleaning_date = valid_start + timedelta(
                    days=days_until_weekday
                )

                if cleaning_date <= valid_end:
                    employees[employee.pk] = employee

                    assignments.append({
                        "employee_id": employee.pk,
                        "room": stay.room.number,
                        "floor": stay.room.floor.number,
                        "first_matching_date": cleaning_date
                    })

        return Response({
            "client": ClientSerializer(client).data,
            "weekday": weekday,
            "date_from": date_from,
            "date_to": date_to,
            "count": len(employees),
            "employees": EmployeeSerializer(
                list(employees.values()),
                many=True
            ).data,
            "assignments": assignments
        })

class FreeRoomsParamsSerializer(serializers.Serializer):
    date = serializers.DateField(
        required=False,
        default=timezone.localdate
    )


class FreeRoomsReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        params = FreeRoomsParamsSerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)

        target_date = params.validated_data["date"]

        occupied_room_ids = Stay.objects.filter(
            Q(check_out__isnull=True)
            | Q(check_out__gt=target_date),
            check_in__lte=target_date
        ).values_list("room_id", flat=True)

        free_rooms = Room.objects.exclude(
            pk__in=occupied_room_ids
        ).order_by("number")

        total_rooms = Room.objects.count()
        free_count = free_rooms.count()

        return Response({
            "date": target_date,
            "total_rooms": total_rooms,
            "occupied_count": total_rooms - free_count,
            "free_count": free_count,
            "free_rooms": RoomSerializer(
                free_rooms,
                many=True
            ).data
        })

class SamePeriodClientsReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        params = ClientPeriodParamsSerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)

        data = params.validated_data

        client = get_object_or_404(
            Client,
            pk=data["client_id"]
        )

        date_from = data["date_from"]
        date_to = data["date_to"]

        client_stays = Stay.objects.filter(
            Q(check_out__isnull=True)
            | Q(check_out__gt=date_from),
            client=client,
            check_in__lte=date_to
        )

        conditions = Q(pk__in=[])

        for stay in client_stays:
            start = max(stay.check_in, date_from)

            condition = (
                Q(check_out__isnull=True)
                | Q(check_out__gt=start)
            ) & Q(check_in__lte=date_to)

            if stay.check_out is not None:
                condition &= Q(
                    check_in__lt=stay.check_out
                )

            conditions |= condition

        matching_stays = Stay.objects.filter(
            conditions
        ).exclude(client=client)

        clients = Client.objects.filter(
            pk__in=matching_stays.values_list(
                "client_id",
                flat=True
            )
        ).order_by("id")

        return Response({
            "client": ClientSerializer(client).data,
            "date_from": date_from,
            "date_to": date_to,
            "count": clients.count(),
            "clients": ClientSerializer(
                clients,
                many=True
            ).data
        })
        
class QuarterlyReportParamsSerializer(serializers.Serializer):
    year = serializers.IntegerField(
        min_value=1,
        max_value=9998,
        required=False,
        default=lambda: timezone.localdate().year
    )

    quarter = serializers.IntegerField(
        min_value=1,
        max_value=4
    )

    as_of = serializers.DateField(
        required=False,
        default=timezone.localdate
    )
    
def calculate_occupied_days(intervals):
    if not intervals:
        return 0

    intervals = sorted(intervals)

    current_start, current_end = intervals[0]

    total_days = 0

    for start, end in intervals[1:]:
        if start <= current_end:
            current_end = max(current_end, end)
        else:
            total_days += (
                current_end - current_start
            ).days

            current_start = start
            current_end = end

    total_days += (current_end - current_start).days

    return total_days

class QuarterlyReportView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        params = QuarterlyReportParamsSerializer(
            data=request.query_params
        )
        params.is_valid(raise_exception=True)

        data = params.validated_data

        year = data["year"]
        quarter = data["quarter"]
        as_of = data["as_of"]

        start_month = (quarter - 1) * 3 + 1

        period_start = date(year, start_month, 1)

        if quarter == 4:
            period_end = date(year + 1, 1, 1)
        else:
            period_end = date(year, start_month + 3, 1)

        calculation_end = max(
            period_start,
            min(period_end, as_of)
        )

        stays = Stay.objects.none()

        if calculation_end > period_start:
            stays = Stay.objects.filter(
                Q(check_out__isnull=True)
                | Q(check_out__gt=period_start),
                check_in__lt=calculation_end
            )

        room_clients = defaultdict(set)
        room_intervals = defaultdict(list)

        for stay in stays:
            start = max(
                stay.check_in,
                period_start
            )

            end = min(
                stay.check_out or calculation_end,
                calculation_end
            )

            if start < end:
                room_clients[stay.room_id].add(
                    stay.client_id
                )

                room_intervals[stay.room_id].append(
                    (start, end)
                )

        rooms = Room.objects.select_related(
            "room_type", "floor"
        ).order_by("number")

        room_statistics = []
        total_income = Decimal("0.00")

        for room in rooms:
            occupied_days = calculate_occupied_days(
                room_intervals[room.pk]
            )

            price = room.room_type.price_per_day
            income = price * occupied_days

            total_income += income

            room_statistics.append({
                "room": room.number,
                "floor": room.floor.number,
                "room_type": room.room_type.name,
                "clients_count": len(
                    room_clients[room.pk]
                ),
                "occupied_days": occupied_days,
                "price_per_day": str(price),
                "income": str(income)
            })

        floors = Floor.objects.annotate(
            rooms_count=Count("rooms")
        ).order_by("number")

        floor_statistics = [
            {
                "floor": floor.number,
                "rooms_count": floor.rooms_count
            }
            for floor in floors
        ]

        return Response({
            "year": year,
            "quarter": quarter,
            "date_from": period_start,
            "date_to": period_end - timedelta(days=1),
            "as_of": as_of,
            "calculation_end_exclusive": calculation_end,
            "rooms": room_statistics,
            "floors": floor_statistics,
            "total_rooms": len(room_statistics),
            "total_income": str(total_income)
        })