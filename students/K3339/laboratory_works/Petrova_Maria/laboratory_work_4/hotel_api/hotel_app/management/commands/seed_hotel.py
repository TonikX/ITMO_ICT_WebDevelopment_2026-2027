from datetime import date, timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from hotel_app import services
from hotel_app.models import (
    Accommodation, CleaningSchedule, Employee, Floor, Guest, Room, RoomType, Stay,
)
from hotel_app.serializers import CleaningScheduleWriteSerializer


EMPLOYEE_NAMES = (
    ("Соколов", "Михаил", "Андреевич"),
    ("Волкова", "Алина", "Игоревна"),
    ("Морозов", "Тимофей", "Ильич"),
    ("Кузнецова", "София", "Львовна"),
    ("Лебедев", "Артём", "Матвеевич"),
    ("Орлова", "Вера", "Олеговна"),
    ("Новиков", "Глеб", "Романович"),
    ("Васильева", "Ева", "Денисовна"),
)

# Порядок соответствует постоянным номерам документов исходного набора.
GUEST_NAMES = (
    ("Мельников", "Алексей", "Владимирович"),
    ("Павлова", "Екатерина", "Сергеевна"),
    ("Белов", "Николай", "Александрович"),
    ("Захарова", "Ольга", "Викторовна"),
    ("Михайлов", "Дмитрий", "Петрович"),
    ("Фомина", "Мария", "Константиновна"),
    ("Денисов", "Иван", "Михайлович"),
    ("Смирнова", "Наталья", "Алексеевна"),
    ("Егоров", "Марк", "Павлович"),
    ("Крылова", "Нина", "Ивановна"),
    ("Никитин", "Даниил", "Игоревич"),
    ("Макарова", "Людмила", "Алексеевна"),
    ("Попов", "Лев", "Сергеевич"),
    ("Семёнова", "Дарья", "Ильинична"),
    ("Громов", "Егор", "Дмитриевич"),
    ("Андреева", "Анна", "Марковна"),
    ("Виноградов", "Илья", "Львович"),
    ("Кириллова", "Юлия", "Олеговна"),
    ("Фёдоров", "Павел", "Николаевич"),
    ("Полякова", "Таисия", "Игоревна"),
)


class Command(BaseCommand):
    help = "Добавить согласованные демонстрационные данные только в hotel_lab4."

    def handle(self, *args, **options):
        if connection.vendor != "postgresql":
            raise CommandError("Команда разрешена только для PostgreSQL hotel_lab4.")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            database = cursor.fetchone()[0]
        if database != "hotel_lab4":
            raise CommandError("Заполнение отменено: фактическая база должна называться hotel_lab4.")
        with transaction.atomic():
            self.seed()

    def seed(self):
        models = [Floor, RoomType, Room, Guest, Employee, Accommodation, Stay, CleaningSchedule]
        before = {model: model.objects.count() for model in models}
        today = timezone.localdate()
        floors = [Floor.objects.get_or_create(number=n)[0] for n in range(1, 5)]
        types = []
        for capacity, name, price in [(1, "Стандарт", 3400), (2, "Комфорт", 5200), (3, "Семейный", 7400)]:
            room_type, _ = RoomType.objects.get_or_create(
                capacity=capacity, defaults={"name": name, "price_per_night": price},
            )
            types.append(room_type)
        rooms = []
        for floor in floors:
            for index in range(1, 6):
                room, _ = Room.objects.get_or_create(
                    number=f"{floor.number}0{index}",
                    defaults={"floor": floor, "room_type": types[(index - 1) % 3],
                              "phone": f"+7 (000) 000-{floor.number}0-{index:02d}"},
                )
                rooms.append(room)
        guests = []
        cities = ["Казань", "Пермь", "Томск", "Псков", "Тула"]
        for index, (last, first, middle) in enumerate(GUEST_NAMES, 1):
            guest, _ = Guest.objects.get_or_create(
                passport_series="DEMO4", passport_number=f"FICTION-{index:03d}",
                defaults={"last_name": last, "first_name": first, "middle_name": middle,
                          "arrival_city": cities[(index - 1) % len(cities)]},
            )
            guests.append(guest)
        employees = []
        for index, (last, first, middle) in enumerate(EMPLOYEE_NAMES):
            employee, _ = Employee.objects.get_or_create(
                last_name=last, first_name=first, middle_name=middle,
                defaults={"hired_on": date(2025, 1, 10) + timedelta(days=index * 20),
                          "dismissed_on": date(2025, 12, 1) if index >= 6 else None},
            )
            employees.append(employee)
        # Даты уже созданных проживаний не сдвигаются при повторном запуске.
        for index in range(10):
            guest = guests[index]
            if Stay.objects.filter(guest=guest).exists():
                continue
            historical = index >= 6
            start = today - timedelta(days=25 if historical else 2)
            end = today - timedelta(days=20) if historical else today + timedelta(days=5)
            try:
                accommodation = services.check_in(
                    room=rooms[index], guests=[guest], check_in=start, planned_check_out=end,
                )
                if historical:
                    services.check_out(accommodation.pk, actual_check_out=end)
            except ValidationError:
                self.stdout.write(self.style.WARNING("Демонстрационное заселение пропущено: даты заняты."))
        for index, floor in enumerate(floors):
            employee = employees[index]
            if employee.dismissed_on is not None:
                continue
            for weekday in range(7):
                if CleaningSchedule.objects.filter(employee=employee, floor=floor, weekday=weekday).exists():
                    continue
                serializer = CleaningScheduleWriteSerializer(data={
                    "employee": employee.pk, "floor": floor.pk, "weekday": weekday,
                    "valid_from": today.isoformat(),
                })
                serializer.is_valid(raise_exception=True)
                serializer.save()
        for model in models:
            total = model.objects.count()
            self.stdout.write(f"{model.__name__}: добавлено {total - before[model]}, всего {total}")
        self.stdout.write(self.style.SUCCESS("Демонстрационные данные hotel_lab4 готовы."))
