import calendar
import datetime

from django.db.models import Count, Prefetch
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import (CleaningSchedule, Employee, Floor, Guest, Room, RoomType,
                     Stay)
from .serializers import (CleaningScheduleDetailSerializer,
                          CleaningScheduleSerializer, EmployeeSerializer,
                          FloorSerializer, GuestSerializer,
                          RoomDetailSerializer, RoomSerializer,
                          RoomTypeSerializer, StayDetailSerializer,
                          StaySerializer)
from .utils import parse_date, period_q


class ProtectedDeleteMixin:
    """Вместо 500 отдаём 409, если запись нельзя удалить из-за связей (PROTECT)."""

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            return Response(
                {"detail": "Нельзя удалить: на запись ссылаются другие данные."},
                status=status.HTTP_409_CONFLICT,
            )


class RoomTypeViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = RoomType.objects.all()
    serializer_class = RoomTypeSerializer


class FloorViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Floor.objects.all()
    serializer_class = FloorSerializer

    @action(detail=True, methods=["get"])
    def rooms(self, request, pk=None):
        """GET /floors/{id}/rooms/ — номера этажа (1:N), с вложенными типом и этажом."""
        floor = self.get_object()
        rooms = floor.rooms.select_related("room_type", "floor")
        return Response(RoomDetailSerializer(rooms, many=True).data)


class RoomViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Room.objects.select_related("room_type", "floor")
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["room_number", "phone"]

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return RoomDetailSerializer
        return RoomSerializer

    @action(detail=False, methods=["get"])
    def free(self, request):
        """GET /rooms/free/ — номера, в которых сейчас никто не проживает."""
        busy = Stay.objects.filter(check_out__isnull=True).values("room_id")
        rooms = self.get_queryset().exclude(pk__in=busy)
        return Response({"count": rooms.count(),
                         "rooms": RoomDetailSerializer(rooms, many=True).data})

    @action(detail=True, methods=["get"])
    def stays(self, request, pk=None):
        """GET /rooms/{id}/stays/ — проживания в номере (1:N), с вложенными клиентами."""
        room = self.get_object()
        qs = room.stays.select_related("room__room_type", "room__floor") \
            .prefetch_related("guests")
        return Response(StayDetailSerializer(qs, many=True).data)

    @action(detail=True, methods=["get"])
    def guests(self, request, pk=None):
        """GET /rooms/{id}/guests/?date_from=&date_to= — клиенты, жившие в номере
        в заданный период."""
        room = self.get_object()
        start = parse_date(request.query_params.get("date_from"), "date_from")
        end = parse_date(request.query_params.get("date_to"), "date_to")
        # все условия в одном filter(), чтобы они относились к одному и тому же проживанию
        guests = Guest.objects.filter(
            period_q(start, end, prefix="stays__"), stays__room=room
        ).distinct()
        return Response(GuestSerializer(guests, many=True).data)


class GuestViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = Guest.objects.all()
    serializer_class = GuestSerializer
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["passport", "last_name", "first_name", "city"]

    @action(detail=True, methods=["get"])
    def stays(self, request, pk=None):
        """GET /guests/{id}/stays/ — проживания клиента (1:N)."""
        guest = self.get_object()
        qs = guest.stays.select_related("room__room_type", "room__floor") \
            .prefetch_related("guests")
        return Response(StayDetailSerializer(qs, many=True).data)


class StayViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    """POST /stays/ — поселить клиентов; POST /stays/{id}/check-out/ — выселить."""

    queryset = Stay.objects.select_related(
        "room__room_type", "room__floor").prefetch_related("guests")

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return StayDetailSerializer
        return StaySerializer

    @action(detail=True, methods=["post"], url_path="check-out")
    def check_out(self, request, pk=None):
        stay = self.get_object()
        if stay.check_out:
            raise ValidationError({"detail": "Клиенты уже выселены."})
        date = parse_date(request.data.get("check_out"), "check_out") \
            or datetime.date.today()
        if date < stay.check_in:
            raise ValidationError(
                {"check_out": "Дата выселения не может быть раньше даты поселения."})
        stay.check_out = date
        stay.save(update_fields=["check_out"])
        return Response(StayDetailSerializer(stay).data)


class EmployeeViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    """Приём на работу — POST /employees/, увольнение — POST /employees/{id}/fire/."""

    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    filter_backends = [SearchFilter]
    search_fields = ["last_name", "first_name"]

    @action(detail=True, methods=["post"])
    def fire(self, request, pk=None):
        employee = self.get_object()
        if not employee.is_active:
            raise ValidationError({"detail": "Служащий уже уволен."})
        date = parse_date(request.data.get("fired_at"), "fired_at") \
            or datetime.date.today()
        if date < employee.hired_at:
            raise ValidationError(
                {"fired_at": "Дата увольнения раньше даты приёма на работу."})
        employee.fired_at = date
        employee.is_active = False
        employee.save(update_fields=["fired_at", "is_active"])
        return Response(EmployeeSerializer(employee).data)

    @action(detail=True, methods=["get"])
    def schedule(self, request, pk=None):
        """GET /employees/{id}/schedule/ — расписание служащего (1:N)."""
        employee = self.get_object()
        qs = employee.schedule.select_related("floor")
        return Response(CleaningScheduleDetailSerializer(qs, many=True).data)


