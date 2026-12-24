import calendar
from datetime import date
from decimal import Decimal
from django.db.models import Count, F, Prefetch, Q, Sum
from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import *
from .models import *

# Create your views here.
class GuestsListView(generics.ListAPIView):
    serializer_class = GuestSerializer
    queryset = Guest.objects.all()

class GuestCreateView(generics.CreateAPIView):
    serializer_class = GuestSerializer

class GuestEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = GuestSerializer
    queryset = Guest.objects.all()
    lookup_field = "id"


class EmployeesListView(generics.ListAPIView):
    serializer_class = EmployeeSerializer
    queryset = Employee.objects.all()

class EmployeeCreateView(generics.CreateAPIView):
    serializer_class = EmployeeSerializer

class EmployeeEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = EmployeeSerializer
    queryset = Employee.objects.all()
    lookup_field = "id"


class FloorsListView(generics.ListAPIView):
    serializer_class = FloorSerializer
    queryset = Floor.objects.all()

class FloorCreateView(generics.CreateAPIView):
    serializer_class = FloorSerializer

class FloorEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = FloorSerializer
    queryset = Floor.objects.all()
    lookup_field = "id"


class RoomTypesListView(generics.ListAPIView):
    serializer_class = RoomTypeSerializer
    queryset = RoomType.objects.all()

class RoomTypeCreateView(generics.CreateAPIView):
    serializer_class = RoomTypeSerializer

class RoomTypeEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = RoomTypeSerializer
    queryset = RoomType.objects.all()
    lookup_field = "id"


class RoomsListView(generics.ListAPIView):
    serializer_class = RoomSerializer
    queryset = Room.objects.all()

class RoomCreateView(generics.CreateAPIView):
    serializer_class = RoomSerializer

class RoomFullView(generics.RetrieveAPIView):
    serializer_class = RoomFullSerializer
    queryset = Room.objects.all()
    lookup_field = "id"

class RoomEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = RoomSerializer
    queryset = Room.objects.all()
    lookup_field = "id"


class StaysListView(generics.ListAPIView):
    serializer_class = StaySerializer
    queryset = Stay.objects.all()

class StayFullView(generics.RetrieveAPIView):
    serializer_class = StayFullSerializer
    queryset = Stay.objects.all()
    lookup_field = "id"

class StayCreateView(generics.CreateAPIView):
    serializer_class = StaySerializer

class StayEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = StaySerializer
    queryset = Stay.objects.all()
    lookup_field = "id"


class ChargesListView(generics.ListAPIView):
    serializer_class = ChargeSerializer
    queryset = Charge.objects.all()

class ChargeFullView(generics.RetrieveAPIView):
    serializer_class = ChargeFullSerializer
    queryset = Charge.objects.all()
    lookup_field = "id"

class ChargeCreateView(generics.CreateAPIView):
    serializer_class = ChargeSerializer

class ChargeEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ChargeSerializer
    queryset = Charge.objects.all()
    lookup_field = "id"


class CleaningSchedulesListView(generics.ListAPIView):
    serializer_class = CleaningScheduleSerializer
    queryset = CleaningSchedule.objects.all()

class CleaningScheduleFullView(generics.RetrieveAPIView):
    serializer_class = CleaningScheduleFullSerializer
    queryset = CleaningSchedule.objects.all()
    lookup_field = "id"

class CleaningScheduleCreateView(generics.CreateAPIView):
    serializer_class = CleaningScheduleSerializer

class CleaningScheduleEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CleaningScheduleSerializer
    queryset = CleaningSchedule.objects.all()
    lookup_field = "id"


class CleaningLogsListView(generics.ListAPIView):
    serializer_class = CleaningLogSerializer
    queryset = CleaningLog.objects.all()

class CleaningLogFullView(generics.RetrieveAPIView):
    serializer_class = CleaningLogFullSerializer
    queryset = CleaningLog.objects.all()
    lookup_field = "id"

class CleaningLogCreateView(generics.CreateAPIView):
    serializer_class = CleaningLogSerializer

class CleaningLogEditView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CleaningLogSerializer
    queryset = CleaningLog.objects.all()
    lookup_field = "id"



class GuestFindByRoomDateView(generics.ListAPIView):
    serializer_class = GuestSearchSerializer

    def get_queryset(self):
        room_id   = self.kwargs["id"]
        date_from = self.request.query_params.get("date_from")
        date_to   = self.request.query_params.get("date_to")

        stays = Stay.objects.filter(
            room_id=room_id,
            check_in_date__lt=F("check_out_date"),
            check_in_date__lte=date_to,
            check_out_date__gt=date_from,
        ).order_by("check_in_date")

        return Guest.objects.filter(pk__in=stays.values("guest_id")).prefetch_related(
            Prefetch("stay_set", queryset=stays, to_attr="stays")
        )


