from datetime import date
from django.db.models import Count, Q
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import (
    City,
    CleaningSchedule,
    Client,
    Country,
    DocumentType,
    Employee,
    Employment,
    HotelFloor,
    Room,
    RoomType,
    Stay,
)
from .serializers import (
    CitySerializer,
    CleaningScheduleReadSerializer,
    CleaningScheduleWriteSerializer,
    ClientReadSerializer,
    ClientWriteSerializer,
    CountrySerializer,
    DocumentTypeSerializer,
    EmployeeSerializer,
    HotelFloorSerializer,
    RoomReadSerializer,
    RoomTypeSerializer,
    RoomWriteSerializer,
    StayReadSerializer,
    StayWriteSerializer,
)


class CountryListCreateView(generics.ListCreateAPIView):
    queryset = Country.objects.all()
    serializer_class = CountrySerializer


class DocumentTypeListCreateView(generics.ListCreateAPIView):
    queryset = DocumentType.objects.all()
    serializer_class = DocumentTypeSerializer


class CityListCreateView(generics.ListCreateAPIView):
    queryset = City.objects.all()
    serializer_class = CitySerializer


class RoomTypeListCreateView(generics.ListCreateAPIView):
    queryset = RoomType.objects.all()
    serializer_class = RoomTypeSerializer


class HotelFloorListCreateView(generics.ListCreateAPIView):
    queryset = HotelFloor.objects.all()
    serializer_class = HotelFloorSerializer


class RoomListCreateView(generics.ListCreateAPIView):
    queryset = Room.objects.all()

    def get_serializer_class(self):
        return (
            RoomReadSerializer
            if self.request.method == "GET"
            else RoomWriteSerializer
        )


class RoomDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Room.objects.all()

    def get_serializer_class(self):
        return (
            RoomReadSerializer
            if self.request.method == "GET"
            else RoomWriteSerializer
        )


class ClientListCreateView(generics.ListCreateAPIView):
    queryset = Client.objects.all()

    def get_serializer_class(self):
        return (
            ClientReadSerializer
            if self.request.method == "GET"
            else ClientWriteSerializer
        )


class ClientDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Client.objects.all()

    def get_serializer_class(self):
        return (
            ClientReadSerializer
            if self.request.method == "GET"
            else ClientWriteSerializer
        )


class StayListCreateView(generics.ListCreateAPIView):
    queryset = Stay.objects.all()

    def get_serializer_class(self):
        return (
            StayReadSerializer
            if self.request.method == "GET"
            else StayWriteSerializer
        )


class StayDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Stay.objects.all()

    def get_serializer_class(self):
        return (
            StayReadSerializer
            if self.request.method == "GET"
            else StayWriteSerializer
        )


