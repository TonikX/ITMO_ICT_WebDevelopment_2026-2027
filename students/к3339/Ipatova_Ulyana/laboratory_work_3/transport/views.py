from datetime import date, datetime, time, timedelta

from django.db.models import Count, Q, Sum
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response

from .models import (
    BusType, Bus, Route, PassportDriver, DriverClass, Driver,
    SalaryTariff, DriverAssignment, WorkShift,
)
from .serializers import (
    BusTypeSerializer, BusSerializer, RouteSerializer, PassportDriverSerializer,
    DriverClassSerializer, DriverSerializer, SalaryTariffSerializer,
    DriverAssignmentSerializer, WorkShiftSerializer,
    BusTypeDetailSerializer, DriverDetailSerializer,
)


# Проверяет параметр даты и использует текущую дату, если необязательный параметр отсутствует.
def get_request_date(value, required=False):
    if value is None:
        if required:
            raise ValidationError({"date": "Укажите дату в формате YYYY-MM-DD."})
        return timezone.localdate()
    try:
        selected_date = date.fromisoformat(value)
        if selected_date.isoformat() != value:
            raise ValueError
    except ValueError:
        raise ValidationError({"date": "Укажите корректную дату в формате YYYY-MM-DD."})
    return selected_date


# Возвращает ошибку 400 вместо ошибки сервера при наличии защищённых связей.
def delete_object(instance):
    try:
        instance.delete()
    except ProtectedError:
        raise ValidationError(
            "Нельзя удалить объект: на него ссылаются другие записи. "
            "Для увольнения, списания или закрытия используйте изменение соответствующих полей.",
        )


# Вычисляет средний возраст в полных годах и средний общий стаж на одну дату.
def calculate_driver_averages(drivers, current_date):
    driver_count = 0
    total_age = 0
    total_experience = 0
    for driver in drivers:
        age = current_date.year - driver.birth_date.year
        if (current_date.month, current_date.day) < (driver.birth_date.month, driver.birth_date.day):
            age -= 1
        total_age += age
        total_experience += driver.calculate_total_experience(as_of_date=current_date)
        driver_count += 1
    if driver_count == 0:
        return None, None
    return round(total_age / driver_count, 2), round(total_experience / driver_count, 2)


