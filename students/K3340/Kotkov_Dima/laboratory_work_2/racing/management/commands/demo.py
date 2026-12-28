from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from racing.models import Race, Entry, Result, Review


class Command(BaseCommand):
    help = "Добавить учебные гонки и результаты"

    def handle(self, **options):
        tracks = [
            "Игора Драйв",
            "Смоленское кольцо",
            "Казань Ринг",
            "Нижегородское кольцо",
        ]
        stages = [
            "Северный кубок",
            "Спринт на кольце",
            "Кубок Волги",
            "Гран-при осени",
            "Зимняя серия",
            "Кубок трассы",
            "Ледовый спринт",
            "Открытый заезд",
            "Весенний этап",
            "Финал чемпионата",
        ]
        for i, title in enumerate(stages):
            race, _ = Race.objects.get_or_create(
                title=title,
                track=tracks[i % 4],
                defaults={"date": timezone.localdate() + timedelta(days=i * 7 - 10)},
            )
            for j, (name, team, car) in enumerate(
                [
                    ("Илья Серов", "Вектор", "Mazda MX-5 · 2.0"),
                    ("Анна Лукина", "Север", "Toyota GR86 · 2.4"),
                    ("Павел Юдин", "Маяк", "Subaru BRZ · 2.0"),
                ]
            ):
                user, new = User.objects.get_or_create(username=f"pilot_{j+1}")
                if new:
                    user.set_unusable_password()
                    user.save()
                entry, _ = Entry.objects.get_or_create(
                    user=user,
                    race=race,
                    defaults=dict(
                        name=name,
                        team=team,
                        car=car,
                        bio="Участник кольцевой серии",
                        experience=j + 2,
                        category="GT",
                    ),
                )
                if i < 2:
                    for heat in [1, 2]:
                        place = (j + heat) % 3 + 1
                        Result.objects.get_or_create(
                            entry=entry,
                            heat=heat,
                            defaults=dict(
                                place=place, seconds=82 + place * 0.714 + heat
                            ),
                        )
            if i < 2:
                Review.objects.get_or_create(
                    race=race,
                    author=user,
                    kind="race",
                    defaults=dict(
                        rating=9, text="Будет ли ещё один этап на этой трассе?"
                    ),
                )
