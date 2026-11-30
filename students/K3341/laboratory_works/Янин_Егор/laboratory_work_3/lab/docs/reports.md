# Представления отчетов

Отчетные представления формируют агрегированные данные о маршрутном движении, водителях и парке автобусов.

```python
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
```

Для активного маршрута формирует отчет с водителями и их сменами на этом маршруте. Если маршрут не найден или неактивен, возвращает ответ `404`.
**Методы:** `GET`

```python
class RouteMovementReportAPIView(generics.ListAPIView):
    queryset = Route.objects.filter(is_active=True).order_by('route_number')
    serializer_class = RouteMovementReportSerializer
```

Возвращает список активных маршрутов с временем начала и окончания движения, отсортированный по номеру маршрута.
**Методы:** `GET`

```python
class DriversByClassReportAPIView(APIView):
    def get(self, request):
        report = DriverClass.objects.annotate(
            active_driver_count=Count('driver', filter=Q(driver__is_active=True))
        ).order_by('name')

        return Response(DriversByClassReportSerializer(report, many=True).data)
```

Группирует водителей по классам и подсчитывает количество активных водителей в каждом классе.
**Методы:** `GET`

```python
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
```

Формирует отчет по типам автобусов. Для каждого типа показывает маршруты, где используются активные автобусы и водители, а также уникальные списки автобусов и водителей для каждого маршрута.
**Методы:** `GET`
