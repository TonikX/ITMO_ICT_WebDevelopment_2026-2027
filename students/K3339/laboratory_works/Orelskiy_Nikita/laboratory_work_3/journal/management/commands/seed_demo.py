import os
from datetime import datetime, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from journal.models import Ascent, Climber, Club, Mountain, Participation, Section


class Command(BaseCommand):
    help = "Заполнить пустой журнал клуба примерами за июль 2026 года"

    @transaction.atomic
    def handle(self, *args, **options):
        if Club.objects.exists() or Mountain.objects.exists() or User.objects.exists():
            self.stdout.write("В базе уже есть данные. Примеры не добавлены.")
            return
        admin_password = os.getenv("CLUB_ADMIN_PASSWORD")
        member_password = os.getenv("CLUB_MEMBER_PASSWORD")
        if not admin_password or not member_password:
            raise CommandError("Задайте CLUB_ADMIN_PASSWORD и CLUB_MEMBER_PASSWORD.")
        User.objects.create_user("admin", "admin@example.org", admin_password, is_staff=True)
        member = User.objects.create_user("climber", "climber@example.org", member_password)
        club = Club.objects.create(
            name="Вертикаль",
            country="Россия",
            city="Санкт-Петербург",
            contact_person="Виктор Карпов",
            email="vertical@example.org",
            phone="+7 000 100 11 22",
        )
        guest = Club.objects.create(
            name="Пик",
            country="Россия",
            city="Казань",
            contact_person="Анна Лебедева",
            email="peak@example.org",
            phone="+7 000 100 33 44",
        )
        sections = [
            Section.objects.create(name=name, club=club)
            for name in ["Север", "Ветер", "Высота"]
        ]
        names = [
            "Мария Соколова",
            "Кирилл Миронов",
            "Андрей Серов",
            "Елизавета Котова",
            "Роман Юдин",
            "Диана Власова",
            "Глеб Мельников",
            "Алиса Громова",
            "Артем Соловьев",
            "Максим Крылов",
        ]
        people = []
        for i, name in enumerate(names):
            home = guest if i in (2, 6, 9) else club
            person = Climber.objects.create(
                full_name=name,
                club=home,
                address=f"{home.city}, Сосновая улица, {i + 1}",
                phone=f"+7 000 200 00 {i:02}",
                user=member if i == 0 else None,
            )
            people.append(person)
        kazbek = Mountain.objects.create(
            name="Казбек", height_m=5033, country="Грузия", region="Большой Кавказ"
        )
        elbrus = Mountain.objects.create(
            name="Эльбрус", height_m=5642, country="Россия", region="Кавказ"
        )
        belukha = Mountain.objects.create(
            name="Белуха", height_m=4506, country="Россия", region="Алтай"
        )
        Mountain.objects.create(
            name="Монблан", height_m=4806, country="Франция", region="Альпы"
        )
        outings = [
            (3, kazbek, "От Степанцминды через ледник Гергети", [0, 1, 2]),
            (5, elbrus, "С юга через скалы Пастухова", [0, 3, 4, 5]),
            (18, elbrus, "С севера через скалы Ленца", [0, 6, 7, 8, 9]),
        ]
        for section, (day, mountain, route, indices) in zip(sections, outings):
            start = timezone.make_aware(datetime(2026, 7, day, 5))
            ascent = Ascent.objects.create(
                section=section,
                mountain=mountain,
                route_description=route,
                status=Ascent.Status.COMPLETED,
                planned_start=start,
                planned_end=start + timedelta(hours=12),
                actual_start=start + timedelta(minutes=10),
                actual_end=start + timedelta(hours=11),
                group_success=True,
                group_note="Участник вернулся с базы сопровождения после осмотра врачом."
                if day == 18
                else None,
            )
            for position, i in enumerate(indices):
                incident = day == 18 and i == 9
                Participation.objects.create(
                    ascent=ascent,
                    climber=people[i],
                    is_leader=position == 0,
                    individual_success=not incident,
                    incident_type="Травма" if incident else None,
                    incident_description="Подвернул ногу на подходе к леднику."
                    if incident
                    else None,
                )
        start = timezone.make_aware(datetime(2027, 5, 14, 6))
        plan = Ascent.objects.create(
            section=sections[0],
            mountain=belukha,
            route_description="От Аккемского озера через перевал Делоне",
            planned_start=start,
            planned_end=start + timedelta(days=3, hours=9),
        )
        plan.climbers.set(people[:4])
        self.stdout.write("Добавлены клубы, альпинисты, три выхода за июль и один план.")
