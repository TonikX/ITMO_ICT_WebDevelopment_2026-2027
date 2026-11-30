from django.shortcuts import render
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from .models import Bus, BusType, Driver, DriverClass, Route, SalaryRate, WorkSchedule
from .serializers import *

DRIVER_ROUTES_PREFETCH = Prefetch('routes', queryset=Route.objects.order_by('id').distinct())


class BusAPIView(generics.ListCreateAPIView):
    queryset = Bus.objects.filter(is_active=True)
    serializer_class = BusSerializer


class AllBusAPIView(generics.ListAPIView):
    queryset = Bus.objects.all()
    serializer_class = AllBusSerializer


class BusByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Bus.objects.filter(is_active=True)
    serializer_class = BusSerializer
    lookup_field = 'id'

class BusDeleteAPIView(generics.DestroyAPIView):
    queryset = Bus.objects.all()
    serializer_class = SoftDeleteSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data={}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=204)


class BusTypeAPIView(generics.ListCreateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer


class BusTypeByIdAPIView(generics.UpdateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer
    lookup_field = 'id'


class RouteAPIView(generics.ListCreateAPIView):
    queryset = Route.objects.filter(is_active=True)
    serializer_class = RouteSerializer


class AllRouteAPIView(generics.ListAPIView):
    queryset = Route.objects.all()
    serializer_class = AllRouteSerializer


class RouteByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Route.objects.filter(is_active=True)
    serializer_class = RouteSerializer
    lookup_field = 'id'


class RouteDeleteAPIView(generics.DestroyAPIView):
    queryset = Route.objects.all()
    serializer_class = SoftDeleteSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data={}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=204)


class DriverAPIView(generics.ListCreateAPIView):
    queryset = Driver.objects.filter(is_active=True).prefetch_related(
        DRIVER_ROUTES_PREFETCH
    )
    serializer_class = DriverSerializer


class AllDriverAPIView(generics.ListAPIView):
    queryset = Driver.objects.all().prefetch_related(DRIVER_ROUTES_PREFETCH)
    serializer_class = AllDriverSerializer


class DriverByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Driver.objects.filter(is_active=True).prefetch_related(
        DRIVER_ROUTES_PREFETCH
    )
    serializer_class = DriverSerializer
    lookup_field = 'id'

class DriverDeleteAPIView(generics.DestroyAPIView):
    queryset = Driver.objects.all()
    serializer_class = SoftDeleteSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data={}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=204)


class DriverClassAPIView(generics.ListCreateAPIView):
    queryset = DriverClass.objects.all()
    serializer_class = DriverClassSerializer


class SalaryRateAPIView(generics.ListCreateAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer


class SalaryRateByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer
    lookup_field = 'id'


class WorkScheduleAPIView(generics.ListCreateAPIView):
    queryset = WorkSchedule.objects.all()
    serializer_class = WorkScheduleSerializer

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class WorkScheduleByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = WorkSchedule.objects.all()
    serializer_class = WorkScheduleSerializer
    lookup_field = 'id'


class RouteDriversReportAPIView(APIView):
    def get(self, request, id):
        schedules = WorkSchedule.objects.filter(route_id=id).select_related(
            'bus__bus_type'
        ).order_by('work_date', 'shift_start', 'shift_end')

        drivers = Driver.objects.filter(is_active=True).distinct().select_related(
            'driver_class'
        ).prefetch_related(
            Prefetch(
                'workschedule_set',
                queryset=schedules,
                to_attr='report_schedules',
            ),
            DRIVER_ROUTES_PREFETCH,
        )

        route = Route.objects.filter(id=id, is_active=True).prefetch_related(
            Prefetch('drivers', queryset=drivers, to_attr='report_drivers')
        ).first()

        if route is None:
            return Response({'detail': 'Active route not found.'}, status=404)

        report = {
            'route': route,
            'drivers': route.report_drivers, # type: ignore
        }

        return Response(RouteDriversReportSerializer(report).data)


class RouteMovementReportAPIView(generics.ListAPIView):
    queryset = Route.objects.filter(is_active=True).order_by('route_number')
    serializer_class = RouteMovementReportSerializer


class DriversByClassReportAPIView(APIView):
    def get(self, request):
        report = DriverClass.objects.annotate(
            active_driver_count=Count('driver', filter=Q(driver__is_active=True))
        ).order_by('name')

        return Response(DriversByClassReportSerializer(report, many=True).data)


class FleetByBusTypeReportAPIView(generics.ListAPIView):
    active_schedules = WorkSchedule.objects.filter(
        route__is_active=True,
        driver__is_active=True,
    ).select_related('route', 'driver__user', 'driver__driver_class'
    ).prefetch_related(
        Prefetch(
            'driver__routes',
            queryset=Route.objects.order_by('id').distinct(),
        )
    ).order_by('route__route_number', 'work_date', 'shift_start', 'id')

    active_buses = Bus.objects.filter(is_active=True).select_related(
        'bus_type'
    ).prefetch_related(Prefetch(
            'workschedule_set',
            queryset=active_schedules,
            to_attr='report_schedules',
        )
    )
    
    queryset = (
        BusType.objects
        .filter(
            bus__is_active=True,
            bus__workschedule__route__is_active=True,
            bus__workschedule__driver__is_active=True,
        )
        .distinct()
        .order_by('type_name')
        .prefetch_related(
            Prefetch(
                'bus_set',
                queryset=active_buses,
                to_attr='report_buses',
            )
        )
    )
    serializer_class = FleetBusTypeReportSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        bus_types = page if page is not None else queryset

        for bus_type in bus_types:
            routes = {}
            for bus in bus_type.report_buses:
                for schedule in bus.report_schedules:
                    route = schedule.route
                    route_report = routes.setdefault(route.id, {
                        'id': route.id,
                        'route_number': route.route_number,
                        'start_point': route.start_point,
                        'end_point': route.end_point,
                        'movement_start': route.movement_start,
                        'movement_end': route.movement_end,
                        'interval_minutes': route.interval_minutes,
                        'duration_minutes': route.duration_minutes,
                        'is_active': route.is_active,
                        'buses': {},
                        'drivers': {},
                    })
                    route_report['buses'][bus.id] = bus
                    route_report['drivers'][schedule.driver.id] = schedule.driver

            bus_type.routes = [
                {
                    **route,
                    'buses': list(route['buses'].values()),
                    'drivers': list(route['drivers'].values()),
                }
                for route in routes.values()
            ]

        serializer = self.get_serializer(bus_types, many=True)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)