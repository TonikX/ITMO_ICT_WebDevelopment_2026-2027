"""Сериализаторы ресурсов аэропорта и правила проверки входных данных"""

from copy import copy

from django.core.exceptions import ValidationError as ModelValidationError
from django.db.models import CompositePrimaryKey
from rest_framework import serializers

from . import models


class AirportSerializer(serializers.ModelSerializer):
    """Проверяет данные моделей перед записью и защищает первичные ключи от изменений"""

    def validate(self, attrs):
        """Проверяет поля и ограничения на копии объекта или на новом экземпляре

        :param attrs: Входные поля после проверки типов
        :type attrs: dict
        :raises ValidationError: Изменён первичный ключ или нарушены правила модели
        :return: Проверенные поля для сохранения
        :rtype: dict
        """
        instance = (
            copy(self.instance) if self.instance is not None else self.Meta.model()
        )
        for field in (
            instance._meta.pk.fields
            if isinstance(instance._meta.pk, CompositePrimaryKey)
            else ()
        ):
            if self.instance is not None and field.name in attrs:
                value = attrs[field.name]
                if value != getattr(self.instance, field.name):
                    raise serializers.ValidationError(
                        {field.name: "Поле входит в первичный ключ."}
                    )
        if self.instance is not None and instance._meta.pk.name in attrs:
            if attrs[instance._meta.pk.name] != self.instance.pk:
                raise serializers.ValidationError(
                    {instance._meta.pk.name: "Первичный ключ нельзя изменить."}
                )
        for name, value in attrs.items():
            setattr(instance, name, value)
        try:
            instance.clean_fields(
                exclude=[
                    field.name
                    for field in instance._meta.fields
                    if field.name not in attrs
                ]
            )
            instance.validate_constraints()
        except ModelValidationError as error:
            raise serializers.ValidationError(error.message_dict) from error
        return attrs


class CompanySerializer(AirportSerializer):
    """Описывает данные компании и её реквизитов"""

    class Meta:
        model = models.Company
        fields = ["company_id", "name", "short_name", "inn"]


class AirportSerializer(AirportSerializer):
    """Представляет аэропорт с принадлежностью к компании, координатами и часовым поясом"""

    class Meta:
        model = models.Airport
        fields = [
            "airport_id",
            "company",
            "name",
            "city",
            "country",
            "timezone",
            "latitude",
            "longitude",
        ]


class AircraftModelSerializer(AirportSerializer):
    """Описывает данные модели самолёта и её характеристик"""

    class Meta:
        model = models.AircraftModel
        fields = [
            "model_id",
            "manufacturer",
            "model",
            "aircraft_type",
            "nominal_capacity",
            "cruise_speed",
            "description",
        ]


class AircraftSerializer(AirportSerializer):
    """Описывает данные самолёта и его эксплуатационных данных"""

    class Meta:
        model = models.Aircraft
        fields = [
            "tail_number",
            "company",
            "model",
            "capacity",
            "aircraft_type",
            "speed",
            "flight_hours",
            "description",
        ]


class AircraftRepairSerializer(AirportSerializer):
    """Описывает данные периода ремонта самолёта"""

    class Meta:
        model = models.AircraftRepair
        fields = ["repair_id", "aircraft", "started_at", "finished_at"]


class EmployeeSerializer(AirportSerializer):
    """Описывает данные сотрудника с доступным только для чтения текущим работодателем"""

    class Meta:
        model = models.Employee
        fields = [
            "employee_id",
            "full_name",
            "age",
            "education",
            "experience_months",
            "company",
            "selected_passport",
        ]
        read_only_fields = ("company",)

    def validate(self, attrs):
        """Проверяет, что выбранный паспорт принадлежит редактируемому сотруднику

        :param attrs: Входные поля после проверки типов
        :type attrs: dict
        :raises ValidationError: Паспорт нельзя привязать к этой записи
        :return: Проверенные поля для сохранения
        :rtype: dict
        """
        passport = attrs.get("selected_passport")
        if passport and (
            self.instance is None or passport.employee_id != self.instance.pk
        ):
            raise serializers.ValidationError(
                {"selected_passport": "Паспорт принадлежит другому сотруднику."}
            )
        return super().validate(attrs)