class GuestCountByCityView(generics.ListAPIView):
    serializer_class = GuestCountByCitySerializer

    queryset = Guest.objects.values("city").annotate(count=Count("id"))


class EmployeeWhoCleanedView(generics.ListAPIView):
    serializer_class = EmployeeSerializer

    def get_queryset(self):
        guest_id = self.kwargs["id"]
        date = self.request.query_params.get("date")

        room = Stay.objects.get(
            guest_id=guest_id,
            check_in_date__lte=date,
            check_out_date__gt=date,
        ).room_id

        return Employee.objects.filter(cleaninglog__room_id=room, cleaninglog__cleaning_date=date)


class FreeRoomsCountView(APIView):
    def get(self, request):
        today = timezone.localdate()

        busy_rooms = Stay.objects.filter(
            check_in_date__lte=today,
            check_out_date__gt=today,
        ).values("room_id")

        count = Room.objects.exclude(id__in=busy_rooms).count()
        return Response({"date": today, "free_rooms": count})


class SameDatesGuestsView(generics.ListAPIView):
    serializer_class = StayFullSerializer

    def get_queryset(self):
        guest_id = self.kwargs["id"]
        date_from = self.request.query_params.get("date_from")
        date_to = self.request.query_params.get("date_to")

        target_stays = Stay.objects.filter(check_out_date__gt=F("check_in_date")).filter(
            guest_id=guest_id,
            check_in_date__lte=date_to,
            check_out_date__gt=date_from,
        )

        overlap_q = Q()
        for stay in target_stays:
            overlap_q |= Q(
                check_in_date__lt=stay.check_out_date,
                check_out_date__gt=stay.check_in_date,
            )

        if not overlap_q:
            return  Stay.objects.none()

        return (
            Stay.objects
            .filter(overlap_q, check_in_date__lt=F("check_out_date"))
            .exclude(guest_id=guest_id)
            .distinct()
        )


class HotelQuarterReportView(APIView):
    def get(self, request):
        year = int(timezone.localdate().year)
        quarter = int(request.query_params.get("quarter"))

        start_month = (quarter - 1) * 3 + 1
        end_month = start_month + 2
        date_from = date(year, start_month, 1)
        date_to = date(year, end_month, calendar.monthrange(year, end_month)[1])

        clients_per_room = (
            Stay.objects
            .filter(
                check_in_date__lt=F("check_out_date"),
                check_in_date__lte=date_to,
                check_out_date__gt=date_from,
            )
            .values("room_id")
            .annotate(clients=Count("guest_id"))
            .order_by("room_id")
        )

        room_numbers = dict(Room.objects.values_list("id", "room_number"))
        clients_per_room = [
            {
                "room_id": room["room_id"],
                "room_number": room_numbers.get(room["room_id"]),
                "clients": room["clients"],
            }
            for room in clients_per_room
        ]

        rooms_per_floor = Room.objects.values("floor_id").annotate(rooms=Count("id")).order_by("floor_id")

        floor_numbers = dict(Floor.objects.values_list("id", "floor_number"))
        rooms_per_floor = [
            {
                "floor_id": room["floor_id"],
                "floor_number": floor_numbers.get(room["floor_id"]),
                "rooms": room["rooms"],
            }
            for room in rooms_per_floor
        ]

        revenue_per_room = (
            Charge.objects
            .filter(charge_date__range=(date_from, date_to))
            .values("stay_id__room_id")
            .annotate(revenue=Sum("amount"))
            .order_by("stay_id__room_id")
        )
        revenue_per_room = [
            {
                "room_id": rev["stay_id__room_id"],
                "room_number": room_numbers.get(rev["stay_id__room_id"]),
                "revenue": rev["revenue"] or Decimal("0.00"),
            }
            for rev in revenue_per_room
        ]

        total_revenue = (Charge.objects.filter(charge_date__range=(date_from, date_to)).aggregate(total=Sum("amount"))["total"] or Decimal("0.00"))

        return Response({
            "period": {
                "year": year,
                "quarter": quarter,
                "date_from": date_from,
                "date_to": date_to,
            },
            "clients_per_room": clients_per_room,
            "rooms_per_floor": rooms_per_floor,
            "revenue_per_room": revenue_per_room,
            "total_revenue": total_revenue,
        })