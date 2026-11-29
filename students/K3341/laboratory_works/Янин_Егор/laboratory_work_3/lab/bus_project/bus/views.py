from django.shortcuts import render
from django.db.models import Count, Q
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from .models import Bus, BusType, Driver, DriverClass, Route, SalaryRate, WorkSchedule
from .serializers import *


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
    queryset = Driver.objects.filter(is_active=True)
    serializer_class = DriverSerializer


class AllDriverAPIView(generics.ListAPIView):
    queryset = Driver.objects.all()
    serializer_class = AllDriverSerializer


class DriverByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Driver.objects.filter(is_active=True)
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


class WorkScheduleByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = WorkSchedule.objects.all()
    serializer_class = WorkScheduleSerializer
    lookup_field = 'id'


class RouteDriversReportAPIView(APIView):
    def get(self, request, id):
        route = Route.objects.filter(id=id, is_active=True).first()
        if route is None:
            return Response({'detail': 'Active route not found.'}, status=404)

        schedules = (
            WorkSchedule.objects
            .filter(route=route)
            .select_related('driver', 'bus')
            .order_by('work_date', 'shift_start', 'shift_end')
        )

        drivers = {}
        for schedule in schedules:
            if schedule.driver.is_active:
                drivers.setdefault(schedule.driver.id, { # type: ignore
                    'id': schedule.driver.id, # type: ignore
                    'name': schedule.driver.name,
                    'surname': schedule.driver.surname,
                    'patronymic': schedule.driver.patronymic,
                    'phone': schedule.driver.phone,
                    'driver_class': schedule.driver.driver_class,
                    'schedules': [],
                })['schedules'].append(schedule)

        report = {
            'route': route,
            'drivers': list(drivers.values()),
        }

        return Response(RouteDriversReportSerializer(report).data)


class RouteMovementReportAPIView(generics.ListAPIView):
    queryset = Route.objects.filter(is_active=True).order_by('route_number')
    serializer_class = RouteMovementReportSerializer


class DriversByClassReportAPIView(APIView):
    def get(self, request):
        report = DriverClass.objects.annotate(
            active_driver_count=Count(
                'driver',
                filter=Q(driver__is_active=True),
            )
        ).order_by('name')

        return Response(
            DriversByClassReportSerializer(report, many=True).data
        )