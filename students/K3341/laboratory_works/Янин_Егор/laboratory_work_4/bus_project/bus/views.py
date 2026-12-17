from django.shortcuts import render
from django.db import transaction
from django.db.models import Count, Prefetch, Q
from django import forms
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from .models import (
    Bus,
    BusLineStatus,
    BusType,
    Driver,
    DriverClass,
    Route,
    SalaryRate,
    WorkSchedule,
)
from .serializers import *
from .filters import QueryParamsFilterBackend

DRIVER_ROUTES_PREFETCH = Prefetch('routes', queryset=Route.objects.order_by('id').distinct())


class QueryFilteredListMixin:
    filter_backends = [QueryParamsFilterBackend]
    search_field = forms.CharField(max_length=100, strip=True)


class BusAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = Bus.objects.filter(is_active=True)
    serializer_class = BusSerializer
    search_fields = ('registration_number', 'bus_type__type_name')
    query_filter_fields = {
        'bus_type': ('bus_type_id', forms.IntegerField(min_value=1)),
        'registration_number': (
            'registration_number__icontains',
            forms.CharField(max_length=20, strip=True),
        ),
    }


class AllBusAPIView(QueryFilteredListMixin, generics.ListAPIView):
    queryset = Bus.objects.all()
    serializer_class = AllBusSerializer
    search_fields = ('registration_number', 'bus_type__type_name')
    query_filter_fields = {
        'bus_type': ('bus_type_id', forms.IntegerField(min_value=1)),
        'registration_number': (
            'registration_number__icontains',
            forms.CharField(max_length=20, strip=True),
        ),
        'is_active': ('is_active', forms.BooleanField(required=False)),
    }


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


class BusTypeAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer
    search_fields = ('type_name',)
    query_filter_fields = {
        'capacity_min': ('capacity__gte', forms.IntegerField(min_value=0)),
        'capacity_max': ('capacity__lte', forms.IntegerField(min_value=0)),
    }


class BusTypeByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer
    lookup_field = 'id'


class RouteAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = Route.objects.filter(is_active=True)
    serializer_class = RouteSerializer
    search_fields = ('route_number', 'start_point', 'end_point')
    query_filter_fields = {
        'route_number': (
            'route_number__icontains',
            forms.CharField(max_length=20, strip=True),
        ),
        'start_point': (
            'start_point__icontains',
            forms.CharField(max_length=255, strip=True),
        ),
        'end_point': (
            'end_point__icontains',
            forms.CharField(max_length=255, strip=True),
        ),
        'movement_start_after': ('movement_start__gte', forms.TimeField()),
        'movement_end_before': ('movement_end__lte', forms.TimeField()),
    }


class AllRouteAPIView(QueryFilteredListMixin, generics.ListAPIView):
    queryset = Route.objects.all()
    serializer_class = AllRouteSerializer
    search_fields = ('route_number', 'start_point', 'end_point')
    query_filter_fields = {
        'route_number': (
            'route_number__icontains',
            forms.CharField(max_length=20, strip=True),
        ),
        'start_point': (
            'start_point__icontains',
            forms.CharField(max_length=255, strip=True),
        ),
        'end_point': (
            'end_point__icontains',
            forms.CharField(max_length=255, strip=True),
        ),
        'movement_start_after': ('movement_start__gte', forms.TimeField()),
        'movement_end_before': ('movement_end__lte', forms.TimeField()),
        'is_active': ('is_active', forms.BooleanField(required=False)),
    }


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


class DriverAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = Driver.objects.filter(is_active=True).prefetch_related(
        DRIVER_ROUTES_PREFETCH
    )
    serializer_class = DriverSerializer
    search_fields = ('name', 'surname', 'patronymic', 'phone', 'user__username')
    query_filter_fields = {
        'driver_class': ('driver_class_id', forms.IntegerField(min_value=1)),
        'route': ('routes__id', forms.IntegerField(min_value=1)),
    }
    filter_results_distinct = True


