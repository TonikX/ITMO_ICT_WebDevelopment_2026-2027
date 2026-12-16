from datetime import date, datetime, timedelta

from django.utils import timezone
from rest_framework import serializers

from .models import (
    BusType,
    Bus,
    Route,
    PassportDriver,
    DriverClass,
    Driver,
    SalaryTariff,
    DriverAssignment,
    WorkShift,
)


class BusTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusType
        fields = ["bus_type_id", "type_name", "capacity"]

    def validate_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError("Вместимость должна быть больше нуля.")
        return value


class BusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bus
        fields = [
            "bus_id", "registration_number", "bus_type",
            "arrival_date", "write_off_date",
        ]

    def validate(self, attrs):
        arrival_date = attrs.get("arrival_date", getattr(self.instance, "arrival_date", None))
        write_off_date = attrs.get("write_off_date", getattr(self.instance, "write_off_date", None))
        if arrival_date is not None and write_off_date is not None:
            if write_off_date < arrival_date:
                raise serializers.ValidationError({
                    "write_off_date": "Дата списания не может быть раньше даты поступления.",
                })
        return attrs


class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = [
            "route_id", "route_number", "start_point", "end_point",
            "service_start_time", "service_end_time", "interval_minutes",
            "duration_minutes", "is_active",
        ]

    def validate_route_number(self, value):
        if value <= 0:
            raise serializers.ValidationError("Номер маршрута должен быть больше нуля.")
        return value

    def validate_interval_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("Интервал движения должен быть больше нуля.")
        return value

    def validate_duration_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("Длительность маршрута должна быть больше нуля.")
        return value

    def validate(self, attrs):
        if self.partial and set(attrs) == {"is_active"}:
            return attrs

        start_time = attrs.get("service_start_time", getattr(self.instance, "service_start_time", None))
        end_time = attrs.get("service_end_time", getattr(self.instance, "service_end_time", None))
        duration = attrs.get("duration_minutes", getattr(self.instance, "duration_minutes", None))

        if end_time <= start_time:
            raise serializers.ValidationError({
                "service_end_time": "Время окончания движения должно быть позже времени начала движения.",
            })

        start = datetime.combine(date.min, start_time)
        end = datetime.combine(date.min, end_time)
        if timedelta(minutes=duration) > end - start:
            raise serializers.ValidationError({
                "duration_minutes": "Продолжительность движения не может превышать общее время работы маршрута.",
            })
        return attrs


class PassportDriverSerializer(serializers.ModelSerializer):
    class Meta:
        model = PassportDriver
        fields = [
            "passport_id", "passport_series", "passport_number",
            "passport_issue_date", "passport_issued_by",
        ]

    def validate_passport_issue_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Дата выдачи паспорта не может находиться в будущем.")
        return value


class DriverClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverClass
        fields = ["class_id", "class_name"]


class DriverSerializer(serializers.ModelSerializer):
    total_experience_months = serializers.SerializerMethodField()
    monthly_salary = serializers.SerializerMethodField()

    class Meta:
        model = Driver
        fields = [
            "driver_id", "last_name", "first_name", "middle_name", "birth_date",
            "passport", "driver_class", "employment_date",
            "experience_months_before_employment", "dismissal_date", "user",
            "total_experience_months", "monthly_salary",
        ]
        read_only_fields = ["user"]

    def get_total_experience_months(self, driver):
        return driver.calculate_total_experience()

    def get_monthly_salary(self, driver):
        salary = driver.calculate_monthly_salary()
        if salary is None:
            return None
        return serializers.DecimalField(
            max_digits=12, decimal_places=2, coerce_to_string=True,
        ).to_representation(salary)

    def validate_birth_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Дата рождения не может находиться в будущем.")
        return value

    def validate(self, attrs):
        birth_date = attrs.get("birth_date", getattr(self.instance, "birth_date", None))
        employment_date = attrs.get("employment_date", getattr(self.instance, "employment_date", None))
        dismissal_date = attrs.get("dismissal_date", getattr(self.instance, "dismissal_date", None))
        if birth_date is not None and employment_date is not None:
            if employment_date <= birth_date:
                raise serializers.ValidationError({
                    "employment_date": "Дата трудоустройства должна быть позже даты рождения.",
                })
        if employment_date is not None and dismissal_date is not None:
            if dismissal_date < employment_date:
                raise serializers.ValidationError({
                    "dismissal_date": "Дата увольнения не может быть раньше даты трудоустройства.",
                })
        return attrs


class SalaryTariffSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryTariff
        fields = [
            "tariff_id", "driver_class", "experience_from_month",
            "experience_to_month", "monthly_salary",
        ]

    def validate_monthly_salary(self, value):
        if value <= 0:
            raise serializers.ValidationError("Оклад должен быть больше нуля.")
        return value

    def validate(self, attrs):
        experience_from = attrs.get(
            "experience_from_month", getattr(self.instance, "experience_from_month", None),
        )
        experience_to = attrs.get(
            "experience_to_month", getattr(self.instance, "experience_to_month", None),
        )
        if experience_from is not None and experience_to is not None:
            if experience_to < experience_from:
                raise serializers.ValidationError({
                    "experience_to_month": "Верхняя граница стажа не может быть меньше нижней.",
                })
        driver_class = attrs.get("driver_class", getattr(self.instance, "driver_class", None))
        if driver_class is not None and experience_from is not None:
            tariffs = SalaryTariff.objects.filter(driver_class=driver_class)
            if self.instance is not None:
                tariffs = tariffs.exclude(pk=self.instance.pk)
            for tariff in tariffs:
                if tariff.experience_to_month is not None:
                    if tariff.experience_to_month < experience_from:
                        continue
                if experience_to is not None and experience_to < tariff.experience_from_month:
                    continue
                raise serializers.ValidationError(
                    "Диапазон стажа пересекается с другим тарифом этого класса водителей.",
                )
        return attrs


class DriverAssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = DriverAssignment
        fields = ["assignment_id", "driver", "bus", "route", "start_date", "end_date"]

    def validate(self, attrs):
        start_date = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end_date = attrs.get("end_date", getattr(self.instance, "end_date", None))
        driver = attrs.get("driver", getattr(self.instance, "driver", None))
        bus = attrs.get("bus", getattr(self.instance, "bus", None))
        route = attrs.get("route", getattr(self.instance, "route", None))
        if start_date is not None and end_date is not None:
            if end_date < start_date:
                raise serializers.ValidationError({
                    "end_date": "Дата окончания назначения не может быть раньше даты начала.",
                })
        if start_date is None or driver is None or bus is None or route is None:
            return attrs
        if start_date < driver.employment_date:
            raise serializers.ValidationError("Назначение не может начинаться раньше трудоустройства водителя.")
        if start_date < bus.arrival_date:
            raise serializers.ValidationError("Назначение не может начинаться раньше поступления автобуса.")
        if driver.dismissal_date is not None:
            if end_date is None or end_date > driver.dismissal_date:
                raise serializers.ValidationError("Назначение должно завершиться не позже увольнения водителя.")
        if bus.write_off_date is not None:
            if end_date is None or end_date > bus.write_off_date:
                raise serializers.ValidationError("Назначение должно завершиться не позже списания автобуса.")
        if not route.is_active and (end_date is None or end_date >= timezone.localdate()):
            closing_assignment = False
            if self.instance is not None and end_date is not None:
                if (
                    route.pk == self.instance.route_id and driver.pk == self.instance.driver_id
                    and bus.pk == self.instance.bus_id and start_date == self.instance.start_date
                ):
                    if self.instance.end_date is None or end_date < self.instance.end_date:
                        closing_assignment = True
            if not closing_assignment:
                raise serializers.ValidationError("Нельзя создать действующее назначение на неактивный маршрут.")

        assignments = DriverAssignment.objects.filter(driver=driver)
        if self.instance is not None:
            assignments = assignments.exclude(pk=self.instance.pk)
        for assignment in assignments:
            if assignment.end_date is not None and assignment.end_date < start_date:
                continue
            if end_date is not None and end_date < assignment.start_date:
                continue
            raise serializers.ValidationError("У водителя уже есть назначение на пересекающийся период.")
        return attrs


class WorkShiftSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkShift
        fields = [
            "shift_id", "assignment", "planned_start_at", "planned_end_at",
            "actual_driver", "actual_bus", "status", "deviation_reason",
        ]

    def validate(self, attrs):
        planned_start = attrs.get("planned_start_at", getattr(self.instance, "planned_start_at", None))
        planned_end = attrs.get("planned_end_at", getattr(self.instance, "planned_end_at", None))
        status = attrs.get("status", getattr(self.instance, "status", "planned"))
        reason = attrs.get("deviation_reason", getattr(self.instance, "deviation_reason", ""))
        assignment = attrs.get("assignment", getattr(self.instance, "assignment", None))
        actual_driver = attrs.get("actual_driver", getattr(self.instance, "actual_driver", None))
        actual_bus = attrs.get("actual_bus", getattr(self.instance, "actual_bus", None))

        if planned_start is not None and planned_end is not None:
            if planned_end <= planned_start:
                raise serializers.ValidationError({
                    "planned_end_at": "Окончание смены должно быть позже её начала.",
                })

        if status == "completed":
            if actual_driver is None or actual_bus is None:
                raise serializers.ValidationError(
                    "Для выполненной смены нужны фактический водитель и автобус.",
                )

        if status == "cancelled":
            if not reason:
                raise serializers.ValidationError({
                    "deviation_reason": "Укажите причину отмены смены.",
                })
            if actual_driver is not None or actual_bus is not None:
                raise serializers.ValidationError(
                    "У отменённой смены не должно быть фактического водителя и автобуса.",
                )

        if assignment is not None and not reason:
            if actual_driver is not None and actual_driver.pk != assignment.driver_id:
                raise serializers.ValidationError({
                    "deviation_reason": "Укажите причину замены водителя.",
                })
            if actual_bus is not None and actual_bus.pk != assignment.bus_id:
                raise serializers.ValidationError({
                    "deviation_reason": "Укажите причину замены автобуса.",
                })
        if assignment is not None and planned_start is not None and planned_end is not None:
            project_timezone = timezone.get_default_timezone()
            start_date = timezone.localtime(planned_start, project_timezone).date()
            end_date = timezone.localtime(planned_end, project_timezone).date()
            if start_date < assignment.start_date:
                raise serializers.ValidationError("Смена начинается раньше периода назначения.")
            if assignment.end_date is not None and end_date > assignment.end_date:
                raise serializers.ValidationError("Смена заканчивается после периода назначения.")

            if status == "completed":
                if start_date < actual_driver.employment_date:
                    raise serializers.ValidationError("Фактический водитель ещё не трудоустроен на дату начала смены.")
                if actual_driver.dismissal_date is not None and end_date > actual_driver.dismissal_date:
                    raise serializers.ValidationError("Смена заканчивается после увольнения фактического водителя.")
                if start_date < actual_bus.arrival_date:
                    raise serializers.ValidationError("Фактический автобус ещё не поступил в автопарк на дату начала смены.")
                if actual_bus.write_off_date is not None and end_date > actual_bus.write_off_date:
                    raise serializers.ValidationError("Смена заканчивается после списания фактического автобуса.")

            if status != "cancelled":
                driver_id = assignment.driver_id
                bus_id = assignment.bus_id
                if status == "completed":
                    driver_id = actual_driver.pk
                    bus_id = actual_bus.pk
                shifts = WorkShift.objects.filter(
                    planned_start_at__lt=planned_end, planned_end_at__gt=planned_start,
                ).exclude(status="cancelled").select_related("assignment")
                if self.instance is not None:
                    shifts = shifts.exclude(pk=self.instance.pk)
                for shift in shifts:
                    other_driver_id = shift.assignment.driver_id
                    other_bus_id = shift.assignment.bus_id
                    if shift.status == "completed":
                        other_driver_id = shift.actual_driver_id
                        other_bus_id = shift.actual_bus_id
                    if other_driver_id == driver_id:
                        raise serializers.ValidationError("Водитель уже занят в другой смене в это время.")
                    if other_bus_id == bus_id:
                        raise serializers.ValidationError("Автобус уже используется в другой смене в это время.")
        return attrs


class BusTypeDetailSerializer(BusTypeSerializer):
    buses = BusSerializer(many=True, read_only=True)

    class Meta:
        model = BusType
        fields = ["bus_type_id", "type_name", "capacity", "buses"]


class DriverDetailSerializer(DriverSerializer):
    routes = RouteSerializer(source="routes.distinct", many=True, read_only=True)

    class Meta(DriverSerializer.Meta):
        fields = DriverSerializer.Meta.fields + ["routes"]
