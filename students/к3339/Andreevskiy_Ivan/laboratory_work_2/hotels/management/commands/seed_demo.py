from datetime import timedelta
import secrets

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from hotels.models import Hotel, Room, Booking, Review
from hotels.services import report_period


class Command(BaseCommand):
    help = 'Добавить учебные отели, гостей и примеры проживания без изменения существующих данных'

    @transaction.atomic
    def handle(self, *args, **options):
        local = settings.BASE_DIR / '.local'
        local.mkdir(exist_ok=True)
        credentials = local / 'demo_credentials.txt'
        accounts = []
        for username, staff in [('lab_admin', True), ('lab_guest', False)]:
            user = get_user_model().objects.filter(username=username).first()
            if user is None:
                password = secrets.token_urlsafe(18)
                user = get_user_model().objects.create_user(username, f'{username}@example.test', password, is_staff=staff, is_superuser=staff)
                accounts.append(f'{username}: {password}')
        if accounts:
            credentials.touch(mode=0o600)
            with credentials.open('a') as file:
                file.write('\n'.join(accounts) + '\n')
        guest = get_user_model().objects.get(username='lab_guest')
        rooms = []
        for i, name in enumerate(['Нева', 'Балтика', 'Ладога', 'Север', 'Панорама', 'Аврора'], 1):
            hotel, _ = Hotel.objects.get_or_create(name=f'Учебный отель «{name}»', address=f'Санкт-Петербург, Учебная улица, {i}', defaults={'owner': 'Учебная гостиничная компания', 'description': 'Демонстрационные данные лабораторной работы №2.'})
            room, _ = Room.objects.get_or_create(hotel=hotel, room_type='Стандарт №1', defaults={'price': 2000+i*200, 'capacity': 2, 'amenities': 'Wi-Fi, душ, рабочее место'})
            Room.objects.get_or_create(hotel=hotel, room_type='Семейный №2', defaults={'price': 4000+i*200, 'capacity': 4, 'amenities': 'Wi-Fi, кухня, две комнаты'})
            rooms.append(room)
        today = timezone.localdate()
        now = timezone.now()
        start, _ = report_period(now)
        # Reserved guest: ready for a staff check-in demonstration.
        Booking.objects.get_or_create(user=guest, room=rooms[0], check_in=today, check_out=today+timedelta(days=3))
        # A guest who arrived before the report period and is still staying.
        Booking.objects.get_or_create(user=guest, room=rooms[1], check_in=timezone.localtime(start).date()-timedelta(days=5), check_out=today+timedelta(days=2), defaults={'status':Booking.Status.CHECKED_IN, 'checked_in_at':start-timedelta(days=5)})
        # Completed stay within the report period.
        Booking.objects.get_or_create(user=guest, room=rooms[2], check_in=today-timedelta(days=10), check_out=today-timedelta(days=7), defaults={'status':Booking.Status.CHECKED_OUT, 'checked_in_at':now-timedelta(days=10), 'checked_out_at':now-timedelta(days=7)})
        Review.objects.get_or_create(user=guest, room=rooms[2], stay_start=today-timedelta(days=10), stay_end=today-timedelta(days=7), defaults={'rating':9, 'comment':'Тихий номер, удобное расположение. Учебный отзыв.'})
        self.stdout.write(self.style.SUCCESS('Учебные данные готовы. Повторный запуск не создаёт дубликаты.'))
        self.stdout.write(f'Учётные данные: {credentials}')
