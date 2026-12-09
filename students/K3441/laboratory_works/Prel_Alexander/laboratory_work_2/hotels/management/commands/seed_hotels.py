"""Вымышленные отели и относительные даты для первого локального запуска."""

from datetime import timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from project_first_app.models import User
from hotels.models import Amenity, Hotel, Room, Booking, Review


class Command(BaseCommand):
    help = "Добавить демонстрационные отели, не перезаписывая существующие записи"

    @transaction.atomic
    def handle(self, *args, **options):
        amenities = [
            Amenity.objects.get_or_create(name=name)[0]
            for name in ["Wi-Fi", "Завтрак", "Рабочее место", "Вид на воду", "Кондиционер"]
        ]
        rooms = []
        data = [
            (
                "Тихий берег",
                "Санкт-Петербург",
                "Набережная Учебная, 12",
                "ООО «Берег Демо»",
                "Небольшой городской отель у воды. Тихий двор, библиотека и неспешные завтраки.",
                4200,
            ),
            (
                "Лесная линия",
                "Петрозаводск",
                "Лесной переулок, 7",
                "ООО «Линия Демо»",
                "Светлые комнаты рядом с парком. Удобная отправная точка для прогулок и поездок к озеру.",
                3500,
            ),
            (
                "Дом на холме",
                "Казань",
                "Улица Примерная, 24",
                "ИП Учебный Д. Д.",
                "Камерный отель в старой части города. Современные номера и тёплый общий зал.",
                3900,
            ),
        ]
        for name, city, address, owner, description, base_price in data:
            hotel, _ = Hotel.objects.get_or_create(
                name=name,
                city=city,
                defaults={"address": address, "owner_name": owner, "description": description},
            )
            for index, (kind, label) in enumerate(Room.TYPES):
                room, created = Room.objects.get_or_create(
                    hotel=hotel,
                    number=str(101 + index),
                    defaults={
                        "room_type": kind,
                        "price": Decimal(base_price + index * 1800),
                        "capacity": index + 2,
                        "description": {
                            "standard": "Уютный номер с двуспальной кроватью, письменным столом и собственной ванной.",
                            "studio": "Просторная студия с зоной отдыха, большим окном и дополнительным спальным местом.",
                            "suite": "Две отдельные зоны для сна и отдыха. Большой стол, диван и спокойный вид из окна.",
                        }[kind],
                    },
                )
                if created:
                    room.amenities.set(
                        amenities[:3] + ([amenities[3]] if index == 2 else [amenities[4]])
                    )
                rooms.append(room)
        student = User.objects.get(username="student")
        today, now = timezone.localdate(), timezone.now()
        guest, created = User.objects.get_or_create(
            username="guest_demo", defaults={"first_name": "Вера", "last_name": "Примерова"}
        )
        if created:
            guest.set_unusable_password()
            guest.save()
        for room, user, start, end, status in [
            (rooms[0], student, 3, 6, Booking.BOOKED),
            (rooms[1], student, 0, 2, Booking.BOOKED),
            (rooms[3], guest, -5, -2, Booking.CHECKED_OUT),
            (rooms[4], guest, -1, 2, Booking.CHECKED_IN),
            (rooms[6], guest, -45, -40, Booking.CHECKED_OUT),
        ]:
            if not Booking.objects.filter(room=room, user=user).exists():
                booking = Booking.objects.create(
                    room=room,
                    user=user,
                    check_in=today + timedelta(days=start),
                    check_out=today + timedelta(days=end),
                    guests=2,
                )
                if status != Booking.BOOKED:
                    # Только фикстура: воспроизводим прошлое проживание, не меняя системные часы.
                    Booking.objects.filter(pk=booking.pk).update(
                        status=status,
                        checked_in_at=now + timedelta(days=start),
                        checked_out_at=now + timedelta(days=end)
                        if status == Booking.CHECKED_OUT
                        else None,
                    )
        reviews = [
            "Тихий номер и удобная кровать. Хорошо отдохнули после прогулок.",
            "Удобный рабочий стол и быстрый интернет. Завтраки понравились.",
            "Чисто, светло, приветливые сотрудники. Вернёмся ещё.",
            "Хорошее расположение. Вечером было спокойно.",
            "Удобно остановиться на выходные. Всё соответствовало описанию.",
            "Просторный номер, достаточно места для вещей.",
        ]
        if not rooms[0].reviews.exists():
            for index, text in enumerate(reviews):
                review = Review(
                    room=rooms[0],
                    user=guest,
                    stay_start=today - timedelta(days=10 + index * 3),
                    stay_end=today - timedelta(days=8 + index * 3),
                    rating=8 + index % 3,
                    text=text,
                )
                review.full_clean()
                review.save()
        self.stdout.write(
            self.style.SUCCESS(
                "Созданы 3 демонстрационных отеля, 9 номеров, бронирования и отзывы. Все данные вымышлены."
            )
        )