class EmployeePassportSerializer(AirportSerializer):
    """Описывает данные паспортных данных сотрудника"""

    class Meta:
        model = models.EmployeePassport
        fields = [
            "passport_id",
            "employee",
            "passenger",
            "series",
            "number",
            "issued_on",
            "issued_by",
        ]


class EmploymentSerializer(AirportSerializer):
    """Описывает данные периода трудоустройства сотрудника"""

    class Meta:
        model = models.Employment
        fields = ["employee", "company", "hired_on", "dismissed_on"]


class JobPositionSerializer(AirportSerializer):
    """Описывает данные должности и требований к ней"""

    class Meta:
        model = models.JobPosition
        fields = [
            "position_id",
            "name",
            "description",
            "required_education",
            "base_rate",
        ]


class EmployeePositionSerializer(AirportSerializer):
    """Описывает данные назначения сотрудника на должность"""

    class Meta:
        model = models.EmployeePosition
        fields = ["employee", "position", "started_on", "ended_on"]


class CrewSerializer(AirportSerializer):
    """Описывает данные экипажа"""

    class Meta:
        model = models.Crew
        fields = ["crew_id", "name"]


class CrewMemberSerializer(AirportSerializer):
    """Описывает данные участника экипажа и его роли"""

    class Meta:
        model = models.CrewMember
        fields = ["crew", "employee", "crew_role"]


class RouteSerializer(AirportSerializer):
    """Описывает данные маршрута и его расписания"""

    class Meta:
        model = models.Route
        fields = [
            "route_id",
            "origin",
            "destination",
            "departure_time",
            "arrival_time",
            "is_active",
            "valid_from",
            "valid_until",
            "aircraft",
        ]


class RouteAircraftModelSerializer(AirportSerializer):
    """Описывает данные связи маршрута с допустимой моделью"""

    class Meta:
        model = models.RouteAircraftModel
        fields = ["route", "model"]


class FlightSerializer(AirportSerializer):
    """Описывает данные рейса и времён отправления и прибытия"""

    class Meta:
        model = models.Flight
        fields = [
            "flight_number",
            "route",
            "aircraft",
            "company",
            "crew",
            "distance_km",
            "status",
            "notes",
            "planned_departure",
            "planned_arrival",
            "actual_departure",
            "actual_arrival",
        ]


class FlightStopSerializer(AirportSerializer):
    """Описывает данные промежуточной остановки рейса"""

    class Meta:
        model = models.FlightStop
        fields = ["flight", "stop_number", "airport", "arrived_at", "departed_at"]


class FlightSeatSerializer(AirportSerializer):
    """Описывает данные места рейса и его статуса"""

    class Meta:
        model = models.FlightSeat
        fields = [
            "seat_id",
            "flight",
            "seat_class",
            "row",
            "label",
            "status",
            "base_price",
        ]


class FlightCrewSerializer(AirportSerializer):
    """Описывает данные назначения сотрудника в экипаж рейса"""

    class Meta:
        model = models.FlightCrew
        fields = ["flight", "employee", "crew", "cleared_for_flight"]

    def validate(self, attrs):
        """Проверяет соответствие экипажу рейса и членство сотрудника в экипаже

        :param attrs: Входные поля после проверки типов
        :type attrs: dict
        :raises ValidationError: Сотрудник не входит в назначенный экипаж рейса
        :return: Проверенные поля для сохранения
        :rtype: dict
        """

        def value(field):
            """Берёт присланное значение поля или существующее при частичном обновлении

            :param field: Имя поля сериализатора
            :type field: str
            :return: Значение поля или ``None``
            :rtype: Any
            """
            return attrs.get(field, getattr(self.instance, field, None))

        crew = value("crew")
        flight = value("flight")
        employee = value("employee")
        if (
            crew
            and flight
            and employee
            and (
                flight.crew_id != crew.pk
                or not models.CrewMember.objects.filter(
                    crew=crew, employee=employee
                ).exists()
            )
        ):
            raise serializers.ValidationError(
                {"crew": "Сотрудник должен входить в экипаж рейса."}
            )
        return super().validate(attrs)