class BusTypeViewSet(viewsets.ModelViewSet):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer
    permission_classes = [IsAdminUser]

    # Формирует текущий сводный отчёт по автопарку с группировкой по типам автобусов.
    @action(detail=False, methods=["get"], url_path="park-report")
    def park_report(self, request):
        current_date = timezone.localdate()

        # Получение действующих автобусов, водителей, маршрутов и назначений.
        current_buses = Bus.objects.filter(arrival_date__lte=current_date).filter(
            Q(write_off_date__isnull=True) | Q(write_off_date__gte=current_date),
        )
        working_drivers = Driver.objects.filter(employment_date__lte=current_date).filter(
            Q(dismissal_date__isnull=True) | Q(dismissal_date__gte=current_date),
        )
        active_routes = Route.objects.filter(is_active=True)
        current_assignments = DriverAssignment.objects.filter(
            start_date__lte=current_date, bus__in=current_buses,
            driver__in=working_drivers, route__in=active_routes,
        ).filter(Q(end_date__isnull=True) | Q(end_date__gte=current_date))

        # Общая статистика считается независимо от назначений и групп типов.
        total_duration = active_routes.aggregate(total=Sum("duration_minutes"))["total"]
        if total_duration is None:
            total_duration = 0
        average_age, average_experience = calculate_driver_averages(working_drivers, current_date)
        summary = {
            "total_bus_count": current_buses.count(),
            "total_driver_count": working_drivers.count(),
            "total_route_count": active_routes.count(),
            "total_duration_minutes": total_duration,
            "average_driver_age_years": average_age,
            "average_driver_experience_months": average_experience,
        }

        # Группировка обслуживаемых маршрутов по всем существующим типам автобусов.
        bus_types = []
        for bus_type in self.get_queryset().order_by("bus_type_id"):
            type_assignments = current_assignments.filter(bus__bus_type=bus_type)
            type_routes = active_routes.filter(assignments__in=type_assignments).distinct().order_by("route_number")
            type_drivers = working_drivers.filter(assignments__in=type_assignments).distinct()
            routes = []
            for route in type_routes:
                route_assignments = type_assignments.filter(route=route)
                route_data = RouteSerializer(route).data

                # Списки содержат только участников назначений данного типа и маршрута.
                route_data["buses"] = []
                route_buses = current_buses.filter(assignments__in=route_assignments).distinct().order_by("bus_id")
                for bus in route_buses:
                    route_data["buses"].append({
                        "bus_id": bus.pk, "registration_number": bus.registration_number,
                    })
                route_data["drivers"] = []
                route_drivers = working_drivers.filter(assignments__in=route_assignments).distinct().select_related(
                    "driver_class",
                ).order_by("driver_id")
                for driver in route_drivers:
                    route_data["drivers"].append({
                        "driver_id": driver.pk, "full_name": str(driver).strip(),
                        "driver_class": driver.driver_class.class_name,
                        "total_experience_months": driver.calculate_total_experience(as_of_date=current_date),
                    })
                routes.append(route_data)

            # Средние значения считаются по уникальным водителям группы.
            average_age, average_experience = calculate_driver_averages(type_drivers, current_date)
            type_duration = type_routes.aggregate(total=Sum("duration_minutes"))["total"]
            if type_duration is None:
                type_duration = 0
            bus_types.append({
                "bus_type_id": bus_type.pk, "type_name": bus_type.type_name, "capacity": bus_type.capacity,
                "bus_count": current_buses.filter(bus_type=bus_type).count(),
                "driver_count": type_drivers.count(), "route_count": type_routes.count(),
                "total_duration_minutes": type_duration,
                "average_driver_age_years": average_age,
                "average_driver_experience_months": average_experience,
                "routes": routes,
            })

        # Формирование итогового ответа без изменения данных в базе.
        return Response({"report_date": current_date, "summary": summary, "bus_types": bus_types})

    # Добавляет вложенные автобусы только при получении одного типа.
    def get_serializer_class(self):
        if self.action == "retrieve":
            return BusTypeDetailSerializer
        return self.serializer_class

    # Обрабатывает удаление типа с защищёнными связями.
    def perform_destroy(self, instance):
        delete_object(instance)


