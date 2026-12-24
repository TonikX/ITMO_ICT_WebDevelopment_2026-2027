from django.shortcuts import render

# Create your views here.
from datetime import date, timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import RoomType, Floor, Room, Client, Stay, Staff, CleaningSchedule
from .serializers import (
    RoomTypeSerializer,
    RoomTypeWithRoomsSerializer,
    FloorSerializer,
    FloorWithRoomsSerializer,
    RoomSerializer,
    ClientSerializer,
    ClientWithStaysSerializer,
    StaySerializer,
    StaffSerializer,
    StaffWithScheduleSerializer,
    CleaningScheduleSerializer,
    DismissStaffSerializer,
    CheckOutSerializer,
)


def parse_iso_date(raw_value, param_name):
    if not raw_value:
        raise ValidationError({param_name: f"Параметр '{param_name}' обязателен (формат YYYY-MM-DD)."})
    try:
        return date.fromisoformat(raw_value)
    except ValueError:
        raise ValidationError({param_name: "Неверный формат даты. Используйте YYYY-MM-DD."})


# --- CRUD ViewSets + вложенные GET (1:N и M2M) + действия администратора ---

class RoomTypeViewSet(viewsets.ModelViewSet):
    queryset = RoomType.objects.all()
    serializer_class = RoomTypeSerializer

    @action(detail=False, methods=["get"], url_path="with-rooms")
    def with_rooms(self, request):
        queryset = RoomType.objects.prefetch_related("rooms__floor", "rooms__room_type")
        serializer = RoomTypeWithRoomsSerializer(queryset, many=True)
        return Response(serializer.data)


class FloorViewSet(viewsets.ModelViewSet):
    queryset = Floor.objects.all()
    serializer_class = FloorSerializer

    @action(detail=False, methods=["get"], url_path="with-rooms")
    def with_rooms(self, request):
        queryset = Floor.objects.prefetch_related("rooms__room_type", "rooms__floor")
        serializer = FloorWithRoomsSerializer(queryset, many=True)
        return Response(serializer.data)


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.select_related("floor", "room_type").all()
    serializer_class = RoomSerializer


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer

    @action(detail=False, methods=["get"], url_path="with-stays")
    def with_stays(self, request):
        queryset = Client.objects.prefetch_related("stays__room__floor", "stays__room__room_type")
        serializer = ClientWithStaysSerializer(queryset, many=True)
        return Response(serializer.data)


