import calendar
from datetime import date
from decimal import Decimal

from django.db.models import (
    Count,
    DateField,
    DurationField,
    ExpressionWrapper,
    F,
    Q,
    Value,
)
from django.db.models.functions import Coalesce, Greatest, Least
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import CleaningLog, CleaningSchedule, Client, Employee, Room, Stay
from .serializers import (
    CleaningLogSerializer,
    CleaningLogNestedSerializer,
    CleaningScheduleNestedSerializer,
    CleaningScheduleSerializer,
    ClientDetailSerializer,
    ClientSerializer,
    EmployeeDetailSerializer,
    EmployeeSerializer,
    RoomDetailSerializer,
    RoomSerializer,
    StaySerializer,
)


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.all()
    serializer_class = RoomSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return RoomDetailSerializer
        return RoomSerializer


class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all()
    serializer_class = ClientSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ClientDetailSerializer
        return ClientSerializer


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return EmployeeDetailSerializer
        return EmployeeSerializer


class StayViewSet(viewsets.ModelViewSet):
    queryset = Stay.objects.select_related("client", "room").all()
    serializer_class = StaySerializer

    @action(detail=True, methods=["post"])
    def evict(self, request, pk=None):
        stay = self.get_object()
        if stay.departure_date is not None:
            return Response(
                {"detail": "Клиент уже выселен."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        stay.departure_date = timezone.localdate()
        stay.save(update_fields=["departure_date"])
        return Response(StaySerializer(stay).data)


class CleaningScheduleViewSet(viewsets.ModelViewSet):
    queryset = CleaningSchedule.objects.select_related("employee").all()
    serializer_class = CleaningScheduleSerializer


class CleaningLogViewSet(viewsets.ModelViewSet):
    queryset = CleaningLog.objects.select_related("room", "employee").all()
    serializer_class = CleaningLogSerializer


def _parse_params(request, spec):
    data, errors = {}, {}
    for name, kind in spec.items():
        raw = request.query_params.get(name)
        if raw is None:
            errors[name] = "Обязательный параметр не передан."
            continue
        if kind == "int":
            try:
                data[name] = int(raw)
            except ValueError:
                errors[name] = "Ожидалось целое число."
        elif kind == "date":
            try:
                data[name] = date.fromisoformat(raw)
            except ValueError:
                errors[name] = "Ожидалась дата в формате ГГГГ-ММ-ДД."
    return data, errors


def _period_overlap_q(alias, date_from, date_to):
    return Q(**{f"{alias}__settlement_date__lte": date_to}) & (
        Q(**{f"{alias}__departure_date__isnull": True})
        | Q(**{f"{alias}__departure_date__gte": date_from})
    )


class RoomGuestsQueryView(APIView):
    def get(self, request):
        params, errors = _parse_params(
            request, {"room_id": "int", "date_from": "date", "date_to": "date"}
        )
        if errors:
            return Response({"errors": errors}, status=status.HTTP_400_BAD_REQUEST)
        room = Room.objects.filter(pk=params["room_id"]).first()
        if room is None:
            return Response(
                {"detail": "Номер не найден."}, status=status.HTTP_404_NOT_FOUND
            )
        date_from, date_to = params["date_from"], params["date_to"]
        stays = (
            Stay.objects.filter(room=room)
            .filter(
                Q(settlement_date__lte=date_to)
                & (Q(departure_date__isnull=True) | Q(departure_date__gte=date_from))
            )
            .select_related("client")
            .order_by("settlement_date")
        )
        guests = [
            {
                "client": ClientSerializer(s.client).data,
                "settlement_date": s.settlement_date,
                "departure_date": s.departure_date,
            }
            for s in stays
        ]
        return Response(
            {
                "room": RoomSerializer(room).data,
                "period": {"from": date_from, "to": date_to},
                "guests_count": len(guests),
                "guests": guests,
            }
        )


class CityClientsQueryView(APIView):
    def get(self, request):
        city = request.query_params.get("city")
        if not city:
            return Response(
                {"errors": {"city": "Обязательный параметр не передан."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        clients_count = Client.objects.filter(city__iexact=city).count()
        return Response({"city": city, "clients_count": clients_count})


class CleanerQueryView(APIView):
    def get(self, request):
        params, errors = _parse_params(request, {"client_id": "int", "weekday": "int"})
        if errors:
            return Response({"errors": errors}, status=status.HTTP_400_BAD_REQUEST)
        weekday = params["weekday"]
        if not 1 <= weekday <= 7:
            return Response(
                {"errors": {"weekday": "День недели — целое число от 1 (Пн) до 7 (Вс)."}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        client = Client.objects.filter(pk=params["client_id"]).first()
        if client is None:
            return Response(
                {"detail": "Клиент не найден."}, status=status.HTTP_404_NOT_FOUND
            )
        stay = (
            Stay.objects.filter(client=client, departure_date__isnull=True)
            .select_related("room")
            .first()
        )
        if stay is None:
            return Response(
                {"detail": "У клиента нет активного проживания."},
                status=status.HTTP_404_NOT_FOUND,
            )
        schedules = (
            CleaningSchedule.objects.filter(weekday=weekday, floor=stay.room.floor)
            .select_related("employee")
        )
        return Response(
            {
                "client": ClientSerializer(client).data,
                "room": RoomSerializer(stay.room).data,
                "weekday": weekday,
                "floor": stay.room.floor,
                "cleaners": CleaningScheduleNestedSerializer(schedules, many=True).data,
            }
        )


class FreeRoomsQueryView(APIView):
    def get(self, request):
        busy_room_ids = Stay.objects.filter(
            departure_date__isnull=True
        ).values("room_id")
        free_rooms = Room.objects.exclude(pk__in=busy_room_ids).order_by("room_number")
        return Response(
            {
                "free_rooms_count": free_rooms.count(),
                "free_rooms": RoomSerializer(free_rooms, many=True).data,
            }
        )


class CoGuestsQueryView(APIView):
    def get(self, request):
        params, errors = _parse_params(
            request, {"client_id": "int", "date_from": "date", "date_to": "date"}
        )
        if errors:
            return Response({"errors": errors}, status=status.HTTP_400_BAD_REQUEST)
        client = Client.objects.filter(pk=params["client_id"]).first()
        if client is None:
            return Response(
                {"detail": "Клиент не найден."}, status=status.HTTP_404_NOT_FOUND
            )
        date_from, date_to = params["date_from"], params["date_to"]
        co_stays = (
            Stay.objects.exclude(client=client)
            .filter(
                Q(settlement_date__lte=date_to)
                & (Q(departure_date__isnull=True) | Q(departure_date__gte=date_from))
            )
            .select_related("client", "room")
            .order_by("client_id", "settlement_date")
        )
        grouped = {}
        order = []
        for s in co_stays:
            if s.client_id not in grouped:
                grouped[s.client_id] = {
                    "client": ClientSerializer(s.client).data,
                    "city": s.client.city,
                    "stays": [],
                }
                order.append(s.client_id)
            grouped[s.client_id]["stays"].append(
                {
                    "room_number": s.room.room_number,
                    "settlement_date": s.settlement_date,
                    "departure_date": s.departure_date,
                }
            )
        return Response(
            {
                "client": ClientSerializer(client).data,
                "period": {"from": date_from, "to": date_to},
                "co_guests": [grouped[i] for i in order],
            }
        )


class QuarterlyReportView(APIView):
    def get(self, request):
        today = date.today()
        year_raw = request.query_params.get("year")
        quarter_raw = request.query_params.get("quarter")
        errors = {}
        year = today.year
        if year_raw is not None:
            try:
                year = int(year_raw)
            except ValueError:
                errors["year"] = "Ожидалось целое число."
        quarter = (today.month - 1) // 3 + 1
        if quarter_raw is not None:
            try:
                quarter = int(quarter_raw)
                if not 1 <= quarter <= 4:
                    errors["quarter"] = "Квартал — число от 1 до 4."
            except ValueError:
                errors["quarter"] = "Ожидалось целое число."
        if errors:
            return Response({"errors": errors}, status=status.HTTP_400_BAD_REQUEST)

        month_start = 3 * (quarter - 1) + 1
        p_start = date(year, month_start, 1)
        p_end = date(year, month_start + 2, calendar.monthrange(year, month_start + 2)[1])

        overlap = _period_overlap_q("stays", p_start, p_end)

        clients_per_room = (
            Room.objects.annotate(
                clients_count=Count("stays__client", distinct=True, filter=overlap)
            )
            .order_by("room_number")
        )
        clients_data = [
            {
                "room_number": r.room_number,
                "floor": r.floor,
                "clients_count": r.clients_count,
            }
            for r in clients_per_room
        ]

        rooms_per_floor = (
            Room.objects.values("floor")
            .annotate(rooms_count=Count("id"))
            .order_by("floor")
        )

        overlapping = (
            Stay.objects.filter(settlement_date__lte=p_end)
            .filter(Q(departure_date__isnull=True) | Q(departure_date__gte=p_start))
            .select_related("room")
            .annotate(
                overlap_start=Greatest(
                    F("settlement_date"), Value(p_start), output_field=DateField()
                ),
                overlap_end=Least(
                    Coalesce(F("departure_date"), Value(p_end), output_field=DateField()),
                    Value(p_end),
                    output_field=DateField(),
                ),
            )
            .annotate(
                nights=ExpressionWrapper(
                    F("overlap_end") - F("overlap_start"), output_field=DurationField()
                )
            )
        )
        income_per_room_id = {}
        nights_per_room_id = {}
        for s in overlapping:
            days = max(s.nights.days, 0)
            income_per_room_id[s.room_id] = (
                income_per_room_id.get(s.room_id, Decimal("0"))
                + days * s.room.price_per_night
            )
            nights_per_room_id[s.room_id] = nights_per_room_id.get(s.room_id, 0) + days

        income_data = [
            {
                "room_number": r.room_number,
                "price_per_night": r.price_per_night,
                "nights": nights_per_room_id.get(r.id, 0),
                "income": income_per_room_id.get(r.id, Decimal("0")),
            }
            for r in Room.objects.order_by("room_number")
        ]
        total_income = sum(income_per_room_id.values(), Decimal("0"))

        return Response(
            {
                "year": year,
                "quarter": quarter,
                "period": {"from": p_start, "to": p_end},
                "clients_per_room": clients_data,
                "rooms_per_floor": list(rooms_per_floor),
                "income_per_room": income_data,
                "total_income": total_income,
            }
        )