class BusViewSet(viewsets.ModelViewSet):
    queryset = Bus.objects.all()
    serializer_class = BusSerializer
    permission_classes = [IsAdminUser]

    # Возвращает автобусы с подтверждённым невыходом и без фактической работы за день.
    @action(detail=False, methods=["get"], url_path="not-on-line")
    def not_on_line(self, request):
        selected_date = get_request_date(request.query_params.get("date"), required=True)
        day_start = timezone.make_aware(
            datetime.combine(selected_date, time.min), timezone.get_default_timezone(),
        )
        day_end = day_start + timedelta(days=1)
        shifts = WorkShift.objects.filter(
            planned_start_at__lt=day_end, planned_end_at__gt=day_start,
        ).select_related("assignment__bus__bus_type").order_by("planned_start_at", "shift_id")

        # Участие хотя бы в одной выполненной смене означает выход автобуса на линию.
        worked_bus_ids = set()
        for shift in shifts:
            if shift.status == "completed" and shift.actual_bus_id is not None:
                worked_bus_ids.add(shift.actual_bus_id)

        buses = {}
        for shift in shifts:
            if shift.deviation_reason not in ["bus_breakdown", "driver_absence"]:
                continue
            missed_shift = shift.status == "cancelled"
            if shift.status == "completed" and shift.deviation_reason == "bus_breakdown":
                if shift.actual_bus_id is not None and shift.actual_bus_id != shift.assignment.bus_id:
                    missed_shift = True
            if not missed_shift:
                continue
            bus = shift.assignment.bus
            if bus.pk in worked_bus_ids or bus.arrival_date > selected_date:
                continue
            if bus.write_off_date is not None and bus.write_off_date < selected_date:
                continue
            if bus.pk not in buses:
                buses[bus.pk] = {
                    "bus_id": bus.pk, "registration_number": bus.registration_number,
                    "bus_type": bus.bus_type.type_name, "reasons": [],
                }
            reason = shift.get_deviation_reason_display()
            if reason not in buses[bus.pk]["reasons"]:
                buses[bus.pk]["reasons"].append(reason)
        return Response(list(buses.values()))

    # Проверяет назначения и смены при изменении дат поступления и списания автобуса.
    def perform_update(self, serializer):
        bus = serializer.instance
        arrival_date = serializer.validated_data.get("arrival_date", bus.arrival_date)
        if arrival_date != bus.arrival_date:
            for assignment in bus.assignments.all():
                if assignment.start_date < arrival_date:
                    raise ValidationError({
                        "arrival_date": "Существующее назначение автобуса начинается раньше новой даты поступления.",
                    })
            shifts = WorkShift.objects.filter(status__in=["planned", "completed"]).select_related("assignment")
            for shift in shifts:
                used_bus_id = shift.assignment.bus_id
                if shift.status == "completed":
                    used_bus_id = shift.actual_bus_id
                start_date = timezone.localtime(shift.planned_start_at, timezone.get_default_timezone()).date()
                if used_bus_id == bus.pk and start_date < arrival_date:
                    raise ValidationError({
                        "arrival_date": "Автобус используется в смене раньше новой даты поступления.",
                    })
        write_off_date = serializer.validated_data.get("write_off_date", bus.write_off_date)
        if write_off_date is not None and write_off_date != bus.write_off_date:
            for assignment in bus.assignments.all():
                if assignment.end_date is None or assignment.end_date > write_off_date:
                    raise ValidationError({
                        "write_off_date": "Сначала завершите назначения автобуса не позже даты списания.",
                    })
            shifts = WorkShift.objects.filter(status__in=["planned", "completed"]).select_related("assignment")
            for shift in shifts:
                used_bus_id = shift.assignment.bus_id
                if shift.status == "completed":
                    used_bus_id = shift.actual_bus_id
                end_date = timezone.localtime(shift.planned_end_at, timezone.get_default_timezone()).date()
                if used_bus_id == bus.pk and end_date > write_off_date:
                    raise ValidationError({
                        "write_off_date": "Автобус используется в смене после даты списания. Скорректируйте смену.",
                    })
        serializer.save()

    # Обрабатывает удаление автобуса с защищёнными связями.
    def perform_destroy(self, instance):
        delete_object(instance)


