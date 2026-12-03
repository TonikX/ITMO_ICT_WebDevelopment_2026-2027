from datetime import date, datetime, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from airport_app.models import (
    Aircraft,
    AircraftType,
    Airline,
    Crew,
    CrewAdmission,
    CrewMember,
    Employee,
    Flight,
    Route,
    TransitStop,
    User,
)


class Command(BaseCommand):
    help = "Инициализация демонстрационных данных для информационной системы аэропорта (Вариант 14)"

    def handle(self, *args, **options):
        if Airline.objects.exists():
            self.stdout.write(self.style.WARNING("База данных уже содержит данные аэропорта. Пропуск."))
            return

        self.stdout.write("Создание пользователей...")
        User.objects.create_superuser(
            username="admin",
            email="admin@airport.local",
            password="admin123",
            first_name="Никита",
            last_name="Тюняев",
            role=User.ROLE_ADMIN,
            phone="+7-999-000-00-01",
            department="Руководство аэропорта",
        )
        User.objects.create_user(
            username="dispatcher",
            email="dispatcher@airport.local",
            password="password123",
            first_name="Алексей",
            last_name="Диспетчеров",
            role=User.ROLE_DISPATCHER,
            phone="+7-999-000-00-02",
            department="Диспетчерская служба",
        )

        self.stdout.write("Создание авиакомпаний и типов самолётов...")
        owner_airline = Airline.objects.create(
            name="Северные Крылья (Владелец аэропорта)",
            iata_code="NW",
            is_owner=True,
            country="Россия",
        )
        aeroflot = Airline.objects.create(
            name="Аэрофлот",
            iata_code="SU",
            is_owner=False,
            country="Россия",
        )
        s7 = Airline.objects.create(
            name="S7 Airlines",
            iata_code="S7",
            is_owner=False,
            country="Россия",
        )

        b737 = AircraftType.objects.create(
            name="Boeing 737-800",
            manufacturer="Boeing",
            seats_count=189,
            cruise_speed_kmh=842,
            max_range_km=5436,
        )
        a320 = AircraftType.objects.create(
            name="Airbus A320neo",
            manufacturer="Airbus",
            seats_count=180,
            cruise_speed_kmh=840,
            max_range_km=6300,
        )
        ssj100 = AircraftType.objects.create(
            name="Sukhoi Superjet 100",
            manufacturer="Иркут / Сухой",
            seats_count=98,
            cruise_speed_kmh=828,
            max_range_km=3048,
        )
        a350 = AircraftType.objects.create(
            name="Airbus A350-900",
            manufacturer="Airbus",
            seats_count=316,
            cruise_speed_kmh=903,
            max_range_km=15000,
        )

        self.stdout.write("Создание парка самолётов...")
        ac_nw1 = Aircraft.objects.create(
            tail_number="RA-73001", aircraft_type=b737, airline=owner_airline, status=Aircraft.STATUS_IN_SERVICE
        )
        ac_nw2 = Aircraft.objects.create(
            tail_number="RA-73002", aircraft_type=b737, airline=owner_airline, status=Aircraft.STATUS_REPAIR
        )
        ac_nw3 = Aircraft.objects.create(
            tail_number="RA-89015", aircraft_type=ssj100, airline=owner_airline, status=Aircraft.STATUS_IN_SERVICE
        )
        ac_nw4 = Aircraft.objects.create(
            tail_number="RA-73110", aircraft_type=a320, airline=owner_airline, status=Aircraft.STATUS_IN_SERVICE
        )
        ac_su1 = Aircraft.objects.create(
            tail_number="RA-73155", aircraft_type=a350, airline=aeroflot, status=Aircraft.STATUS_IN_SERVICE
        )
        ac_su2 = Aircraft.objects.create(
            tail_number="RA-89100", aircraft_type=ssj100, airline=aeroflot, status=Aircraft.STATUS_REPAIR
        )
        ac_s71 = Aircraft.objects.create(
            tail_number="RA-73400", aircraft_type=a320, airline=s7, status=Aircraft.STATUS_IN_SERVICE
        )

        self.stdout.write("Создание сотрудников...")
        emp_cmd_1 = Employee.objects.create(
            full_name="Соколов Андрей Викторович",
            age=45,
            education=Employee.EDU_HIGHER,
            experience_years=19,
            passport_data="4010 100201",
            position=Employee.POS_COMMANDER,
            airline=owner_airline,
            hired_at=date(2015, 3, 10),
        )
        emp_cop_1 = Employee.objects.create(
            full_name="Крылов Максим Олегович",
            age=33,
            education=Employee.EDU_HIGHER,
            experience_years=8,
            passport_data="4014 200302",
            position=Employee.POS_COPILOT,
            airline=owner_airline,
            hired_at=date(2019, 6, 15),
        )
        emp_nav_1 = Employee.objects.create(
            full_name="Громов Сергей Павлович",
            age=41,
            education=Employee.EDU_HIGHER,
            experience_years=15,
            passport_data="4011 300403",
            position=Employee.POS_NAVIGATOR,
            airline=owner_airline,
            hired_at=date(2016, 9, 1),
        )
        emp_stw_1 = Employee.objects.create(
            full_name="Волкова Анна Дмитриевна",
            age=27,
            education=Employee.EDU_SECONDARY_SPECIAL,
            experience_years=4,
            passport_data="4018 400504",
            position=Employee.POS_STEWARD,
            airline=owner_airline,
            hired_at=date(2022, 2, 1),
        )
        emp_gnd_1 = Employee.objects.create(
            full_name="Морозов Игорь Николаевич",
            age=52,
            education=Employee.EDU_HIGHER,
            experience_years=25,
            passport_data="4005 500605",
            position=Employee.POS_GROUND,
            airline=owner_airline,
            is_employed=False,
            hired_at=date(2010, 1, 15),
            fired_at=date(2026, 10, 1),
        )

        emp_su_cmd = Employee.objects.create(
            full_name="Лебедев Дмитрий Сергеевич",
            age=48,
            education=Employee.EDU_HIGHER,
            experience_years=21,
            passport_data="4510 600706",
            position=Employee.POS_COMMANDER,
            airline=aeroflot,
            hired_at=date(2012, 4, 20),
        )
        emp_su_cop = Employee.objects.create(
            full_name="Орлова Екатерина Ивановна",
            age=31,
            education=Employee.EDU_HIGHER,
            experience_years=6,
            passport_data="4515 700807",
            position=Employee.POS_COPILOT,
            airline=aeroflot,
            hired_at=date(2020, 8, 5),
        )
        emp_s7_cmd = Employee.objects.create(
            full_name="Белов Кирилл Алексеевич",
            age=39,
            education=Employee.EDU_HIGHER,
            experience_years=13,
            passport_data="5012 800908",
            position=Employee.POS_COMMANDER,
            airline=s7,
            hired_at=date(2017, 11, 12),
        )

        self.stdout.write("Создание маршрутов и экипажей...")
        route_led_mow = Route.objects.create(
            code="LED-SVO",
            departure_city="Санкт-Петербург",
            destination_city="Москва",
            distance_km=635,
        )
        route_led_mow.allowed_aircraft_types.add(b737, a320, ssj100)

        route_led_aer = Route.objects.create(
            code="LED-AER",
            departure_city="Санкт-Петербург",
            destination_city="Сочи",
            distance_km=1950,
        )
        route_led_aer.allowed_aircraft_types.add(b737, a320)

        route_led_vvo = Route.objects.create(
            code="LED-VVO",
            departure_city="Санкт-Петербург",
            destination_city="Владивосток",
            distance_km=6550,
        )
        route_led_vvo.allowed_aircraft_types.add(a350, b737)

        route_led_kzn = Route.objects.create(
            code="LED-KZN",
            departure_city="Санкт-Петербург",
            destination_city="Казань",
            distance_km=1200,
        )
        route_led_kzn.allowed_aircraft_types.add(ssj100, a320)

        crew_nw = Crew.objects.create(name="Экипаж Север-1", airline=owner_airline)
        CrewMember.objects.create(crew=crew_nw, employee=emp_cmd_1, role_in_crew=CrewMember.ROLE_COMMANDER)
        CrewMember.objects.create(crew=crew_nw, employee=emp_cop_1, role_in_crew=CrewMember.ROLE_COPILOT)
        CrewMember.objects.create(crew=crew_nw, employee=emp_nav_1, role_in_crew=CrewMember.ROLE_NAVIGATOR)
        CrewMember.objects.create(crew=crew_nw, employee=emp_stw_1, role_in_crew=CrewMember.ROLE_STEWARD)

        crew_su = Crew.objects.create(name="Экипаж Аэрофлот-Восток", airline=aeroflot)
        CrewMember.objects.create(crew=crew_su, employee=emp_su_cmd, role_in_crew=CrewMember.ROLE_COMMANDER)
        CrewMember.objects.create(crew=crew_su, employee=emp_su_cop, role_in_crew=CrewMember.ROLE_COPILOT)

        crew_s7 = Crew.objects.create(name="Экипаж S7-Юг", airline=s7)
        CrewMember.objects.create(crew=crew_s7, employee=emp_s7_cmd, role_in_crew=CrewMember.ROLE_COMMANDER)

        self.stdout.write("Создание рейсов, транзитных посадок и допусков...")
        now = timezone.now().replace(minute=0, second=0, microsecond=0)

        f1 = Flight.objects.create(
            flight_number="NW-101",
            route=route_led_mow,
            aircraft=ac_nw1,  # 189 seats
            crew=crew_nw,
            departure_datetime=now + timedelta(days=1, hours=8),
            arrival_datetime=now + timedelta(days=1, hours=9, minutes=30),
            tickets_sold=170,  # ~90%
        )
        f2 = Flight.objects.create(
            flight_number="NW-103",
            route=route_led_mow,
            aircraft=ac_nw1,  # 189 seats
            crew=crew_nw,
            departure_datetime=now + timedelta(days=2, hours=10),
            arrival_datetime=now + timedelta(days=2, hours=11, minutes=30),
            tickets_sold=189,  # 100% (нет свободных мест)
        )
        f3 = Flight.objects.create(
            flight_number="NW-205",
            route=route_led_aer,
            aircraft=ac_nw4,  # 180 seats
            crew=crew_nw,
            departure_datetime=now + timedelta(days=3, hours=6),
            arrival_datetime=now + timedelta(days=3, hours=10),
            tickets_sold=60,  # 33.3% (менее 50%)
        )
        f4 = Flight.objects.create(
            flight_number="SU-500",
            route=route_led_vvo,
            aircraft=ac_su1,  # 316 seats
            crew=crew_su,
            departure_datetime=now + timedelta(days=4, hours=12),
            arrival_datetime=now + timedelta(days=4, hours=22),
            tickets_sold=250,  # ~79%
        )
        TransitStop.objects.create(
            flight=f4,
            stop_order=1,
            city="Новосибирск (Толмачёво)",
            arrival_datetime=now + timedelta(days=4, hours=16, minutes=20),
            departure_datetime=now + timedelta(days=4, hours=17, minutes=30),
        )
        f5 = Flight.objects.create(
            flight_number="NW-310",
            route=route_led_kzn,
            aircraft=ac_nw3,  # 98 seats
            crew=crew_nw,
            departure_datetime=now + timedelta(days=5, hours=14),
            arrival_datetime=now + timedelta(days=5, hours=16, minutes=15),
            tickets_sold=35,  # 35.7% (менее 50%)
        )
        f6 = Flight.objects.create(
            flight_number="S7-412",
            route=route_led_mow,
            aircraft=ac_s71,  # 180 seats
            crew=crew_s7,
            departure_datetime=now + timedelta(days=6, hours=18),
            arrival_datetime=now + timedelta(days=6, hours=19, minutes=30),
            tickets_sold=140,  # 77.8%
        )

        for emp in [emp_cmd_1, emp_cop_1, emp_nav_1, emp_stw_1]:
            CrewAdmission.objects.create(
                flight=f1,
                employee=emp,
                is_admitted=True,
                medical_check_passed=True,
                notes="Предполётный допуск подтверждён.",
            )
        CrewAdmission.objects.create(
            flight=f4,
            employee=emp_su_cmd,
            is_admitted=True,
            medical_check_passed=True,
            notes="Допуск к дальнемагистральному рейсу подтверждён.",
        )

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные аэропорта успешно созданы!"))
