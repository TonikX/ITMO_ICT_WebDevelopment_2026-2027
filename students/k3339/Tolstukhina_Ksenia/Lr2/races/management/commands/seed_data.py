from django.core.management.base import BaseCommand
from races.models import User, Auto, Race, Result, Registration, Comment
from datetime import date, time, timedelta


class Command(BaseCommand):
    help = 'Загружает тестовые данные для лабораторной'

    def handle(self, *args, **kwargs):
        if User.objects.exists():
            self.stdout.write(self.style.WARNING('База уже содержит данные'))
            return

        admin = User.objects.create_superuser(
            username='anxi', password='pass', email='anxi@example.com'
        )
        admin.first_name = 'Anxi'
        admin.last_name = 'Ax'
        admin.team = 'Red Bull Racing'
        admin.racer_class = 'pro'
        admin.driving_experience = 10
        admin.birthday = date(2000, 11, 26)
        admin.save()

        alex = User.objects.create_user(
            username='alex', password='alexpass123',
            first_name='Александр', last_name='Александров',
            team='Ferrari', racer_class='junior', driving_experience=3,
            birthday=date(2006, 3, 20)
        )

        lexi = User.objects.create_user(
            username='lexi', password='lexiapass123',
            first_name='Алексия', last_name='Бренсон',
            team='Mercedes', racer_class='am', driving_experience=130,
            birthday=date(1659, 11, 13)
        )

        # --- Автомобили ---
        auto1 = Auto.objects.create(
            state='A123BC', make='Ferrari', model='488 GTB', color='Красный', owner=lexi
        )
        auto2 = Auto.objects.create(
            state='B456CD', make='Mercedes', model='AMG GT', color='Чёрный', owner=alex
        )
        auto3 = Auto.objects.create(
            state='C789DE', make='Red Bull', model='RB16B', color='Серобурмалиновый', owner=admin
        )

        # --- Гонки ---
        race1 = Race.objects.create(
            name='Гран-при Монако',
            description='Легендарная городская трасса',
            date=date(2025, 5, 25),
            start_time=time(14, 0),
            end_time=time(16, 0),
        )
        race2 = Race.objects.create(
            name='Гран-при Италии',
            description='Монца, скоростная трасса',
            date=date(2025, 9, 7),
            start_time=time(15, 0),
            end_time=time(17, 0),
        )
        race3 = Race.objects.create(
            name='Гран-при Японии',
            description='Сузука, восьмёрка',
            date=date(2025, 10, 12),
            start_time=time(7, 0),
            end_time=time(9, 0),
        )

        # --- Регистрации ---
        Registration.objects.create(user=admin, race=race1)
        Registration.objects.create(user=alex, race=race1)
        Registration.objects.create(user=admin, race=race2)
        Registration.objects.create(user=lexi, race=race2)
        Registration.objects.create(user=alex, race=race3)

        # --- Результаты ---
        Result.objects.create(user=admin, auto=auto3, race=race1, duration=timedelta(hours=2, minutes=15))
        Result.objects.create(user=alex, auto=auto2, race=race1, duration=timedelta(hours=2, minutes=20))
        Result.objects.create(user=lexi, auto=auto1, race=race2, duration=timedelta(hours=1, minutes=58))

        # --- Комментарии ---
        Comment.objects.create(
            user=alex, race=race1, race_date=race1.date,
            text='Отличная гонка, спасибо организаторам!',
            comment_type='race', rating=9,
        )
        Comment.objects.create(
            user=lexi, race=race1, race_date=race1.date,
            text='Хочу обсудить сотрудничество с командой.',
            comment_type='cooperation', rating=8,
        )
        Comment.objects.create(
            user=admin, race=race2, race_date=race2.date,
            text='Трасса в Монце — классика',
            comment_type='other', rating=10,
        )

        self.stdout.write(self.style.SUCCESS('Тестовые данные загружены'))
