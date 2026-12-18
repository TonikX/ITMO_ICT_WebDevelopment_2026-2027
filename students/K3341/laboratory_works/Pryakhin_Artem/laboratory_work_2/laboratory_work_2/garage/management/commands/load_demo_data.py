from datetime import date
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from garage.models import Car, Ownership

User = get_user_model()

class Command(BaseCommand):
    help = "Создаёт демонстрационные записи владельцев, автомобилей и истории владения"

    def handle(self, *args, **options):
        demo_users = [
            {
                "username": "ivanov",
                "first_name": "Иван",
                "last_name": "Иванов",
                "email": "ivanov@example.com",
                "passport_number": "4500 123456",
                "home_address": "Москва, ул. Лесная, 10",
                "nationality": "Русский",
            },
            {
                "username": "petrova",
                "first_name": "Анна",
                "last_name": "Петрова",
                "email": "petrova@example.com",
                "passport_number": "4501 234567",
                "home_address": "Санкт-Петербург, Невский проспект, 20",
                "nationality": "Русская",
            },
            {
                "username": "sidorov",
                "first_name": "Павел",
                "last_name": "Сидоров",
                "email": "sidorov@example.com",
                "passport_number": "4502 345678",
                "home_address": "Казань, ул. Баумана, 5",
                "nationality": "Русский",
            },
        ]
        users = []
        for data in demo_users:
            user, created = User.objects.get_or_create(username=data["username"], defaults=data)
            if created:
                user.set_password("DemoPass123!")
                user.save()
            users.append(user)

        demo_cars = [
            {"brand": "Toyota", "model_name": "Camry", "year": 2021, "registration_number": "A111AA", "vin": "JTNB11HK303000001", "color": "Белый"},
            {"brand": "Kia", "model_name": "K5", "year": 2022, "registration_number": "B222BB", "vin": "KNAG241ABN5000001", "color": "Чёрный"},
            {"brand": "Hyundai", "model_name": "Solaris", "year": 2020, "registration_number": "C333CC", "vin": "Z94K241CBLR000001", "color": "Серый"},
        ]
        cars = []
        for data in demo_cars:
            car, created = Car.objects.get_or_create(registration_number=data["registration_number"], defaults=data)
            cars.append(car)

        periods = [
            (users[0], cars[0], date(2021, 5, 1)),
            (users[1], cars[1], date(2022, 3, 10)),
            (users[2], cars[2], date(2020, 8, 15)),
        ]
        for owner, car, start in periods:
            Ownership.objects.get_or_create(owner=owner, car=car, start_date=start, defaults={"end_date": None})

        self.stdout.write(self.style.SUCCESS("Демонстрационные данные добавлены. Пароль созданных пользователей: DemoPass123!"))