class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.all()
    serializer_class = RouteSerializer
    permission_classes = [IsAdminUser]

    # Возвращает водителей маршрута и график с плановыми и фактическими участниками.
    @action(detail=True, methods=["get"], url_path="drivers-schedule")
    def drivers_schedule(self, request, pk=None):
        route = self.get_object()
        date_value = request.query_params.get("date")
        selected_date = get_request_date(date_value)
        assignments = route.assignments.filter(start_date__lte=selected_date).filter(
            Q(end_date__isnull=True) | Q(end_date__gte=selected_date),
        ).select_related("driver").order_by("driver_id", "assignment_id")

        # Сохраняем закреплённых водителей даже при отсутствии смен.
        drivers = {}
        for assignment in assignments:
            driver = assignment.driver
            if driver.pk not in drivers:
                drivers[driver.pk] = {"driver_id": driver.pk, "full_name": str(driver).strip(), "shifts": []}

        shifts = WorkShift.objects.filter(assignment__route=route)
        if date_value is not None:
            day_start = timezone.make_aware(
                datetime.combine(selected_date, time.min), timezone.get_default_timezone(),
            )
            day_end = day_start + timedelta(days=1)
            shifts = shifts.filter(planned_start_at__lt=day_end, planned_end_at__gt=day_start)
        else:
            shifts = shifts.filter(assignment__in=assignments)
        shifts = shifts.select_related(
            "assignment__driver", "assignment__bus", "actual_driver", "actual_bus",
        ).order_by("planned_start_at", "shift_id")

        # Одна смена может относиться к плановому водителю и к заменяющему его сотруднику.
        for shift in shifts:
            planned_driver = shift.assignment.driver
            planned_bus = shift.assignment.bus
            shift_data = {
                "shift_id": shift.pk,
                "planned_start_at": timezone.localtime(shift.planned_start_at, timezone.get_default_timezone()),
                "planned_end_at": timezone.localtime(shift.planned_end_at, timezone.get_default_timezone()),
                "planned_driver": {"driver_id": planned_driver.pk, "full_name": str(planned_driver).strip()},
                "planned_bus": {"bus_id": planned_bus.pk, "registration_number": planned_bus.registration_number},
                "actual_driver": None, "actual_bus": None,
                "status": shift.status, "deviation_reason": shift.deviation_reason,
                "deviation_reason_display": shift.get_deviation_reason_display(),
            }
            shift_drivers = [planned_driver]
            if shift.actual_driver is not None:
                shift_data["actual_driver"] = {
                    "driver_id": shift.actual_driver.pk, "full_name": str(shift.actual_driver).strip(),
                }
                if shift.actual_driver_id != planned_driver.pk:
                    shift_drivers.append(shift.actual_driver)
            if shift.actual_bus is not None:
                shift_data["actual_bus"] = {
                    "bus_id": shift.actual_bus.pk, "registration_number": shift.actual_bus.registration_number,
                }
            for driver in shift_drivers:
                if driver.pk not in drivers:
                    drivers[driver.pk] = {"driver_id": driver.pk, "full_name": str(driver).strip(), "shifts": []}
                drivers[driver.pk]["shifts"].append(shift_data)
        return Response({"route_id": route.pk, "route_number": route.route_number, "drivers": list(drivers.values())})

    # Возвращает время обслуживания активных маршрутов из их собственных характеристик.
    @action(detail=False, methods=["get"], url_path="service-hours")
    def service_hours(self, request):
        routes = self.get_queryset().filter(is_active=True).order_by("route_number").values(
            "route_id", "route_number", "start_point", "end_point",
            "service_start_time", "service_end_time", "interval_minutes",
        )
        return Response(list(routes))

    # Суммирует длительность каждого активного маршрута ровно один раз.
    @action(detail=False, methods=["get"], url_path="total-duration")
    def total_duration(self, request):
        result = self.get_queryset().filter(is_active=True).aggregate(total_duration_minutes=Sum("duration_minutes"))
        if result["total_duration_minutes"] is None:
            result["total_duration_minutes"] = 0
        return Response(result)

    # Не закрывает маршрут с незавершёнными назначениями или будущими плановыми сменами.
    def perform_update(self, serializer):
        route = serializer.instance
        is_active = serializer.validated_data.get("is_active", route.is_active)
        if route.is_active and not is_active:
            for assignment in route.assignments.all():
                if assignment.end_date is None or assignment.end_date >= timezone.localdate():
                    raise ValidationError({
                        "is_active": "Сначала завершите текущие и будущие назначения маршрута.",
                    })
            if WorkShift.objects.filter(
                assignment__route=route, status="planned", planned_start_at__gte=timezone.now(),
            ).exists():
                raise ValidationError({
                    "is_active": "Сначала скорректируйте будущие запланированные смены маршрута.",
                })
        serializer.save()

    # Обрабатывает удаление маршрута с защищёнными связями.
    def perform_destroy(self, instance):
        delete_object(instance)


class PassportDriverViewSet(viewsets.ModelViewSet):
    queryset = PassportDriver.objects.all()
    serializer_class = PassportDriverSerializer
    permission_classes = [IsAdminUser]

    # Обрабатывает удаление паспорта, используемого водителем.
    def perform_destroy(self, instance):
        delete_object(instance)


class DriverClassViewSet(viewsets.ModelViewSet):
    queryset = DriverClass.objects.all()
    serializer_class = DriverClassSerializer
    permission_classes = [IsAdminUser]

    # Считает работающих сегодня водителей каждого класса, включая классы с нулём сотрудников.
    @action(detail=False, methods=["get"], url_path="driver-count")
    def driver_count(self, request):
        today = timezone.localdate()
        classes = self.get_queryset().annotate(
            driver_count=Count("drivers", filter=(
                Q(drivers__employment_date__lte=today)
                & (Q(drivers__dismissal_date__isnull=True) | Q(drivers__dismissal_date__gte=today))
            )),
        ).order_by("class_id").values("class_id", "class_name", "driver_count")
        return Response(list(classes))

    # Обрабатывает удаление класса с защищёнными связями.
    def perform_destroy(self, instance):
        delete_object(instance)


