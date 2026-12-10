from collections import defaultdict

from django.db.models import Exists, OuterRef, Q, Sum
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from . import serializers
from .models import Bus, BusType, Driver, DriverClass, PayRate, Route, ServiceAbsence, WorkSchedule
from .reports import drivers_per_class, fleet_report


class DriverClassViewSet(viewsets.ModelViewSet):
    queryset = DriverClass.objects.order_by("pk")
    serializer_class = serializers.DriverClassSerializer


class PayRateViewSet(viewsets.ModelViewSet):
    queryset = PayRate.objects.order_by("driver_class", "min_years")
    serializer_class = serializers.PayRateSerializer


class BusTypeViewSet(viewsets.ModelViewSet):
    queryset = BusType.objects.prefetch_related("buses").order_by("pk")
    serializer_class = serializers.BusTypeSerializer


class BusViewSet(viewsets.ModelViewSet):
    queryset = Bus.objects.select_related("bus_type").order_by("pk")
    serializer_class = serializers.BusSerializer


class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.order_by("route_number")
    serializer_class = serializers.RouteSerializer

    def get_serializer_class(self):
        if self.action == "retrieve":
            return serializers.RouteDetailSerializer
        return super().get_serializer_class()

    @action(detail=True, methods=["get"])
    def drivers(self, request, pk=None):
        route = self.get_object()
        shifts_by_driver = defaultdict(list)
        for shift in route.shifts.all():
            data = serializers.WorkScheduleSerializer(shift).data
            shifts_by_driver[shift.planned_driver_id].append(data)
            if shift.actual_driver_id and shift.actual_driver_id != shift.planned_driver_id:
                shifts_by_driver[shift.actual_driver_id].append(data)

        drivers = (Driver.objects.filter(Q(route=route) | Q(pk__in=shifts_by_driver))
                   .order_by("pk").values("employee_number", "last_name", "first_name"))
        return Response([{**driver, "shifts": shifts_by_driver[driver["employee_number"]]} for driver in drivers])


class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.select_related("driver_class").order_by("pk")
    serializer_class = serializers.DriverSerializer


class WorkScheduleViewSet(viewsets.ModelViewSet):
    queryset = WorkSchedule.objects.all()
    serializer_class = serializers.WorkScheduleSerializer


class ServiceAbsenceViewSet(viewsets.ModelViewSet):
    queryset = ServiceAbsence.objects.select_related("schedule").order_by("schedule__date", "pk")
    serializer_class = serializers.ServiceAbsenceSerializer


@api_view(["GET"])
def route_hours(request):
    return Response(Route.objects.order_by("route_number").values("route_id", "route_number", "opens_at", "closes_at"))


@api_view(["GET"])
def route_duration(request):
    return Response(Route.objects.aggregate(total_duration_minutes=Sum("duration_minutes", default=0)))


@api_view(["GET"])
def absences_by_day(request):
    query = serializers.ReportDateSerializer(data=request.query_params)
    query.is_valid(raise_exception=True)
    # При замене водителя плановый автобус всё же мог выйти в эту смену.
    operated = WorkSchedule.objects.filter(
        result=WorkSchedule.Result.OPERATED, date=OuterRef("schedule__date"),
        shift_number=OuterRef("schedule__shift_number"), actual_bus=OuterRef("schedule__planned_bus"),
    )
    rows = (ServiceAbsence.objects.select_related("schedule").filter(schedule__date=query.validated_data["date"])
            .filter(~Exists(operated)).order_by("schedule__shift_number", "schedule__planned_bus"))
    return Response(serializers.ServiceAbsenceSerializer(rows, many=True).data)


@api_view(["GET"])
def driver_classes(request):
    return Response(drivers_per_class(timezone.localdate()))


@api_view(["GET"])
def fleet_summary(request):
    day = request.query_params.get("date", timezone.localdate())
    query = serializers.ReportDateSerializer(data={"date": day})
    query.is_valid(raise_exception=True)
    return Response(fleet_report(query.validated_data["date"]))