class AllDriverAPIView(QueryFilteredListMixin, generics.ListAPIView):
    queryset = Driver.objects.all().prefetch_related(DRIVER_ROUTES_PREFETCH)
    serializer_class = AllDriverSerializer
    search_fields = ('name', 'surname', 'patronymic', 'phone', 'user__username')
    query_filter_fields = {
        'driver_class': ('driver_class_id', forms.IntegerField(min_value=1)),
        'route': ('routes__id', forms.IntegerField(min_value=1)),
        'is_active': ('is_active', forms.BooleanField(required=False)),
    }
    filter_results_distinct = True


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


class DriverClassAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = DriverClass.objects.all()
    serializer_class = DriverClassSerializer
    search_fields = ('name',)


class SalaryRateAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer
    search_fields = ('driver_class__name',)
    query_filter_fields = {
        'driver_class': ('driver_class_id', forms.IntegerField(min_value=1)),
        'experience_from_min': (
            'experience_from__gte',
            forms.IntegerField(min_value=0),
        ),
        'experience_to_max': (
            'experience_to__lte',
            forms.IntegerField(min_value=0),
        ),
        'salary_min': (
            'salary_amount__gte',
            forms.DecimalField(max_digits=10, decimal_places=2, min_value=0),
        ),
        'salary_max': (
            'salary_amount__lte',
            forms.DecimalField(max_digits=10, decimal_places=2, min_value=0),
        ),
    }


class SalaryRateByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer
    lookup_field = 'id'


class WorkScheduleAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = WorkSchedule.objects.all()
    serializer_class = WorkScheduleSerializer
    search_fields = (
        'driver__name',
        'driver__surname',
        'route__route_number',
        'bus__registration_number',
    )
    query_filter_fields = {
        'work_date': ('work_date', forms.DateField()),
        'date_from': ('work_date__gte', forms.DateField()),
        'date_to': ('work_date__lte', forms.DateField()),
        'driver': ('driver_id', forms.IntegerField(min_value=1)),
        'bus': ('bus_id', forms.IntegerField(min_value=1)),
        'route': ('route_id', forms.IntegerField(min_value=1)),
        'shift_start_after': ('shift_start__gte', forms.TimeField()),
        'shift_end_before': ('shift_end__lte', forms.TimeField()),
    }

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class WorkScheduleByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = WorkSchedule.objects.all()
    serializer_class = WorkScheduleSerializer
    lookup_field = 'id'


class BusLineStatusAPIView(QueryFilteredListMixin, generics.ListCreateAPIView):
    queryset = BusLineStatus.objects.select_related('bus', 'route')
    serializer_class = BusLineStatusSerializer
    search_fields = (
        'bus__registration_number',
        'route__route_number',
        'description',
    )
    query_filter_fields = {
        'service_date': ('service_date', forms.DateField()),
        'date_from': ('service_date__gte', forms.DateField()),
        'date_to': ('service_date__lte', forms.DateField()),
        'status': (
            'status',
            forms.ChoiceField(choices=BusLineStatus._meta.get_field('status').choices),
        ),
        'reason': (
            'reason',
            forms.ChoiceField(choices=BusLineStatus._meta.get_field('reason').choices),
        ),
        'bus': ('bus_id', forms.IntegerField(min_value=1)),
        'route': ('route_id', forms.IntegerField(min_value=1)),
    }


class BusLineStatusByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = BusLineStatus.objects.select_related('bus', 'route')
    serializer_class = BusLineStatusSerializer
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


class RouteMovementReportAPIView(QueryFilteredListMixin, generics.ListAPIView):
    queryset = Route.objects.filter(is_active=True).order_by('route_number')
    serializer_class = RouteMovementReportSerializer
    search_fields = ('route_number',)
    query_filter_fields = {
        'movement_start_after': ('movement_start__gte', forms.TimeField()),
        'movement_end_before': ('movement_end__lte', forms.TimeField()),
    }


class DriversByClassReportAPIView(APIView):
    def get(self, request):
        report = DriverClass.objects.annotate(
            active_driver_count=Count('driver', filter=Q(driver__is_active=True))
        ).order_by('name')

        return Response(DriversByClassReportSerializer(report, many=True).data)


class FleetByBusTypeReportAPIView(QueryFilteredListMixin, generics.ListAPIView):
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
    search_fields = ('type_name',)
    query_filter_fields = {
        'capacity_min': ('capacity__gte', forms.IntegerField(min_value=0)),
        'capacity_max': ('capacity__lte', forms.IntegerField(min_value=0)),
    }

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