class EmployeeListCreateView(generics.ListCreateAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class EmployeeDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


class CleaningScheduleListCreateView(generics.ListCreateAPIView):
    queryset = CleaningSchedule.objects.all()

    def get_serializer_class(self):
        return (
            CleaningScheduleReadSerializer
            if self.request.method == "GET"
            else CleaningScheduleWriteSerializer
        )


class CleaningScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = CleaningSchedule.objects.all()

    def get_serializer_class(self):
        return (
            CleaningScheduleReadSerializer
            if self.request.method == "GET"
            else CleaningScheduleWriteSerializer
        )


class HireEmployeeView(APIView):

    def post(self, request):
        emp_serializer = EmployeeSerializer(data=request.data)
        if emp_serializer.is_valid(raise_exception=True):
            employee = emp_serializer.save()
            hire_date = request.data.get("hire_date", date.today())
            Employment.objects.create(employee=employee, hire_date=hire_date)
            return Response(
                EmployeeSerializer(employee).data,
                status=status.HTTP_201_CREATED,
            )


class DismissEmployeeView(APIView):

    def post(self, request, pk):
        try:
            employee = Employee.objects.get(pk=pk)
        except Employee.DoesNotExist:
            return Response(
                {"error": "Служащий не найден"},
                status=status.HTTP_404_NOT_FOUND,
            )

        active_emp = employee.employments.filter(
            dismissal_date__isnull=True
        ).first()
        if not active_emp:
            return Response(
                {"error": "Служащий уже уволен"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        active_emp.dismissal_date = request.data.get(
            "dismissal_date", date.today()
        )
        active_emp.save()
        return Response({"message": f"Служащий {employee} уволен."})


class CheckInClientView(APIView):

    def post(self, request):
        room_id = request.data.get("room")
        client_id = request.data.get("client")
        check_in_date = request.data.get("check_in_date", date.today())

        try:
            room = Room.objects.get(pk=room_id)
            client = Client.objects.get(pk=client_id)
        except (Room.DoesNotExist, Client.DoesNotExist, ValueError, TypeError):
            return Response(
                {"error": "Номер или клиент не найдены"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not room.is_free:
            return Response(
                {"error": f"Номер {room.room_number} сейчас занят!"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        stay = Stay.objects.create(
            client=client, room=room, check_in_date=check_in_date
        )
        stay.refresh_from_db()
        return Response(
            StayReadSerializer(stay).data, status=status.HTTP_201_CREATED
        )


class CheckOutClientView(APIView):

    def post(self, request, pk):
        try:
            stay = Stay.objects.get(pk=pk)
        except Stay.DoesNotExist:
            return Response(
                {"error": "Запись о проживании не найдена"},
                status=status.HTTP_404_NOT_FOUND,
            )

        if stay.check_out_date is not None:
            return Response(
                {"error": "Клиент уже выселен"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        stay.check_out_date = request.data.get("check_out_date", date.today())
        stay.save()
        stay.refresh_from_db()
        return Response(StayReadSerializer(stay).data)


class RoomClientsInPeriodView(APIView):

    def get(self, request, room_id):
        start_str = request.GET.get("start_date")
        end_str = request.GET.get("end_date")

        stays = Stay.objects.filter(room_id=room_id)
        if start_str and end_str:
            stays = stays.filter(
                Q(check_in_date__lte=end_str)
                & (
                    Q(check_out_date__gte=start_str)
                    | Q(check_out_date__isnull=True)
                )
            )

        clients = Client.objects.filter(stays__in=stays).distinct()
        return Response(ClientReadSerializer(clients, many=True).data)


class ClientsByCityCountView(APIView):

    def get(self, request):
        city_name = request.GET.get("city", "")
        clients = Client.objects.filter(city__city_name__icontains=city_name)
        return Response(
            {
                "city_query": city_name,
                "clients_count": clients.count(),
                "clients": ClientReadSerializer(clients, many=True).data,
            }
        )


class ClientRoomCleanerView(APIView):

    def get(self, request, client_id):
        day = request.GET.get("day")
        try:
            day_int = int(day)
        except (TypeError, ValueError):
            return Response(
                {"error": "Укажите параметр ?day=1..7"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if day_int < 1 or day_int > 7:
            return Response(
                {"error": "Параметр day должен быть от 1 до 7"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        stay = (
            Stay.objects.filter(
                client_id=client_id, check_out_date__isnull=True
            ).first()
            or Stay.objects.filter(client_id=client_id).first()
        )
        if not stay:
            return Response(
                {"error": "У клиента нет проживаний"},
                status=status.HTTP_404_NOT_FOUND,
            )

        schedule = CleaningSchedule.objects.filter(
            floor=stay.room.floor, day_of_week=day_int
        ).first()

        if not schedule:
            return Response(
                {"message": "На этот день и этаж уборщик не назначен"}
            )

        return Response(
            {
                "client": str(stay.client),
                "room": stay.room.room_number,
                "floor": stay.room.floor.floor_number,
                "day_of_week": schedule.get_day_of_week_display(),
                "cleaner": EmployeeSerializer(schedule.employee).data,
            }
        )


class FreeRoomsCountView(APIView):

    def get(self, request):
        free_rooms = Room.objects.exclude(stays__check_out_date__isnull=True)
        return Response(
            {
                "free_rooms_count": free_rooms.count(),
                "total_rooms_count": Room.objects.count(),
                "free_rooms": RoomReadSerializer(free_rooms, many=True).data,
            }
        )


class OverlappingClientsView(APIView):

    def get(self, request, client_id):
        start_str = request.GET.get("start_date")
        end_str = request.GET.get("end_date")

        target_stays = Stay.objects.filter(client_id=client_id)
        try:
            start_dt = date.fromisoformat(start_str) if start_str else None
            end_dt = date.fromisoformat(end_str) if end_str else None
        except ValueError:
            return Response(
                {"error": "Неверный формат даты (нужен YYYY-MM-DD)"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if start_dt and end_dt:
            target_stays = target_stays.filter(
                Q(check_in_date__lte=end_dt)
                & (
                    Q(check_out_date__gte=start_dt)
                    | Q(check_out_date__isnull=True)
                )
            )

        overlapping_client_ids = set()
        for ts in target_stays:
            ts_start = max(ts.check_in_date, start_dt) if start_dt else ts.check_in_date
            ts_end = ts.check_out_date or date.today()
            if end_dt:
                ts_end = min(ts_end, end_dt)
            if ts_end < ts_start:
                continue

            overlaps = Stay.objects.exclude(client_id=client_id).filter(
                Q(check_in_date__lte=ts_end)
                & (
                    Q(check_out_date__gte=ts_start)
                    | Q(check_out_date__isnull=True)
                )
            )
            overlapping_client_ids.update(
                overlaps.values_list("client_id", flat=True)
            )

        clients = Client.objects.filter(client_id__in=overlapping_client_ids)
        return Response(ClientReadSerializer(clients, many=True).data)


class QuarterlyReportView(APIView):

    def get(self, request):
        today = date.today()
        try:
            year = int(request.GET.get("year", today.year))
            quarter = int(
                request.GET.get("quarter", (today.month - 1) // 3 + 1)
            )
        except ValueError:
            return Response(
                {"error": "year и quarter должны быть целыми числами"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        quarter_bounds = {
            1: (date(year, 1, 1), date(year, 3, 31)),
            2: (date(year, 4, 1), date(year, 6, 30)),
            3: (date(year, 7, 1), date(year, 9, 30)),
            4: (date(year, 10, 1), date(year, 12, 31)),
        }
        if quarter not in quarter_bounds:
            return Response(
                {"error": "Квартал должен быть от 1 до 4"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        q_start, q_end = quarter_bounds[quarter]

        rooms_stats = []
        total_hotel_income = 0

        for room in Room.objects.all():
            stays = room.stays.filter(
                Q(check_in_date__lte=q_end)
                & (
                    Q(check_out_date__gte=q_start)
                    | Q(check_out_date__isnull=True)
                )
            )
            clients_count = stays.values("client").distinct().count()

            room_income = 0
            for s in stays:
                eff_start = max(s.check_in_date, q_start)
                eff_end = min(s.check_out_date or min(today, q_end), q_end)
                if eff_end >= eff_start:
                    days = max((eff_end - eff_start).days, 1)
                    room_income += float(days * room.type.price_per_day)

            total_hotel_income += room_income
            rooms_stats.append(
                {
                    "room_number": room.room_number,
                    "floor": room.floor.floor_number,
                    "type": room.type.type_name,
                    "clients_count": clients_count,
                    "income": round(room_income, 2),
                }
            )

        floors_stats = list(
            HotelFloor.objects.annotate(rooms_count=Count("rooms")).values(
                "floor_number", "rooms_count"
            )
        )

        return Response(
            {
                "year": year,
                "quarter": quarter,
                "period": f"{q_start} — {q_end}",
                "rooms_by_floor": floors_stats,
                "rooms_report": rooms_stats,
                "total_hotel_income": round(total_hotel_income, 2),
            }
        )