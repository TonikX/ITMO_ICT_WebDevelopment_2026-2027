from datetime import timedelta
from django.db.models import Q, Count
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from api_common.permissions import StaffOnly
from project_first_app.search import text_search
from .models import Room, Client, Stay, CleaningSchedule, hotel_transaction
from . import serializers as s
from .reports import period_stays, occupied_days, quarterly_report


class AnalyticsViewSet(viewsets.ViewSet):
    permission_classes = [StaffOnly]

    @action(detail=False, url_path="room-clients")
    def room_clients(self, request):
        data = s.validated(s.RoomPeriodQuery, request.query_params)
        stays = (
            period_stays(data["start"], data["end"])
            .filter(room=data["room"])
            .select_related("client", "room")
        )
        return Response(
            {
                "room": data["room"].number,
                "start": data["start"],
                "end": data["end"],
                "clients_count": stays.order_by().values("client").distinct().count(),
                "stays": s.StaySerializer(stays, many=True).data,
            }
        )

    @action(detail=False, url_path="city-count")
    def city_count(self, request):
        city = s.validated(s.CityQuery, request.query_params)["city"]
        clients = text_search(
            Client.objects.filter(stays__isnull=False), city, "city", exact=True
        ).distinct()
        return Response({"city": city, "clients_count": clients.count()})

    @action(detail=False)
    def cleaners(self, request):
        data = s.validated(s.CleanerQuery, request.query_params)
        today = timezone.localdate()
        day = data.get("on_date", today - timedelta(days=(today.weekday() - data["weekday"]) % 7))
        if day.weekday() != data["weekday"] or day > today:
            raise ValidationError(
                "Дата должна соответствовать дню недели и быть не позднее сегодня."
            )
        stays = period_stays(day, day).filter(client=data["client"]).select_related("room")
        results = []
        for stay in stays:
            schedules = (
                CleaningSchedule.objects.filter(
                    floor=stay.room.floor,
                    weekday=data["weekday"],
                    effective_from__lte=day,
                    employee__hired_on__lte=day,
                )
                .filter(Q(effective_to__isnull=True) | Q(effective_to__gt=day))
                .filter(Q(employee__dismissed_on__isnull=True) | Q(employee__dismissed_on__gt=day))
                .select_related("employee", "floor")
            )
            results.append(
                {
                    "room": stay.room.number,
                    "stay": stay.pk,
                    "schedules": s.ScheduleSerializer(schedules, many=True).data,
                }
            )
        return Response(
            {
                "client": data["client"].pk,
                "on_date": day,
                "weekday": data["weekday"],
                "results": results,
            }
        )

    @action(detail=False, url_path="free-rooms")
    def free_rooms(self, request):
        now = timezone.now()
        occupancy = {
            r["room"]: r["n"]
            for r in Stay.objects.filter(check_in__lte=now)
            .filter(Q(check_out__isnull=True) | Q(check_out__gt=now))
            .order_by()
            .values("room")
            .annotate(n=Count("id"))
        }
        rooms, free, beds = [], 0, 0
        for room in Room.objects.select_related("room_type", "floor"):
            count = occupancy.get(room.pk, 0)
            available = room.room_type.capacity - count
            rooms.append(
                {
                    "id": room.pk,
                    "number": room.number,
                    "occupied": count,
                    "capacity": room.room_type.capacity,
                    "free_beds": available,
                }
            )
            free += int(count == 0)
            beds += available
        return Response(
            {"as_of": now, "free_rooms_count": free, "free_beds_count": beds, "rooms": rooms}
        )

    @action(detail=False, url_path="co-residents")
    def co_residents(self, request):
        data = s.validated(s.ClientPeriodQuery, request.query_params)
        today = timezone.localdate()
        stop = min(data["end"], today) + timedelta(days=1)
        stays = list(period_stays(data["start"], data["end"]).select_related("client"))
        own = [occupied_days(stay, today) for stay in stays if stay.client_id == data["client"].pk]
        clients = {}
        for stay in stays:
            if stay.client_id == data["client"].pk:
                continue
            first, last = occupied_days(stay, today)
            if any(max(first, a, data["start"]) < min(last, b, stop) for a, b in own):
                client = stay.client
                clients[client.pk] = {
                    "id": client.pk,
                    "name": str(client),
                    "city": client.city,
                    "home_address": client.home_address,
                }
        return Response(
            {
                "client": data["client"].pk,
                "start": data["start"],
                "end": data["end"],
                "count": len(clients),
                "results": list(clients.values()),
            }
        )

    @action(detail=False)
    def quarterly(self, request):
        quarter = s.validated(s.QuarterQuery, request.query_params)["quarter"]
        # Согласованный снимок всех комнат и проживаний во время построения отчёта.
        with hotel_transaction():
            result = quarterly_report(quarter)
        return Response(result)