class CleaningScheduleViewSet(ProtectedDeleteMixin, viewsets.ModelViewSet):
    queryset = CleaningSchedule.objects.select_related("floor")

    def get_serializer_class(self):
        if self.action in ("list", "retrieve"):
            return CleaningScheduleDetailSerializer
        return CleaningScheduleSerializer


# ---------- аналитика ----------

def _int_param(request, name, required=True):
    raw = request.query_params.get(name)
    if raw is None:
        if required:
            raise ValidationError({name: "Обязательный параметр."})
        return None
    try:
        return int(raw)
    except ValueError:
        raise ValidationError({name: "Ожидается целое число."})


class GuestsByCityView(APIView):
    """GET /analytics/guests-by-city/?city=Москва — число клиентов из города.
    Без параметра city возвращает счётчики по всем городам."""

    def get(self, request):
        city = request.query_params.get("city")
        if city:
            count = Guest.objects.filter(city__iexact=city).count()
            return Response({"city": city, "count": count})
        rows = Guest.objects.values("city").annotate(count=Count("id")) \
            .order_by("-count", "city")
        return Response(list(rows))


class CleanersView(APIView):
    """GET /analytics/cleaners/?guest=1&weekday=3 — кто из служащих убирал номер
    клиента в заданный день недели (по всем его проживаниям)."""

    def get(self, request):
        guest = Guest.objects.filter(pk=_int_param(request, "guest")).first()
        if not guest:
            return Response({"guest": "Клиент не найден."}, status=404)
        weekday = _int_param(request, "weekday")
        if not 1 <= weekday <= 7:
            raise ValidationError({"weekday": "Допустимо от 1 до 7."})

        result = []
        stays = guest.stays.select_related("room__floor")
        for stay in stays:
            employees = Employee.objects.filter(
                schedule__floor=stay.room.floor, schedule__weekday=weekday
            ).distinct()
            result.append({
                "stay": stay.pk,
                "room": stay.room.room_number,
                "floor": stay.room.floor.number,
                "employees": EmployeeSerializer(employees, many=True).data,
            })
        return Response(result)


class CohabitantsView(APIView):
    """GET /analytics/cohabitants/?guest=1&date_from=&date_to= — клиенты (с городом),
    которые проживали в те же дни, что и заданный клиент, в указанный период."""

    def get(self, request):
        guest = Guest.objects.filter(pk=_int_param(request, "guest")).first()
        if not guest:
            return Response({"guest": "Клиент не найден."}, status=404)
        start = parse_date(request.query_params.get("date_from"), "date_from")
        end = parse_date(request.query_params.get("date_to"), "date_to")

        found = {}
        for stay in guest.stays.filter(period_q(start, end)):
            # пересечение и с проживанием заданного клиента, и с выбранным периодом
            others = Guest.objects.filter(
                period_q(stay.check_in, stay.check_out, prefix="stays__")
            ).filter(period_q(start, end, prefix="stays__")).exclude(pk=guest.pk)
            for g in others.distinct():
                found[g.pk] = g
        data = [{"id": g.pk, "last_name": g.last_name, "first_name": g.first_name,
                 "middle_name": g.middle_name, "city": g.city}
                for g in found.values()]
        return Response(data)


class QuarterReportView(APIView):
    """GET /reports/quarterly/?quarter=1&year=2026 — отчёт за квартал (по умолчанию
    текущий год): клиенты, ночи и доход по каждому номеру, номера по этажам, итоги."""

    def get(self, request):
        today = datetime.date.today()
        quarter = _int_param(request, "quarter")
        year = _int_param(request, "year", required=False) or today.year
        if quarter not in (1, 2, 3, 4):
            raise ValidationError({"quarter": "Допустимо от 1 до 4."})

        first_month = 3 * (quarter - 1) + 1
        q_start = datetime.date(year, first_month, 1)
        q_end = datetime.date(
            year, first_month + 2, calendar.monthrange(year, first_month + 2)[1])
        q_end_excl = q_end + datetime.timedelta(days=1)

        stays_qs = Stay.objects.filter(period_q(q_start, q_end)).prefetch_related("guests")
        rooms = Room.objects.select_related("room_type", "floor").prefetch_related(
            Prefetch("stays", queryset=stays_qs, to_attr="q_stays"))

        rows, all_guests, total_income = [], set(), 0
        for room in rooms:
            guests = set()
            nights = 0
            for s in room.q_stays:
                guests.update(g.pk for g in s.guests.all())
                lower = max(s.check_in, q_start)
                # у ещё не выселенных считаем ночи до сегодняшнего дня
                upper = min(s.check_out or today, q_end_excl)
                nights += max((upper - lower).days, 0)
            income = nights * room.room_type.price_per_day
            total_income += income
            all_guests |= guests
            rows.append({
                "room": room.room_number,
                "floor": room.floor.number,
                "clients": len(guests),
                "nights": nights,
                "income": f"{income:.2f}",
            })

        floors = Floor.objects.annotate(rooms_count=Count("rooms")) \
            .values("number", "rooms_count")
        return Response({
            "year": year, "quarter": quarter,
            "period": {"from": q_start, "to": q_end},
            "rooms": rows,
            "floors": [{"floor": f["number"], "rooms": f["rooms_count"]} for f in floors],
            "total_clients": len(all_guests),
            "total_income": f"{total_income:.2f}",
        })