class PassengerSerializer(AirportSerializer):
    """Описывает данные пассажира"""

    class Meta:
        model = models.Passenger
        fields = ["passenger_id", "full_name", "age"]


class PassengerPassportSerializer(AirportSerializer):
    """Описывает данные паспортных данных пассажира"""

    class Meta:
        model = models.PassengerPassport
        fields = [
            "passport_id",
            "passenger",
            "series",
            "number",
            "issued_on",
            "issued_by",
        ]


class TicketOfficeSerializer(AirportSerializer):
    """Описывает данные кассы"""

    class Meta:
        model = models.TicketOffice
        fields = ["office_number", "address", "status"]


class BookingOrderSerializer(AirportSerializer):
    """Описывает данные заказа и сведений об оплате"""

    class Meta:
        model = models.BookingOrder
        fields = [
            "order_id",
            "office",
            "booked_at",
            "paid_at",
            "payment_status",
            "payment_method",
            "services_cost",
        ]


class TicketSerializer(AirportSerializer):
    """Описывает данные билета с доступной только для чтения датой отмены"""

    class Meta:
        model = models.Ticket
        fields = [
            "ticket_id",
            "order",
            "passenger_passport",
            "flight",
            "seat",
            "discount",
            "price",
            "cancelled_at",
        ]
        read_only_fields = ("cancelled_at",)

    def validate(self, attrs):
        """Проверяет принадлежность места рейсу и ограничивает изменение места или рейса существующего билета

        :param attrs: Входные поля после проверки типов
        :type attrs: dict
        :raises ValidationError: Место относится к другому рейсу или требуется операция назначения места
        :return: Проверенные поля для сохранения
        :rtype: dict
        """
        seat = attrs.get("seat")
        flight = attrs.get("flight", getattr(self.instance, "flight", None))
        if self.instance and (
            "seat" in attrs
            or ("flight" in attrs and flight.pk != self.instance.flight_id)
        ):
            raise serializers.ValidationError(
                "Для назначения места используйте действие assign-seat."
            )
        if seat and flight and seat.flight_id != flight.pk:
            raise serializers.ValidationError(
                {"seat": "Место относится к другому рейсу."}
            )
        return super().validate(attrs)


class ServiceSerializer(AirportSerializer):
    """Описывает данные дополнительной услуги и её лимита"""

    class Meta:
        model = models.Service
        fields = [
            "service_id",
            "name",
            "description",
            "max_quantity",
            "conditions",
            "base_price",
        ]


class TicketServiceSerializer(AirportSerializer):
    """Описывает данные услуги в составе билета"""

    class Meta:
        model = models.TicketService
        fields = ["ticket", "service", "quantity", "status"]

    def validate(self, attrs):
        """Проверяет количество заказанной услуги по её лимиту

        :param attrs: Входные поля после проверки типов
        :type attrs: dict
        :raises ValidationError: Количество превышает допустимый максимум
        :return: Проверенные поля для сохранения
        :rtype: dict
        """
        service = attrs.get("service", getattr(self.instance, "service", None))
        quantity = attrs.get("quantity", getattr(self.instance, "quantity", None))
        if service and quantity is not None and quantity > service.max_quantity:
            raise serializers.ValidationError(
                {"quantity": "Превышено максимальное количество услуги."}
            )
        return super().validate(attrs)


class FlightDetailSerializer(FlightSerializer):
    """Дополняет карточку рейса остановками и местами, доступными только для чтения"""

    stops = FlightStopSerializer(many=True, read_only=True)
    seats = FlightSeatSerializer(many=True, read_only=True)

    class Meta(FlightSerializer.Meta):
        fields = [*FlightSerializer.Meta.fields, "stops", "seats"]


class RouteDetailSerializer(RouteSerializer):
    """Дополняет карточку маршрута допустимыми моделями самолётов"""

    allowed_models = AircraftModelSerializer(many=True, read_only=True)

    class Meta(RouteSerializer.Meta):
        fields = [*RouteSerializer.Meta.fields, "allowed_models"]


class SeatAssignmentSerializer(serializers.Serializer):
    """Проверяет идентификатор места в запросе на назначение"""

    seat = serializers.PrimaryKeyRelatedField(queryset=models.FlightSeat.objects.all())