class StayViewSet(viewsets.ModelViewSet):
    queryset = Stay.objects.select_related("client", "room__room_type", "room__floor").all()
    serializer_class = StaySerializer

    @action(detail=True, methods=["post"], url_path="check-out")
    def check_out(self, request, pk=None):
        stay = self.get_object()
        if stay.check_out_date is not None:
            return Response(
                {"detail": "Клиент уже выселен из этого номера."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = CheckOutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        check_out_date = serializer.validated_data["check_out_date"]

        if check_out_date < stay.check_in_date:
            return Response(
                {"check_out_date": "Дата выселения не может быть раньше даты поселения."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        stay.check_out_date = check_out_date
        stay.save(update_fields=["check_out_date"])
        return Response(StaySerializer(stay).data)


class StaffViewSet(viewsets.ModelViewSet):
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer

    @action(detail=False, methods=["get"], url_path="with-schedule")
    def with_schedule(self, request):
        queryset = Staff.objects.prefetch_related("cleaning_schedules__floor")
        serializer = StaffWithScheduleSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["post"], url_path="dismiss")
    def dismiss(self, request, pk=None):
        staff = self.get_object()
        if not staff.is_active:
            return Response(
                {"detail": "Служащий уже уволен."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = DismissStaffSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dismissal_date = serializer.validated_data["dismissal_date"]

        if dismissal_date < staff.hire_date:
            return Response(
                {"dismissal_date": "Дата увольнения не может быть раньше даты приёма."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            staff.is_active = False
            staff.dismissal_date = dismissal_date
            staff.save(update_fields=["is_active", "dismissal_date"])
            deleted_schedules, _ = staff.cleaning_schedules.all().delete()

        return Response(
            {
                "staff": StaffSerializer(staff).data,
                "deleted_schedule_entries": deleted_schedules,
            }
        )


class CleaningScheduleViewSet(viewsets.ModelViewSet):
    queryset = CleaningSchedule.objects.select_related("staff", "floor").all()
    serializer_class = CleaningScheduleSerializer


# --- Аналитические запросы по варианту 1 ---

class RoomClientsAnalyticsView(APIView):
    """1. Клиенты, проживавшие в заданном номере в заданный период времени."""

    def get(self, request):
        room_id = request.query_params.get("room_id")
        room_number = request.query_params.get("room_number")
        start_date = parse_iso_date(request.query_params.get("start_date"), "start_date")
        end_date = parse_iso_date(request.query_params.get("end_date"), "end_date")

        if end_date < start_date:
            raise ValidationError({"end_date": "Конечная дата не может быть раньше начальной."})

        if room_id:
            room = get_object_or_404(Room, pk=room_id)
        elif room_number:
            room = get_object_or_404(Room, room_number=room_number)
        else:
            raise ValidationError({"room": "Укажите параметр 'room_id' или 'room_number'."})

        clients = Client.objects.filter(
            stays__room=room,
            stays__check_in_date__lte=end_date,
        ).filter(
            Q(stays__check_out_date__isnull=True) | Q(stays__check_out_date__gte=start_date)
        ).distinct()

        return Response(
            {
                "room": RoomSerializer(room).data,
                "period": {"start_date": start_date, "end_date": end_date},
                "clients_count": clients.count(),
                "clients": ClientSerializer(clients, many=True).data,
            }
        )


class ClientsByCityAnalyticsView(APIView):
    """2. Количество клиентов, прибывших из заданного города."""

    def get(self, request):
        city = request.query_params.get("city", "").strip()
        if not city:
            raise ValidationError({"city": "Укажите параметр 'city'."})

        clients = Client.objects.filter(stays__arrival_city__iexact=city).distinct()
        return Response(
            {
                "arrival_city": city,
                "clients_count": clients.count(),
                "clients": ClientSerializer(clients, many=True).data,
            }
        )


class ClientCleanerAnalyticsView(APIView):
    """3. Кто из служащих убирал номер указанного клиента в заданный день недели."""

    def get(self, request):
        client_id = request.query_params.get("client_id")
        raw_day = request.query_params.get("day_of_week")
        raw_date = request.query_params.get("date")

        if not client_id:
            raise ValidationError({"client_id": "Укажите параметр 'client_id'."})
        if not raw_day:
            raise ValidationError({"day_of_week": "Укажите параметр 'day_of_week' (1–7)."})

        try:
            day_of_week = int(raw_day)
            if not 1 <= day_of_week <= 7:
                raise ValueError
        except ValueError:
            raise ValidationError({"day_of_week": "День недели должен быть целым числом от 1 до 7."})

        client = get_object_or_404(Client, pk=client_id)

        stays_qs = Stay.objects.select_related("room__floor").filter(client=client)
        if raw_date:
            target_date = parse_iso_date(raw_date, "date")
            stay = stays_qs.filter(
                check_in_date__lte=target_date,
            ).filter(
                Q(check_out_date__isnull=True) | Q(check_out_date__gte=target_date)
            ).first()
        else:
            stay = stays_qs.filter(check_out_date__isnull=True).first() or stays_qs.first()

        if not stay:
            return Response(
                {"detail": "У указанного клиента не найдено проживание."},
                status=status.HTTP_404_NOT_FOUND,
            )

        schedule = (
            CleaningSchedule.objects.select_related("staff", "floor")
            .filter(floor=stay.room.floor, day_of_week=day_of_week, staff__is_active=True)
            .first()
        )
        if not schedule:
            return Response(
                {"detail": "На этот этаж в указанный день недели служащий не назначен."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            {
                "client": ClientSerializer(client).data,
                "room_number": stay.room.room_number,
                "floor": stay.room.floor.number,
                "day_of_week": day_of_week,
                "day_of_week_display": schedule.get_day_of_week_display(),
                "staff": StaffSerializer(schedule.staff).data,
            }
        )


class FreeRoomsAnalyticsView(APIView):
    """4. Количество свободных номеров в гостинице."""

    def get(self, request):
        occupied_room_ids = Stay.objects.filter(
            check_out_date__isnull=True
        ).values("room_id")
        free_rooms = (
            Room.objects.select_related("floor", "room_type")
            .exclude(id__in=occupied_room_ids)
        )
        return Response(
            {
                "free_rooms_count": free_rooms.count(),
                "total_rooms_count": Room.objects.count(),
                "free_rooms": RoomSerializer(free_rooms, many=True).data,
            }
        )


class SamePeriodClientsAnalyticsView(APIView):
    """5. Клиенты (с городом), проживавшие в те же дни, что и заданный клиент, в указанный период."""

    def get(self, request):
        client_id = request.query_params.get("client_id")
        start_date = parse_iso_date(request.query_params.get("start_date"), "start_date")
        end_date = parse_iso_date(request.query_params.get("end_date"), "end_date")

        if not client_id:
            raise ValidationError({"client_id": "Укажите параметр 'client_id'."})
        if end_date < start_date:
            raise ValidationError({"end_date": "Конечная дата не может быть раньше начальной."})

        target_client = get_object_or_404(Client, pk=client_id)

        target_stays = Stay.objects.filter(
            client=target_client,
            check_in_date__lte=end_date,
        ).filter(
            Q(check_out_date__isnull=True) | Q(check_out_date__gte=start_date)
        )

        overlap_filter = Q()
        has_intervals = False
        for stay in target_stays:
            c_start = max(stay.check_in_date, start_date)
            c_end = min(stay.check_out_date or end_date, end_date)
            if c_start <= c_end:
                has_intervals = True
                overlap_filter |= Q(
                    stays__check_in_date__lte=c_end
                ) & (
                    Q(stays__check_out_date__isnull=True) | Q(stays__check_out_date__gte=c_start)
                )

        if has_intervals:
            co_clients = (
                Client.objects.exclude(pk=target_client.pk)
                .filter(overlap_filter)
                .distinct()
            )
        else:
            co_clients = Client.objects.none()

        return Response(
            {
                "target_client": ClientSerializer(target_client).data,
                "period": {"start_date": start_date, "end_date": end_date},
                "clients_count": co_clients.count(),
                "clients": ClientSerializer(co_clients, many=True).data,
            }
        )


class QuarterlyReportView(APIView):
    """Отчёт о работе гостиницы за указанный квартал текущего (или заданного) года."""

    def get(self, request):
        raw_quarter = request.query_params.get("quarter")
        raw_year = request.query_params.get("year")

        if not raw_quarter:
            raise ValidationError({"quarter": "Укажите параметр 'quarter' (1–4)."})

        try:
            quarter = int(raw_quarter)
            if quarter not in (1, 2, 3, 4):
                raise ValueError
        except ValueError:
            raise ValidationError({"quarter": "Квартал должен быть числом от 1 до 4."})

        if raw_year:
            try:
                year = int(raw_year)
            except ValueError:
                raise ValidationError({"year": "Год должен быть целым числом."})
        else:
            year = date.today().year

        q_start_month = (quarter - 1) * 3 + 1
        q_start = date(year, q_start_month, 1)
        if quarter == 4:
            q_end_excl = date(year + 1, 1, 1)
        else:
            q_end_excl = date(year, q_start_month + 3, 1)
        q_end = q_end_excl - timedelta(days=1)

        today = date.today()

        rooms_per_floor = list(
            Floor.objects.annotate(rooms_count=Count("rooms"))
            .values("number", "rooms_count")
            .order_by("number")
        )

        rooms = Room.objects.select_related("floor", "room_type").all()
        stays_in_quarter = Stay.objects.filter(
            check_in_date__lte=q_end,
        ).filter(
            Q(check_out_date__isnull=True) | Q(check_out_date__gte=q_start)
        )

        room_stats_map = {
            room.id: {
                "room_id": room.id,
                "room_number": room.room_number,
                "floor": room.floor.number,
                "room_type": room.room_type.name,
                "client_ids": set(),
                "income": Decimal("0.00"),
            }
            for room in rooms
        }

        for stay in stays_in_quarter:
            if stay.check_out_date is not None:
                stay_end_excl = (
                    stay.check_out_date
                    if stay.check_out_date > stay.check_in_date
                    else stay.check_in_date + timedelta(days=1)
                )
            else:
                if today < stay.check_in_date:
                    continue
                stay_end_excl = max(stay.check_in_date + timedelta(days=1), today)

            ov_start = max(stay.check_in_date, q_start)
            ov_end_excl = min(stay_end_excl, q_end_excl)
            days = (ov_end_excl - ov_start).days

            if days > 0:
                entry = room_stats_map[stay.room_id]
                entry["client_ids"].add(stay.client_id)
                entry["income"] += Decimal(days) * stay.price_per_day

        rooms_report = []
        total_income = Decimal("0.00")
        for entry in room_stats_map.values():
            total_income += entry["income"]
            rooms_report.append(
                {
                    "room_id": entry["room_id"],
                    "room_number": entry["room_number"],
                    "floor": entry["floor"],
                    "room_type": entry["room_type"],
                    "clients_count": len(entry["client_ids"]),
                    "income": f"{entry['income']:.2f}",
                }
            )

        return Response(
            {
                "year": year,
                "quarter": quarter,
                "period": {"start_date": q_start, "end_date": q_end},
                "rooms_per_floor": rooms_per_floor,
                "rooms_report": rooms_report,
                "total_hotel_income": f"{total_income:.2f}",
            }
        )