class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.all()
    serializer_class = DriverSerializer
    permission_classes = [IsAdminUser]

    # Добавляет вложенные маршруты только при получении одного водителя.
    def get_serializer_class(self):
        if self.action == "retrieve":
            return DriverDetailSerializer
        return self.serializer_class

    # Проверяет назначения и смены при изменении дат трудоустройства и увольнения.
    def perform_update(self, serializer):
        driver = serializer.instance
        employment_date = serializer.validated_data.get("employment_date", driver.employment_date)
        if employment_date != driver.employment_date:
            for assignment in driver.assignments.all():
                if assignment.start_date < employment_date:
                    raise ValidationError({
                        "employment_date": "Существующее назначение водителя начинается раньше новой даты трудоустройства.",
                    })
            shifts = WorkShift.objects.filter(status__in=["planned", "completed"]).select_related("assignment")
            for shift in shifts:
                used_driver_id = shift.assignment.driver_id
                if shift.status == "completed":
                    used_driver_id = shift.actual_driver_id
                start_date = timezone.localtime(shift.planned_start_at, timezone.get_default_timezone()).date()
                if used_driver_id == driver.pk and start_date < employment_date:
                    raise ValidationError({
                        "employment_date": "Водитель участвует в смене раньше новой даты трудоустройства.",
                    })
        dismissal_date = serializer.validated_data.get("dismissal_date", driver.dismissal_date)
        if dismissal_date is not None and dismissal_date != driver.dismissal_date:
            for assignment in driver.assignments.all():
                if assignment.end_date is None or assignment.end_date > dismissal_date:
                    raise ValidationError({
                        "dismissal_date": "Сначала завершите назначения водителя не позже даты увольнения.",
                    })
            shifts = WorkShift.objects.filter(status__in=["planned", "completed"]).select_related("assignment")
            for shift in shifts:
                used_driver_id = shift.assignment.driver_id
                if shift.status == "completed":
                    used_driver_id = shift.actual_driver_id
                end_date = timezone.localtime(shift.planned_end_at, timezone.get_default_timezone()).date()
                if used_driver_id == driver.pk and end_date > dismissal_date:
                    raise ValidationError({
                        "dismissal_date": "Водитель участвует в смене после даты увольнения. Скорректируйте смену.",
                    })
        serializer.save()

    # Обрабатывает удаление водителя с защищёнными связями.
    def perform_destroy(self, instance):
        delete_object(instance)


class SalaryTariffViewSet(viewsets.ModelViewSet):
    queryset = SalaryTariff.objects.all()
    serializer_class = SalaryTariffSerializer
    permission_classes = [IsAdminUser]


class DriverAssignmentViewSet(viewsets.ModelViewSet):
    queryset = DriverAssignment.objects.all()
    serializer_class = DriverAssignmentSerializer
    permission_classes = [IsAdminUser]

    # Сохраняет участников и период назначения согласованными с существующими сменами.
    def perform_update(self, serializer):
        assignment = serializer.instance
        driver = serializer.validated_data.get("driver", assignment.driver)
        bus = serializer.validated_data.get("bus", assignment.bus)
        route = serializer.validated_data.get("route", assignment.route)
        start_date = serializer.validated_data.get("start_date", assignment.start_date)
        end_date = serializer.validated_data.get("end_date", assignment.end_date)
        shifts = assignment.shifts.all()
        if shifts.exists():
            if driver.pk != assignment.driver_id or bus.pk != assignment.bus_id or route.pk != assignment.route_id:
                raise ValidationError("У назначения уже есть смены. Завершите его и создайте новое назначение.")
            if start_date != assignment.start_date or end_date != assignment.end_date:
                for shift in shifts:
                    shift_start = timezone.localtime(shift.planned_start_at, timezone.get_default_timezone()).date()
                    shift_end = timezone.localtime(shift.planned_end_at, timezone.get_default_timezone()).date()
                    if shift_start < start_date or (end_date is not None and shift_end > end_date):
                        raise ValidationError("Новый период назначения не включает существующие смены.")
        serializer.save()

    # Обрабатывает удаление назначения с рабочими сменами.
    def perform_destroy(self, instance):
        delete_object(instance)


class WorkShiftViewSet(viewsets.ModelViewSet):
    queryset = WorkShift.objects.all()
    serializer_class = WorkShiftSerializer
    permission_classes = [IsAdminUser]
