"""Общие данные и вспомогательные методы для тестов аэропорта"""

from datetime import timedelta

from django.utils import timezone

from .. import models

API = "/api/airport/"


class AirportData:
    """Подготавливает связанный набор объектов для сценариев API"""

    def setUp(self):
        """Создаёт компании, аэропорты, самолёты, рейс, место, пассажира и заказ"""
        super().setUp()
        now = timezone.now()
        self.now = now
        self.today = timezone.localdate(now)
        self.company = models.Company.objects.create(
            name="Владелец", short_name="В", inn="1000000000"
        )
        self.carrier = models.Company.objects.create(
            name="Перевозчик", short_name="П", inn="2000000000"
        )
        airports = [
            models.Airport.objects.create(
                company=self.company,
                name=city,
                city=city,
                country="Россия",
                timezone="Europe/Moscow",
                latitude=60,
                longitude=30,
            )
            for city in ("Петербург", "Москва")
        ]
        self.route = models.Route.objects.create(
            origin=airports[0],
            destination=airports[1],
            departure_time=now.time(),
            arrival_time=(now + timedelta(hours=2)).time(),
            valid_from=self.today,
        )
        self.crew = models.Crew.objects.create(name="Экипаж 1")
        self.aircraft_models = [
            models.AircraftModel.objects.create(
                manufacturer="Производитель",
                model=name,
                aircraft_type="реактивный",
                nominal_capacity=12,
                cruise_speed=650,
                description="Учебный борт",
            )
            for name in ("А1", "А2")
        ]
        self.aircraft = [
            models.Aircraft.objects.create(
                tail_number=f"RA-{index}",
                company=self.company,
                model=aircraft_model,
                capacity=10,
                aircraft_type="реактивный",
                speed=650,
            )
            for index, aircraft_model in enumerate(self.aircraft_models, start=1)
        ]
        self.flight = self.make_flight("A1", self.aircraft[0])
        self.seat = models.FlightSeat.objects.create(
            flight=self.flight, seat_class="economy", row=1, label="1A", base_price=100
        )
        passenger = models.Passenger.objects.create(
            full_name="Учебный пассажир", age=29
        )
        self.passport = models.PassengerPassport.objects.create(
            passenger=passenger,
            series="00",
            number="000001",
            issued_on=self.today,
            issued_by="Учебный орган",
        )
        office = models.TicketOffice.objects.create(
            office_number="1", address="Вокзальная, 1"
        )
        self.order = models.BookingOrder.objects.create(
            office=office, booked_at=now, paid_at=now, payment_status="paid"
        )

    def make_flight(self, number, aircraft, flown=True):
        """Создаёт рейс на тестовом маршруте

        :param number: Номер нового рейса
        :type number: str
        :param aircraft: Самолёт для рейса
        :type aircraft: Aircraft
        :param flown: Указать фактический вылет, по умолчанию ``True``
        :type flown: bool
        :return: Созданный рейс
        :rtype: Flight
        """
        return models.Flight.objects.create(
            flight_number=number,
            route=self.route,
            aircraft=aircraft,
            company=self.company,
            crew=self.crew,
            planned_departure=self.now,
            planned_arrival=self.now + timedelta(hours=2),
            actual_departure=self.now if flown else None,
        )

    def ticket_payload(self, **overrides):
        """Готовит тело запроса на создание билета

        :param overrides: Поля, заменяющие значения по умолчанию
        :type overrides: dict
        :return: Данные для запроса создания билета
        :rtype: dict
        """
        return {
            "flight": self.flight.pk,
            "order": self.order.pk,
            "passenger_passport": self.passport.pk,
            "price": "120.00",
            **overrides,
        }

    def endpoint(self, url):
        """Добавляет базовый путь API к относительному адресу ресурса

        :param url: Путь относительно префикса API
        :type url: str
        :return: Путь для тестового HTTP-запроса
        :rtype: str
        """
        return API + url
